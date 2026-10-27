"""Test src/lvl/rfdetr_tiles.py (FID-019 v1.1 §2 (3)): ham o dai cap chuyen tu EXP-056 cho KET QUA Y HET ban EXP-056;
luat 'box ca dai' theo RPT-032 §6.6; tile_predict quy ve anh goc + NMS + top K + giu ban tho — khong GPU (det gia)."""
import importlib.util
import random
from pathlib import Path

import _lvl_world  # noqa: F401,E402 — them src vao sys.path
from lvl import rfdetr_tiles as T

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("exp056", ROOT / "experiments" / "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2" / "exp056.py")
E56 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E56)


def test_same_as_exp056():
    rng = random.Random(0)
    for _ in range(200):
        W, H = 1920, 1080
        x0, y0 = rng.uniform(0, 1500), rng.uniform(0, 700)
        crop = (x0, y0, min(W, x0 + rng.uniform(40, 1800)), min(H, y0 + rng.uniform(40, 1000)))
        assert T.square_tiles(crop, W, H) == E56.square_tiles(crop, W, H)
        boxes = [{"bbox": [rng.uniform(0, 1800), rng.uniform(0, 1000), rng.uniform(5, 200), rng.uniform(5, 200)]} for _ in range(5)]
        for t in T.square_tiles(crop, W, H):
            assert T.boxes_in_tile(boxes, t) == E56.boxes_in_tile(boxes, t)
        preds = [{"box": b["bbox"], "score": rng.random()} for b in boxes]
        assert T.nms_keep(preds, 0.5) == E56.nms_keep(preds, 0.5)


def test_full_strip_rule_keeps_raw():
    crop = (100, 0, 200, 1000)                         # dai doc, be rong 100 px
    preds = [{"box": [100, 10, 85, 300], "score": 0.9},   # canh ngan 85 >= 0,8 x 100 -> bo
             {"box": [120, 400, 15, 60], "score": 0.5}]   # 15 px -> giu
    keep, drop = T.filter_full_strip(preds, crop)
    assert [p["score"] for p in keep] == [0.5] and [p["score"] for p in drop] == [0.9]
    assert len(preds) == 2                              # khong xoa ban tho


def test_tile_predict_maps_to_original():
    from PIL import Image
    img = Image.new("RGB", (1920, 1080))
    crop = (900, 0, 1000, 1080)                        # doc -> nhieu o 512
    calls = []

    def det(arr):
        calls.append(arr.shape)
        return [((10.0, 20.0, 30.0, 40.0), 0.9 - 0.1 * len(calls), 0), ((10.0, 20.0, 30.0, 40.0), 0.1, 1)]
    out = T.tile_predict(det, img, crop, classes=["defect"], k=10, full_strip=0.8)
    tiles = T.square_tiles(crop, 1920, 1080)
    assert len(calls) == len(tiles) and all(s[:2] == (512, 512) for s in calls)
    assert len(out["raw"]) == 2 * len(tiles)
    assert out["raw"][0]["box"][:2] == [10.0 + tiles[0][0], 20.0 + tiles[0][1]]
    assert out["raw"][1]["cls"] == 1                    # chi so lop ngoai danh sach giu nguyen so
    assert len(out["ranked"]) <= 10 and out["ranked"] == sorted(out["ranked"], key=lambda p: -p["score"])
    assert len(out["kept"]) + len(out["dropped"]) == len(out["ranked"])
