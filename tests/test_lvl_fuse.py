"""@verifies SRS-ST1-002 — FID-017 v1.2 T4 (phan luat trung · ca nguoc · K_add · log): src/lvl/fuse.py.
Phan CVAT (annotation_id sau pull, blind_fraction, an ten nguon) — viet khi lam lo CVAT that."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)

from lvl import fuse


# ------------------------------------------------------------------ 3 ca coi la trung
def test_dup_by_iou():
    assert fuse.is_duplicate([100, 100, 40, 40], [110, 105, 40, 40])          # IoU ~0,5


def test_dup_by_ioa_low_iou():
    a, s = [100, 100, 20, 20], [90, 90, 120, 120]                             # a nam trong s: IoU 0,028, IoA 1
    assert fuse._iou(a, s) < 0.3 and fuse.is_duplicate(a, s)


def test_dup_by_axis_continuation_low_iou_ioa():
    big, small = [100, 100, 6, 200], [96, 190, 14, 20]                        # vet manh doc; box nho rong hon, cung tam
    assert fuse._iou(small, big) < 0.3 and fuse._ioa(small, big) < 0.5          # 0,088 / 0,43 — chi luat (3) bat
    assert fuse.is_duplicate(small, big)


# ------------------------------------------------------------------ 2 ca nguoc: hai vet that sat nhau -> KHONG gop
def test_two_parallel_thin_defects_side_by_side_not_merged():
    a, b = [100, 100, 10, 200], [113, 100, 10, 200]                           # song song, cach 3 px, khong chong
    assert fuse._iou(a, b) == 0 and fuse._ioa(a, b) == 0
    assert not fuse.is_duplicate(a, b)


def test_close_centers_but_different_orientation_not_merged():
    a, b = [100, 100, 10, 60], [95, 125, 60, 10]                              # doc vs ngang, tam gan nhau
    assert fuse._ioa(a, b) < 0.5 and fuse._iou(a, b) < 0.3
    assert not fuse.is_duplicate(a, b)


# ------------------------------------------------------------------ K_add + giu 100 % S2 + log
def test_add_map_keeps_all_s2_caps_kadd_and_logs():
    s2 = [{"box": [100, 100, 40, 40]}, {"box": [500, 500, 40, 40]}]
    mp = [{"box": [105, 102, 40, 40], "score": 0.9},                          # trung S2
          {"box": [300, 300, 30, 30], "score": 0.8}, {"box": [700, 700, 30, 30], "score": 0.7},
          {"box": [900, 900, 30, 30], "score": 0.6}]
    out, log = fuse.add_map(s2, mp, k_add=2)
    assert [b["box"] for b in out[:2]] == [s["box"] for s in s2]
    assert [b["score"] for b in out[2:]] == [0.8, 0.7] and all(b["sources"] == ["map"] for b in out[2:])
    assert log == {"n_s2": 2, "n_map_candidates": 4, "n_added": 2, "n_dropped_overlap": 1, "n_dropped_kadd": 1}
    assert log["n_added"] + log["n_dropped_overlap"] + log["n_dropped_kadd"] == log["n_map_candidates"]
    out0, log0 = fuse.add_map(s2, mp, k_add=0)
    assert len(out0) == 2 and log0["n_dropped_kadd"] == 3
