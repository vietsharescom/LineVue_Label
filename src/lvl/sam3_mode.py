"""Che do cat cho SAM 3 (box -> mask) — LVL-FID-017 v1.2 §3.5 F5 (M0–M4), test T5. Khong nap model o day.
  M0 ca khung, bo xu ly tu ep ve 1008² khong giu ti le (K6) — nhu hien tai.
  M1 crop chu nhat quanh box, le 1× canh box moi phia (cat bot o mep anh) -> resize thang 1008² (khong giu ti le).
  M2 crop VUONG s = max(6 × canh dai box, 256), tam box, DICH vao trong khi cham mep; s = min(s, H, W) -> phong k = 1008 / s
     giu ti le -> letterbox dem xam (chia deu, le 1 px don phai / duoi) -> box qua cung affine A.
  M3 nhu M2, 3 × canh dai.
  M4 nhu M2 nhung TU DUNG tensor 1008² (rescale + normalize theo image_processor) va original_sizes = [[1008, 1008]] —
     bo xu ly khong resize anh lan nao (transformers 5.14.1: Sam3TrackerProcessor chi co original_sizes, khong co
     reshaped_input_sizes — V0 doc processing_sam3_tracker.py).
A  : x' = (x - x0) · kx + pad_l ; y' = (y - y0) · ky + pad_t  (M1: kx != ky; M2–M4: kx = ky = k).
A⁻¹ cho mask: moi pixel anh goc (u, v) trong vung crop lay mau gan nhat tai tam pixel da bien doi
     ((u + 0,5 − x0) · kx − 0,5 + pad_l, ...) tren mask 1008² -> dan vao khung goc (ngoai crop = 0).
@req SRS-CS-007 SRS-ST1-003"""
import math

import numpy as np

OUT = 1008
MIN_SIDE = 256
PAD_GRAY = (128, 128, 128)
MODES = {"M0": {"kind": "full"}, "M1": {"kind": "rect", "margin": 1.0}, "M2": {"kind": "square", "mult": 6.0},
         "M3": {"kind": "square", "mult": 3.0}, "M4": {"kind": "square", "mult": 6.0, "own_tensor": True}}


class ModeError(ValueError):
    pass


def plan(mode, box_xyxy, W, H, out=OUT, min_side=MIN_SIDE):
    """-> ke hoach (dict, ghi duoc vao meta): crop (x0, y0, x1, y1) nguyen · kx, ky · scaled_wh · pad (l, t, r, b) · round_px."""
    if mode not in MODES:
        raise ModeError(f"sam3_mode {mode!r} khong co (co {sorted(MODES)})")
    cfg = MODES[mode]
    x1, y1, x2, y2 = map(float, box_xyxy)
    if not (x2 > x1 and y2 > y1):
        raise ModeError(f"box hong {box_xyxy}")
    base = {"sam3_mode": mode, **cfg, "out": out, "image_wh": [W, H], "box_xyxy": [x1, y1, x2, y2]}
    if cfg["kind"] == "full":
        return {**base, "crop": [0, 0, W, H], "kx": out / W, "ky": out / H, "scaled_wh": [out, out], "pad": [0, 0, 0, 0],
                "round_px": [0.0, 0.0], "clamped": False, "shifted": False}
    if cfg["kind"] == "rect":
        bw, bh = x2 - x1, y2 - y1
        m = cfg["margin"]
        c = [max(0, math.floor(x1 - m * bw)), max(0, math.floor(y1 - m * bh)),
             min(W, math.ceil(x2 + m * bw)), min(H, math.ceil(y2 + m * bh))]
        cw, ch = c[2] - c[0], c[3] - c[1]
        return {**base, "crop": c, "kx": out / cw, "ky": out / ch, "scaled_wh": [out, out], "pad": [0, 0, 0, 0],
                "round_px": [0.0, 0.0], "clamped": c != [math.floor(x1 - m * bw), math.floor(y1 - m * bh),
                                                        math.ceil(x2 + m * bw), math.ceil(y2 + m * bh)], "shifted": False}
    s_want = max(int(math.ceil(cfg["mult"] * max(x2 - x1, y2 - y1))), min_side)
    s = min(s_want, H, W)                                              # ca bien (a): van vuong
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    ox, oy = int(round(cx - s / 2)), int(round(cy - s / 2))
    sx, sy = min(max(ox, 0), W - s), min(max(oy, 0), H - s)           # ca bien (b): dich vao trong
    k = out / s
    sw = sh = int(round(s * k))                                        # ca bien (c)
    pw, ph = out - sw, out - sh                                        # ca bien (d): chia deu, le don phai / duoi
    pad = [pw // 2, ph // 2, pw - pw // 2, ph - ph // 2]
    return {**base, "s_want": s_want, "s": s, "crop": [sx, sy, sx + s, sy + s], "kx": k, "ky": k, "scaled_wh": [sw, sh],
            "pad": pad, "round_px": [round(s * k - sw, 6), round(s * k - sh, 6)], "clamped": s < s_want,
            "shifted": (sx, sy) != (ox, oy)}


def _kxy(p):
    """He so thuc te giua crop va vung anh da phong (khac kx danh nghia chi khi lam tron scaled_wh)."""
    cw, ch = p["crop"][2] - p["crop"][0], p["crop"][3] - p["crop"][1]
    return p["scaled_wh"][0] / cw, p["scaled_wh"][1] / ch


def fwd_points(p, pts):
    """A: diem anh goc -> toa do anh dau vao 1008² (M0 tra nguyen — bo xu ly tu quy doi)."""
    if p["kind"] == "full":
        return [[float(x), float(y)] for x, y in pts]
    kx, ky = _kxy(p)
    x0, y0 = p["crop"][:2]
    return [[(x - x0) * kx + p["pad"][0], (y - y0) * ky + p["pad"][1]] for x, y in pts]


def inv_points(p, pts):
    if p["kind"] == "full":
        return [[float(x), float(y)] for x, y in pts]
    kx, ky = _kxy(p)
    x0, y0 = p["crop"][:2]
    return [[(x - p["pad"][0]) / kx + x0, (y - p["pad"][1]) / ky + y0] for x, y in pts]


def fwd_box(p, xyxy):
    (a, b), (c, d) = fwd_points(p, [xyxy[:2], xyxy[2:]])
    return [a, b, c, d]


def make_input(p, image):
    """Anh PIL goc -> anh dau vao (M0: chinh anh goc; M1–M4: crop -> phong -> letterbox xam 1008²)."""
    from PIL import Image
    if p["kind"] == "full":
        return image
    crop = image.crop(tuple(p["crop"])).resize(tuple(p["scaled_wh"]), Image.BICUBIC)
    if p["scaled_wh"] == [p["out"], p["out"]]:
        return crop
    canvas = Image.new("RGB", (p["out"], p["out"]), PAD_GRAY)
    canvas.paste(crop, (p["pad"][0], p["pad"][1]))
    return canvas


def pixels(p, image_in, mean, std, rescale):
    """M4: tensor (1, 3, 1008, 1008) float32 tu anh dau vao 1008² — cung rescale / normalize voi image_processor."""
    a = np.asarray(image_in.convert("RGB"), np.float32) * float(rescale)
    a = (a - np.asarray(mean, np.float32)) / np.asarray(std, np.float32)
    if a.shape[:2] != (p["out"], p["out"]):
        raise ModeError(f"M4 can anh {p['out']}², nhan {a.shape[:2]}")
    return a.transpose(2, 0, 1)[None]


def inv_mask(p, mask_in, W, H):
    """A⁻¹: mask tren anh dau vao (M0: da o khung goc) -> mask khung goc H × W (lay mau gan nhat tai tam pixel)."""
    m = np.asarray(mask_in, bool)
    if p["kind"] == "full":
        if m.shape != (H, W):
            raise ModeError(f"M0 mask {m.shape} != {(H, W)}")
        return m
    if m.shape != (p["out"], p["out"]):
        raise ModeError(f"mask dau vao {m.shape} != {(p['out'], p['out'])}")
    kx, ky = _kxy(p)
    x0, y0, x1, y1 = p["crop"]
    u = np.arange(x0, x1)
    v = np.arange(y0, y1)
    xs = np.clip(np.floor((u + 0.5 - x0) * kx + p["pad"][0]).astype(int), 0, p["out"] - 1)
    ys = np.clip(np.floor((v + 0.5 - y0) * ky + p["pad"][1]).astype(int), 0, p["out"] - 1)
    full = np.zeros((H, W), bool)
    full[y0:y1, x0:x1] = m[np.ix_(ys, xs)]
    return full


def meta(p):
    """Truong ghi kem moi mask (T5: sam3_mode + tham so trong meta)."""
    keep = ("sam3_mode", "kind", "margin", "mult", "own_tensor", "s_want", "s", "crop", "kx", "ky", "scaled_wh", "pad",
            "round_px", "clamped", "shifted", "out")
    return {k: p[k] for k in keep if k in p}


def segment_box(seg, image, xyxy, mode):
    """Mot box qua segmenter theo che do -> (mask khung goc, ket qua segmenter, meta). seg = Sam3TrackerSegmenter da load()."""
    W, H = image.size
    p = plan(mode, xyxy, W, H)
    img_in = make_input(p, image)
    box_in = fwd_box(p, xyxy) if p["kind"] != "full" else list(map(float, xyxy))
    if p.get("own_tensor"):
        ip = seg.proc.image_processor
        img_in = {"pixels": pixels(p, img_in, ip.image_mean, ip.image_std, ip.rescale_factor)}
    o = seg.segment(img_in, [{"type": "box", "xyxy": box_in}])[0]
    return inv_mask(p, o["mask"], W, H), o, {**meta(p), "box_in": [round(v, 3) for v in box_in]}


__all__ = ["OUT", "MIN_SIDE", "MODES", "ModeError", "plan", "fwd_points", "inv_points", "fwd_box", "make_input", "pixels",
           "inv_mask", "meta", "segment_box"]
