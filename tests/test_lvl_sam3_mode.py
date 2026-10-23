"""@verifies SRS-CS-007 — FID-017 v1.2 T5 tang 1 (hinh hoc, khong GPU): che do cat SAM 3 M0–M4 (src/lvl/sam3_mode.py).
Tang 2 (qua processor SAM 3 that, IoU >= 0,9) chay bang buoc GPU cua EXP F5, khong o day."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np
import pytest
from PIL import Image

from lvl import sam3_mode as sm

W, H = 1920, 1080


def _warp_to_input(p, mask):
    """Gia lap SAM 3 tra mask HOAN HAO tren anh dau vao: lay mau mask goc tai tam pixel dau vao qua A⁻¹."""
    kx, ky = sm._kxy(p)
    x0, y0 = p["crop"][:2]
    X = np.arange(p["out"])
    us = np.floor((X + 0.5 - p["pad"][0]) / kx + x0).astype(int)
    vs = np.floor((X + 0.5 - p["pad"][1]) / ky + y0).astype(int)
    okx = (us >= p["crop"][0]) & (us < p["crop"][2])
    oky = (vs >= p["crop"][1]) & (vs < p["crop"][3])
    out = mask[np.ix_(np.clip(vs, 0, H - 1), np.clip(us, 0, W - 1))]
    return out & oky[:, None] & okx[None, :]


def _boundary_band(m, r=1):
    """Pixel cach bien mask <= r px (ca trong lan ngoai)."""
    m = np.asarray(m, bool)
    pad = np.pad(m, r)
    dil, ero = np.zeros_like(m), np.ones_like(m)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            sl = pad[r + dy:r + dy + m.shape[0], r + dx:r + dx + m.shape[1]]
            dil |= sl
            ero &= sl
    return dil & ~ero


def _rect(x1, y1, x2, y2):
    m = np.zeros((H, W), bool)
    m[int(y1):int(y2), int(x1):int(x2)] = True
    return m


def _diag(x1, y1, x2, y2, width=2):
    m = np.zeros((H, W), bool)
    n = int(max(x2 - x1, y2 - y1)) * 2
    for t in np.linspace(0, 1, n):
        x, y = int(x1 + t * (x2 - x1)), int(y1 + t * (y2 - y1))
        m[y:y + width, x:x + width] = True
    return m


CASES = {   # ten: (box xyxy, mo ta)
    "giua": [900, 500, 942, 530],
    "cham_mep_phai_duoi": [1890, 1060, 1915, 1078],
    "cham_mep_trai_tren": [2, 3, 30, 40],
    "s_bi_chan_canh_anh": [700, 100, 1000, 900],          # 6 × 800 > 1080 -> s = 1080
    "lam_tron": [811, 411, 853.7, 449.2],                  # s = 257 -> k = 3,922...
    "doc_dai_manh": [950, 120, 962, 980],
}


@pytest.mark.parametrize("mode", ["M1", "M2", "M3", "M4"])
@pytest.mark.parametrize("case", list(CASES))
def test_box_corners_roundtrip_and_inside_input(mode, case):
    b = CASES[case]
    p = sm.plan(mode, b, W, H)
    corners = [[b[0], b[1]], [b[2], b[1]], [b[0], b[3]], [b[2], b[3]]]
    back = sm.inv_points(p, sm.fwd_points(p, corners))
    assert np.abs(np.array(back) - np.array(corners)).max() <= 1.0
    fb = sm.fwd_box(p, b)
    if p["kind"] == "square":                                # box luon nam tron trong o vuong -> trong anh dau vao
        assert -1e-6 <= fb[0] < fb[2] <= p["out"] + 1e-6 and -1e-6 <= fb[1] < fb[3] <= p["out"] + 1e-6


@pytest.mark.parametrize("mode", ["M1", "M2", "M3", "M4"])
@pytest.mark.parametrize("case", list(CASES))
@pytest.mark.parametrize("shape", ["rect", "diag"])
def test_mask_roundtrip_error_only_on_boundary(mode, case, shape):
    b = CASES[case]
    p = sm.plan(mode, b, W, H)
    g = _rect(*b) if shape == "rect" else _diag(*b)
    back = sm.inv_mask(p, _warp_to_input(p, g), W, H)
    x0, y0, x1, y1 = p["crop"]
    inside = np.zeros((H, W), bool)
    inside[y0:y1, x0:x1] = True
    diff = (back ^ g) & inside
    if p["kx"] <= 1.0 or p["ky"] <= 1.0:                     # thu nho (s bi chan / M1 crop lon): sai so <= 1 px anh dau vao
        r = int(np.ceil(1.0 / min(p["kx"], p["ky"])))
    else:
        r = 1
    assert not (diff & ~_boundary_band(g, r)).any(), f"lech ngoai bien {r} px"
    assert not (back & ~inside).any()


def test_square_plan_edge_cases():
    p = sm.plan("M2", CASES["giua"], W, H)
    assert p["s"] == 256 and p["crop"][2] - p["crop"][0] == 256 and p["pad"] == [0, 0, 0, 0] and not p["shifted"]
    p = sm.plan("M2", CASES["cham_mep_phai_duoi"], W, H)
    assert p["shifted"] and p["crop"][2] == W and p["crop"][3] == H and p["s"] == 256
    p = sm.plan("M2", CASES["s_bi_chan_canh_anh"], W, H)
    assert p["clamped"] and p["s"] == H and p["s_want"] == 4800
    p = sm.plan("M3", CASES["lam_tron"], W, H)
    assert p["s"] == 256 and p["scaled_wh"] == [1008, 1008] and p["round_px"] == [0.0, 0.0]
    p = sm.plan("M2", [800, 400, 860, 450], W, H)          # 6 × 60 = 360 -> k = 2,8
    assert p["s"] == 360 and abs(p["kx"] - 2.8) < 1e-9


def test_m1_rect_margin_and_clip():
    p = sm.plan("M1", [900, 500, 940, 520], W, H)
    assert p["crop"] == [860, 480, 980, 540] and abs(p["kx"] - 1008 / 120) < 1e-9 and abs(p["ky"] - 1008 / 60) < 1e-9
    p = sm.plan("M1", [5, 5, 45, 25], W, H)
    assert p["crop"][:2] == [0, 0] and p["clamped"]


def test_m0_identity_and_errors():
    p = sm.plan("M0", [10, 10, 50, 50], W, H)
    m = _rect(10, 10, 50, 50)
    assert (sm.inv_mask(p, m, W, H) == m).all() and sm.fwd_box(p, [10, 10, 50, 50]) == [10, 10, 50, 50]
    with pytest.raises(sm.ModeError):
        sm.plan("M9", [0, 0, 1, 1], W, H)
    with pytest.raises(sm.ModeError):
        sm.plan("M2", [5, 5, 5, 9], W, H)
    with pytest.raises(sm.ModeError):
        sm.inv_mask(sm.plan("M2", [10, 10, 50, 50], W, H), np.zeros((10, 10), bool), W, H)


def test_make_input_and_pixels():
    img = Image.new("RGB", (W, H), (200, 10, 10))
    for mode in ("M1", "M2", "M3"):
        assert sm.make_input(sm.plan(mode, CASES["giua"], W, H), img).size == (1008, 1008)
    p = sm.plan("M4", CASES["giua"], W, H)
    a = sm.pixels(p, sm.make_input(p, img), [0.5] * 3, [0.5] * 3, 1 / 255)
    assert a.shape == (1, 3, 1008, 1008) and a.dtype == np.float32
    assert abs(a[0, 0, 0, 0] - (200 / 255 - 0.5) / 0.5) < 1e-5


class _FakeSeg:
    """Segmenter gia: tra mask = hinh chu nhat dung box nhan duoc (tren anh / tensor dau vao)."""
    class proc:
        class image_processor:
            image_mean, image_std, rescale_factor = [0.5] * 3, [0.5] * 3, 1 / 255

    def __init__(self):
        self.seen = []

    def segment(self, image, prompts):
        if isinstance(image, dict):
            h, w = image["pixels"].shape[-2:]
        else:
            w, h = image.size
        x1, y1, x2, y2 = prompts[0]["xyxy"]
        m = np.zeros((h, w), bool)
        m[int(round(y1)):int(round(y2)), int(round(x1)):int(round(x2))] = True
        self.seen.append(type(image).__name__)
        return [{"mask": m, "scores": [0.9], "chosen_index": 0, "note": None}]


@pytest.mark.parametrize("mode", ["M0", "M1", "M2", "M3", "M4"])
def test_segment_box_fake_returns_box_mask_in_original_frame(mode):
    img = Image.new("RGB", (W, H), (90, 90, 90))
    seg = _FakeSeg()
    b = CASES["lam_tron"]
    m, o, meta = sm.segment_box(seg, img, b, mode)
    g = _rect(round(b[0]), round(b[1]), round(b[2]), round(b[3]))
    assert m.shape == (H, W) and (m & g).sum() / (m | g).sum() >= 0.9
    assert meta["sam3_mode"] == mode and "crop" in meta and "box_in" in meta
    assert seg.seen == (["dict"] if mode == "M4" else ["Image"])
