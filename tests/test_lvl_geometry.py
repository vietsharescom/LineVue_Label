"""LVL-FID-004 v1.0 §4 — T2 OBB, T3 RLE + AABB, T7 so kiem mask, T9 phan hinh hoc (diem). Khong can GPU."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl import geometry as g  # noqa: E402
from lvl import masks  # noqa: E402


def rect_mask(cx, cy, w, h, theta, H=400, W=400):
    """Hinh chu nhat xoay dung san: pixel co tam nam trong hinh (theta theo chieu kim dong ho, y xuong)."""
    t = math.radians(theta)
    ys, xs = np.mgrid[0:H, 0:W]
    px, py = xs + 0.5 - cx, ys + 0.5 - cy
    a = px * math.cos(t) + py * math.sin(t)
    b = -px * math.sin(t) + py * math.cos(t)
    return ((np.abs(a) <= w / 2) & (np.abs(b) <= h / 2)).astype(np.uint8)


def adiff(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


# ----------------------------------------------------------------------------- T2
@pytest.mark.parametrize("theta", [0, 1, 30, 90, 135, 179])
def test_t2_obb_rotated_rectangle(theta):
    o = g.mask_obb(rect_mask(200.3, 180.7, 120, 30, theta))
    assert adiff(o["theta"], theta) <= 1
    assert 0 <= o["theta"] < 180
    assert o["w"] >= o["h"]
    assert abs(o["w"] - 120) <= 1 and abs(o["h"] - 30) <= 1
    assert abs(o["cx"] - 200.3) <= 1 and abs(o["cy"] - 180.7) <= 1
    assert o["n_parts"] == 1 and not o["obb_multi_part"] and not o["angle_unstable"]
    # 4 dinh dung lai dung: canh dai theo theta, dien tich ~ w x h
    p = np.array(o["points"])
    assert math.isclose(masks.poly_area(p), o["w"] * o["h"], rel_tol=1e-3)
    assert np.allclose(p.mean(axis=0), [o["cx"], o["cy"]], atol=1e-3)


def test_t2_thin_and_corner_and_square():
    thin = rect_mask(100, 100, 150, 2, 30, 300, 300)
    o = g.mask_obb(thin)
    assert adiff(o["theta"], 30) <= 1 and o["w"] >= o["h"]
    corner = np.zeros((50, 50), np.uint8)
    corner[0:10, 0:30] = 1                                            # cham goc anh
    o = g.mask_obb(corner)
    assert (o["w"], o["h"]) == pytest.approx((30, 10), abs=1e-3) and adiff(o["theta"], 0) <= 1
    sq = np.zeros((50, 50), np.uint8)
    sq[10:30, 10:30] = 1
    o = g.mask_obb(sq)
    assert o["angle_unstable"] and "aspect" in o["angle_unstable_reason"]


@pytest.mark.parametrize("k", [2, 3, 4])
def test_t2_multi_part_obb_covers_all(k):
    m = np.zeros((100, 200), np.uint8)
    for i in range(k):
        m[40:50, 10 + 45 * i:30 + 45 * i] = 1
    o = g.mask_obb(m)
    assert o["n_parts"] == k and o["obb_multi_part"]
    ys, xs = np.nonzero(m)
    assert o["w"] >= xs.max() - xs.min() + 1 - 1e-3                  # bao het moi manh


def test_t2_mask_with_hole_and_degenerate():
    m = np.zeros((60, 80), np.uint8)
    m[10:40, 10:70] = 1
    m[20:30, 30:50] = 0                                                # lo
    o = g.mask_obb(m)
    assert (o["w"], o["h"]) == pytest.approx((60, 30), abs=1e-3) and o["n_parts"] == 1
    one = np.zeros((10, 10), np.uint8)
    one[3, 4] = 1
    o = g.mask_obb(one)
    assert o["w"] == pytest.approx(1, abs=0.01) and o["h"] == pytest.approx(1, abs=0.01) and o["angle_unstable"]
    row = np.zeros((10, 10), np.uint8)
    row[3, 2:9] = 1
    o = g.mask_obb(row)
    assert (o["w"], o["h"]) == pytest.approx((7, 1), abs=1e-3) and o["angle_unstable"]
    assert "degenerate" in o["angle_unstable_reason"]


def test_t2_empty_mask_none():
    assert g.mask_obb(np.zeros((5, 5), np.uint8)) is None


def test_masks_delegates_to_geometry():
    m = rect_mask(50, 50, 40, 10, 30, 100, 100)
    assert masks.obb_info(m) == g.mask_obb(m)
    assert masks.GEOMETRY_VERSION == g.GEOMETRY_VERSION


# ----------------------------------------------------------------------------- T3
def _cases():
    H, W = 60, 80
    out = {}
    m = np.zeros((H, W), np.uint8); m[10:30, 20:50] = 1; out["thuong"] = m
    m = np.zeros((H, W), np.uint8); m[5, 7] = 1; out["1pixel"] = m
    m = np.zeros((H, W), np.uint8); m[5, 3:70] = 1; out["1hang"] = m
    m = np.zeros((H, W), np.uint8); m[2:50, 9] = 1; out["1cot"] = m
    m = np.zeros((H, W), np.uint8); m[10:40, 10:70] = 1; m[20:30, 30:50] = 0; out["lo"] = m
    m = np.zeros((H, W), np.uint8); m[0:5, 0:5] = 1; m[50:60, 70:80] = 1; out["nhieu_manh_cham_bien"] = m
    big = np.zeros((1080, 1920), np.uint8); big[100:900, 300:1700] = 1; big[400:500, 800:900] = 0; out["1920x1080"] = big
    return out


@pytest.mark.parametrize("name", list(_cases()))
def test_t3_rle_roundtrip_and_aabb(name):
    m = _cases()[name]
    back = g.decode_rle(g.encode_rle(m))
    assert back.shape == m.shape and np.array_equal(back, m)
    x, y, w, h = g.mask_aabb(m)
    ys, xs = np.nonzero(m)
    assert (x, y, w, h) == (xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
    assert w > 0 and h > 0


def test_t3_empty_mask_no_aabb_no_obb():
    m = np.zeros((10, 10), np.uint8)
    assert g.mask_aabb(m) is None and g.mask_obb(m) is None


# ----------------------------------------------------------------------------- T7
def test_t7_mask_checks():
    H, W = 100, 100
    box = [20, 20, 40, 20]                                              # x, y, w, h
    full = np.zeros((H, W), bool); full[20:40, 20:60] = True
    c = g.box_checks(full, box)
    assert c["fill_ratio"] == 1 and c["outside_ratio"] == 0
    assert set(c["touches_edge"]) == {"top", "bottom", "left", "right"}
    half = np.zeros((H, W), bool); half[20:40, 25:45] = True
    c = g.box_checks(half, box)
    assert c["fill_ratio"] == 0.5 and c["touches_edge"] == ["top", "bottom"]
    spill = np.zeros((H, W), bool); spill[20:40, 30:60] = True; spill[20:40, 60:70] = True   # 25 % ngoai box
    assert g.box_checks(spill, box)["outside_ratio"] == 0.25
    lr = np.zeros((H, W), bool); lr[28:32, 20:60] = True
    assert g.box_checks(lr, box)["touches_edge"] == ["left", "right"]
    two = np.zeros((H, W), bool); two[22:26, 22:26] = True; two[30:35, 40:50] = True
    c = g.box_checks(two, box)
    assert c["n_parts"] == 2 and g.mask_obb(two)["obb_multi_part"]


# ----------------------------------------------------------------------------- T9 (hinh hoc)
def test_t9_point_checks_and_reference_point_u_shape():
    m = np.zeros((60, 60), np.uint8)
    m[10:50, 10:15] = 1; m[10:50, 45:50] = 1; m[45:50, 10:50] = 1       # chu U: tam khoi roi ra ngoai mask
    ys, xs = np.nonzero(m)
    cx, cy = int(xs.mean()), int(ys.mean())
    assert m[cy, cx] == 0
    px, py = g.reference_point(m)
    assert m[int(py), int(px)] == 1
    assert g.reference_point(m) == [px, py]                             # tat dinh
    c = g.point_checks(m, (px, py))
    assert c["point_in_mask"] is True and c["mask_area_px"] == int(m.sum())
    assert c["fill_ratio"] is None and c["outside_ratio"] is None and c["touches_edge"] is None
    assert g.point_checks(m, (30, 20))["point_in_mask"] is False


def test_prompt_type_and_normalization():
    assert g.prompt_type([1, 2, 3, 4]) == "box" and g.prompt_type([5, 6, 0, 0]) == "point"
    assert g.prompt_type([1, 2, 0, 4]) == "bad" and g.prompt_type([1, 2, -3, 4]) == "bad"
    assert g.normalize_box([10, 10, 20, 5], 100, 50) == ([10, 10, 30, 15], None)
    assert g.normalize_box([-5, 40, 20, 20], 100, 50) == ([0.0, 40.0, 15.0, 50.0], None)   # cat theo anh, luat co dinh
    for bad in ([0, 0, 0, 5], [200, 10, 5, 5], [-30, -30, 10, 10], [float("nan"), 0, 5, 5], [0, 0, float("inf"), 5]):
        assert g.normalize_box(bad, 100, 50) == (None, "bad_box")
    assert g.normalize_point([5, 6, 0, 0], 100, 50) == ([5.0, 6.0], None)
    for bad in ([100, 6, 0, 0], [-1, 6, 0, 0], [float("nan"), 1, 0, 0]):
        assert g.normalize_point(bad, 100, 50) == (None, "bad_point")
