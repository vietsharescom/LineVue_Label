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
