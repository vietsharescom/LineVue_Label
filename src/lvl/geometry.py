"""Hinh hoc mask chinh thuc — RLE, AABB, OBB, so kiem mask, chuan hoa prompt. LVL-FID-004 v1.0 §3.2–3.4.
Mot noi duy nhat tinh OBB cho MOI model phan doan va cho gold (FID-004 §3.3 "OBB luon suy ra tu mask"); lvl.masks goi lai day.
Toa do: pixel anh goc kieu COCO — pixel (x, y) phu o [x, x + 1) x [y, y + 1); y huong xuong.
@req SRS-CS-007 SRS-ST1-003"""
import math

import cv2
import numpy as np
from pycocotools import mask as mutils

GEOMETRY_VERSION = "lvl.geometry 1.0"   # doi thuat toan / quy uoc -> doi ban (FID-004 §3.3)
ASPECT_UNSTABLE = 1.2                   # nguong quy uoc DE XUAT, chua co bang chung cho LineVue (LVL-CONS-015 5.2 B)
# Moi tam pixel duoc noi bang mot dia ban kinh 0,5 (32 diem + 4 diem truc) truoc khi tim hinh chu nhat nho nhat:
# - dung truc: canh = so pixel (vat 1 pixel = 1 x 1, 1 hang = n x 1);
# - xoay: khong phinh theo goc nhu o vuong pixel (o vuong lam w / h lon hon toi ~1,4 px o goc 30-45 do).
_PIXEL_DISC = np.array([[0.5 * math.cos(a), 0.5 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
                       + [[.5, 0], [0, .5], [-.5, 0], [0, -.5]], np.float32)
REFERENCE_POINT_RULE ="pixel mask gan tam khoi nhat (tam pixel), hoa -> y roi x nho nhat"


# ----------------------------------------------------------------------------- RLE
def encode_rle(m: np.ndarray) -> dict:
    """COCO RLE nen, counts dang chuoi ASCII (cung dang chuan lvl.masks.canonical_rle)."""
    r = mutils.encode(np.asfortranarray(np.asarray(m, dtype=np.uint8)))
    return {"size": [int(x) for x in r["size"]], "counts": r["counts"].decode("ascii")}


def decode_rle(rle: dict) -> np.ndarray:
    return mutils.decode({"size": rle["size"], "counts": rle["counts"].encode("ascii")}).astype(np.uint8)


# ----------------------------------------------------------------------------- AABB / OBB
def mask_aabb(m: np.ndarray):
    """[x, y, w, h] bao pixel foreground (nam trong anh -> da cat), w > 0, h > 0. Mask rong -> None."""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    return [float(xs.min()), float(ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1)]


def n_parts(m: np.ndarray) -> int:
    return int(cv2.connectedComponents(np.asarray(m, dtype=np.uint8), connectivity=8)[0] - 1)


def mask_obb(m: np.ndarray):
    """Hinh chu nhat xoay dien tich nho nhat bao MOI pixel foreground (tinh tren goc o pixel, nen vat 1 pixel = 1 x 1).
    -> cx, cy (tam), w >= h (do doc canh), theta = goc tu truc +x toi canh dai, chieu kim dong ho (y xuong), [0, 180);
    4 dinh, aspect, n_parts, angle_unstable (+ ly do), obb_multi_part. Mask rong -> None (FID-004 §3.3)."""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    centres = np.stack([xs, ys], axis=1).astype(np.float32) + 0.5
    hull = cv2.convexHull(centres).reshape(-1, 2)
    corners = (hull[:, None, :] + _PIXEL_DISC).reshape(-1, 2)
    rect = cv2.minAreaRect(corners)
    pts = cv2.boxPoints(rect).astype(np.float64)
    e0, e1 = pts[1] - pts[0], pts[2] - pts[1]
    l0, l1 = float(np.hypot(*e0)), float(np.hypot(*e1))
    long_edge = e0 if l0 >= l1 else e1
    w, h = max(l0, l1), min(l0, l1)
    theta = math.degrees(math.atan2(long_edge[1], long_edge[0])) % 180.0
    if theta >= 180.0 - 1e-9:
        theta = 0.0
    k = n_parts(m)
    aspect = w / h if h > 0 else float("inf")
    reasons = []
    if xs.min() == xs.max() or ys.min() == ys.max():
        reasons.append("degenerate")                         # 1 pixel / 1 hang / 1 cot
    if aspect < ASPECT_UNSTABLE:
        reasons.append(f"aspect<{ASPECT_UNSTABLE}")
    return {"cx": float(rect[0][0]), "cy": float(rect[0][1]), "w": w, "h": h, "theta": float(theta),
            "points": [[float(x), float(y)] for x, y in pts], "aspect": float(aspect), "n_parts": k,
            "angle_unstable": bool(reasons), "angle_unstable_reason": ",".join(reasons) or None,
            "obb_multi_part": k > 1}


# ----------------------------------------------------------------------------- so kiem mask (khong can gold, §3.4)
def _box_window(box_xywh, H, W):
    x, y, w, h = box_xywh
    x0, y0 = max(0, int(round(x))), max(0, int(round(y)))
    x1, y1 = min(W, int(round(x + w))), min(H, int(round(y + h)))
    return x0, y0, x1, y1


def box_checks(m: np.ndarray, box_xywh) -> dict:
    """So tho so voi prompt_box CUA CHINH NO: fill_ratio = pixel mask / dien tich box (pixel), outside_ratio = pixel mask
    ngoai box / pixel mask, touches_edge = canh box ma mask cham, n_parts. Khong nguong, khong co tu dong (§3.4)."""
    m = np.asarray(m, dtype=bool)
    H, W = m.shape
    x0, y0, x1, y1 = _box_window(box_xywh, H, W)
    box_area = max(0, x1 - x0) * max(0, y1 - y0)
    total = int(m.sum())
    inside = int(m[y0:y1, x0:x1].sum()) if box_area else 0
    touches = []
    if box_area and inside:
        win = m[y0:y1, x0:x1]
        for name, edge in (("top", win[0, :]), ("bottom", win[-1, :]), ("left", win[:, 0]), ("right", win[:, -1])):
            if edge.any():
                touches.append(name)
    return {"fill_ratio": total / box_area if box_area else None,
            "outside_ratio": (total - inside) / total if total else None,
            "touches_edge": touches, "n_parts": n_parts(m)}


def point_checks(m: np.ndarray, point_xy) -> dict:
    """Prompt diem: point_in_mask (diem co nam tren mask khong), mask_area_px, n_parts; so kiem box = null (§3.4)."""
    m = np.asarray(m, dtype=bool)
    H, W = m.shape
    px, py = int(math.floor(point_xy[0])), int(math.floor(point_xy[1]))
    inside = 0 <= px < W and 0 <= py < H and bool(m[py, px])
    return {"fill_ratio": None, "outside_ratio": None, "touches_edge": None, "point_in_mask": inside,
            "mask_area_px": int(m.sum()), "n_parts": n_parts(m)}


def reference_point(m: np.ndarray):
    """Diem tham chieu tu mask chuyen gia (FID-004 §3.2): tam pixel mask GAN tam khoi nhat — luon nam trong mask, ke ca vat
    cong / manh (tam khoi co the roi ra ngoai). Quy tac co dinh: REFERENCE_POINT_RULE. Mask rong -> None."""
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    cx, cy = xs.mean() + 0.5, ys.mean() + 0.5
    d = (xs + 0.5 - cx) ** 2 + (ys + 0.5 - cy) ** 2
    order = np.lexsort((xs, ys, d))                          # khoang cach, roi y, roi x — tat dinh
    i = order[0]
    return [float(xs[i]) + 0.5, float(ys[i]) + 0.5]


# ----------------------------------------------------------------------------- chuan hoa prompt (§3.2)
def prompt_type(box_xywh) -> str:
    """Theo HINH cua tung du doan (Andy #115): w > 0 va h > 0 -> box; w = h = 0 -> point; con lai -> bad."""
    try:
        w, h = float(box_xywh[2]), float(box_xywh[3])
    except (TypeError, ValueError, IndexError):
        return "bad"
    if w > 0 and h > 0:
        return "box"
    if w == 0 and h == 0:
        return "point"
    return "bad"


def normalize_box(box_xywh, W: int, H: int):
    """(x, y, w, h) pixel goc -> ((x1, y1, x2, y2) da cat theo anh, None) hoac (None, 'bad_box').
    Luat co dinh: NaN / vo cuc / w, h <= 0 -> bad_box; cat vao [0, W] x [0, H]; dien tich sau cat <= 0 -> bad_box.
    Khong sua lang le: box goc van duoc ghi ben canh box da chuan hoa."""
    try:
        x, y, w, h = (float(v) for v in box_xywh)
    except (TypeError, ValueError):
        return None, "bad_box"
    if not all(math.isfinite(v) for v in (x, y, w, h)) or w <= 0 or h <= 0:
        return None, "bad_box"
    x1, y1 = min(max(x, 0.0), W), min(max(y, 0.0), H)
    x2, y2 = min(max(x + w, 0.0), W), min(max(y + h, 0.0), H)
    if x2 - x1 <= 0 or y2 - y1 <= 0:
        return None, "bad_box"
    return [x1, y1, x2, y2], None


def normalize_point(box_xywh, W: int, H: int):
    """Diem luu dang box w = h = 0 (FID-001 §3.4) -> ([x, y], None) hoac (None, 'bad_point') khi NaN / ngoai anh."""
    try:
        x, y = float(box_xywh[0]), float(box_xywh[1])
    except (TypeError, ValueError):
        return None, "bad_point"
    if not (math.isfinite(x) and math.isfinite(y)) or not (0 <= x < W and 0 <= y < H):
        return None, "bad_point"
    return [x, y], None
