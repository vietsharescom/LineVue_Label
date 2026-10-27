"""LVL-FID-019 v1.1 §2 (2)–(3) / FID-018 §3.5.2 — o dai cap cho RF-DETR (chuyen tu EXP-056, khong doi thuat toan):
o vuong `size` px do phan giai goc doc truc dai khung cap (chong `overlap`) · box anh goc -> box theo o (giu khi >= min_frac dien
tich trong o) · du doan tung o -> quy ve anh goc -> NMS -> xep theo diem -> top K · luat loc "box ca dai" (canh ngan >= 0,8 be rong
dai — GIA THUYET khoa truoc, CONS-045 G-2) tra ca ban loc lan ban tho (FID-019 H2: luu nhap tho truoc loc).
Box dang [x, y, w, h] anh goc; khung cap `crop` dang [x0, y0, x1, y1]."""
import math

from lvl import region
from lvl.stage0_e2e import rank_by_score

FULL_STRIP_FRAC = 0.8                                   # RPT-032 §6.6 / CONS-045 G-2 — gia thuyet, luon cham ca ban khong loc


def square_tiles(crop_xyxy, W, H, size=512, overlap=0.10):
    """O vuong `size` px (do phan giai goc) doc truc dai khung cap, chong `overlap`, nam trong anh; truc ngang dat giua khung."""
    x0, y0, x1, y1 = crop_xyxy
    vertical = (y1 - y0) >= (x1 - x0)
    a, b = (y0, y1) if vertical else (x0, x1)
    c = ((x0 + x1) / 2) if vertical else ((y0 + y1) / 2)
    L = b - a
    n = max(1, math.ceil((L - size * overlap) / (size * (1 - overlap)))) if L > size else 1
    step = (L - size) / (n - 1) if n > 1 else 0
    lim_c = W if vertical else H
    lim_a = H if vertical else W
    cs = min(max(0, c - size / 2), max(0, lim_c - size))
    out = []
    for k in range(n):
        s = min(max(0, a + k * step), max(0, lim_a - size))
        out.append((cs, s, cs + size, s + size) if vertical else (s, cs, s + size, cs + size))
    return [tuple(round(v, 1) for v in t) for t in out]


def boxes_in_tile(boxes, tile, min_frac=0.5):
    """box xywh anh goc -> box cat theo o (toa do o), giu khi >= min_frac dien tich nam trong o."""
    tx0, ty0, tx1, ty1 = tile
    out = []
    for b in boxes:
        x, y, w, h = b["bbox"]
        ix0, iy0, ix1, iy1 = max(x, tx0), max(y, ty0), min(x + w, tx1), min(y + h, ty1)
        if ix1 <= ix0 or iy1 <= iy0 or (ix1 - ix0) * (iy1 - iy0) < min_frac * w * h:
            continue
        out.append({**b, "bbox": [ix0 - tx0, iy0 - ty0, ix1 - ix0, iy1 - iy0]})
    return out


def nms_keep(boxes, thr):
    keep = []
    for b in sorted(boxes, key=lambda b: -b["score"]):
        if all(region._iou(b["box"], k["box"]) < thr for k in keep):
            keep.append(b)
    return keep


def strip_frac(box, crop_xyxy):
    """canh ngan box / be rong dai cap (canh ngan khung cap) — dinh nghia RPT-032 §6.6."""
    x0, y0, x1, y1 = crop_xyxy
    return min(box[2], box[3]) / min(x1 - x0, y1 - y0)


def filter_full_strip(preds, crop_xyxy, thr=FULL_STRIP_FRAC):
    """Tach nhap 'ca dai' (strip_frac >= thr). Tra (giu, bo) — KHONG xoa ban tho; nguoi goi luu ca hai."""
    keep, drop = [], []
    for p in preds:
        (drop if strip_frac(p["box"], crop_xyxy) >= thr else keep).append(p)
    return keep, drop


def tile_predict(det, image, crop_xyxy, *, classes, size=512, overlap=0.10, nms_iou=0.5, k=10, full_strip=None):
    """det(np.ndarray RGB) -> [(xywh, score, cls_idx)] cho MOT o. image = PIL RGB. Tra dict:
    raw (moi o quy ve anh goc, truoc NMS) · ranked (NMS + xep diem + top k) · kept / dropped (luat ca dai neu full_strip != None)."""
    import numpy as np
    W, H = image.size
    raw = []
    for t in square_tiles(crop_xyxy, W, H, size, overlap):
        sub = np.asarray(image.crop(tuple(int(round(x)) for x in t)))
        for b, sc, c in det(sub):
            raw.append({"box": [b[0] + t[0], b[1] + t[1], b[2], b[3]], "score": sc,
                        "cls": classes[c] if c < len(classes) else c, "tile": list(t)})
    ranked = rank_by_score(nms_keep(raw, nms_iou))[:k]
    out = {"raw": raw, "ranked": ranked}
    if full_strip is not None:
        out["kept"], out["dropped"] = filter_full_strip(ranked, crop_xyxy, full_strip)
    return out


__all__ = ["FULL_STRIP_FRAC", "square_tiles", "boxes_in_tile", "nms_keep", "strip_frac", "filter_full_strip", "tile_predict"]
