"""Test lvl.stage0 (LVL-FID-012 v1.0 §5) — khong GPU."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lvl import stage0 as s0  # noqa: E402


# ---------------------------------------------------------------- §3.3a toa do
@pytest.mark.parametrize("rot", [False, True])
def test_frame_round_trip(rot):
    f = s0.Frame((1920, 1080), crop_xywh=[800, 0, 360, 1080], rot90=rot, tile_xywh=[100, 20, 300, 300], scale=2.0)
    for x, y in [(850.5, 10.5), (1100.0, 900.0), (950.25, 200.75)]:
        u, v = f.from_orig(x, y)
        assert f.to_orig(u, v) == pytest.approx((x, y), abs=1e-6)


def test_frame_rot90_matches_numpy():
    """Diem pixel tren anh da np.rot90(k=1) chieu ve dung pixel cua crop."""
    a = np.arange(6 * 4).reshape(6, 4)                     # crop H = 6, W = 4
    r = np.rot90(a, k=1)
    f = s0.Frame((4, 6), crop_xywh=[0, 0, 4, 6], rot90=True)
    for i in range(r.shape[0]):
        for j in range(r.shape[1]):
            x, y = f.to_orig(j + 0.5, i + 0.5)
            assert a[int(y), int(x)] == r[i, j]


def test_frame_identity_and_size():
    f = s0.Frame((1920, 1080))
    assert f.to_orig(10, 20) == (10, 20) and f.size == (1920, 1080)
    g = s0.Frame((1920, 1080), crop_xywh=[0, 0, 300, 1080], rot90=True, scale=2)
    assert g.size == (2160, 600)


def test_tile_boxes_cover_and_overlap():
    t = s0.tile_boxes(1080, 300, 300, 0.25)
    assert all(b[2] == 300 for b in t) and t[0][0] == 0 and t[-1][0] + 300 == 1080
    xs = [b[0] for b in t]
    assert all(b - a <= 225 + 1e-6 for a, b in zip(xs, xs[1:]))


@pytest.mark.parametrize("rot", [False, True])
def test_cable_strip_matches_frame(rot):
    """Pixel dai cap (crop + rot90) chieu ve dung pixel anh goc qua Frame."""
    img = np.arange(40 * 30).reshape(30, 40)
    strip, f = s0.cable_strip(img, [10, 2, 18, 27], rot)
    assert strip.shape == ((8, 25) if rot else (25, 8))
    for i in range(0, strip.shape[0], 3):
        for j in range(0, strip.shape[1], 2):
            x, y = f.to_orig(j + 0.5, i + 0.5)
            assert img[int(y), int(x)] == strip[i, j]


@pytest.mark.parametrize("rot", [False, True])
def test_tiles_to_pixel_map_hotspot_and_max(rot):
    """Diem nong trong o -> dung vi tri goc (Frame); vung chong lay max; ngoai crop = nan."""
    img = np.zeros((300, 400, 3), np.uint8)
    strip, f = s0.cable_strip(img, [100, 0, 160, 300], rot)
    h, w = strip.shape[:2]
    tiles = s0.tile_boxes(w, h, min(w, h), 0.25)
    maps = []
    for k, (tx, ty, s, _) in enumerate(tiles):
        m = np.full((6, 6), 0.1 * (k + 1), np.float32)
        if k == 1:
            m[2, 3] = 5.0
        maps.append(m)
    pm = s0.tiles_to_pixel_map(maps, tiles, f)
    assert pm.shape == (300, 400) and np.isnan(pm[:, :100]).all() and np.isnan(pm[:, 160:]).all()
    tx, ty, s, _ = tiles[1]
    cx, cy = f.to_orig(tx + (3 + 0.5) * s / 6, ty + (2 + 0.5) * s / 6)
    py, px = np.unravel_index(np.nanargmax(pm), pm.shape)
    assert abs(px + 0.5 - cx) <= s / 6 and abs(py + 0.5 - cy) <= s / 6          # dinh nam trong o token goc
    assert 4.0 < np.nanmax(pm) <= 5.0 and np.isfinite(pm[:, 100:160]).all()   # bilinear: dinh hoi thap hon gia tri o
    g = s0.pixel_to_grid(pm, (6, 8))
    assert g.shape == (6, 8) and (g[:, 0] == 0).all() and g.max() > 0
    whole = np.zeros((3, 9), np.float32); whole[1, 7] = 2.0                 # B1: ca dai = mot o chu nhat
    pw = s0.tiles_to_pixel_map([whole], [[0, 0, w, h]], f)
    py, px = np.unravel_index(np.nanargmax(pw), pw.shape)
    cx, cy = f.to_orig((7 + 0.5) * w / 9, (1 + 0.5) * h / 3)
    assert abs(px + 0.5 - cx) <= w / 9 + 1 and abs(py + 0.5 - cy) <= h / 3 + 1


# ---------------------------------------------------------------- §3.3 / §3.4 diem anh
def test_image_score_top_frac_in_mask_and_status():
    m = np.zeros((10, 10)); cab = np.zeros((10, 10), bool)
    cab[:, 4:6] = True                                     # 20 token cap
    m[:, 4:6] = 0.1; m[0, 4] = 0.9; m[1, 4] = 0.7; m[2, 4] = 0.5
    m[0, 0] = 5.0                                          # ngoai cap -> bo qua
    s, st = s0.image_score(m, cab)
    assert st == "scored" and s == pytest.approx((0.9 + 0.7 + 0.5) / 3)


def test_image_score_too_few_tokens_is_nan_not_zero():
    few = np.zeros((4, 4), bool); few[0, :2] = True        # 2 token < toi thieu 3
    for cab in (np.zeros((4, 4), bool), few):
        s, st = s0.image_score(np.ones((4, 4)), cab)
        assert st == "cable_mask_invalid" and math.isnan(s)


# ---------------------------------------------------------------- §3.6 gom vung
def _map():
    m = np.zeros((20, 20), np.float32)
    cab = np.zeros((20, 20), bool); cab[:, 5:15] = True
    m[8:11, 8:11] = 1.0                                     # vung lon
    m[15, 12] = 0.6                                         # vung nho
    m[2, 5] = 3.0                                           # sat vien mask -> bi xoi mon
    return m, cab


def test_regions_order_point_inside_mask_and_threshold_artifact():
    m, cab = _map()
    thr = 0.05
    f = s0.Frame((200, 200))
    regs = s0.regions(m, cab, thr, f, sigma=0.5)
    assert regs and regs[0]["score_sum"] >= regs[-1]["score_sum"]
    x, y = regs[0]["proposal_point"]
    assert 80 <= x <= 110 and 80 <= y <= 110
    inner = s0.smooth_inner(m, cab, 0.5)[1]
    for g in regs:
        r, c = g["peak_rc"]
        assert inner[r, c]                                  # dinh luon trong mask da xoi mon
    assert all(g["region_obb"] for g in regs)


def test_region_threshold_from_good_only():
    good = [(np.random.default_rng(i).random((20, 20)).astype(np.float32) * 0.1, np.ones((20, 20), bool)) for i in range(3)]
    t = s0.region_threshold(good, q=99, sigma=1)
    assert 0 < t < 0.1


def test_regions_tie_break_deterministic():
    m = np.zeros((10, 20), np.float32); cab = np.ones((10, 20), bool)
    m[4, 4] = 1; m[4, 14] = 1
    f = s0.Frame((200, 100))
    a = s0.regions(m, cab, 0.01, f, sigma=0.7)
    b = s0.regions(m, cab, 0.01, f, sigma=0.7)
    assert [g["peak_rc"] for g in a] == [g["peak_rc"] for g in b] and a[0]["peak_rc"][1] < a[1]["peak_rc"][1]


# ---------------------------------------------------------------- §3.4 chi so vi tri
def test_point_in_annotations_union_box_polygon():
    anns = [{"type": "box", "xywh": [0, 0, 10, 10]}, {"type": "polygon", "points": [[20, 20], [30, 20], [30, 30], [20, 30]]}]
    assert s0.point_in_annotations((5, 5), anns) and s0.point_in_annotations((25, 25), anns)
    assert not s0.point_in_annotations((15, 15), anns)


def test_pointing_group_average_and_not_visible():
    box = [{"type": "box", "xywh": [0, 0, 10, 10]}]
    items = [{"group": "g1", "anns": box, "points": [[5, 5]]},
             {"group": "g1", "anns": box, "points": [[50, 50]]},
             {"group": "g2", "anns": box, "points": [[50, 50], [5, 5]]},
             {"group": "g3", "not_visible": True, "anns": [], "points": [[5, 5]]}]
    r1 = s0.pointing(items, k=1)
    assert r1["n_not_visible"] == 1 and r1["n_groups"] == 2
    assert r1["hit_group"] == pytest.approx((0.5 + 0.0) / 2) and r1["hit_image"] == pytest.approx(1 / 3)
    assert s0.pointing(items, k=3)["per_group"]["g2"] == 1.0


def test_fp_good_keeps_unscored_in_denominator():
    recs = [{"label": "good", "status": "scored", "n_regions": 1}, {"label": "good", "status": "scored", "n_regions": 0},
            {"label": "good", "status": "cable_not_found", "n_regions": 0}, {"label": "anomaly", "status": "scored", "n_regions": 2}]
    r = s0.fp_good(recs)
    assert r["n_good"] == 3 and r["n_fp"] == 1 and r["n_not_scored"] == 1


# ---------------------------------------------------------------- §3.7 canh bao + phu / phinh
def test_mask_warnings_and_raw_logged():
    cab = np.zeros((50, 50), bool); cab[:, 20:30] = True
    m = np.zeros((50, 50), bool); m[0:40, 18:30] = True; m[45:48, 0:3] = True
    w, raw = s0.mask_warnings(m, cab)
    assert set(w) == {"too_large", "disconnected", "outside_cable"}
    assert raw["n_parts"] == 2 and raw["frac_outside_cable"] > 0.1
    w2, _ = s0.mask_warnings(np.zeros((50, 50), bool), cab)
    assert w2 == []


def test_cover_and_bloat():
    cab = np.ones((10, 10), bool); ann = np.zeros((10, 10), bool); ann[0:2, 0:2] = True
    r = s0.cover_and_bloat(np.ones((10, 10), bool), ann, cab)
    assert r["cover"] == 1.0 and r["bloat_vs_ann"] == 25.0 and r["bloat_vs_cable"] == 1.0


# ---------------------------------------------------------------- §3.5 baseline P0a
def test_baseline_images():
    img = np.full((4, 4, 3), 200, np.uint8); m = np.zeros((4, 4), bool); m[:, 1:3] = True
    bg = s0.background_only(img, m)
    assert (bg[:, 1:3] == 128).all() and (bg[:, 0] == 200).all()
    mo = s0.mask_only(m)
    assert (mo[:, 1:3] == 160).all() and (mo[:, 0] == 128).all()


def test_run_rate_scores_and_single_label_runs():
    fit = [{"run": "a", "label": "anomaly"}, {"run": "a", "label": "good"}, {"run": "b", "label": "anomaly"}]
    ev = [{"run": "a", "label": "good"}, {"run": "b", "label": "anomaly"}, {"run": "c", "label": "good"}]
    s = s0.run_rate_scores(fit, ev)
    assert s[0] == 0.5 and s[1] == 1.0 and math.isnan(s[2])
    assert s0.single_label_runs(ev + [{"run": "a", "label": "anomaly"}]) == {"b": "anomaly", "c": "good"}


def test_auroc_within_runs_ignores_run_confound():
    """Diem 'chi luot' hoan hao o AUROC gop nhung TRONG luot = 0,5 / undefined (QĐ 39)."""
    runs = ["a"] * 4 + ["b"] * 4 + ["c"] * 2
    y = [1, 1, 0, 0, 1, 1, 0, 0, 1, 1]
    groups = ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4", "c1", "c2"]
    run_score = [0.9] * 4 + [0.1] * 4 + [0.95] * 2           # hang so trong luot
    det = [0.8, 0.7, 0.2, 0.3, 0.6, 0.9, 0.1, 0.2, 0.5, 0.5]  # tach hoan hao trong a, b
    r = s0.auroc_within_runs(y, run_score, runs, groups, s2=None, n=100)
    assert r["auroc_within"] == pytest.approx(0.5) and r["per_run"]["c"] == "undefined" and r["n_runs_both"] == 2
    d = s0.auroc_within_runs(y, det, runs, groups, s2=run_score, n=100)
    assert d["auroc_within"] == pytest.approx(1.0) and d["delta"] == pytest.approx(0.5)
    assert d["ci95"][0] <= 1.0 and d["delta_ci95"] is not None


def test_paired_delta_ci_groups_and_sign():
    y = [1, 1, 0, 0, 1, 0, 1, 0]
    s1 = [0.9, 0.8, 0.1, 0.2, 0.7, 0.3, 0.95, 0.05]
    s2 = [0.5, 0.4, 0.6, 0.5, 0.45, 0.55, 0.5, 0.5]
    g = ["a", "a", "b", "b", "c", "c", "d", "d"]
    r = s0.paired_delta_ci(y, s1, s2, g, n=200, seed=1)
    assert r["delta"] > 0 and r["ci95"][0] <= r["delta"] <= r["ci95"][1] + 1e-9
    assert s0.spearman(s1, s1) == pytest.approx(1.0)
