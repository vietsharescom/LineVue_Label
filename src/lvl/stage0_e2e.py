"""Stage 0 tron vong (slide James 1 o 3 -> 5) — LVL-FID-018 v1.2 APPROVED §3.2 / §4 A, LVL-EXP-053 v0.2 (QD 128-130).
Ham thuan, KHONG goi model (test duoc — tests/test_lvl_stage0_e2e.py):
  - doc thuoc GT3 (v1.3 chinh / v1.2 kem): quy lop theo yaml (label_renames + ontology_map_1_0_to_1_1), danh dau
    `defect` · `nuisance` (shadow — khong phai loi) · `ignore` (chac = unsure)
  - ghep tam MOT-NHIEU nhu EXP-044 f85_loose (CA-051): cham = tam nhap trong box nguoi HOAC tam box nguoi trong nhap
    P = ti le nhap cham >= 1 vet · R = ti le vet duoc >= 1 nhap cham · IoU 0,3 1-1 (region_score) bao kem
  - nhap chi cham `ignore` -> bo khoi mau so P; nhap cham `shadow` (khong cham vet) = FP + dem rieng "bao nham tren bong"
  - KTC 95 % bootstrap theo don vi (group_id) · hieu ghep cap hai nguon tren cung anh
  - luat gop N3 (README §3: tam trong box HOAC IoU >= 0,3 -> cung vet, giu hinh hoc N1-P1, provenance)
  - cham predicted-box co lop + ti le annotation hoan chinh (box + mask + OBB + lop)
  - VONG 2 (FID-018 v1.4 §3.4, QD 142 / 143): ghep tam 1-1 (so chinh) · R@K / duong R@1..10 · luat 2b (PROVISIONAL_WINNER /
    INCONCLUSIVE, PRODUCTIVITY_NOT_VERIFIED) · KTC bootstrap theo video · gop N4 luan phien (gop trung truoc khi cat K) ·
    thuoc tu nhan train (VALID_SELECTION)
@req SRS-CS-005 SRS-CS-009 SRS-P1-004"""
import hashlib
import json
from pathlib import Path

import numpy as np

from . import region_score as rs

MERGE_IOU = 0.3                      # README EXP-053 §3 (QD 130 muc 2)


class Stage0Error(ValueError):
    pass


# ----------------------------------------------------------------------------- thuoc
def class_maps(project_cfg):
    """yaml -> (bang doi ten lop, tap lop khong phai loi). Doc tu `class_card` + `non_defect` (QD 122 / 126)."""
    cc = project_cfg.get("class_card") or {}
    ren = dict(cc.get("ontology_map_1_0_to_1_1") or {})
    ren.update(cc.get("label_renames") or {})
    nd = set()
    for c in project_cfg.get("non_defect") or []:
        nd.add(c["class_id"])
        if c.get("old_id"):
            nd.add(c["old_id"])
    return ren, nd


def load_gt3(path, project_cfg, expect_sha256=None):
    """-> {"sha256", "images": [image_id], "boxes": {image_id: [{bbox, lop, lop_raw, box_id, kind}]}}.
    kind: `defect` · `nuisance` (lop khong phai loi) · `ignore` (chac = unsure). Sai sha256 -> Stage0Error (thuoc phai khoa)."""
    raw = Path(path).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if expect_sha256 and not sha.startswith(expect_sha256):
        raise Stage0Error(f"thuoc {path} sha256 {sha[:12]} khac khoa {expect_sha256[:12]}")
    d = json.loads(raw.decode("utf-8"))
    ren, nd = class_maps(project_cfg)
    boxes = {}
    for i, v in d["gt3"].items():
        out = []
        for b in v:
            raw_l = b.get("lop") or b.get("class_id") or "_"
            lop = ren.get(raw_l, raw_l)
            kind = "nuisance" if (lop in nd or raw_l in nd) else ("ignore" if b.get("chac") == "unsure" else "defect")
            out.append({"bbox": [float(x) for x in b["bbox"]], "lop": lop, "lop_raw": raw_l, "box_id": b.get("box_id"), "kind": kind})
        boxes[i] = out
    return {"sha256": sha, "version": d.get("version"), "images": sorted(boxes), "boxes": boxes}


def common_box_ids(gt_a, gt_b):
    """box_id co o ca hai ban thuoc va KHONG doi hinh / lop (v1.2 -> v1.3: 121 box — QD 128)."""
    def idx(g):
        return {b["box_id"]: (i, tuple(round(x, 3) for x in b["bbox"]), b["lop"]) for i, v in g["boxes"].items() for b in v
                if b.get("box_id")}
    a, b = idx(gt_a), idx(gt_b)
    return sorted(k for k in set(a) & set(b) if a[k] == b[k])


def restrict(gt, box_ids):
    """Thuoc chi gom box co box_id trong tap (nuisance / ignore giu nguyen de luat cham khong doi)."""
    keep = set(box_ids)
    return {**gt, "boxes": {i: [b for b in v if b["kind"] != "defect" or b.get("box_id") in keep] for i, v in gt["boxes"].items()}}


# ----------------------------------------------------------------------------- ghep
def _inside(x, y, b):
    return b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]


def touch(p, g):
    """Ghep tam CA-051 / EXP-044 f85_loose: tam p trong g HOAC tam g trong p (box xywh)."""
    return _inside(p[0] + p[2] / 2, p[1] + p[3] / 2, g) or _inside(g[0] + g[2] / 2, g[1] + g[3] / 2, p)


def _valid(preds):
    return [p for p in preds if p["box"][2] > 0 and p["box"][3] > 0]


def image_counts(preds, gt_boxes):
    """Mot anh -> dem cho P / R tam + FP tren bong. preds [{box, ...}] · gt_boxes tu load_gt3."""
    P = _valid(preds)
    D = [g for g in gt_boxes if g["kind"] == "defect"]
    N = [g for g in gt_boxes if g["kind"] == "nuisance"]
    I = [g for g in gt_boxes if g["kind"] == "ignore"]
    p_hit = p_n = on_shadow = 0
    for p in P:
        hd = any(touch(p["box"], g["bbox"]) for g in D)
        if not hd and any(touch(p["box"], g["bbox"]) for g in I) and not any(touch(p["box"], g["bbox"]) for g in N):
            continue                                       # chi cham vung ignore -> khong tinh
        p_n += 1
        p_hit += hd
        if not hd and any(touch(p["box"], g["bbox"]) for g in N):
            on_shadow += 1
    g_hit = sum(any(touch(p["box"], g["bbox"]) for p in P) for g in D)
    return {"p_hit": p_hit, "p_n": p_n, "g_hit": g_hit, "g_n": len(D), "fp_on_shadow": on_shadow, "n_drafts": len(P)}


def _prf(c):
    p = c["p_hit"] / c["p_n"] if c["p_n"] else 0.0
    r = c["g_hit"] / c["g_n"] if c["g_n"] else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def _sum(rows):
    keys = ("p_hit", "p_n", "g_hit", "g_n", "fp_on_shadow", "n_drafts")
    rows = list(rows)                                  # nhan ca generator (dung nhieu lan)
    return {k: sum(r[k] for r in rows) for k in keys}


def _units(ids, units_of):
    us = sorted({units_of.get(i, i) for i in ids})
    return us, {u: [i for i in ids if units_of.get(i, i) == u] for u in us}


def score_source(preds, gt, units_of=None, n_boot=2000, seed=0):
    """Mot nguon tren mot ban thuoc. preds {image_id: [{box, class_id?, source?}]}. -> so tam + IoU 0,3 + KTC + theo lop."""
    ids = gt["images"]
    units_of = units_of or {}
    per = {i: image_counts(preds.get(i, []), gt["boxes"][i]) for i in ids}
    tot = _sum(per.values())
    p, r, f = _prf(tot)
    us, by_u = _units(ids, units_of)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        rows = [per[i] for u in rng.choice(us, size=len(us), replace=True) for i in by_u[u]]
        bs.append(_prf(_sum(rows)))
    bs = np.array(bs)
    ci = lambda k: [round(float(np.percentile(bs[:, k], 2.5)), 4), round(float(np.percentile(bs[:, k], 97.5)), 4)]  # noqa: E731
    by_cls = {}
    for i in ids:
        P = _valid(preds.get(i, []))
        for g in gt["boxes"][i]:
            if g["kind"] != "defect":
                continue
            c = by_cls.setdefault(g["lop"], [0, 0])
            c[0] += any(touch(q["box"], g["bbox"]) for q in P)
            c[1] += 1
    # IoU 0,3 1-1 (region_score) — chi vet that; nhap chi cham ignore da bo nhu tren
    G = {i: [{"bbox": g["bbox"]} for g in gt["boxes"][i] if g["kind"] == "defect"] for i in ids}
    tp = sum(len(rs._match(_valid(preds.get(i, [])), G[i], rs.IOU_MAIN)) for i in ids)
    iou03 = rs._prf(tp, tot["p_n"] - tp, tot["g_n"] - tp)
    return {"thuoc": {"version": gt.get("version"), "sha256": gt["sha256"][:12]}, "n_images": len(ids),
            "n_units": len(us), "tam": {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "p_ci95": ci(0), "r_ci95": ci(1),
                                        "f1_ci95": ci(2), **tot},
            "iou03": iou03, "drafts_per_image": {"mean": round(tot["n_drafts"] / len(ids), 3) if ids else 0.0,
                                                 "max": max((v["n_drafts"] for v in per.values()), default=0)},
            "recall_by_class": {k: {"r": round(a / b, 4), "n": b} for k, (a, b) in sorted(by_cls.items())}, "per_image": per}


def paired_delta(per_a, per_b, units_of, ids, n_boot=2000, seed=0):
    """Hieu (b - a) P / R / F1 tam tren CUNG anh, KTC 95 % bootstrap theo don vi. per_* = score_source(...)["per_image"]."""
    us, by_u = _units(ids, units_of or {})
    obs = [y - x for x, y in zip(_prf(_sum(per_a[i] for i in ids)), _prf(_sum(per_b[i] for i in ids)))]
    rng = np.random.default_rng(seed)
    ds = []
    for _ in range(n_boot):
        pick = [i for u in rng.choice(us, size=len(us), replace=True) for i in by_u[u]]
        a, b = _prf(_sum(per_a[i] for i in pick)), _prf(_sum(per_b[i] for i in pick))
        ds.append([y - x for x, y in zip(a, b)])
    ds = np.array(ds)
    out = {}
    for k, name in enumerate(("dP", "dR", "dF1")):
        lo, hi = float(np.percentile(ds[:, k], 2.5)), float(np.percentile(ds[:, k], 97.5))
        out[name] = {"obs": round(obs[k], 4), "ci95": [round(lo, 4), round(hi, 4)], "clear": lo > 0 or hi < 0}
    return out


# ----------------------------------------------------------------------------- N3
def merge_n3(n1, n2, iou_thr=MERGE_IOU):
    """README §3 (QD 130): box N2 co tam trong box N1 (hai chieu) HOAC IoU >= nguong voi box N1 -> cung vet: giu hinh hoc N1,
    source = both. Khong gop hai box cung nguon. Tat dinh (thu tu dau vao). -> {image_id: [{box, source, ...}]}"""
    out = {}
    for i in sorted(set(n1) | set(n2)):
        a = [dict(p, source="N1") for p in _valid(n1.get(i, []))]
        for q in _valid(n2.get(i, [])):
            j = next((k for k, p in enumerate(a) if p["source"] in ("N1", "both")
                      and (touch(q["box"], p["box"]) or rs.iou(q["box"], p["box"]) >= iou_thr)), None)
            if j is None:
                a.append(dict(q, source="N2"))
            elif a[j]["source"] == "N1":
                a[j] = dict(a[j], source="both", n2_box=q["box"])
            else:
                a.append(dict(q, source="N2"))             # box N1 da gop voi mot box N2 khac -> giu rieng (khong gop 2 box N2)
        out[i] = a
    return out


# ----------------------------------------------------------------------------- co lop (predicted-box)
def score_named(preds, gt):
    """Duong that pipeline: vet duoc TP-co-lop khi co >= 1 nhap cham tam VA class_id nhap = lop vet.
    Annotation hoan chinh = TP-co-lop tu mot nhap co mask_ok VA obb_ok (Andy danh dau). preds them {class_id, mask_ok?, obb_ok?}."""
    n = hit = full = 0
    by = {}
    for i in gt["images"]:
        P = _valid(preds.get(i, []))
        for g in gt["boxes"][i]:
            if g["kind"] != "defect":
                continue
            n += 1
            ok = [p for p in P if touch(p["box"], g["bbox"]) and p.get("class_id") == g["lop"]]
            hit += bool(ok)
            full += any(p.get("mask_ok") is True and p.get("obb_ok") is True for p in ok)
            c = by.setdefault(g["lop"], [0, 0])
            c[0] += bool(ok)
            c[1] += 1
    rec = {k: round(a / b, 4) for k, (a, b) in sorted(by.items())}
    return {"n_defects": n, "tp_vi_tri_va_lop": hit, "recall_co_lop": round(hit / n, 4) if n else 0.0,
            "macro_recall_co_lop": round(float(np.mean(list(rec.values()))), 4) if rec else 0.0, "recall_by_class": rec,
            "annotation_hoan_chinh": full, "ti_le_hoan_chinh": round(full / n, 4) if n else 0.0}


# ----------------------------------------------------------------------------- vong 2 (FID-018 v1.4 §3.4.2 / §3.4.4, QD 142 / 143)
# Them, khong doi ham cu: ghep tam 1-1 · R@K / duong R@1..K · luat 2b · gop N4 luan phien · thuoc tu nhan train (VALID).
K_MAIN = 10
RULE_2B = {"d_recall": 0.05, "maj_units": 2 / 3, "p_min": 0.5, "fp_ratio": 1.5}   # FID §3.4.2 (2b) — khoa truoc (QD 143)
WIDTH_BINS = ((0, 13), (13, 19), (19, float("inf")))                          # canh ngan box nguoi, px (EXP-053 §9)
MIN_CLASS_N = 10            # lop co < 10 vet tren tap cham -> NOT_EVALUABLE (khong bao R = 0) — GPT r5 (CONS-044), Andy #1838


def gt_from_labels(labels, project_cfg, images=None):
    """Nhan train {image_id: [{bbox, lop, chac?}]} (vd m0_rare_labels.json["labels"]) -> cung khuon load_gt3 (khong sha256).
    lop `ignore` hoac chac = unsure -> ignore; lop khong phai loi (shadow) -> nuisance."""
    ren, nd = class_maps(project_cfg)
    ids = sorted(images if images is not None else labels)
    boxes = {}
    for i in ids:
        out = []
        for b in labels.get(i, []):
            raw_l = b.get("lop") or b.get("class_id") or "_"
            lop = ren.get(raw_l, raw_l)
            kind = ("nuisance" if (lop in nd or raw_l in nd) else
                    "ignore" if (lop == "ignore" or b.get("chac") == "unsure") else "defect")
            out.append({"bbox": [float(x) for x in b["bbox"]], "lop": lop, "lop_raw": raw_l, "box_id": b.get("box_id"), "kind": kind})
        boxes[i] = out
    return {"sha256": None, "version": "labels", "images": ids, "boxes": boxes}


def one_to_one(preds, gts):
    """Ghep tam 1-1 (RPT-031 §18): cap toi da, moi nhap <= 1 vet, moi vet <= 1 nhap, canh = touch (CA-051).
    -> [(chi so nhap, chi so vet)] tat dinh."""
    if not preds or not gts:
        return []
    from scipy.optimize import linear_sum_assignment
    A = np.array([[1.0 if touch(p["box"], g["bbox"]) else 0.0 for g in gts] for p in preds])
    r, c = linear_sum_assignment(-A)
    return sorted((int(a), int(b)) for a, b in zip(r, c) if A[a, b] > 0)


def _width_bin(b):
    s = min(b[2], b[3])
    return next(f"{lo:g}-{hi:g}" for lo, hi in WIDTH_BINS if lo <= s < hi)


def image_counts_k(preds, gt_boxes, k):
    """Mot anh, nhap DA XEP HANG (thu tu list) cat top k. Nhap chi cham ignore -> bo truoc khi cat (khong chiem ngan sach).
    -> tp (1-1) · p_n · g_n · fp · fp_on_shadow · vet trung theo lop / be rong · box qua to (dien tich box / vet ghep)."""
    D = [g for g in gt_boxes if g["kind"] == "defect"]
    N = [g for g in gt_boxes if g["kind"] == "nuisance"]
    I = [g for g in gt_boxes if g["kind"] == "ignore"]
    P = []
    for p in _valid(preds):
        hd = any(touch(p["box"], g["bbox"]) for g in D)
        if not hd and any(touch(p["box"], g["bbox"]) for g in I) and not any(touch(p["box"], g["bbox"]) for g in N):
            continue
        P.append(p)
    P = P[:k]
    pairs = one_to_one(P, D)
    hit_g = {b for _, b in pairs}
    hit_p = {a for a, _ in pairs}
    fp_idx = [a for a in range(len(P)) if a not in hit_p]
    shadow = sum(1 for a in fp_idx if not any(touch(P[a]["box"], g["bbox"]) for g in D) and
                 any(touch(P[a]["box"], g["bbox"]) for g in N))
    by_cls, by_w = {}, {}
    for j, g in enumerate(D):
        c = by_cls.setdefault(g["lop"], [0, 0])
        w = by_w.setdefault(_width_bin(g["bbox"]), [0, 0])
        c[0] += j in hit_g
        w[0] += j in hit_g
        c[1] += 1
        w[1] += 1
    ratio = [P[a]["box"][2] * P[a]["box"][3] / max(1.0, D[b]["bbox"][2] * D[b]["bbox"][3]) for a, b in pairs]
    return {"tp": len(pairs), "p_n": len(P), "g_n": len(D), "fp": len(fp_idx), "fp_on_shadow": shadow,
            "by_class": by_cls, "by_width": by_w, "area_ratio": ratio}


def _prf_k(c):
    p = c["tp"] / c["p_n"] if c["p_n"] else 0.0
    r = c["tp"] / c["g_n"] if c["g_n"] else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def _agg(rows):
    rows = list(rows)                                  # nhan ca generator (duyet nhieu khoa)
    return {k: sum(r[k] for r in rows) for k in ("tp", "p_n", "g_n", "fp", "fp_on_shadow")}


def score_at_k(preds, gt, units_of=None, ks=tuple(range(1, K_MAIN + 1)), n_boot=2000, seed=0, exclude_class="mold"):
    """Mot nguon, nhap da xep hang moi anh. -> duong {k: P / R / F1 / FP-anh} · so chinh tai K_MAIN (+ KTC bootstrap theo don vi —
    vong 2: don vi = video `run`) · R theo lop / be rong · R khong tinh `exclude_class` · ti le dien tich box / vet (trung vi)."""
    ids = gt["images"]
    units_of = units_of or {}
    curve, per_main = {}, {}
    for k in ks:
        per = {i: image_counts_k(preds.get(i, []), gt["boxes"][i], k) for i in ids}
        t = _agg(per.values())
        p, r, f = _prf_k(t)
        curve[k] = {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "fp_per_image": round(t["fp"] / len(ids), 4) if ids else 0.0,
                    "drafts_per_image": round(t["p_n"] / len(ids), 4) if ids else 0.0}
        if k == max(ks):
            per_main = per
    km = max(ks)
    tot = _agg(per_main.values())
    us, by_u = _units(ids, units_of)
    rng = np.random.default_rng(seed)
    bs = np.array([_prf_k(_agg(per_main[i] for u in rng.choice(us, size=len(us), replace=True) for i in by_u[u]))
                   for _ in range(n_boot)]) if us else np.zeros((1, 3))
    ci = lambda j: [round(float(np.percentile(bs[:, j], 2.5)), 4), round(float(np.percentile(bs[:, j], 97.5)), 4)]  # noqa: E731
    by_cls, by_w = {}, {}
    for v in per_main.values():
        for name, src, dst in (("c", v["by_class"], by_cls), ("w", v["by_width"], by_w)):
            for key, (a, b) in src.items():
                d = dst.setdefault(key, [0, 0])
                d[0] += a
                d[1] += b
    ex = [(a, b) for c, (a, b) in by_cls.items() if c != exclude_class]
    ea, eb = sum(a for a, _ in ex), sum(b for _, b in ex)
    ratios = [x for v in per_main.values() for x in v["area_ratio"]]
    p, r, f = _prf_k(tot)
    return {"k": km, "n_images": len(ids), "n_units": len(us),
            "main": {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "p_ci95": ci(0), "r_ci95": ci(1), "f1_ci95": ci(2),
                     "fp_per_image": curve[km]["fp_per_image"], "fp_on_shadow": tot["fp_on_shadow"], **{x: tot[x] for x in ("tp", "p_n", "g_n")}},
            "curve": curve,
            "recall_by_class": {c: ({"r": round(a / b, 4), "n": b} if b >= MIN_CLASS_N else {"r": None, "n": b, "status": "NOT_EVALUABLE"})
                                for c, (a, b) in sorted(by_cls.items())},
            "recall_by_width": {w: {"r": round(a / b, 4), "n": b} for w, (a, b) in sorted(by_w.items())},
            f"recall_excl_{exclude_class}": round(ea / eb, 4) if eb else 0.0,
            "area_ratio_median": round(float(np.median(ratios)), 3) if ratios else None,
            "per_image": per_main}


def rule_2b(cand, base, units_of, *, rule=None, n_boot=2000, seed=0):
    """FID §3.4.2 (2b) + QD 143 (iv). cand / base = score_at_k(...) tren CUNG anh (VALID), cung K.
    -> {label: PROVISIONAL_WINNER | INCONCLUSIVE, checks, d_recall, units_better, d_recall_ci95 (theo don vi — chi mo ta),
        productivity: PRODUCTIVITY_NOT_VERIFIED}."""
    rule = {**RULE_2B, **(rule or {})}
    pc, pb = cand["per_image"], base["per_image"]
    ids = sorted(pc)
    if sorted(pb) != ids:
        raise Stage0Error("rule_2b: hai nguon khong cung tap anh")
    rc, rb = _prf_k(_agg(pc.values()))[1], _prf_k(_agg(pb.values()))[1]
    us, by_u = _units(ids, units_of or {})
    better = 0
    unit_rows = {}
    for u in us:
        a, b = _prf_k(_agg(pc[i] for i in by_u[u]))[1], _prf_k(_agg(pb[i] for i in by_u[u]))[1]
        unit_rows[u] = {"r_cand": round(a, 4), "r_base": round(b, 4)}
        better += a > b
    rng = np.random.default_rng(seed)
    ds = []
    for _ in range(n_boot):
        pick = [i for u in rng.choice(us, size=len(us), replace=True) for i in by_u[u]]
        ds.append(_prf_k(_agg(pc[i] for i in pick))[1] - _prf_k(_agg(pb[i] for i in pick))[1])
    fp_c, fp_b = cand["main"]["fp_per_image"], base["main"]["fp_per_image"]
    checks = {"d_recall": rc - rb >= rule["d_recall"],
              "units": bool(us) and better / len(us) >= rule["maj_units"] - 1e-6,   # CA-063: config ghi 0.6666667 > 2/3
              "precision": cand["main"]["p"] >= rule["p_min"],
              "fp_budget": fp_c <= rule["fp_ratio"] * fp_b if fp_b > 0 else fp_c == 0}
    return {"label": "PROVISIONAL_WINNER" if all(checks.values()) else "INCONCLUSIVE", "checks": checks,
            "d_recall": round(rc - rb, 4), "units_better": f"{better} / {len(us)}", "by_unit": unit_rows,
            "d_recall_ci95": [round(float(np.percentile(ds, 2.5)), 4), round(float(np.percentile(ds, 97.5)), 4)] if ds else None,
            "fp_per_image": {"cand": fp_c, "base": fp_b}, "rule": rule, "productivity": "PRODUCTIVITY_NOT_VERIFIED"}


def merge_round_robin(sources, order, iou_thr=MERGE_IOU, k=None):
    """N4 baseline (FID §3.4.4): sources = {ten: {image_id: [box DA XEP HANG trong nguon]}} · order = thu tu uu tien nguon co dinh.
    Luan phien: vong 1 lay hang 1 moi nguon theo `order`, vong 2 hang 2 ... ; box trung (tam hai chieu HOAC IoU >= nguong) voi box
    da giu -> bo (ghi vao `also` cua box da giu). Gop trung TRUOC khi cat k. Tat dinh. -> {image_id: [{box, source, src_rank, also}]}"""
    out = {}
    ids = sorted({i for s in sources.values() for i in s})
    for i in ids:
        lists = {n: _valid(sources.get(n, {}).get(i, [])) for n in order}
        keep = []
        depth = max((len(v) for v in lists.values()), default=0)
        for r in range(depth):
            for n in order:
                if r >= len(lists[n]):
                    continue
                q = lists[n][r]
                hit = next((p for p in keep if touch(q["box"], p["box"]) or rs.iou(q["box"], p["box"]) >= iou_thr), None)
                if hit is None:
                    keep.append({**q, "source": n, "src_rank": r + 1, "also": []})
                else:
                    hit["also"].append(n)
        out[i] = keep[:k] if k else keep
    return out


def rank_by_score(preds, key="score"):
    """Xep hang tat dinh trong nguon: diem giam dan; hoa -> dien tich lon truoc -> x -> y. Thieu diem -> giu thu tu goc, xep sau."""
    with_s = [p for p in preds if p.get(key) is not None]
    without = [p for p in preds if p.get(key) is None]
    with_s.sort(key=lambda p: (-float(p[key]), -p["box"][2] * p["box"][3], p["box"][0], p["box"][1]))
    return with_s + without


__all__ = ["Stage0Error", "MERGE_IOU", "class_maps", "load_gt3", "common_box_ids", "restrict", "touch", "image_counts",
           "score_source", "paired_delta", "merge_n3", "score_named",
           "K_MAIN", "RULE_2B", "gt_from_labels", "one_to_one", "image_counts_k", "score_at_k", "rule_2b", "merge_round_robin",
           "rank_by_score"]
