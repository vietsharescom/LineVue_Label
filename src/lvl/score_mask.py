"""Cham nhap tren gold — mask (so chinh), box tu mask, OBB, so sanh 2 model, bang nhap sai lop, tep cham tai lap.
LVL-FID-005 v1.0 (APPROVED; OBB theo v1.1 / quyet dinh 25). Luat ghep giong score.match (Hungarian 1-1, IoU >= 0,3 tinh,
uu tien so cap hop le roi tong IoU). Gold doc qua gold.read_for_scoring (module nay la ben doc hop le, FID-003 §3.5).
@req SRS-CS-004 SRS-CS-008"""
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np
from scipy.optimize import linear_sum_assignment

from . import gold as goldmod
from . import masks
from .score import _hit, prf
from .store import sha256_file

SCORER_VERSION = "score_mask 1.0"
IOU_MAIN = 0.3                                  # Q4: 0,3 la so chinh (FID-005 v1.0), bao kem 0,5 / 0,7
EXTRA_IOU = (0.5, 0.7)
MIN_UNITS = 5


class ScoreError(ValueError):
    pass


@dataclass
class MaskPred:
    frame_id: str
    label: str
    mask: object = None          # np.ndarray (h, w) hoac None (nhanh chi co box)
    box: tuple = None            # box VLM goc (x, y, w, h)
    score: float = 0.5


@dataclass
class MaskGold:
    frame_id: str
    label: str
    mask: object                 # np.ndarray (h, w)
    unit: str = ""
    box: tuple = None


def match_pairs(m: np.ndarray, thr: float):
    """Ghep 1-1 giong score.match; tra [(i_pred, j_gold, iou)] chi cap hop le."""
    if m.size == 0:
        return []
    valid = m >= thr
    r, c = linear_sum_assignment(np.where(valid, min(m.shape) + 1 + m, 0.0), maximize=True)
    return [(int(i), int(j), float(m[i, j])) for i, j in zip(r, c) if valid[i, j]]


def _f1(tp, fp, fn):
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0


def _boot(unit_rows: dict, n: int, seed: int, fn):
    """Bootstrap theo don vi; TINH LAI so trong moi lan lay mau (fn nhan tong cac hang)."""
    keys = sorted(unit_rows)
    if not keys:
        return None
    arr = np.array([unit_rows[k] for k in keys], dtype=float)
    rng = np.random.default_rng(seed)
    vals = [fn(arr[rng.integers(0, len(arr), len(arr))].sum(0)) for _ in range(n)]
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def load_gold(store, class_id: str, version: int, purpose: str, by: str):
    """Doc gold qua duong duy nhat cua FID-003 -> [MaskGold], meta (hash, vai tro, don vi tung khung)."""
    g = goldmod.read_for_scoring(store, class_id, version, purpose, by)
    out = []
    for a in g["annotations"]:
        if a.get("uncertain"):
            continue                              # co `uncertain`: khong tinh vao cham, bao rieng (FID-003 §3.2)
        m = masks.decode(a["mask"], *a["mask"]["size"]) if a.get("mask") else None
        out.append(MaskGold(a["image_id"], a["class_id"], m, g["frame_units"].get(a["image_id"], ""), tuple(a["bbox"])))
    meta = {k: g[k] for k in ("annotation_hash", "dataset_manifest_hash", "gold_role", "gold_version", "definition_version",
                              "manifest_sha256", "frame_units", "images")}
    meta["n_uncertain"] = sum(bool(a.get("uncertain")) for a in g["annotations"])
    return out, meta


def gold_box_gts(store, class_versions: dict, purpose: str, by: str):
    """Box gold cua nhieu lop qua read_for_scoring (FID-003 §3.5) -> ([score.Gt], {frame_id: don vi}, {lop: meta}).
    class_versions: {class_id: gold_version}. Dung cho cham box FID-001 / EXP-002 tren gold da dong bang."""
    from .data import Gt
    gts, frames, metas = [], {}, {}
    for cid, ver in sorted(class_versions.items()):
        golds, meta = load_gold(store, cid, ver, purpose, by)
        metas[cid] = {k: meta[k] for k in ("annotation_hash", "dataset_manifest_hash", "gold_role", "gold_version", "manifest_sha256")}
        for f in meta["images"]:
            frames.setdefault(f, meta["frame_units"].get(f, f"frame:{f}"))
        gts += [Gt(g.frame_id, tuple(g.box), cid, g.unit) for g in golds]
    return gts, frames, metas


# ----------------------------------------------------------------------------- §3.2 mask + §3.6 OBB
def score_masks(frames: dict, preds, golds, thr=IOU_MAIN, extra=EXTRA_IOU, n_boot=2000, seed=0) -> dict:
    """frames: {frame_id: unit}. Tra so mask + OBB + dem. Mask gold rong / sai kich thuoc -> ScoreError."""
    by_g, by_p = defaultdict(list), defaultdict(list)
    for g in golds:
        if g.frame_id not in frames:
            continue
        if g.mask is None or masks.area(g.mask) == 0:
            raise ScoreError(f"mask gold rong o {g.frame_id} — nhan khong hop le, FID-003 phai sua")
        by_g[g.frame_id].append(g)
    invalid = 0
    for p in preds:
        if p.frame_id not in frames:
            continue
        if p.mask is None or masks.area(p.mask) == 0:
            invalid += 1                          # dau ra loi: dem, tinh nhu khong co du doan
            continue
        by_p[p.frame_id].append(p)
    for f in set(by_g) | set(by_p):
        shapes = {x.mask.shape for x in by_g.get(f, []) + by_p.get(f, [])}
        if len(shapes) > 1:
            raise ScoreError(f"kich thuoc mask khac nhau o {f}: {shapes}")

    rows = defaultdict(lambda: np.zeros(5))       # don vi -> [tp, fp, fn, tong q, n_gold]   (mask, nguong chinh)
    orows = defaultdict(lambda: np.zeros(3))      # don vi -> [tp, fp, fn]                   (OBB)
    extra_cnt = {t: np.zeros(3) for t in extra}
    tp_ious, ang_err, ctr_px, ctr_pct = [], [], [], []
    for f, unit in frames.items():
        P, G = by_p.get(f, []), by_g.get(f, [])
        m = np.array([[masks.mask_iou(p.mask, g.mask) for g in G] for p in P]) if P and G else np.zeros((len(P), len(G)))
        pairs = match_pairs(m, thr)
        q = np.zeros(len(G))
        for _, j, v in pairs:
            q[j] = v
            tp_ious.append(v)
        tp = len(pairs)
        rows[unit] += [tp, len(P) - tp, len(G) - tp, q.sum(), len(G)]
        for t in extra:
            k = len(match_pairs(m, t))
            extra_cnt[t] += [k, len(P) - k, len(G) - k]
        po = [masks.obb_info(p.mask) for p in P]
        go = [masks.obb_info(g.mask) for g in G]
        om = np.array([[masks.obb_iou(a["points"], b["points"]) for b in go] for a in po]) if P and G else np.zeros((len(P), len(G)))
        opairs = match_pairs(om, thr)
        orows[unit] += [len(opairs), len(P) - len(opairs), len(G) - len(opairs)]
        for i, j, _ in opairs:
            a, b = po[i], go[j]
            if not (a["angle_unstable"] or b["angle_unstable"] or a["obb_multi_part"] or b["obb_multi_part"]):
                ang_err.append(masks.angle_diff(a["theta"], b["theta"]))
            d = float(np.hypot(a["cx"] - b["cx"], a["cy"] - b["cy"]))
            ctr_px.append(d)
            ctr_pct.append(100 * d / b["w"])
    tot = sum(rows.values(), np.zeros(5))
    otot = sum(orows.values(), np.zeros(3))
    n_units = len([u for u, r in rows.items() if r[4] > 0])
    res = {
        "mask": {**prf(*map(int, tot[:3])),
                 "median_iou_tp": float(np.median(tp_ious)) if tp_ious else None,
                 "e2e_iou": float(tot[3] / tot[4]) if tot[4] else None,
                 "f1_ci95": _boot(rows, n_boot, seed, lambda s: _f1(*s[:3])),
                 "e2e_iou_ci95": _boot(rows, n_boot, seed, lambda s: s[3] / s[4] if s[4] else 0.0),
                 **{f"f1_iou{t}": prf(*map(int, extra_cnt[t]))["f1"] for t in extra}},
        "obb": {**prf(*map(int, otot)), "f1_ci95": _boot(orows, n_boot, seed, lambda s: _f1(*s)),
                "angle_err_deg_median": float(np.median(ang_err)) if ang_err else None, "n_angle_pairs": len(ang_err),
                "center_err_px_median": float(np.median(ctr_px)) if ctr_px else None,
                "center_err_pct_long_side_median": float(np.median(ctr_pct)) if ctr_pct else None,
                "note": "goc chi tren cap trung khong co angle_unstable / obb_multi_part; khong gom vat bi bo sot"},
        "counts": {"n_units_with_gold": n_units, "n_units": len(rows), "n_frames": len(frames),
                   "n_frames_with_gold": len(by_g), "n_gold": int(tot[4]),
                   "n_pred": int(sum(len(v) for v in by_p.values())), "invalid_pred": invalid},
        "geometry_version": masks.GEOMETRY_VERSION,
    }
    if n_units < MIN_UNITS:
        res["warning"] = f"{n_units} don vi co gold < {MIN_UNITS}: chi mo ta, khong ket luan (Andy #70)"
    return res


# ----------------------------------------------------------------------------- §3.3 so 2 nhanh / 2 model (ghep cap)
def _box_counts(frames, preds, golds, thr):
    """{frame: (tp, fp, fn)} cho box / diem — cung luat ghep."""
    bp, bg = defaultdict(list), defaultdict(list)
    for p in preds:
        bp[p[0]].append(p[1])
    for g in golds:
        bg[g[0]].append(g[1])
    out = {}
    for f in frames:
        P, G = bp.get(f, []), bg.get(f, [])
        m = np.array([[_hit(p, g) for g in G] for p in P]) if P and G else np.zeros((len(P), len(G)))
        k = len(match_pairs(m, thr))
        out[f] = (k, len(P) - k, len(G) - k)
    return out


def paired_bootstrap(counts_a: dict, counts_b: dict, frames: dict, n=2000, seed=0) -> dict:
    """KTC 95 % cua hieu F1(B) - F1(A); moi lan lay mau giu nguyen cap ket qua 2 nhanh tren cung don vi, tinh lai F1."""
    rows = defaultdict(lambda: np.zeros(6))
    for f, unit in frames.items():
        rows[unit] += list(counts_a.get(f, (0, 0, 0))) + list(counts_b.get(f, (0, 0, 0)))
    tot = sum(rows.values(), np.zeros(6))
    fa, fb = _f1(*tot[:3]), _f1(*tot[3:])
    ci = _boot(rows, n, seed, lambda s: _f1(*s[3:]) - _f1(*s[:3]))
    return {"f1_a": fa, "f1_b": fb, "delta": fb - fa, "delta_ci95": ci, "method": f"bootstrap ghep cap theo don vi, n={n}, seed={seed}"}


def sam_helps(frames: dict, preds, gold_boxes, thr=IOU_MAIN, n_boot=2000, seed=0) -> dict:
    """§3.4: box VLM goc vs box suy tu mask SAM 3, ca hai so voi CUNG box gold; ghep doc lap tung nhanh.
    preds: [MaskPred] co .box (VLM) va .mask (SAM 3). gold_boxes: [(frame_id, box)]."""
    vlm = [(p.frame_id, p.box) for p in preds if p.box is not None and p.frame_id in frames]
    sam, sam_err = [], 0
    for p in preds:
        if p.frame_id not in frames:
            continue
        b = masks.bbox_from_mask(p.mask) if p.mask is not None else None
        if b is None:
            sam_err += 1                          # mask rong / khong doi duoc -> loi cua nhanh SAM 3
        else:
            sam.append((p.frame_id, b))
    ca = _box_counts(frames, vlm, gold_boxes, thr)
    cb = _box_counts(frames, sam, gold_boxes, thr)
    out = paired_bootstrap(ca, cb, frames, n_boot, seed)
    out.update({"a": "box VLM goc", "b": "box suy tu mask SAM 3", "sam_branch_errors": sam_err,
                "limit": "SAM 3 chi duoc goi tren box VLM: do muc tinh chinh ung vien, khong chung minh tim vat VLM bo sot"})
    return out


# ----------------------------------------------------------------------------- §3.5 bang nhap sai lop
def confusion_table(frames: dict, preds, golds, thr=IOU_MAIN) -> dict:
    """O (A, B), A != B: so don vi doc lap co >= 1 nhap prompt A ghep duoc (IoU >= thr) voi gold B; kem so cap.
    Dung mask neu ca hai co mask, khong thi box. Gold B chi dem 1 lan moi hang (ghep 1-1). Chan doan, khong ket luan nguyen nhan."""
    def sim(p, g):
        if p.mask is not None and g.mask is not None:
            return masks.mask_iou(p.mask, g.mask)
        return _hit(p.box, g.box)
    out = {}
    pa = sorted({p.label for p in preds})
    gb = sorted({g.label for g in golds})
    for A in pa:
        for B in gb:
            if A == B:
                continue
            units, pairs = set(), 0
            for f in frames:
                P = [p for p in preds if p.frame_id == f and p.label == A]
                G = [g for g in golds if g.frame_id == f and g.label == B]
                if not P or not G:
                    continue
                prs = match_pairs(np.array([[sim(p, g) for g in G] for p in P]), thr)
                pairs += len(prs)
                units |= {G[j].unit or frames[f] for _, j, _ in prs}
            if pairs:
                out[f"{A}|{B}"] = {"units": len(units), "pairs": pairs}
    return out


# ----------------------------------------------------------------------------- §3.8 tep cham
def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def evaluation_config(thr=IOU_MAIN, extra=EXTRA_IOU, n_boot=2000, seed=0) -> dict:
    return {"iou_main": thr, "iou_extra": list(extra), "matching": "hungarian 1-1, iou>=thr, max so cap roi tong iou",
            "scorer_version": SCORER_VERSION, "geometry_version": masks.GEOMETRY_VERSION, "n_boot": n_boot, "seed": seed}


def write_evaluation(store, class_cfg: dict, gold_meta: dict, *, results: dict, model: dict, prompt: str,
                     selection_set: str, draft_path, unit_fallback: bool, eval_cfg: dict = None,
                     box_results: dict = None) -> dict:
    """Ghi scores/<class_id>/<evaluation_id>.json — moi luot mot id, khong ghi de. Tra {evaluation_id, path}."""
    if selection_set == "gold":
        raise ScoreError("khong duoc chon nguong / prompt tren gold (FID-005 §3.1)")
    eval_cfg = eval_cfg or evaluation_config()
    cid, dv = class_cfg["class_id"], class_cfg["definition_version"]
    if gold_meta["definition_version"] != dv:
        raise ScoreError(f"gold thuoc definition_version {gold_meta['definition_version']}, lop dang o {dv}")
    now = datetime.now(timezone.utc)
    draft_sha = sha256_file(store.check(draft_path))
    base = f"{cid}-{now.strftime('%Y%m%dT%H%M%S%f')}-{_h([draft_sha, gold_meta['annotation_hash'], eval_cfg])[:8]}"
    eid, k = base, 1
    while store.path("scores", f"{cid}/{eid}.json").exists():     # dong ho Windows tho: 2 luot lien nhau trung %f
        k += 1                                                     # -> them hau to -2, -3 ... (van khong ghi de)
        eid = f"{base}-{k}"
    rel = f"{cid}/{eid}.json"
    body = {
        "evaluation_id": eid, "gold_role": gold_meta["gold_role"], "gold_version": gold_meta["gold_version"],
        "dataset_manifest_hash": gold_meta["dataset_manifest_hash"], "annotation_hash": gold_meta["annotation_hash"],
        "class_definition_hash": class_cfg["config_hash"], "evaluation_config_hash": _h(eval_cfg), "evaluation_config": eval_cfg,
        "gold_sha256": gold_meta["manifest_sha256"], "draft_sha256": draft_sha,
        "model": model, "prompt": prompt, "selection_set": selection_set,
        "box": box_results if box_results is not None else "khong ho tro",
        "mask": results["mask"] if results and "mask" in results else "chua co — SAM 3 chua chay",
        "obb": results.get("obb", "chua co — SAM 3 chua chay"), "counts": results.get("counts"),
        "warning": results.get("warning"), "n_uncertain_excluded": gold_meta.get("n_uncertain", 0),
        "unit_fallback": bool(unit_fallback), "status": "complete", "run_at": now.isoformat(timespec="seconds"),
    }
    p = store.write_json("scores", rel, body, class_id=cid, definition_version=dv)
    return {"evaluation_id": eid, "path": p}


def compare_evaluations(store, class_id: str, eid_a: str, eid_b: str) -> dict:
    """So 2 tep cham: tu choi neu khac gold (annotation_hash), khac lop / phien ban, khac cau hinh cham."""
    a = store.read_json("scores", f"{class_id}/{eid_a}.json")
    b = store.read_json("scores", f"{class_id}/{eid_b}.json")
    for k in ("class_id", "definition_version", "annotation_hash", "evaluation_config_hash"):
        if a.get(k) != b.get(k):
            raise ScoreError(f"khong so duoc 2 luot cham: {k} khac nhau")
    return {"a": a["model"], "b": b["model"], "mask_f1": (a["mask"] or {}).get("f1") if isinstance(a["mask"], dict) else None,
            "mask_f1_b": (b["mask"] or {}).get("f1") if isinstance(b["mask"], dict) else None}
