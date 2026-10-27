"""Stage 2 (slide 2 duoi, o 12-16): train model pre-label rieng cua du an -> nhap box + mask -> nguoi sua -> den han train lai
-> chi giu neu tot hon tren gold. LVL-FID-007 v1.0 (Andy #334). Chi LOGIC + so ghi, KHONG GPU: model that nam sau `adapter`
(vd train_rfdetr.py, chua viet — cong 2 / 3 chua duyet). Moi doc / ghi qua ProjectStore; trang thai lop chi doi qua StateLog.
@req SRS-ST2-001 SRS-ST2-002 SRS-ST2-004 SRS-ST2-005 SRS-ST2-006 SRS-CS-003 SRS-CS-012"""
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np
from scipy.optimize import linear_sum_assignment

from .score import iou
from .score_mask import paired_bootstrap
from .store import StoreError, sha256_file

OUTCOMES = ("KEPT", "REJECTED", "INCONCLUSIVE", "NO_VALID_BASELINE")
REQUIRED_CFG = ("min_gain", "gold_decision_max_reads")            # bat buoc khai TRUOC khi cham (v0.5, khong mac dinh)
PRETRAIN_KEYS = ("weights", "source_url", "version", "sha256", "license_file", "license_file_sha256", "license_code",
                 "license_weights", "allowed_for_client", "accepted_by", "date")
FORBIDDEN_SOURCE = ("hydro", "cableinspect")                     # khong bao gio la khoi tao cho model giao khach (PA-015)
ELIGIBLE = ("ENOUGH_LABELS", "STAGE2")
MIN_GROUPS = 5                                                    # luat Andy #70: < 5 nhom don vi -> chi mo ta
MANIFEST_DIR = ("stage2", "manifests")
ISSUER = "lvl.stage2.build_manifest"


class Stage2Error(ValueError):
    pass


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- T4 / T14 cong pretrain
def check_pretrain(store, block: dict, *, client_project: bool) -> dict:
    """FID-007 §3.2: khoi `pretrain` cung khuon model_licences.sam3 — thieu / sai hash / chua duyet -> dung.
    Duong dan `weights`, `license_file` nam TRONG du an (models/), doc qua store.check."""
    if not isinstance(block, dict):
        raise Stage2Error("thieu khoi pretrain")
    miss = [k for k in PRETRAIN_KEYS if block.get(k) in (None, "")]
    if miss:
        raise Stage2Error(f"khoi pretrain thieu: {miss}")
    for k_path, k_sha in (("weights", "sha256"), ("license_file", "license_file_sha256")):
        p = store.check(block[k_path])
        if not p.exists():
            raise Stage2Error(f"{k_path} khong ton tai: {block[k_path]}")
        if sha256_file(p) != block[k_sha]:
            raise Stage2Error(f"{k_sha} khong khop tep {k_path}")
    src = " ".join(str(block.get(k, "")) for k in ("source_url", "weights", "trained_on")).lower()
    if client_project and any(w in src for w in FORBIDDEN_SOURCE):
        raise Stage2Error("Hydro / hydro_sim khong duoc lam khoi tao cho du an khach (PA-015)")
    if block.get("trained_on_project") not in (None, store.project_id):
        raise Stage2Error(f"khoi tao tu model cua du an khac ({block['trained_on_project']!r}) — cam (T14)")
    if client_project and block["allowed_for_client"] is not True:
        raise Stage2Error("allowed_for_client khong phai true cho du an khach")
    return {"weights_sha256": block["sha256"], "license_file_sha256": block["license_file_sha256"],
            "accepted_by": block["accepted_by"], "date": str(block["date"]), "allowed_for_client": block["allowed_for_client"]}


# ----------------------------------------------------------------------------- T1 T2 T3 T10 T12 T13 T14 manifest
def build_manifest(store, statelog, labels, images: dict, protected: dict, *, buffer_frames: int, near_duplicates=()):
    """o 12 dau vao. labels: [dict annotation_id, project_id, image_id, unit_id, class_id, definition_version, bbox,
    review_status, annotation_source, mask_status (verified / unknown), mask_source].
    images: {image_id: {sha256, split, video, seq, units, no_object_confirmed}} — moi anh du an (de kiem don vi 2 vai tro).
    protected: {image_sha256: set, units: set, frames: [(video, seq)]} = gold + TEST (danh sach hash FID-005 xuat).
    near_duplicates: [(image_id, protected_id, score)] tu perceptual hash — CHI canh bao.
    Tra {manifest_hash, path, manifest}. Sai -> Stage2Error, khong ghi gi."""
    pid = store.project_id
    bad_pid = sorted({l.get("project_id") for l in labels} - {pid})
    if bad_pid:
        raise Stage2Error(f"manifest chua project_id khac: {bad_pid} (T14)")
    eligible = sorted({(l["class_id"], l["definition_version"]) for l in labels
                       if statelog.state(l["class_id"], l["definition_version"]) in ELIGIBLE})
    if not eligible:
        raise Stage2Error("khong lop nao o ENOUGH_LABELS / STAGE2 — chua duoc train (T1)")
    # don vi o 2 vai tro (tren TOAN BO anh du an)
    roles = defaultdict(set)
    for im in images.values():
        for u in im.get("units", []):
            roles[u].add(im["split"])
    two = sorted(u for u, r in roles.items() if len(r) > 1)
    if two:
        raise Stage2Error(f"unit_id o 2 vai tro: {two[:5]} (T2)")
    kept, dropped = [], defaultdict(int)
    for l in labels:
        if l.get("review_status") != "reviewed":
            dropped["not_reviewed"] += 1
            continue
        kept.append(l)
    used = sorted({l["image_id"] for l in kept} | {i for i, im in images.items()
                                                    if im.get("no_object_confirmed") and im["split"] == "train"})
    for i in used:
        im = images.get(i)
        if im is None:
            raise Stage2Error(f"anh {i} khong co trong danh sach anh du an")
        if im["split"] != "train":
            raise Stage2Error(f"anh {i} co vai tro {im['split']!r}, chi 'train' duoc train (T2)")
        if im["sha256"] in protected.get("image_sha256", set()):
            raise Stage2Error(f"anh {i} trung hash gold / TEST (T2)")
        if set(im.get("units", [])) & set(protected.get("units", set())):
            raise Stage2Error(f"anh {i} mang don vi gold / TEST (T2)")
    pf = defaultdict(list)
    for v, s in protected.get("frames", []):
        pf[v].append(s)
    near_time = sorted(i for i in used if any(abs(images[i]["seq"] - s) <= buffer_frames for s in pf.get(images[i]["video"], [])))
    if near_time:
        raise Stage2Error(f"{len(near_time)} khung train nam trong vung dem {buffer_frames} khung cua gold / TEST: {near_time[:5]}")
    # nhanh mask (T10 / T12): khung ma MOI nhan co mask verified that; unknown KHONG bao gio thanh mask rong
    by_img = defaultdict(list)
    for l in kept:
        by_img[l["image_id"]].append(l)
    mask_frames, mask_excluded = [], 0
    for i in used:
        ls = by_img.get(i, [])
        if not ls:
            mask_frames.append(i)                                  # khung sach da xac nhan: khong vat -> khong mask loss
        elif all(l.get("mask_status") == "verified" and l.get("mask_source") != "pseudo_sam3" for l in ls):
            mask_frames.append(i)
        else:
            mask_excluded += 1
    body = {
        "issued_by": ISSUER, "project_id": pid, "created_at": _now(),
        "classes": [{"class_id": c, "definition_version": dv} for c, dv in eligible],
        "box_branch": {"images": used, "annotations": sorted(l["annotation_id"] for l in kept)},
        "mask_branch": {"images": mask_frames,
                        "annotations": sorted(l["annotation_id"] for l in kept if l["image_id"] in set(mask_frames)),
                        "excluded_frames_mask_unknown": mask_excluded},
        "image_sha256": {i: images[i]["sha256"] for i in used},
        "dropped": dict(dropped),
        "leakage_report": {"exact_hash_dup": 0, "unit_violations": 0, "within_buffer": 0, "buffer_frames": buffer_frames,
                           "near_duplicate_warnings": len(near_duplicates),
                           "near_duplicates": [list(x) for x in near_duplicates][:50]},
        "counts_by_class": _counts(kept, used, images),
    }
    mh = _h(body)
    p = store.write_json("models", "/".join(MANIFEST_DIR + (f"{mh}.json",)), {**body, "manifest_hash": mh})
    return {"manifest_hash": mh, "path": p, "manifest": body}


def load_manifest(store, manifest_hash: str) -> dict:
    """T13: chi manifest do build_manifest sinh, hash noi dung khop ten tep."""
    if not isinstance(manifest_hash, str):
        raise Stage2Error("train() chi nhan manifest_hash do build_manifest tra ve (T13)")
    rel = "/".join(MANIFEST_DIR + (f"{manifest_hash}.json",))
    if not store.path("models", rel).exists():
        raise Stage2Error(f"manifest {manifest_hash} khong do build_manifest sinh (T13)")
    o = store.read_json("models", rel)
    body = {k: v for k, v in o.items() if k != "manifest_hash"}
    if o.get("issued_by") != ISSUER or _h(body) != manifest_hash:
        raise Stage2Error("manifest bi sua sau khi kiem (hash khong khop) (T13)")
    return body


def _counts(labels, used, images):
    out = defaultdict(lambda: {"images": set(), "units": set(), "objects": 0, "verified_masks": 0})
    for l in labels:
        c = out[l["class_id"]]
        c["images"].add(l["image_id"])
        c["units"].add(l["unit_id"])
        c["objects"] += 1
        c["verified_masks"] += l.get("mask_status") == "verified" and l.get("mask_source") != "pseudo_sam3"
    return {k: {"images": len(v["images"]), "units": len(v["units"]), "objects": v["objects"],
                "verified_masks": int(v["verified_masks"])} for k, v in out.items()}


# ----------------------------------------------------------------------------- T5 train + ho so model + T1 STAGE2
def train(store, statelog, manifest_hash, adapter, *, pretrain: dict, client_project: bool, family: str, seed: int,
          config: dict, by: str, init: str = "from_public_pretrain", parent_model_id=None, cumulative_manifests=None):
    """o 12 / 16: chi qua day moi goi adapter. adapter.train(manifest, init=, seed=, config=) ->
    {weights_relpath (trong models/), conf_threshold, mask_match_iou, packages, vram_peak_mb, seconds}."""
    man = load_manifest(store, manifest_hash)
    lic = check_pretrain(store, pretrain, client_project=client_project)
    if init not in ("from_public_pretrain", "from_active_model"):
        raise Stage2Error(f"init la: {init}")
    if init == "from_active_model" and (not parent_model_id or not cumulative_manifests):
        raise Stage2Error("from_active_model can parent_model_id + manifest cong don (FID-007 §3.3)")
    base = f"stage2/{family}"
    k = 1
    while store.path("models", f"{base}/v{k}/record.json").exists():
        k += 1
    res = adapter.train(man, init=init, seed=seed, config=config)
    for f in ("weights_relpath", "conf_threshold", "mask_match_iou"):
        if res.get(f) is None:
            raise Stage2Error(f"adapter thieu {f}")
    model_id = f"{store.project_id}/{family}/v{k}"
    rec = {"model_id": model_id, "family": family, "version": k, "manifest_hash": manifest_hash,
           "classes": man["classes"], "init": init, "parent_model_id": parent_model_id,
           "cumulative_manifests": list(cumulative_manifests or []), "pretrain": lic, "seed": seed,
           "config": config, "config_hash": _h(config),
           "weights_sha256": sha256_file(store.path("models", res["weights_relpath"])),
           "conf_threshold": res["conf_threshold"], "mask_match_iou": res["mask_match_iou"],
           "thresholds_chosen_on": "train-val", "packages": res.get("packages", {}),
           "vram_peak_mb": res.get("vram_peak_mb"), "seconds": res.get("seconds"),
           "counts_by_class": man["counts_by_class"], "trained_by": by, "trained_at": _now(),
           "note": "trong so co the khac giua 2 lan do GPU khong tat dinh; dau vao + cau hinh tai lap duoc"}
    rp = store.write_json("models", f"{base}/v{k}/record.json", rec)
    moved = []
    for c in man["classes"]:                                       # P1-2: chuyen THEO LOP, khong ca du an
        cid, dv = c["class_id"], c["definition_version"]
        if statelog.state(cid, dv) == "ENOUGH_LABELS":
            ev = store.write_json("models", f"{base}/v{k}/class_{cid}.json",
                                  {"model_id": model_id, "record_sha256": sha256_file(rp)}, class_id=cid, definition_version=dv)
            statelog.transition(cid, dv, "STAGE2", by, reason=f"train {model_id} xong", evidence=[ev])
            moved.append(cid)
    return {"model_id": model_id, "record": rp, "moved_to_stage2": moved}


# ----------------------------------------------------------------------------- T7 den han
def count_new(labels, images: dict, since_annotations, triggers: dict) -> dict:
    """o 15: dem nhan da duyet MOI (chua co trong manifest model hien hanh), theo lop. triggers {class_id: so don vi | None}.
    None = chua co so (OPN-03) -> khong bao gio 'den han'."""
    seen = set(since_annotations)
    out = defaultdict(lambda: {"units": set(), "images": set(), "objects": 0, "masks": 0})
    for l in labels:
        if l.get("review_status") != "reviewed" or l["annotation_id"] in seen:
            continue
        c = out[l["class_id"]]
        c["units"].add(l["unit_id"])
        c["images"].add(l["image_id"])
        c["objects"] += 1
        c["masks"] += l.get("mask_status") == "verified" and l.get("mask_source") != "pseudo_sam3"
    res = {}
    for cid in set(out) | set(triggers):
        c = out.get(cid, {"units": set(), "images": set(), "objects": 0, "masks": 0})
        n = len(c["units"])
        trig = triggers.get(cid)
        res[cid] = {"new_independent_units": n, "new_reviewed_images": len(c["images"]), "new_positive_objects": c["objects"],
                    "new_verified_masks": int(c["masks"]), "trigger": trig, "due": trig is not None and n >= trig}
    clean = {i for i, im in images.items() if im.get("no_object_confirmed") and i not in seen}
    res["_new_clean_images"] = len(clean)
    return res


# ----------------------------------------------------------------------------- T6 hop dong dau ra
MATCH_MODES = ("pixels", "bbox")
FLAG_DISAGREE, FLAG_SHARED = "MASK_DISAGREE", "MASK_SHARED"


def _decode(rle):
    from . import masks
    return masks.decode(rle, *rle["size"]).astype(bool)


def _px_in_box(m, box) -> int:
    H, W = m.shape
    x0, y0 = max(0, int(np.floor(box[0]))), max(0, int(np.floor(box[1])))
    x1, y1 = min(W, int(np.ceil(box[0] + box[2]))), min(H, int(np.ceil(box[1] + box[3])))
    return int(m[y0:y1, x0:x1].sum()) if x1 > x0 and y1 > y0 else 0


def _g1(box, cands, min_px):
    """G1 (FID-007 v1.1 A3, CAL-FID-211 §9): mask co NHIEU diem anh trong box nhat (>= min_px), giu tron mask."""
    hits = [_px_in_box(m, box) for m in cands]
    if not hits:
        return None
    j = int(np.argmax(hits))
    return j if hits[j] >= min_px else None


def _mask_iou(a, b) -> float:
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def combine_drafts(box_preds, mask_preds, *, box_model_id: str, mask_model_id=None, match_mode: str = "pixels",
                   min_px: int = 1, match_iou: float = 0.3, second_masks=None, disagree_thr: float = 0.5):
    """o 13, hop dong T6 v1.1. box chinh = nhanh box; mask = nhanh mask ghep **G1** (mac dinh `pixels`: mask co nhieu diem
    anh trong box nhat, giu tron mask; mot mask co the cho nhieu box) — `bbox` = cach cu v1.0 (Hungarian theo IoU box <->
    khung bao mask >= match_iou), chi de so / tai lap. Khong ghep duoc -> draft_mask_status 'none' (KHONG mask rong).
    **Point (A9):** co mask -> geometry.reference_point(mask), `point_source = mask_ref`; khong -> tam box, `box_center`.
    **OBB (A10, v1.2):** co mask -> geometry.mask_obb(mask) (cung noi tinh voi gold, FID-004 §3.3); khong -> None.
    **Co (A4):** `second_masks` (nhanh phu) ghep G1 cung box; IoU voi mask chinh < disagree_thr -> MASK_DISAGREE (mask chinh
    khong doi); hai nhap cung khung chung >= 1 diem anh -> MASK_SHARED (khong tu chia).
    box_preds: [{frame_id, class_id, box xywh, score}]; mask_preds / second_masks: [{frame_id, class_id | None (moi lop),
    mask_rle, score}]."""
    from .geometry import GEOMETRY_VERSION, mask_obb, reference_point
    if match_mode not in MATCH_MODES:
        raise Stage2Error(f"match_mode phai la {MATCH_MODES}")
    if min_px < 1:
        raise Stage2Error("min_px phai >= 1")
    byf = defaultdict(lambda: ([], [], []))
    for b in box_preds:
        byf[b["frame_id"]][0].append(b)
    for m in mask_preds:
        byf[m["frame_id"]][1].append(m)
    for m in second_masks or ():
        byf[m["frame_id"]][2].append(m)
    out, unmatched_masks = [], 0
    for fid in sorted(byf):
        B, M, S = byf[fid]
        dm = [_decode(m["mask_rle"]) for m in M]
        ds = [_decode(m["mask_rle"]) for m in S]
        ok = lambda m, b: m.get("class_id") in (None, b["class_id"])              # noqa: E731
        pick = {}
        if match_mode == "pixels":
            for i, b in enumerate(B):
                idx = [j for j, m in enumerate(M) if ok(m, b)]
                k = _g1(b["box"], [dm[j] for j in idx], min_px)
                if k is not None:
                    pick[i] = idx[k]
        elif B and M:
            s = np.array([[iou(b["box"], masks_box(dm[j])) if ok(M[j], b) else 0.0 for j in range(len(M))] for b in B])
            r, c = linear_sum_assignment(s, maximize=True)
            pick = {int(i): int(j) for i, j in zip(r, c) if s[i, j] >= match_iou}
        unmatched_masks += len(M) - len(set(pick.values()))
        drafts = []
        for i, b in enumerate(B):
            j = pick.get(i)
            d = {"frame_id": fid, "class_id": b["class_id"], "box": list(b["box"]), "box_score": b.get("score"),
                 "box_model_id": box_model_id, "annotation_source": "model_draft", "match_mode": match_mode, "flags": []}
            if j is not None:
                p = reference_point(dm[j])
                d.update(draft_mask_status="predicted", mask_rle=M[j]["mask_rle"], mask_score=M[j].get("score"),
                         mask_model_id=mask_model_id, point=[float(p[0]), float(p[1])], point_source="mask_ref", _m=dm[j])
                o = mask_obb(dm[j])
                d.update(obb=None if o is None else {k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in o.items()},
                         obb_source="mask", geometry_version=GEOMETRY_VERSION)
                if second_masks is not None:
                    idx = [k for k, m in enumerate(S) if ok(m, b)]
                    k = _g1(b["box"], [ds[x] for x in idx], min_px)
                    agree = _mask_iou(dm[j], ds[idx[k]]) if k is not None else None
                    d["mask_agreement_second"] = None if agree is None else round(agree, 4)
                    if agree is not None and agree < disagree_thr:
                        d["flags"].append(FLAG_DISAGREE)
            else:
                x, y, w, h = b["box"]
                d.update(draft_mask_status="none", mask_rle=None, mask_score=None, mask_model_id=None,
                         point=[float(x + w / 2), float(y + h / 2)], point_source="box_center", _m=None, obb=None,
                         obb_source="none")
            drafts.append(d)
        for a in range(len(drafts)):
            for c in range(a + 1, len(drafts)):
                ma, mc = drafts[a]["_m"], drafts[c]["_m"]
                if ma is not None and mc is not None and (ma & mc).any():
                    for d in (drafts[a], drafts[c]):
                        if FLAG_SHARED not in d["flags"]:
                            d["flags"].append(FLAG_SHARED)
        for d in drafts:
            d.pop("_m")
        out += drafts
    return {"drafts": out, "unmatched_masks": unmatched_masks}


def masks_box(m):
    ys, xs = np.nonzero(m)
    if not len(xs):
        return (0.0, 0.0, 0.0, 0.0)
    return (float(xs.min()), float(ys.min()), float(xs.max() + 1 - xs.min()), float(ys.max() + 1 - ys.min()))


# ----------------------------------------------------------------------------- T8 T9 o 16
def _reads_path(store):
    return store.path("logs", "stage2_gold_reads.jsonl")


def gold_reads(store) -> int:
    p = _reads_path(store)
    return sum(1 for x in p.read_text(encoding="utf-8").splitlines() if x.strip()) if p.exists() else 0


def evaluate_keep(store, *, cfg: dict, frames: dict, candidate: dict, current, class_groups: dict, reason: str,
                  n_boot: int = 2000, seed: int = 0) -> dict:
    """o 16. cfg: {min_gain, gold_decision_max_reads} BAT BUOC. frames: {frame: unit} gold decision.
    candidate / current: {model_id, gold: {class_id: {annotation_hash, gold_role, definition_version}},
    counts: {class_id: {frame: (tp, fp, fn)}}} — ghep 1-1 TRONG tung lop (box F1 @ 0,3 CO XET LOP).
    current = None -> NO_VALID_BASELINE. current la moc Stage 1 -> phai co baseline_frozen + selected_on (P0-1)."""
    miss = [k for k in REQUIRED_CFG if cfg.get(k) is None]
    if miss:
        raise Stage2Error(f"thieu cau hinh bat buoc {miss} — tu choi cham gold (FID-007 v0.5)")
    if not str(reason).strip():
        raise Stage2Error("thieu ly do danh gia")
    if gold_reads(store) >= cfg["gold_decision_max_reads"]:
        raise Stage2Error(f"da dat gold_decision_max_reads = {cfg['gold_decision_max_reads']} — can xem xet lam moi gold (T9)")
    for side in (candidate, current):
        if side is None:
            continue
        for cid, g in side["gold"].items():
            if g.get("gold_role") != "decision":
                raise Stage2Error(f"{cid}: gold_role {g.get('gold_role')!r} — o 16 chi dung gold decision, TEST khong mo (T9)")
    if current is not None:
        if current.get("kind") == "stage1_baseline" and not (current.get("baseline_frozen") and current.get("selected_on")):
            raise Stage2Error("moc Stage 1 phai dong bang truoc + ghi selected_on (P0-1)")
        for cid in candidate["counts"]:
            a, b = candidate["gold"].get(cid), current["gold"].get(cid)
            if not a or not b or a["annotation_hash"] != b["annotation_hash"] or a["definition_version"] != b["definition_version"]:
                raise Stage2Error(f"{cid}: khac gold / definition_version — danh gia khong hop le, khong doi active_model")
    with _reads_path(store).open("a", encoding="utf-8") as f:     # ghi so doc TRUOC khi tinh (moi lan cham la mot lan dung gold)
        f.write(json.dumps({"at": _now(), "candidate": candidate["model_id"],
                            "current": None if current is None else current["model_id"], "reason": reason}, ensure_ascii=False) + "\n")
    res = {"candidate": candidate["model_id"], "current": None if current is None else current["model_id"],
           "metric": "box F1 @ IoU 0,3 co xet lop, gop vi mo", "min_gain": cfg["min_gain"], "reason": reason, "classes": {}}
    if current is None:
        res.update(outcome="NO_VALID_BASELINE", note="lop khong co moc co box hop le — bat nhap qua do thoi gian FID-006 (T11)")
        return res
    if current.get("kind") == "stage1_baseline":
        res["limitation"] = f"moc chon tren {current['selected_on']} — khong phai danh gia doc lap"
    agg_a, agg_b = defaultdict(lambda: np.zeros(3)), defaultdict(lambda: np.zeros(3))
    worse = []
    for cid in candidate["counts"]:
        ca, cb = current["counts"].get(cid, {}), candidate["counts"][cid]
        for fr in frames:
            agg_a[fr] += ca.get(fr, (0, 0, 0))
            agg_b[fr] += cb.get(fr, (0, 0, 0))
        pb = paired_bootstrap(ca, cb, frames, n_boot, seed)
        st = "OK"
        if class_groups.get(cid, 0) < MIN_GROUPS:
            st = "INSUFFICIENT_CLASS_EVIDENCE"                    # bao, KHONG phu quyet, khong = "da chung minh khong giam"
        elif pb["delta_ci95"] and pb["delta_ci95"][1] < 0:
            st = "WORSE"
            worse.append(cid)
        res["classes"][cid] = {**pb, "n_groups": class_groups.get(cid, 0), "status": st}
    tot = paired_bootstrap({f: tuple(v) for f, v in agg_a.items()}, {f: tuple(v) for f, v in agg_b.items()}, frames, n_boot, seed)
    res["aggregate"] = tot
    lo, hi = tot["delta_ci95"] or (None, None)
    if worse:
        res["outcome"] = "REJECTED"
        res["why"] = f"lop >= {MIN_GROUPS} nhom giam ro: {worse}"
    elif lo is not None and lo > 0 and tot["delta"] >= cfg["min_gain"]:
        res["outcome"] = "KEPT"
    elif hi is not None and hi < 0:
        res["outcome"] = "REJECTED"
        res["why"] = "KTC hieu gop < 0"
    else:
        res["outcome"] = "INCONCLUSIVE"
        res["why"] = "KTC hieu gop chua tach khoi 0 — thu them nhan doc lap"
    return res


def record_keep(store, statelog, result: dict, by: str, extra: dict = None):
    """Ghi ket qua o 16 vao so su kien (FID-002), khong ghi de. active_model chi doi khi KEPT. extra = truong mo ta them
    (FID-008 v1.1: model_origin, keep_scope, model_quality_claim) — khong doi trang thai."""
    if result.get("outcome") not in OUTCOMES:
        raise Stage2Error("ket qua o 16 khong hop le — khong ghi")
    rp = store.write_json("reports", f"stage2/keep/{_h(result)[:16]}.json", result)
    return statelog._append({**{k: v for k, v in (extra or {}).items() if v is not None},
                             "class_id": None, "definition_version": None, "from": None,
                             "to": "MODEL_" + result["outcome"] if result["outcome"] != "NO_VALID_BASELINE" else "NO_VALID_BASELINE",
                             "kind": "STAGE2_KEEP", "by": by, "model_id": result["candidate"],
                             "evidence": [{"path": str(rp.relative_to(store.root)).replace("\\", "/"), "sha256": sha256_file(rp)}]})


def active_model(statelog):
    """Model dang dung = MODEL_KEPT moi nhat (None khi chua co). FID-019 v1.1: MODEL_ROLLBACK bo model dang dung ->
    tro ve model giu truoc do (khong co su kien rollback -> y nhu truoc)."""
    stack = []
    for e in statelog.events:
        if e.get("to") == "MODEL_KEPT":
            stack.append(e["model_id"])
        elif e.get("to") == "MODEL_ROLLBACK" and stack and stack[-1] == e.get("model_id"):
            stack.pop()
    return stack[-1] if stack else None


# ----------------------------------------------------------------------------- T11 bat nhap theo lop
def drafts_enabled(statelog, class_id: str, definition_version: int, timing: dict = None) -> bool:
    """Bat nhap model cho lop CHI khi lop o STAGE2 VA phep do thoi gian FID-006 §3.4 cho 'giam thoi gian, chat luong
    khong giam' cho dung lop. Giu model (o 16) khong tu bat nhap."""
    if statelog.state(class_id, definition_version) != "STAGE2":
        return False
    return bool(timing) and timing.get("class_id") == class_id and timing.get("verdict") == "faster_same_quality"


__all__ = ["Stage2Error", "check_pretrain", "build_manifest", "load_manifest", "train", "count_new", "combine_drafts",
           "evaluate_keep", "record_keep", "active_model", "drafts_enabled", "gold_reads", "OUTCOMES", "REQUIRED_CFG"]
