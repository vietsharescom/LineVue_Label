"""LVL-FID-017 v1.0 §3.9 F8 — nhanh Qwen doi vai tro (QD 96). Phan KHONG GPU (test duoc, T9):
  - o vuong quanh vung de xuat (Q0 / cascade) · xoay 90 do + quy nguoc box (Q-S2r)
  - diem YES / NO tu log-xac suat chuoi tra loi · AUROC + KTC bootstrap theo don vi
  - am N1 / N2 khong cham gold · luat quyet ba trang thai PASS / FAIL / INCONCLUSIVE (Q0 / Q1 / cascade / fp16)
Phan goi model nam o script EXP (EXP-041 `q0_*` / `qs2_*`).
@req SRS-P1-002"""
import math

import numpy as np

PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"


# ------------------------------------------------------------------ hinh hoc
def iou(a, b):
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u > 0 else 0.0


def ioa(a, b):
    """Dien tich giao / dien tich box NHO hon (box nam trong box kia -> 1)."""
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    m = min(a[2] * a[3], b[2] * b[3])
    return ix * iy / m if m > 0 else 0.0


def touches(box, others, iou_max=0.1, ioa_max=0.3):
    """True neu box cham bat ky box nao trong others (IoU >= iou_max hoac IoA >= ioa_max) — luat am N1 (README §4e)."""
    return any(iou(box, o) >= iou_max or ioa(box, o) >= ioa_max for o in others)


def square_crop(box_xywh, W, H, mult=4.0, lo=128, hi=640):
    """O vuong canh s = clamp(mult x canh dai box, lo, hi), chan boi canh anh (min(s, W, H)), tam tai tam box, DICH vao
    trong khi cham mep (khong cat bot). -> (x0, y0, s) so nguyen; o luon chua tron box neu box nho hon s."""
    x, y, w, h = box_xywh
    s = int(round(min(max(mult * max(w, h), lo), hi)))
    s = min(s, int(W), int(H))
    cx, cy = x + w / 2, y + h / 2
    x0 = int(round(cx - s / 2))
    y0 = int(round(cy - s / 2))
    x0 = min(max(0, x0), int(W) - s)
    y0 = min(max(0, y0), int(H) - s)
    return x0, y0, s


def box_in_crop(box_xywh, crop, out_size):
    """Box anh goc -> xyxy tren o da phong ve out_size (de ve khung danh dau)."""
    x0, y0, s = crop
    k = out_size / s
    x, y, w, h = box_xywh
    return [(x - x0) * k, (y - y0) * k, (x + w - x0) * k, (y + h - y0) * k]


def unrotate90_rel1000(box_xyxy):
    """Box [x1, y1, x2, y2] thang 0-1000 tren anh da xoay PIL `Image.ROTATE_90` (nguoc chieu kim dong ho) -> thang 0-1000
    tren anh GOC. Anh goc W x H, diem (u, v) -> anh xoay (v, 1000 - u) (thang chuan hoa) => nguoc: u = 1000 - y', v = x'."""
    a, b, c, d = box_xyxy
    return [1000 - d, a, 1000 - b, c]


# ------------------------------------------------------------------ diem + AUROC
def yes_no_score(lp_yes, lp_no):
    """s = sigma(log P(YES) - log P(NO)) cua CA CHUOI tra loi; doi xung: hoan doi -> 1 - s."""
    z = lp_yes - lp_no
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def auroc(pos, neg):
    """AUROC Mann-Whitney (hoa = 0,5). pos / neg: list diem."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return None
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv))
    sv = allv[order]
    i = 0
    while i < len(sv):                                   # hang trung binh cho gia tri trung
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    rp = ranks[:len(pos)].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def auprc(pos, neg):
    """Average precision (dien tich duoi P-R, bac thang) — duong = 1."""
    s = np.concatenate([np.asarray(pos, float), np.asarray(neg, float)])
    y = np.concatenate([np.ones(len(pos)), np.zeros(len(neg))])
    if not y.sum():
        return None
    o = np.argsort(-s, kind="mergesort")
    y = y[o]
    tp = np.cumsum(y)
    prec = tp / np.arange(1, len(y) + 1)
    return float((prec * y).sum() / y.sum())


def auroc_ci(items, n_boot=2000, seed=0):
    """items: [(unit, label 1/0, score)]. KTC 95 % bootstrap lay lai DON VI (co hoan lai). -> {auroc, ci95, n_pos, n_neg}."""
    pos = [s for _, y, s in items if y]
    neg = [s for _, y, s in items if not y]
    est = auroc(pos, neg)
    units = sorted({u for u, _, _ in items})
    by = {u: [(y, s) for uu, y, s in items if uu == u] for u in units}
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        P, N = [], []
        for u in rng.choice(len(units), len(units)):
            for y, s in by[units[u]]:
                (P if y else N).append(s)
        a = auroc(P, N)
        if a is not None:
            bs.append(a)
    ci = [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)] if bs else None
    return {"auroc": None if est is None else round(est, 4), "ci95": ci, "n_pos": len(pos), "n_neg": len(neg),
            "auprc": None if not pos else round(auprc(pos, neg), 4)}


def auroc_delta_ci(items_a, items_b, n_boot=2000, seed=0):
    """Hieu AUROC (b - a) GHEP CAP: items_x = {key: (unit, label, score)} cung tap key. Bootstrap lay lai DON VI chung cho
    ca hai (cung mau). -> {obs, ci95}. Dung cho fp16 / int8 - NF4 tren Q0 (QD 99)."""
    keys = sorted(set(items_a) & set(items_b))
    if not keys:
        return None

    def auc(items, ks):
        return auroc([items[k][2] for k in ks if items[k][1]], [items[k][2] for k in ks if not items[k][1]])
    units = sorted({items_a[k][0] for k in keys})
    by = {u: [k for k in keys if items_a[k][0] == u] for u in units}
    rng = np.random.default_rng(seed)
    d = []
    for _ in range(n_boot):
        ks = [k for u in rng.choice(len(units), len(units)) for k in by[units[u]]]
        a, b = auc(items_a, ks), auc(items_b, ks)
        if a is not None and b is not None:
            d.append(b - a)
    obs = auc(items_b, keys) - auc(items_a, keys)
    return {"obs": round(obs, 4), "ci95": [round(float(np.percentile(d, 2.5)), 4), round(float(np.percentile(d, 97.5)), 4)]}


# ------------------------------------------------------------------ luat quyet ba trang thai (FID-017 v1.0 §3.9, QD 96 sua)
def decide_q0(auc, ci, thr=0.70):
    """PASS AUROC >= thr · FAIL can tren KTC < thr · con lai INCONCLUSIVE."""
    if auc is None or ci is None:
        return INCONCLUSIVE
    if auc >= thr:
        return PASS
    if ci[1] < thr:
        return FAIL
    return INCONCLUSIVE


def decide_q1(f1, d_ci, f1_min=0.25, margin=0.05):
    """d_ci = KTC 95 % cua dF1 (bien the - A3). PASS: F1 >= f1_min va can duoi > 0 · FAIL: F1 < f1_min va can tren < margin."""
    lo, hi = d_ci
    if f1 >= f1_min and lo > 0:
        return PASS
    if f1 < f1_min and hi < margin:
        return FAIL
    return INCONCLUSIVE


def decide_cascade(dp, dp_ci, df1_ci, dp_min=0.10):
    """PASS: dP >= dp_min va can duoi dF1 > 0 · FAIL: can tren dP < dp_min hoac can tren dF1 < 0."""
    if dp >= dp_min and df1_ci[0] > 0:
        return PASS
    if dp_ci[1] < dp_min or df1_ci[1] < 0:
        return FAIL
    return INCONCLUSIVE


def decide_ranking(dauc_ci, df1_ci, d_spaced, spaced_tol=0.05):
    """F8.1b Ranking Test (QD 106, Andy #1532): Qwen = diem thu hai xep hang lai de xuat (khong loai box).
    PASS: can duoi dAUROC xep hang (ban do + Qwen - ban do) > 0 VA can tren dF1 (cung K) >= 0 (khong lam F1 kem di co y nghia)
          VA recall spaced strand giam khong qua `spaced_tol` · FAIL: can tren dAUROC < 0 hoac can tren dF1 < 0 · con lai INCONCLUSIVE."""
    if dauc_ci[1] < 0 or df1_ci[1] < 0:
        return FAIL
    if dauc_ci[0] > 0 and df1_ci[1] >= 0 and d_spaced >= -spaced_tol:
        return PASS
    return INCONCLUSIVE


def decide_fp16(df1_ci, narrow=0.03):
    """fp16 - NF4: can duoi > 0 -> 'NF4_HARM' · KTC chua 0 va hai bien trong +-narrow -> 'NO_LARGE_EFFECT' · con lai
    INCONCLUSIVE. Khong bao gio tra 'GPU khong phai nut that' (CONS-040 §2e Y16)."""
    lo, hi = df1_ci
    if lo > 0:
        return "NF4_HARM"
    if lo >= -narrow and hi <= narrow:
        return "NO_LARGE_EFFECT"
    return INCONCLUSIVE


# ------------------------------------------------------------------ F8.4 audit mu gold v1 (FID-017 §3.9; CONS-040 §2e Y13)
AUDIT_LABELS = ("real_defect", "not_defect", "uncertain")


def audit_merge(items, iou_thr=0.5, ioa_thr=0.7):
    """items: [{image_id, box xywh, source, source_id}] (khong co vung ngau nhien). Box cung anh chong nhau (IoU >= iou_thr hoac
    IoA >= ioa_thr) -> MOT muc duyet; gop bac cau (A~B, B~C -> mot muc). Box dai dien = box dau tien theo thu tu dau vao.
    -> [{image_id, box, source_ids: [...], sources: [...]}] — source_ids / sources chi luu ngoai CVAT."""
    out = []
    by_img = {}
    for k, it in enumerate(items):
        by_img.setdefault(it["image_id"], []).append(k)
    for i, ks in by_img.items():
        parent = {k: k for k in ks}

        def find(k):
            while parent[k] != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k
        for a_ in range(len(ks)):
            for b_ in range(a_ + 1, len(ks)):
                a, b = items[ks[a_]]["box"], items[ks[b_]]["box"]
                if iou(a, b) >= iou_thr or ioa(a, b) >= ioa_thr:
                    parent[find(ks[b_])] = find(ks[a_])
        groups = {}
        for k in ks:
            groups.setdefault(find(k), []).append(k)
        for g in sorted(groups.values()):
            out.append({"image_id": i, "box": list(items[g[0]]["box"]),
                        "source_ids": [items[k]["source_id"] for k in g], "sources": sorted({items[k]["source"] for k in g})})
    return out


def audit_random_ok(box, others, ioa_max=0.1):
    """Vung ngau nhien hop le khi khong cham box nao khac (IoA < ioa_max)."""
    return all(ioa(box, o) < ioa_max for o in others)


def audit_shuffle(merged, randoms, seed=0):
    """Tron muc da gop + vung ngau nhien theo seed -> [{audit_id, image_id, box, source_ids, sources}] (audit_id an nguon)."""
    allm = list(merged) + [{"image_id": r["image_id"], "box": list(r["box"]), "source_ids": [r["source_id"]],
                            "sources": ["random"]} for r in randoms]
    order = np.random.default_rng(seed).permutation(len(allm))
    return [{"audit_id": f"au{n:04d}", **allm[j]} for n, j in enumerate(order)]


def audit_cvat_view(items):
    """Phan dua vao CVAT: CHI audit_id + anh + box (khong ten nguon, khong source_ids)."""
    return [{"audit_id": t["audit_id"], "image_id": t["image_id"], "box": t["box"]} for t in items]


__all__ = ["PASS", "FAIL", "INCONCLUSIVE", "iou", "ioa", "touches", "square_crop", "box_in_crop", "unrotate90_rel1000",
           "yes_no_score", "auroc", "auprc", "auroc_ci", "auroc_delta_ci", "decide_q0", "decide_q1", "decide_cascade", "decide_ranking", "decide_fp16",
           "AUDIT_LABELS", "audit_merge", "audit_random_ok", "audit_shuffle", "audit_cvat_view"]
