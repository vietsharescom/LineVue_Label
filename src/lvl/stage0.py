"""Stage 0 LineVue — ham thuan (khong GPU) theo LVL-FID-012 v1.0: hop dong toa do §3.3a, trang thai / diem anh §3.3–§3.4,
gom vung §3.6, chi so vi tri §3.4, canh bao mask §3.7, anh baseline P0a §3.5, bootstrap ghep cap theo nhom.
Toa do: pixel anh goc, lien tuc theo goc pixel (tam pixel i = i + 0,5); box [x, y, w, h] (geometry). Nhom = `physical_unit_id`.
@req SRS-CS-005 SRS-CS-007 SRS-P1-002 D-09"""
import random
from collections import defaultdict

import cv2
import numpy as np

from . import geometry

STATUS = ("scored", "cable_not_found", "cable_mask_invalid", "scoring_failed")


# ----------------------------------------------------------------------------- §3.3a hop dong toa do
class Frame:
    """Bien doi anh goc -> anh vao model: crop [x, y, w, h] goc -> (tuy chon) np.rot90(k=1) -> (tuy chon) o [x, y, w, h]
    trong khung da xoay -> phong `scale`. Luu tuong minh, co ham nguoc (FID-012 §3.3a)."""

    def __init__(self, orig_wh, crop_xywh=None, rot90=False, tile_xywh=None, scale=1.0):
        W, H = orig_wh
        self.orig_wh = (int(W), int(H))
        self.crop = [float(v) for v in (crop_xywh or [0, 0, W, H])]
        self.rot90 = bool(rot90)
        cw, ch = self.crop[2], self.crop[3]
        self.rot_wh = (ch, cw) if self.rot90 else (cw, ch)
        self.tile = [float(v) for v in (tile_xywh or [0, 0, *self.rot_wh])]
        self.scale = float(scale)

    @property
    def size(self):
        """Co anh dua vao model (w, h)."""
        return (self.tile[2] * self.scale, self.tile[3] * self.scale)

    def to_orig(self, x, y):
        x, y = x / self.scale + self.tile[0], y / self.scale + self.tile[1]
        if self.rot90:                                    # np.rot90(k=1): A_rot[i, j] = A[j, W - 1 - i] -> lien tuc: x = W - y', y = x'
            x, y = self.crop[2] - y, x
        return x + self.crop[0], y + self.crop[1]

    def from_orig(self, x, y):
        x, y = x - self.crop[0], y - self.crop[1]
        if self.rot90:
            x, y = y, self.crop[2] - x
        return (x - self.tile[0]) * self.scale, (y - self.tile[1]) * self.scale

    def rect_to_orig(self, x1, y1, x2, y2):
        """Hinh chu nhat truc (khung model) -> hinh chu nhat truc goc [x1, y1, x2, y2] (rot90 giu hinh chu nhat)."""
        a, b = self.to_orig(x1, y1), self.to_orig(x2, y2)
        return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def tile_boxes(w, h, side, overlap=0.25):
    """O vuong canh `side` phu khung (w, h), chong `overlap`; o cuoi ap vao bien. -> [[x, y, s, s]]."""
    side = min(side, w, h)
    step = max(1.0, side * (1 - overlap))

    def starts(n):
        if n <= side:
            return [0.0]
        v = list(np.arange(0, n - side, step)) + [n - side]
        return sorted(set(round(float(x), 3) for x in v))
    return [[x, y, side, side] for y in starts(h) for x in starts(w)]


# ----------------------------------------------------------------------------- luoi token
def token_rect(r, c, grid, frame_wh):
    gh, gw = grid
    w, h = frame_wh
    return c * w / gw, r * h / gh, (c + 1) * w / gw, (r + 1) * h / gh


def mask_on_grid(mask, grid):
    """Mask pixel (khung model) -> mask o token: o thuoc mask neu >= 50 % dien tich (giong EXP-024)."""
    gh, gw = grid
    m = cv2.resize(np.asarray(mask, np.float32), (gw, gh), interpolation=cv2.INTER_AREA)
    return m >= 0.5


# ----------------------------------------------------------------------------- §3.3 / §3.4 diem anh
def image_score(token_map, cable_tokens, frac=0.01, min_k=3):
    """-> (score, status). Trung binh `frac` token cao nhat TRONG mask cap (lam tron len, toi thieu `min_k`).
    < min_k token trong mask -> (nan, 'cable_mask_invalid') — khong gan 0 (0 = 'binh thuong')."""
    v = np.asarray(token_map, np.float64)[np.asarray(cable_tokens, bool)]
    if v.size < min_k:
        return float("nan"), "cable_mask_invalid"
    k = max(min_k, int(np.ceil(v.size * frac)))
    return float(np.sort(v)[-k:].mean()), "scored"


# ----------------------------------------------------------------------------- §3.6 gom vung
def smooth_inner(token_map, cable_tokens, sigma=1.0):
    """Buoc 1–2: lam muot Gauss sigma (o token); giu token trong mask cap da xoi mon 1 token, ngoai = -inf."""
    from scipy.ndimage import gaussian_filter
    hs = gaussian_filter(np.asarray(token_map, np.float32), sigma)
    inner = cv2.erode(np.asarray(cable_tokens, np.uint8), np.ones((3, 3), np.uint8)) > 0
    return np.where(inner, hs, -np.inf), inner


def region_threshold(maps_and_masks, q=99.0, sigma=1.0):
    """Buoc 3: phan vi q cua token da lam muot (trong mask xoi mon) tren anh good de rieng -> mot nguong / bien the."""
    vals = [smooth_inner(m, c, sigma)[0] for m, c in maps_and_masks]
    v = np.concatenate([x[np.isfinite(x)] for x in vals]) if vals else np.array([])
    if not v.size:
        raise ValueError("khong co token nao de tinh nguong")
    return float(np.percentile(v, q))


def regions(token_map, cable_tokens, thr, frame, sigma=1.0, top_k=3, min_tokens=1):
    """Buoc 4–6 (FID-012 §3.6) -> list vung (<= top_k, xep tong diem giam; hoa: dinh cao hon, roi (y, x) nho hon):
    point = tam token dinh chieu ve goc; region_obb = geometry.mask_obb cua vung chieu ve goc."""
    hs, _ = smooth_inner(token_map, cable_tokens, sigma)
    grid = hs.shape
    n, lab = cv2.connectedComponents((hs > thr).astype(np.uint8), connectivity=8)
    W, H = frame.orig_wh
    out = []
    for k in range(1, n):
        cells = lab == k
        if cells.sum() < min_tokens:
            continue
        pk = np.where(cells, hs, -np.inf)
        r, c = np.unravel_index(np.argmax(pk), grid)
        x1, y1, x2, y2 = token_rect(r, c, grid, frame.size)
        px, py = frame.to_orig((x1 + x2) / 2, (y1 + y2) / 2)
        big = np.zeros((H, W), np.uint8)
        for rr, cc in zip(*np.nonzero(cells)):
            a = frame.rect_to_orig(*token_rect(rr, cc, grid, frame.size))
            big[max(0, int(np.floor(a[1]))):min(H, int(np.ceil(a[3]))), max(0, int(np.floor(a[0]))):min(W, int(np.ceil(a[2])))] = 1
        o = geometry.mask_obb(big > 0)
        out.append({"proposal_point": [round(px, 2), round(py, 2)], "score_sum": float(hs[cells].sum()), "score_peak": float(hs[r, c]),
                    "n_tokens": int(cells.sum()), "peak_rc": [int(r), int(c)],
                    "region_obb": None if o is None else [[round(a, 2), round(b, 2)] for a, b in o["points"]]})
    out.sort(key=lambda g: (-g["score_sum"], -g["score_peak"], g["peak_rc"][0], g["peak_rc"][1]))
    return out[:top_k]


# ----------------------------------------------------------------------------- §3.4 chi so vi tri
def point_in_annotations(pt, anns):
    """anns: [{"type": "polygon", "points": [[x, y], ...]} | {"type": "box", "xywh": [...]}] pixel goc; hop moi vung, bien tinh la trung."""
    x, y = pt
    for a in anns:
        if a["type"] == "box":
            bx, by, bw, bh = a["xywh"]
            if bx <= x <= bx + bw and by <= y <= by + bh:
                return True
        else:
            if cv2.pointPolygonTest(np.asarray(a["points"], np.float32), (float(x), float(y)), False) >= 0:
                return True
    return False


def pointing(items, k=1):
    """items: [{"group", "not_visible": bool, "anns": [...], "points": [[x, y], ...] (da xep, top-k dau)}].
    -> hit theo anh, theo nhom (hit anh -> trung binh trong nhom -> trung binh cac nhom), so anh not_visible (loai khoi mau so)."""
    by_g = defaultdict(list)
    n_nv = 0
    for it in items:
        if it.get("not_visible"):
            n_nv += 1
            continue
        hit = any(point_in_annotations(p, it["anns"]) for p in it["points"][:k])
        by_g[it["group"]].append(float(hit))
    per_img = [h for v in by_g.values() for h in v]
    grp = {g: float(np.mean(v)) for g, v in by_g.items()}
    return {"k": k, "n_images": len(per_img), "n_groups": len(grp), "n_not_visible": n_nv,
            "hit_image": float(np.mean(per_img)) if per_img else None,
            "hit_group": float(np.mean(list(grp.values()))) if grp else None, "per_group": grp}


def fp_good(records):
    """records: [{"label", "status", "n_regions"}] -> FP vi tri tren good (don vi anh); status != scored giu trong mau so, bao rieng."""
    g = [r for r in records if r["label"] == "good"]
    flagged = [r for r in g if r["status"] == "scored" and r["n_regions"] > 0]
    return {"n_good": len(g), "n_fp": len(flagged), "fp_rate": len(flagged) / len(g) if g else None,
            "n_not_scored": sum(r["status"] != "scored" for r in g)}


# ----------------------------------------------------------------------------- §3.7 canh bao mask
def mask_warnings(mask, cable_mask, too_large=0.5, outside=0.10, max_parts=1):
    """-> (warnings, raw). too_large: dien tich mask / dien tich cap trong khung bao mask cap; disconnected: > max_parts manh (lien thong 8);
    outside_cable: ti le mask ngoai mask cap. Luat canh bao, KHONG phai do tin; raw luon log."""
    m = np.asarray(mask, bool)
    c = np.asarray(cable_mask, bool)
    area = int(m.sum())
    raw = {"mask_area_px": area, "cable_area_px": int(c.sum()), "frac_of_cable": area / c.sum() if c.sum() else None,
           "n_parts": geometry.n_parts(m) if area else 0, "frac_outside_cable": float((m & ~c).sum() / area) if area else None}
    w = []
    if raw["frac_of_cable"] is not None and raw["frac_of_cable"] > too_large:
        w.append("too_large")
    if raw["n_parts"] > max_parts:
        w.append("disconnected")
    if raw["frac_outside_cable"] is not None and raw["frac_outside_cable"] > outside:
        w.append("outside_cable")
    return w, raw


def cover_and_bloat(mask, anns_mask, cable_mask):
    """Phu = |mask ∩ vung khoanh| / |vung khoanh| · phinh = |mask| / |vung khoanh| va |mask| / |cap| (bao cung nhau)."""
    m, a, c = (np.asarray(x, bool) for x in (mask, anns_mask, cable_mask))
    na = a.sum()
    return {"cover": float((m & a).sum() / na) if na else None, "bloat_vs_ann": float(m.sum() / na) if na else None,
            "bloat_vs_cable": float(m.sum() / c.sum()) if c.sum() else None}


# ----------------------------------------------------------------------------- o cap (FID-012 P1 B1 / C1, FID-013 §3)
def cable_strip(img, crop_xyxy, rot90):
    """Anh da to xam ngoai mask (bgfill) -> dai cap: crop [x1, y1, x2, y2] goc, xoay np.rot90(k=1) neu rot90.
    -> (dai, Frame khung dai) — Frame.to_orig chieu toa do dai ve goc."""
    x1, y1, x2, y2 = (int(round(v)) for v in crop_xyxy)
    H, W = np.asarray(img).shape[:2]
    strip = np.asarray(img)[y1:y2, x1:x2]
    if rot90:
        strip = np.rot90(strip, 1)
    return np.ascontiguousarray(strip), Frame((W, H), [x1, y1, x2 - x1, y2 - y1], rot90)


def tiles_to_pixel_map(tile_maps, tiles, strip_frame):
    """Ban do diem tung o (luoi bat ky) -> ban do pixel khung goc: phong bilinear len co o, gop o chong bang max,
    xoay nguoc + dat vao vi tri crop. Pixel khong o nao phu = nan. (FID-012 §3.4 'gop o bang max', FID-013 §3a)"""
    rw, rh = (int(round(v)) for v in strip_frame.rot_wh)
    canvas = np.full((rh, rw), -np.inf, np.float32)
    for m, (tx, ty, tw, th) in zip(tile_maps, tiles):                 # o vuong (C1) hoac ca dai (B1: [0, 0, w, h])
        tx, ty, tw, th = (int(round(v)) for v in (tx, ty, tw, th))
        up = cv2.resize(np.asarray(m, np.float32), (tw, th), interpolation=cv2.INTER_LINEAR)
        sub = canvas[ty:ty + th, tx:tx + tw]
        np.maximum(sub, up[:sub.shape[0], :sub.shape[1]], out=sub)
    if strip_frame.rot90:
        canvas = np.rot90(canvas, -1)
    W, H = strip_frame.orig_wh
    out = np.full((H, W), np.nan, np.float32)
    x1, y1, cw, ch = (int(round(v)) for v in strip_frame.crop)
    c = np.where(np.isfinite(canvas), canvas, np.nan)
    out[y1:y1 + ch, x1:x1 + cw] = c[:ch, :cw]
    return out


def pixel_to_grid(pixel_map, grid):
    """Ban do pixel (nan = khong phu) -> luoi token (gh, gw): trung binh pixel duoc phu trong moi o; o khong phu = 0."""
    gh, gw = grid
    v = np.nan_to_num(np.asarray(pixel_map, np.float32), nan=0.0)
    c = np.isfinite(np.asarray(pixel_map, np.float32)).astype(np.float32)
    sv = cv2.resize(v, (gw, gh), interpolation=cv2.INTER_AREA)
    sc = cv2.resize(c, (gw, gh), interpolation=cv2.INTER_AREA)
    return np.where(sc > 0, sv / np.maximum(sc, 1e-9), 0.0).astype(np.float32)


# ----------------------------------------------------------------------------- §3.5 anh baseline P0a
def background_only(img, cable_mask_dilated, gray=128):
    """Giu nen, to xam cap (mask noi)."""
    out = np.array(img, copy=True)
    out[np.asarray(cable_mask_dilated, bool)] = gray
    return out


def mask_only(cable_mask, cable_gray=160, bg_gray=128):
    """Giu toa do / hinh / kich thuoc / huong mask cap, xoa moi chi tiet anh: cap xam deu tren nen xam."""
    m = np.asarray(cable_mask, bool)
    out = np.full(m.shape + (3,), bg_gray, np.uint8)
    out[m] = cable_gray
    return out


def run_rate_scores(fit_rows, eval_rows, positive="anomaly"):
    """Baseline 'chi luot': diem = ti le `positive` cua luot trong fit. Luot khong co o fit -> nan (bao rieng)."""
    cnt = defaultdict(lambda: [0, 0])
    for r in fit_rows:
        cnt[r["run"]][0] += r["label"] == positive
        cnt[r["run"]][1] += 1
    return [cnt[r["run"]][0] / cnt[r["run"]][1] if cnt[r["run"]][1] else float("nan") for r in eval_rows]


def single_label_runs(rows):
    """-> {run: nhan} cho luot chi co mot nhan trong `rows`."""
    labs = defaultdict(set)
    for r in rows:
        labs[r["run"]].add(r["label"])
    return {k: next(iter(v)) for k, v in labs.items() if len(v) == 1}


# ----------------------------------------------------------------------------- thong ke ghep cap theo nhom
def auroc(y, s):
    from sklearn.metrics import roc_auc_score
    y = np.asarray(y, bool)
    s = np.asarray(s, float)
    ok = np.isfinite(s)
    return float(roc_auc_score(y[ok], s[ok])) if len(set(y[ok])) == 2 else None


def paired_delta_ci(y, s1, s2, groups, n=1000, seed=0, metric=auroc):
    """KTC 95 % cua metric(s1) − metric(s2), bootstrap lay lai NHOM (giu moi anh cua nhom), cung mau cho hai diem."""
    by = defaultdict(list)
    for i, g in enumerate(groups):
        by[g].append(i)
    keys = sorted(by)
    rng = random.Random(seed)
    y, s1, s2 = np.asarray(y), np.asarray(s1, float), np.asarray(s2, float)
    d = []
    for _ in range(n):
        idx = [i for k in (rng.choice(keys) for _ in keys) for i in by[k]]
        a, b = metric(y[idx], s1[idx]), metric(y[idx], s2[idx])
        if a is not None and b is not None:
            d.append(a - b)
    d.sort()
    a0, b0 = metric(y, s1), metric(y, s2)
    return {"delta": None if a0 is None or b0 is None else a0 - b0, "n_boot": len(d),
            "ci95": [d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]] if d else None}


def auroc_within_runs(y, s, runs, groups, s2=None, n=1000, seed=0):
    """QĐ 39 — AUROC TRONG LUOT: trung binh AUROC cac luot co du 2 nhan, trong so = so nhom cua luot; luot 1 nhan -> 'undefined'.
    KTC 95 % bootstrap lay lai NHOM trong tung luot. s2 -> them Δ = (s) − (s2) ghep cap, cung mau."""
    y, s = np.asarray(y, bool), np.asarray(s, float)
    s2 = None if s2 is None else np.asarray(s2, float)
    idx_run = defaultdict(lambda: defaultdict(list))
    for i, (r, g) in enumerate(zip(runs, groups)):
        idx_run[r][g].append(i)

    def value(sel, sc):
        num = den = 0.0
        for r, gs in sel.items():
            ii = [i for v in gs for i in v]
            a = auroc(y[ii], sc[ii])
            if a is not None:
                num += a * len(gs); den += len(gs)
        return num / den if den else None
    full = {r: list(g.values()) for r, g in idx_run.items()}
    per_run = {r: (auroc(y[[i for v in g for i in v]], s[[i for v in g for i in v]]) or "undefined") for r, g in full.items()}
    rng = random.Random(seed)
    bv, bd = [], []
    for _ in range(n):
        smp = {r: [g[rng.randrange(len(g))] for _ in g] for r, g in full.items()}
        a = value(smp, s)
        if a is not None:
            bv.append(a)
            if s2 is not None:
                b = value(smp, s2)
                if b is not None:
                    bd.append(a - b)
    ci = lambda v: [sorted(v)[int(0.025 * len(v))], sorted(v)[int(0.975 * len(v)) - 1]] if v else None   # noqa: E731
    out = {"auroc_within": value(full, s), "ci95": ci(bv), "per_run": per_run,
           "n_runs_both": sum(1 for v in per_run.values() if v != "undefined")}
    if s2 is not None:
        a2 = value(full, s2)
        out.update({"auroc_within_s2": a2, "delta": None if out["auroc_within"] is None or a2 is None else out["auroc_within"] - a2,
                    "delta_ci95": ci(bd)})
    return out


def spearman(a, b):
    from scipy.stats import spearmanr
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    return float(spearmanr(a[ok], b[ok]).statistic) if ok.sum() > 2 else None
