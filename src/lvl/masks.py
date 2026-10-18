"""Tien ich mask / OBB dung chung cho gold (LVL-FID-003 §3.3) va cham (LVL-FID-005 §3.2, §3.6).
Mask doc tu COCO: polygon, RLE nen (chuoi) hoac RLE khong nen (danh sach). Dang chuan de hash = RLE nen cua pycocotools.
@req SRS-CS-007 SRS-CS-008"""
import cv2
import numpy as np
from pycocotools import mask as mutils


from . import geometry

GEOMETRY_VERSION = geometry.GEOMETRY_VERSION     # OBB chinh thuc o geometry.py (FID-004 v1.0); ban tam "lvl.masks 0.1" da thay
ASPECT_UNSTABLE = geometry.ASPECT_UNSTABLE


class MaskError(ValueError):
    pass


def decode(seg, h: int, w: int) -> np.ndarray:
    """COCO segmentation -> mask nhi phan uint8 (h, w). Sai kich thuoc RLE -> MaskError."""
    if isinstance(seg, list):
        if not seg or not all(len(p) >= 6 for p in seg):
            raise MaskError("polygon rong / it hon 3 dinh")
        rle = mutils.merge(mutils.frPyObjects(seg, h, w))
    elif isinstance(seg, dict) and "counts" in seg:
        size = list(seg.get("size") or [])
        if size != [h, w]:
            raise MaskError(f"mask sai kich thuoc {size}, anh {[h, w]}")
        rle = mutils.frPyObjects(seg, h, w) if isinstance(seg["counts"], list) else seg
    else:
        raise MaskError("segmentation khong doc duoc")
    return mutils.decode(rle).astype(np.uint8)


def canonical_rle(m: np.ndarray) -> dict:
    r = mutils.encode(np.asfortranarray(m.astype(np.uint8)))
    return {"size": [int(x) for x in r["size"]], "counts": r["counts"].decode("ascii")}


def area(m: np.ndarray) -> int:
    return int(m.sum())


def bbox_from_mask(m: np.ndarray):
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    return (float(xs.min()), float(ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1))


def mask_iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return float(inter / union) if union else 0.0


def dice(a: np.ndarray, b: np.ndarray) -> float:
    s = int(a.astype(bool).sum() + b.astype(bool).sum())
    return float(2 * np.logical_and(a, b).sum() / s) if s else 0.0


def crop_union(a: np.ndarray, b: np.ndarray, pad: int = 1):
    """Cat cap mask ve hop bao CHUNG (+ le `pad` pixel 0) — de cham nhanh. IoU / Dice / clDice / so manh khong doi vi
    ngoai hop bao ca hai mask deu 0 va skeleton dung vien = 0 (bat bien tinh tien). Ca hai rong -> tra nguyen."""
    a, b = np.asarray(a) > 0, np.asarray(b) > 0
    u = a | b
    if not u.any():
        return a, b
    ys, xs = np.nonzero(u)
    y0, y1 = max(0, ys.min() - pad), min(u.shape[0], ys.max() + 1 + pad)
    x0, x1 = max(0, xs.min() - pad), min(u.shape[1], xs.max() + 1 + pad)
    return a[y0:y1, x0:x1], b[y0:y1, x0:x1]


def skeleton(m: np.ndarray) -> np.ndarray:
    """Khung xuong hinh thai hoc (Lantuejoul, phan tu cau truc chu thap 3x3) bang OpenCV — khong co skimage trong moi
    truong (V0 2026-10-18). Khong bao toan topo hoan toan nhu thinning; du cho clDice so sanh tuong doi giua cau hinh."""
    img = (np.asarray(m) > 0).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    sk = np.zeros_like(img)
    while img.any():                                   # vien = 0: mask cham bien anh van co dan (khong lap vo han)
        er = cv2.erode(img, k, borderType=cv2.BORDER_CONSTANT, borderValue=0)
        sk |= img & (1 - cv2.dilate(er, k, borderType=cv2.BORDER_CONSTANT, borderValue=0))
        img = er
    return sk.astype(bool)


def cldice(pred: np.ndarray, gold: np.ndarray) -> float:
    """clDice (Shit et al., CVPR 2021) = 2 Tprec Tsens / (Tprec + Tsens); Tprec = |S(P) ∩ G| / |S(P)|,
    Tsens = |S(G) ∩ P| / |S(G)|. Do do phu theo duong tam — hop loi dai / manh (FID-012 v1.3 §4). Mask rong -> 0."""
    p, g = np.asarray(pred) > 0, np.asarray(gold) > 0
    sp, sg = skeleton(p), skeleton(g)
    if not sp.any() or not sg.any():
        return 0.0
    tprec = np.logical_and(sp, g).sum() / sp.sum()
    tsens = np.logical_and(sg, p).sum() / sg.sum()
    return float(2 * tprec * tsens / (tprec + tsens)) if tprec + tsens else 0.0


def obb_from_mask(m: np.ndarray):
    """4 dinh OBB (geometry.mask_obb). Mask rong -> None."""
    o = geometry.mask_obb(m)
    return None if o is None else [tuple(p) for p in o["points"]]


def obb_info(m: np.ndarray):
    """OBB + co — goi geometry.mask_obb (FID-004 v1.0 §3.3, mot noi tinh cho model va gold). Mask rong -> None."""
    return geometry.mask_obb(m)


def angle_diff(a: float, b: float) -> float:
    """Sai lech goc mod 180 (FID-005 §3.6)."""
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def poly_area(p) -> float:
    p = np.asarray(p, dtype=np.float64)
    x, y = p[:, 0], p[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2)


def obb_iou(a, b) -> float:
    """IoU xoay = giao da giac / hop da giac (FID-005 §3.6) — hai OBB loi."""
    pa, pb = np.asarray(a, np.float32), np.asarray(b, np.float32)
    inter, _ = cv2.intersectConvexConvex(cv2.convexHull(pa), cv2.convexHull(pb))
    union = poly_area(a) + poly_area(b) - inter
    return float(inter / union) if union > 0 else 0.0
