"""@verifies SRS-P1-005 SRS-P1-006 — LVL-FID-008 v1.2 §3.10b P18: chuan bi anh (cat theo mask cap, chia o, phong 1 lan),
cong K5 (co thuc nhan = thiet ke), du phong mask cap hong, quy doi toa do o <-> anh goc."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import pytest

from lvl import prep
from lvl.prep import PrepError

P = {"crop": "cable_mask", "pad_px": 20, "tiles": 3, "tile_overlap": 0.1, "zoom": 2.5, "max_pixels": 1_400_000,
     "resample": "bicubic"}


def test_smart_resize_matches_exp040_logs():
    assert prep.smart_resize(1920, 1080, 1_016_064) == (1344, 736)          # V0 cold_qwen.jsonl resized_wh
    assert prep.smart_resize(710, 2160, 1_016_064) == (576, 1728)           # V0 cold_qwen_crop.jsonl


def test_k5_blocks_silent_downscale():
    with pytest.raises(PrepError, match="K5"):                              # EXP-040: thiet ke x2, thuc x1,6
        prep.check_k5((704, 2144), prep.smart_resize(704, 2144, 1_016_064))
    assert prep.check_k5((1056, 1216), (1056, 1216)) == 0
    r = prep.plan((1920, 1080), {**P, "tiles": 1, "zoom": 3.0, "max_pixels": 1_016_064}, mask_xyxy=(800, 0, 1150, 1080))
    assert r["tiles"][0]["zoom_used"] < 3.0                                   # ke hoach tu ha zoom (khong de thu ngam)
    with pytest.raises(PrepError, match="K5"):                                # khi chay: co thuc nhan khac -> chan
        prep.check_k5(tuple(r["tiles"][0]["design_wh"]), (640, 1920))


def test_plan_tiles_cover_and_overlap():
    t = prep.plan_tiles((800, 0, 1150, 1080), 3, 0.1)
    assert t[0][1] == 0 and t[-1][3] == 1080 and all(a[0] == 800 and a[2] == 1150 for a in t)
    assert all(t[k][3] > t[k + 1][1] for k in range(2))                     # chong nhau
    h = prep.plan_tiles((0, 500, 1920, 700), 2, 0.0)                         # dai ngang -> chia theo be ngang
    assert h[0][0] == 0 and h[-1][2] == 1920 and h[0][2] == h[1][0]


def test_plan_ok_and_degraded():
    r = prep.plan((1920, 1080), P, mask_xyxy=(830, 0, 1130, 1080))
    assert r["degraded"] is False and len(r["tiles"]) == 3 and r["strip"] == [810, 0, 1150, 1080]
    assert all(x["px_per_token"] <= 13 for x in r["tiles"])                  # muc tieu ~10-13 px / token
    with pytest.raises(PrepError, match="hong"):
        prep.plan((1920, 1080), P, mask_xyxy=(830, 0, 1130, 1080), mask_flags="sam3_iou_lt_0.9")
    d = prep.plan((1920, 1080), P, mask_xyxy=None, allow_degraded=True)
    assert d["degraded"] is True and d["tiles"][0]["tile"] == [0, 0, 1920, 1080]


def test_wide_strip_lowers_zoom_instead_of_silent_downscale():
    """EXP-041 audit_set (V0): dai cap rong ~525 px x 2,5 vuot max_pixels -> ha zoom o do (ghi zoom_used), K5 van dat."""
    r = prep.plan((1920, 1080), {**P, "max_pixels": 1_016_064}, mask_xyxy=(700, 0, 1225, 1080))
    for t in r["tiles"]:
        assert t["design_wh"][0] * t["design_wh"][1] <= 1_016_064 and t["zoom_used"] < 2.5
        assert t["expected_wh"] == t["design_wh"]                              # bo xu ly khong thu them


def test_prep_hash_changes_with_prep():
    assert prep.prep_hash(P) != prep.prep_hash({**P, "zoom": 2.0})
    with pytest.raises(PrepError, match="thieu"):
        prep.prep_hash({k: v for k, v in P.items() if k != "zoom"})


def test_coordinates_roundtrip_tiles():
    for tile in prep.plan_tiles((810, 0, 1150, 1080), 3, 0.1):
        tw, th = tile[2] - tile[0], tile[3] - tile[1]
        box = prep.tile_to_image([100, 250, 400, 500], tile)
        assert box[0] == pytest.approx(tile[0] + 0.1 * tw) and box[1] == pytest.approx(tile[1] + 0.25 * th)
        back = prep.image_to_tile(box, tile)
        assert back[0] == pytest.approx(0.1 * tw) and back[3] == pytest.approx(0.5 * th)
