"""Cham nhap tren gold (slide 1 o 5 "Score the drafts on the gold set") — LVL-FID-001 §3.4. Viet moi; dinh nghia giu
dung thang Auto_Label (Hungarian 1-1, IoU 0,3, NMS 0,5, quet nguong 0,05..0,95, bootstrap theo don vi doc lap) de so duoc.
@req SRS-P1-004"""
import random
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment

SWEEP = tuple(round(0.05 * i, 2) for i in range(1, 20))


@dataclass(frozen=True)
class Pred:
    frame_id: str
    box: tuple                 # (x, y, w, h) pixel anh goc
    label: str
    score: float = 0.5         # VLM khong co diem tin cay -> 0,5 (mot diem F1, khong tinh AP)


def iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw, ih = min(ax2, bx2) - max(a[0], b[0]), min(ay2, by2) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter)


def is_point(box):
    return box[2] == 0 and box[3] == 0


def _hit(pbox, gbox):
    """Box: IoU. Diem (type = point, box w = h = 0): 1,0 neu diem nam trong box gold, nguoc lai 0 (FID §3.4)."""
    if is_point(pbox):
        x, y = pbox[0], pbox[1]
        return 1.0 if gbox[0] <= x <= gbox[0] + gbox[2] and gbox[1] <= y <= gbox[1] + gbox[3] else 0.0
    return iou(pbox, gbox)


def nms(preds, thr=0.5):
    """Khong theo lop (class-agnostic) — dung cho cham GOP."""
    by = defaultdict(list)
    for p in preds:
        by[p.frame_id].append(p)
    out = []
    for fid in sorted(by):
        keep = []
        for p in sorted(by[fid], key=lambda q: -q.score):
            if all(iou(p.box, k.box) <= thr for k in keep):
                keep.append(p)
        out += keep
    return out


def match(preds, gts, thr):
    """Ghep 1-1 Hungarian. Chi cap IoU >= thr duoc tinh; uu tien SO CAP HOP LE toi da, roi tong IoU cao nhat
    (trong so = N + IoU cho cap hop le, 0 cho cap duoi nguong; N = min(P, G) + 1). Cap duoi nguong khong bao gio
    chan cap hop le (LVL-CONS-002 GPT van de 4). Moi gold toi da 1 TP; nhap thua = FP; gold thieu = FN. Tra ve (tp, fp, fn)."""
    if not preds or not gts:
        return 0, len(preds), len(gts)
    m = np.array([[_hit(p.box, g.box) for g in gts] for p in preds])
    valid = m >= thr
    r, c = linear_sum_assignment(np.where(valid, min(m.shape) + 1 + m, 0.0), maximize=True)
    tp = int(sum(1 for i, j in zip(r, c) if valid[i, j]))
    return tp, len(preds) - tp, len(gts) - tp


def _group(items):
    d = defaultdict(list)
    for x in items:
        d[x.frame_id].append(x)
    return d


def per_frame(frames, preds, gts, thr):
    pb, gb = _group(preds), _group(gts)
    return {f: match(pb.get(f, []), gb.get(f, []), thr) for f in frames}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
    return {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": r, "f1": f1}


def units_of(frames, gts):
    """Don vi doc lap cua tung khung: cac don vi cua nhan tren khung (ghep lai), khung sach -> 'clean:<nhom>'.
    Khach KHONG khai don vi (g.unit rong) -> lui ve NHOM cua khung (video / luot chup) = muc chat nhat du lieu cho phep
    (D-04), khong lui ve tung khung le (LVL-CONS-001)."""
    u = defaultdict(set)
    for g in gts:
        u[g.frame_id].add(g.unit or f"group:{frames.get(g.frame_id, g.frame_id)}")
    return {fid: "|".join(sorted(u[fid])) if u[fid] else f"clean:{grp}" for fid, grp in frames.items()}


def bootstrap_f1(counts, units, n=2000, seed=0):
    cl = defaultdict(lambda: np.zeros(3))
    for fid, c in counts.items():
        cl[units[fid]] += c
    arr = np.array(list(cl.values()))
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        tp, fp, fn = arr[rng.integers(0, len(arr), len(arr))].sum(0)
        vals.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0)
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def auroc(y, s):
    y, s = np.asarray(y), np.asarray(s, float)
    pos, neg = s[y == 1], s[y == 0]
    if not len(pos) or not len(neg):
        return None
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order))
    allv = np.concatenate([pos, neg])[order]
    i = 0
    while i < len(allv):                         # hang trung binh cho gia tri bang nhau
        j = i
        while j + 1 < len(allv) and allv[j + 1] == allv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def evaluate(frames, preds, gts, iou_thr=0.3, extra_iou=(0.5, 0.7), do_nms=True, n_boot=2000, seed=0):
    """frames: {frame_id: group}. Quet nguong diem, chon F1 cao nhat (hoa -> nguong nho). Tra ve so chinh + duong quet."""
    preds = [p for p in preds if p.frame_id in frames]
    gts = [g for g in gts if g.frame_id in frames]
    scores = {p.score for p in preds}
    sweep = SWEEP if len(scores) > 1 else (min(scores) if scores else 0.5,)
    curve, best = [], None
    for t in sweep:
        kept = [p for p in preds if p.score >= t]
        kept = nms(kept) if do_nms else kept
        c = per_frame(frames, kept, gts, iou_thr)
        s = prf(*map(int, np.sum(list(c.values()), 0))) if c else prf(0, 0, len(gts))
        curve.append({"t": t, **s})
        if best is None or (s["f1"] or 0) > (best[1]["f1"] or 0):
            best = (t, s, kept, c)
    t, s, kept, c = best
    units = units_of(frames, gts)
    out = {"cutoff": t, **s, "n_frames": len(frames), "n_gt": len(gts), "n_pred": len(kept),
           "f1_ci95": bootstrap_f1(c, units, n_boot, seed), "curve": curve}
    for thr in extra_iou:
        out[f"f1_iou{thr}"] = prf(*map(int, np.sum(list(per_frame(frames, kept, gts, thr).values()), 0)))["f1"]
    # muc anh
    smax = defaultdict(float)
    for p in (nms(preds) if do_nms else preds):
        smax[p.frame_id] = max(smax[p.frame_id], p.score)
    has = {g.frame_id for g in gts}
    y = [1 if f in has else 0 for f in frames]
    sc = [smax.get(f, 0.0) for f in frames]
    flagged = {p.frame_id for p in kept}
    clean = [f for f in frames if f not in has]
    out["image"] = {"auroc": auroc(y, sc), "tpr": (sum(1 for f in has if f in flagged) / len(has)) if has else None,
                    "fpr_clean": (sum(1 for f in clean if f in flagged) / len(clean)) if clean else None}
    # don vi doc lap tim thay (>= 1 khung cua don vi co nhap ghep duoc)
    found = defaultdict(bool)
    pb, gb = _group(kept), _group(gts)
    for fid, gl in gb.items():
        hit = match(pb.get(fid, []), gl, iou_thr)[0] > 0
        for g in gl:
            found[g.unit or f"group:{frames.get(fid, fid)}"] |= hit      # cung luat lui nhu units_of (D-04)
    out["units_found"] = [int(sum(found.values())), len(found)]
    out["n_units"] = len(found)
    out["f1_crossfit"] = crossfit_f1(frames, preds, gts, iou_thr, do_nms, units, seed) if len(sweep) > 1 else s["f1"]
    return out


def crossfit_f1(frames, preds, gts, iou_thr, do_nms, units, seed=0):
    """So phu (LVL-CONS-002 P0-1, Andy #70): chia DON VI DOC LAP lam 2 nua (seed); chon nguong tot nhat tren nua A, cham nua B
    va nguoc lai; cong TP / FP / FN hai nua -> F1 khong chon nguong tren chinh du lieu cham."""
    us = sorted(set(units.values()))
    random.Random(seed).shuffle(us)
    half = {u: i % 2 for i, u in enumerate(us)}
    parts = [{f: g for f, g in frames.items() if half[units[f]] == k} for k in (0, 1)]
    tot = np.zeros(3, int)
    for a, b in ((0, 1), (1, 0)):
        best_t, best_f = SWEEP[0], -1.0
        for t in SWEEP:
            kept = [p for p in preds if p.score >= t and p.frame_id in parts[a]]
            kept = nms(kept) if do_nms else kept
            c = per_frame(parts[a], kept, [g for g in gts if g.frame_id in parts[a]], iou_thr)
            f = prf(*map(int, np.sum(list(c.values()), 0)))["f1"] if c else None
            if (f or 0) > best_f:
                best_t, best_f = t, f or 0
        kept = [p for p in preds if p.score >= best_t and p.frame_id in parts[b]]
        kept = nms(kept) if do_nms else kept
        c = per_frame(parts[b], kept, [g for g in gts if g.frame_id in parts[b]], iou_thr)
        if c:
            tot += np.sum(list(c.values()), 0).astype(int)
    return prf(*map(int, tot))["f1"]


def evaluate_per_class(frames, preds, gts, classes, **kw):
    """Moi lop c: nhap cua lop c (prompt lop c) vs gold lop c; NMS trong lop."""
    return {c: evaluate(frames, [p for p in preds if p.label == c], [g for g in gts if g.label == c], **kw) for c in classes}


def subsample_frames(frames, k, seed=0):
    ids = sorted(frames)
    random.Random(seed).shuffle(ids)
    return {f: frames[f] for f in ids[:k]}
