"""Cham o 5 hai thuoc + pheu + cong GP5 — LVL-FID-008 v1.2 §3.10d (QD 82 / 83; RPT-021 GP4 / GP5; CONS-037 GPT e4 / e5,
Grok r3 P1-C). Khong goi model.
  - Thuoc "tim vung": khong xet lop, ghep 1-1 Hungarian theo IoU box, @ 0,3 (chinh) + 0,5 (phu) + "tam box trong vet" (phu).
  - E10: co xet lop @ 0,5, ghep rieng — bao DOC LAP (khong phai mot tang cua pheu).
  - Mau so bat buoc: anh / anh loi / anh am · vet theo lop + theo don vi · box tho / bi loc ca cap / sau NMS / khong doc duoc ·
    box bi loc ma cham vet gold (vet that bi loc oan).
  - Pheu TICH LUY tren cung tap cap da ghep o tang 1: box IoU >= 0,5 -> mask IoU >= 0,5 -> dung lop -> duoc nguoi chap nhan.
  - Mask: mIoU + Dice tren cap trung; tran SAM 3 (tu box gold) bao rieng, co dieu kien.
  - Cong GP5 theo KTC 95 % bootstrap theo don vi: PASS (can duoi P va R >= nguong) / FAIL (can tren P hoac R < nguong) /
    INCONCLUSIVE (con lai — xu ly nhu FAIL cho push nhap).
@req SRS-P1-005 SRS-P1-006"""
import numpy as np
from scipy.optimize import linear_sum_assignment

IOU_MAIN, IOU_AUX, CENTER_PX = 0.3, 0.5, 10
MASK_OK = 0.5


def iou(a, b):
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u else 0.0


def _center_in(p, g, m=CENTER_PX):
    cx, cy = p[0] + p[2] / 2, p[1] + p[3] / 2
    return g[0] - m <= cx <= g[0] + g[2] + m and g[1] - m <= cy <= g[1] + g[3] + m


def _match(P, G, thr):
    """Hungarian 1-1 theo IoU box; tra [(i, j, iou)] voi iou >= thr."""
    if not P or not G:
        return []
    M = np.array([[iou(p["box"], g["bbox"]) for g in G] for p in P])
    r, c = linear_sum_assignment(-M)
    return [(int(a), int(b), float(M[a, b])) for a, b in zip(r, c) if M[a, b] >= thr]


def _mask_iou(a, b):
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def _prf(tp, fp, fn):
    P = tp / (tp + fp) if tp + fp else 0.0
    R = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(P, 4), "recall": round(R, 4),
            "f1": round(2 * P * R / (P + R), 4) if P + R else 0.0}


def _counts(preds, gold, images, thr, class_aware=False):
    """-> {image_id: (tp, fp, fn)} (de bootstrap theo anh / don vi)."""
    out = {}
    for i in images:
        P, G = preds.get(i, []), gold.get(i, [])
        if class_aware:
            tp = 0
            for c in {x.get("class_id") for x in P} | {g["class_id"] for g in G}:
                tp += len(_match([p for p in P if p.get("class_id") == c], [g for g in G if g["class_id"] == c], thr))
        else:
            tp = len(_match(P, G, thr))
        out[i] = (tp, len(P) - tp, len(G) - tp)
    return out


def bootstrap_pr(counts, units_of, n_boot=2000, seed=0):
    """KTC 95 % cho P va R, lay mau lai theo DON VI (moi don vi keo theo moi anh cua no)."""
    units = sorted({units_of[i] for i in counts})
    by_u = {u: [i for i in counts if units_of[i] == u] for u in units}
    rng = np.random.default_rng(seed)
    Ps, Rs = [], []
    for _ in range(n_boot):
        tp = fp = fn = 0
        for u in rng.choice(units, size=len(units), replace=True):
            for i in by_u[u]:
                a, b, c = counts[i]
                tp, fp, fn = tp + a, fp + b, fn + c
        Ps.append(tp / (tp + fp) if tp + fp else 0.0)
        Rs.append(tp / (tp + fn) if tp + fn else 0.0)
    q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]  # noqa: E731
    return {"precision_ci95": q(Ps), "recall_ci95": q(Rs), "n_units": len(units)}


def score(preds, gold, images, units_of, *, counts_src=None, filtered=None, accepted_ids=None, n_boot=2000, seed=0):
    """preds {image_id: [{box xywh, mask?, class_id?, annotation_id?}]} · gold {image_id: [{bbox, mask?, class_id, unit}]} ·
    images {image_id: andy_label} · units_of {image_id: don vi bootstrap} · counts_src {raw, filtered_whole, after_nms,
    unreadable} tu region.postprocess · filtered {image_id: [box]} box bi loc ca cap · accepted_ids = annotation_id nguoi giu."""
    ims = sorted(images)
    n_gold = sum(len(gold.get(i, [])) for i in ims)
    by_cls = {}
    for i in ims:
        for g in gold.get(i, []):
            by_cls.setdefault(g["class_id"], {"defects": 0, "units": set()})
            by_cls[g["class_id"]]["defects"] += 1
            by_cls[g["class_id"]]["units"].add(g.get("unit") or i)
    denom = {"n_images": len(ims), "n_anomaly": sum(str(images[i]).lower() != "good" for i in ims),
             "n_good": sum(str(images[i]).lower() == "good" for i in ims), "n_gold_defects": n_gold,
             "gold_by_class": {c: {"defects": v["defects"], "units": len(v["units"])} for c, v in sorted(by_cls.items())},
             "n_pred": sum(len(preds.get(i, [])) for i in ims), **(counts_src or {}), "matching": "hungarian_box_iou_1to1"}
    if filtered is not None:
        denom["filtered_touching_gold"] = sum(1 for i in ims for b in filtered.get(i, [])
                                              if any(iou(b, g["bbox"]) >= 0.1 or _center_in(b, g["bbox"]) for g in gold.get(i, [])))
        denom["filtered_would_match_gold"] = sum(1 for i in ims for b in filtered.get(i, [])      # phu: le ra da khop @ 0,3
                                                 if any(iou(b, g["bbox"]) >= IOU_MAIN for g in gold.get(i, [])))
    region = {}
    for thr in (IOU_MAIN, IOU_AUX):
        c = _counts(preds, gold, ims, thr)
        t = [sum(v[k] for v in c.values()) for k in range(3)]
        region[str(thr)] = {**_prf(*t), **bootstrap_pr(c, units_of, n_boot, seed)}
    region["center_in_aux"] = sum(1 for i in ims for p in preds.get(i, []) if any(_center_in(p["box"], g["bbox"])
                                                                                   for g in gold.get(i, [])))
    has_cls = any(p.get("class_id") not in (None, "_region") for i in ims for p in preds.get(i, []))
    e10 = None
    if has_cls:
        c = _counts(preds, gold, ims, IOU_AUX, class_aware=True)
        e10 = _prf(*[sum(v[k] for v in c.values()) for k in range(3)])
    # pheu tich luy tren cap ghep o tang 1 (IoU 0,3 khong lop)
    t1 = t2 = t3 = t4 = t5 = 0
    mious, dices = [], []
    for i in ims:
        P, G = preds.get(i, []), gold.get(i, [])
        for a, b, bi in _match(P, G, IOU_MAIN):
            t1 += 1
            if bi < IOU_AUX:
                continue
            t2 += 1
            pm, gm = P[a].get("mask"), G[b].get("mask")
            if pm is None or gm is None:
                continue
            mi = _mask_iou(pm, gm)
            mious.append(mi)
            s = np.asarray(pm, bool).sum() + np.asarray(gm, bool).sum()
            dices.append(2 * (np.asarray(pm, bool) & np.asarray(gm, bool)).sum() / s if s else 0.0)
            if mi < MASK_OK:
                continue
            t3 += 1
            if P[a].get("class_id") != G[b]["class_id"]:
                continue
            t4 += 1
            if accepted_ids is not None and P[a].get("annotation_id") in accepted_ids:
                t5 += 1
    funnel = [{"tang": "1 tim vung (IoU 0,3)", "n": t1}, {"tang": "2 box dung (IoU 0,5)", "n": t2},
              {"tang": "3 mask dung (mask IoU 0,5)", "n": t3}, {"tang": "4 dung lop", "n": t4},
              {"tang": "5 nguoi chap nhan", "n": t5 if accepted_ids is not None else None}]
    for k in range(1, len(funnel)):
        prev = funnel[k - 1]["n"]
        funnel[k]["ti_le"] = None if funnel[k]["n"] is None or not prev else round(funnel[k]["n"] / prev, 3)
    masks = {"miou_on_matched": round(float(np.mean(mious)), 4) if mious else None,
             "dice_on_matched": round(float(np.mean(dices)), 4) if dices else None, "n": len(mious)}
    return {"denominators": denom, "region": region, "e10_class_aware": e10, "funnel": funnel, "masks": masks}


def ceiling(sam_masks_from_gold_box, gold):
    """Tran SAM 3 (co dieu kien): mask SAM 3 sinh tu box GOLD so voi mask gold — khong phai hieu qua dau–cuoi."""
    ious = [_mask_iou(m, g["mask"]) for i, ms in sam_masks_from_gold_box.items() for m, g in zip(ms, gold.get(i, []))
            if g.get("mask") is not None]
    return {"miou": round(float(np.mean(ious)), 4) if ious else None, "n": len(ious), "note": "tran co dieu kien (box gold)"}


def gate(region_result, p_min, r_min):
    """GP5 (nguong pilot): PASS / FAIL / INCONCLUSIVE theo KTC 95 % cua P va R @ IoU 0,3 khong lop."""
    r = region_result[str(IOU_MAIN)]
    (pl, ph), (rl, rh) = r["precision_ci95"], r["recall_ci95"]
    if pl >= p_min and rl >= r_min:
        out = "PASS"
    elif ph < p_min or rh < r_min:
        out = "FAIL"
    else:
        out = "INCONCLUSIVE"
    return {"outcome": out, "p": r["precision"], "r": r["recall"], "precision_ci95": [pl, ph], "recall_ci95": [rl, rh],
            "p_min": p_min, "r_min": r_min, "kind": "pilot_threshold", "n_units": r["n_units"]}


__all__ = ["IOU_MAIN", "IOU_AUX", "iou", "bootstrap_pr", "score", "ceiling", "gate"]
