"""@verifies SRS-P1-005 SRS-P1-006 — LVL-FID-008 v1.2 §3.10e P21: bo audit co dinh du 5 loai ca (vet nho, vet lon, Good,
sat mep o cat, nhieu vet); lech toa do gia lap (+5 px) -> chan; mask CVAT doc lai khac -> chan; ve hinh."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np
import pytest

from lvl import audit, prep
from lvl.audit import AuditError

TILES = [(800, 0, 1150, 400), (800, 360, 1150, 760), (800, 720, 1150, 1080)]
GOLD = [{"image_id": "a", "bbox": [900, 100, 10, 12]}, {"image_id": "b", "bbox": [900, 100, 14, 15]},
        {"image_id": "c", "bbox": [850, 100, 200, 300]}, {"image_id": "d", "bbox": [850, 500, 150, 150]},
        {"image_id": "e", "bbox": [900, 390, 40, 40]},                                        # cat bien o 0/1 (y 360-400)
        *[{"image_id": "f", "bbox": [900, 100 + 100 * k, 40, 40]} for k in range(3)]]
IMGS = {"a": "Anomaly", "b": "Anomaly", "c": "Anomaly", "d": "Anomaly", "e": "Anomaly", "f": "Anomaly", "g": "Good"}


def test_p21_select_fixed_set_covers_kinds():
    s = audit.select_set(GOLD, IMGS, lambda i: TILES)
    kinds = {p["kind"] for p in s["images"]}
    assert kinds == {"small", "large", "good", "tile_edge", "multi"} and s["missing"] == []
    assert 5 <= len(s["images"]) <= 7
    assert audit.select_set(GOLD, IMGS, lambda i: TILES)["set_sha256"] == s["set_sha256"]   # co dinh, tai lap


def _layers(shift=0.0, mask_flip=False):
    tile = TILES[0]
    b = [900.0, 100.0, 20.0, 30.0]
    xyxy = prep.image_to_tile(b, tile)
    xyxy = [xyxy[0] + shift, xyxy[1], xyxy[2] + shift, xyxy[3]]
    m = np.zeros((1080, 1920), bool)
    m[100:130, 900:920] = True
    r = m.copy()
    if mask_flip:
        r[:] = False
        r[200:230, 900:920] = True
    return {"qwen_raw": [b], "after_filter": [b], "sam_input": [(tile, xyxy)], "sam_mask": [m], "cvat_readback": [r],
            "tiles": TILES}


def test_p21_check_ok_and_blocks_shift_and_mask():
    assert audit.check(_layers(), prep.tile_to_image) == {"max_box_dev_px": 0.0, "min_mask_iou": 1.0}
    with pytest.raises(AuditError, match="lech 5.0 px"):
        audit.check(_layers(shift=5.0), prep.tile_to_image)
    with pytest.raises(AuditError, match="CVAT"):
        audit.check(_layers(mask_flip=True), prep.tile_to_image)
    bad = _layers()
    bad["sam_mask"] = []
    with pytest.raises(AuditError, match="so phan tu"):
        audit.check(bad, prep.tile_to_image)


def test_p21_render(tmp_path):
    img = np.full((1080, 1920, 3), 120, np.uint8)
    p = audit.render(img, _layers(), [[905, 105, 10, 10]], tmp_path / "a.png", title="audit a")
    assert (tmp_path / "a.png").stat().st_size > 1000 and p.endswith("a.png")


def test_p21_render_panels(tmp_path):
    img = np.full((1080, 1920, 3), 120, np.uint8)
    lay = {**_layers(), "filtered": [[800.0, 0.0, 350.0, 400.0]]}
    v = audit.view_box(TILES, 1920, 1080)
    assert v == (760, 0, 1190, 1080)
    p = audit.render_panels(img, lay, [([905, 105, 10, 10], "broken_strand")], tmp_path / "b.png", title="k9 b", view=v)
    assert (tmp_path / "b.png").stat().st_size > 1000 and p.endswith("b.png")
    audit.render_panels(img, lay, [], tmp_path / "c.png", view=(0, 400, 1920, 700))      # Good + dai cap ngang
    assert (tmp_path / "c.png").stat().st_size > 1000
