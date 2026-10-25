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


__all__ = ["Stage0Error", "MERGE_IOU", "class_maps", "load_gt3", "common_box_ids", "restrict", "touch", "image_counts",
           "score_source", "paired_delta", "merge_n3", "score_named"]
