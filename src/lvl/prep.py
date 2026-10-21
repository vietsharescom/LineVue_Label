"""Chuan bi anh cho nguon nhap — LVL-FID-008 v1.2 §3.10b (QD 82 / 83; RPT-021, CONS-037). Khong goi model.
  - prep = {crop: cable_mask | none, pad_px, tiles, tile_overlap, zoom, max_pixels, resample} -> hash vao khoa lan chay.
  - Dai cap tu MASK CAP S0 (FID-012 / EXP-022), khong tu hop bao box Qwen; mask hong (co / thieu) -> chan, hoac du phong
    crop = none + `degraded` (dem rieng).
  - Chia dai cap theo CHIEU DAI thanh `tiles` o chong `tile_overlap`; moi o phong 1 lan thang toi co cuoi (mot lan noi suy).
  - Cong K5: co model THUC nhan (`resized_wh` ghi o vlm_run.ask) lech co thiet ke > 5 % -> PrepError (khong am tham thu anh).
  - Bang duong di anh moi o: co goc -> vung cat -> co sau phong -> co model nhan -> px anh goc / token.
  - Quy doi toa do: box thang 0-1000 tren o -> anh goc; box anh goc -> toa do o (cho SAM 3 tren o cat).
Qwen3-VL: patch 16 x merge 2 -> boi so 32 px; tong px <= max_pixels (smart_resize — khop V0 EXP-040: 1920 x 1080 -> 1344 x 736,
710 x 2160 -> 576 x 1728).
@req SRS-P1-005 SRS-P1-006"""
import hashlib
import json
import math

FACTOR = 32                    # Qwen3-VL: patch 16 x merge 2
K5_TOL = 0.05
PREP_KEYS = ("crop", "pad_px", "tiles", "tile_overlap", "zoom", "max_pixels", "resample")


class PrepError(ValueError):
    """Chuan bi anh sai / lech thiet ke -> chan."""


def prep_hash(prep: dict) -> str:
    miss = [k for k in PREP_KEYS if k not in prep]
    if miss:
        raise PrepError(f"prep thieu {miss}")
    if prep["crop"] not in ("cable_mask", "none"):
        raise PrepError(f"crop la {prep['crop']!r}")
    return hashlib.sha256(json.dumps({k: prep[k] for k in PREP_KEYS}, sort_keys=True).encode()).hexdigest()


def smart_resize(w, h, max_pixels, factor=FACTOR, min_pixels=FACTOR * FACTOR):
    """Co Qwen thuc nhan (cung cong thuc bo xu ly; kiem lai bang resized_wh luu o moi luot)."""
    hb, wb = max(factor, round(h / factor) * factor), max(factor, round(w / factor) * factor)
    if hb * wb > max_pixels:
        beta = math.sqrt(h * w / max_pixels)
        hb, wb = max(factor, math.floor(h / beta / factor) * factor), max(factor, math.floor(w / beta / factor) * factor)
    elif hb * wb < min_pixels:
        beta = math.sqrt(min_pixels / (h * w))
        hb, wb = math.ceil(h * beta / factor) * factor, math.ceil(w * beta / factor) * factor
    return wb, hb


def strip_from_mask_bbox(mask_xyxy, W, H, pad_px, flags=""):
    """Dai cap doc = bbox mask cap (x0, y0, x1, y1) noi pad_px theo be ngang, giu du chieu cao. flags != '' -> None (hong)."""
    if flags or not mask_xyxy:
        return None
    x0, y0, x1, y1 = mask_xyxy
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    return (max(0, int(x0 - pad_px)), 0, min(W, int(math.ceil(x1 + pad_px))), H)


def plan_tiles(strip, tiles, overlap):
    """Chia dai cap (x0, y0, x1, y1) theo chieu dai (truc dai hon) thanh `tiles` o chong `overlap` (0..0.5)."""
    if tiles < 1 or not 0 <= overlap < 0.5:
        raise PrepError("tiles >= 1, 0 <= tile_overlap < 0.5")
    x0, y0, x1, y1 = strip
    vertical = (y1 - y0) >= (x1 - x0)
    L = (y1 - y0) if vertical else (x1 - x0)
    step = L / (tiles - (tiles - 1) * overlap)
    out = []
    for k in range(tiles):
        a = int(round(k * step * (1 - overlap)))
        b = int(round(min(L, a + step))) if k < tiles - 1 else L
        out.append((x0, y0 + a, x1, y0 + b) if vertical else (x0 + a, y0, x0 + b, y1))
    return out


def design_size(tile, zoom, max_pixels=None):
    """Co sau phong (mot lan noi suy, lam tron boi FACTOR de bo xu ly khong thu them). max_pixels: neu o x zoom vuot gioi han
    thi HA zoom cua o nay (ghi lai) — khong de bo xu ly thu ngam (EXP-041: dai cap rong ~525 px x 2,5 = 1,26 MP > 1,02 MP)."""
    w, h = tile[2] - tile[0], tile[3] - tile[1]
    z = zoom
    for _ in range(50):
        d = (max(FACTOR, round(w * z / FACTOR) * FACTOR), max(FACTOR, round(h * z / FACTOR) * FACTOR))
        if not max_pixels or d[0] * d[1] <= max_pixels:
            return d
        z *= 0.98
    raise PrepError(f"o {w}x{h} khong vua max_pixels {max_pixels}")


def check_k5(design_wh, resized_wh, tol=K5_TOL):
    """Cong K5: co model thuc nhan phai bang co thiet ke (lech <= tol theo moi chieu)."""
    dw, dh = design_wh
    rw, rh = resized_wh
    dev = max(abs(rw - dw) / dw, abs(rh - dh) / dh)
    if dev > tol:
        raise PrepError(f"K5: co thuc nhan {rw}x{rh} lech thiet ke {dw}x{dh} {dev:.1%} > {tol:.0%} (max_pixels / zoom?)")
    return round(dev, 4)


def plan(image_wh, prep: dict, *, mask_xyxy=None, mask_flags="", allow_degraded=False):
    """Ke hoach chuan bi 1 anh -> {degraded, tiles: [{tile, design_wh, expected_wh, px_per_token}], prep_hash}.
    K5 kiem truoc bang smart_resize (khong can model); kiem lai khi chay bang resized_wh that (check_k5)."""
    W, H = image_wh
    ph = prep_hash(prep)
    degraded = False
    if prep["crop"] == "cable_mask":
        strip = strip_from_mask_bbox(mask_xyxy, W, H, prep["pad_px"], mask_flags)
        if strip is None:
            if not allow_degraded:
                raise PrepError(f"mask cap hong / thieu (co {mask_flags or 'khong co mask'}) — chan anh nay")
            strip, degraded = (0, 0, W, H), True
    else:
        strip = (0, 0, W, H)
    tiles = plan_tiles(strip, prep["tiles"], prep["tile_overlap"]) if not degraded else [strip]
    zoom = prep["zoom"] if not degraded else 1.0
    out = []
    for t in tiles:
        d = design_size(t, zoom, prep["max_pixels"]) if not degraded else (t[2] - t[0], t[3] - t[1])
        exp = smart_resize(*d, prep["max_pixels"])
        if not degraded:
            check_k5(d, exp)
        sx = exp[0] / (t[2] - t[0])
        out.append({"tile": list(t), "design_wh": list(d), "expected_wh": list(exp), "zoom_design": zoom,
                    "zoom_used": round(d[0] / (t[2] - t[0]), 3), "scale": round(sx, 4), "px_per_token": round(FACTOR / sx, 1)})
    return {"image_wh": [W, H], "strip": list(strip), "degraded": degraded, "prep_hash": ph, "tiles": out}


def tile_to_image(box_rel1000, tile):
    """Box [x1, y1, x2, y2] thang 0-1000 tren o -> xywh anh goc."""
    x0, y0, x1, y1 = tile
    tw, th = x1 - x0, y1 - y0
    a, b, c, d = box_rel1000
    return [x0 + a * tw / 1000, y0 + b * th / 1000, (c - a) * tw / 1000, (d - b) * th / 1000]


def image_to_tile(box_xywh, tile):
    """Box xywh anh goc -> xyxy toa do o (cho SAM 3 chay tren anh o cat)."""
    x, y, w, h = box_xywh
    return [x - tile[0], y - tile[1], x + w - tile[0], y + h - tile[1]]


__all__ = ["FACTOR", "K5_TOL", "PREP_KEYS", "PrepError", "prep_hash", "smart_resize", "strip_from_mask_bbox", "plan_tiles",
           "design_size", "check_k5", "plan", "tile_to_image", "image_to_tile"]
