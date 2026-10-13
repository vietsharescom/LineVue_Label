"""FID-006 v1.2 T4 (phan khong can CVAT): ma hoa mask CVAT (RLE trong bbox + [l, t, r, b]) khu hoi dung tung pixel."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("cvat_roundtrip", Path(__file__).resolve().parents[1] / "scripts" / "cvat_roundtrip.py")
rt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rt)


def test_mask_rle_roundtrip_with_hole_and_edges():
    h, w = 40, 60
    m = np.zeros((h, w), np.uint8)
    m[5:30, 10:50] = 1
    m[12:20, 20:30] = 0                      # lo ben trong
    m[0, 0] = 1                              # pixel sat goc -> bbox mo rong toi mep
    pts = rt.mask_rle(m)
    assert pts[-4:] == [0.0, 0.0, 49.0, 29.0]
    assert int(sum(pts[:-4])) == 50 * 30     # tong run = so pixel trong bbox
    assert (rt.rle_mask(pts, h, w) == m).all()
