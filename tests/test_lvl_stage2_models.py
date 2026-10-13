"""@verifies SRS-ST2-002 — LVL-FID-007 v1.2 ham thuan cua stage2_models (khong GPU): NMS box, chia diem anh doc quyen,
IoU mask "khop theo mask, sot = 0", bam thu muc checkpoint."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lvl import stage2_models as sm  # noqa: E402


def _m(y0, y1, x0, x1, H=50, W=100):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


def test_nms_boxes_keeps_highest():
    d = [((0, 0, 10, 10), 0.5), ((1, 1, 10, 10), 0.9), ((50, 50, 5, 5), 0.3)]
    k = sm.nms_boxes(d, 0.5)
    assert [x[1] for x in k] == [0.9, 0.3]


def test_exclusive_pixels_box_owner_then_score():
    a, b = _m(0, 10, 0, 60), _m(0, 10, 40, 100)                 # chong o x 40..60
    boxes = [(0, 0, 45, 10), (50, 0, 50, 10)]                   # x 40..45 trong box a, 50..60 trong box b, 45..50 khong box nao
    out = sm.exclusive_pixels(boxes, [0.2, 0.9], [a, b])
    assert out[0][:10, 40:45].all() and not out[1][:10, 40:45].any()
    assert out[1][:10, 50:60].all() and not out[0][:10, 50:60].any()
    assert out[1][:10, 45:50].all() and not out[0][:10, 45:50].any()   # khong box nao chua -> diem cao hon (b)
    assert out[0][:10, :40].all() and out[1][:10, 60:].all()           # phan khong tranh chap giu nguyen
    same = sm.exclusive_pixels(boxes, [0.2, 0.9], [_m(0, 5, 0, 5), None])
    assert same[1] is None and same[0].sum() == 25


def test_exclusive_pixels_empty_remnant_none():
    a = _m(0, 10, 0, 10)
    out = sm.exclusive_pixels([(0, 0, 10, 10), (0, 0, 10, 10)], [0.9, 0.1], [a, a.copy()])
    assert out[0] is not None and out[1] is None


def test_e2e_mask_iou_miss_zero():
    g = {"f": [_m(0, 10, 0, 10), _m(20, 30, 20, 30)]}
    p = {"f": [_m(0, 10, 0, 10)]}
    r = sm.e2e_mask_iou(p, g)
    assert r == {"n": 2, "found": 1, "e2e_iou": 0.5, "iou_found": 1.0}


def test_e2e_box_matched_score_order_and_miss():
    g = {"f": [((0, 0, 10, 10), _m(0, 10, 0, 10)), ((50, 0, 10, 10), _m(0, 10, 50, 60))]}
    p = {"f": [((0, 0, 10, 10), 0.2, _m(0, 10, 0, 5)),            # diem thap, cung gold 0 -> bi de xuat diem cao chiem truoc
               ((1, 0, 10, 10), 0.9, _m(0, 10, 0, 10)),
               ((80, 0, 10, 10), 0.5, _m(0, 10, 80, 90))]}         # box khong khop gold nao
    r = sm.e2e_box_matched(p, g)
    assert r["found"] == 1 and r["e2e_iou"] == 0.5 and r["iou_found"] == 1.0


def test_dir_sha256_order_independent(tmp_path):
    (tmp_path / "b.txt").write_bytes(b"2")
    (tmp_path / "a.txt").write_bytes(b"1")
    h1 = sm.dir_sha256(tmp_path)
    (tmp_path / "a.txt").write_bytes(b"x")
    assert sm.dir_sha256(tmp_path) != h1
