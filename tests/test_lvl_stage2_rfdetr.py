"""@verifies SRS-ST2-001 — adapter RF-DETR that (stage2_rfdetr): tao du lieu COCO dung lop / box / anh, chia valid theo seed;
goi rfdetr gia (khong GPU) va tra dung hop dong adapter FID-007."""
import json
import sys
import types

from _lvl_world import world
from PIL import Image

from lvl import stage2_rfdetr


def _img(p):
    Image.new("RGB", (40, 20), "white").save(p)
    return str(p)


def test_coco_dataset(tmp_path):
    paths = {i: _img(tmp_path / f"{i}.jpg") for i in ("a", "b")}
    labs = {"a": [{"class_id": "crack", "bbox": [1, 2, 3, 4]}, {"class_id": "khac", "bbox": [0, 0, 1, 1]}]}
    r = stage2_rfdetr.coco_dataset(tmp_path / "out", ["b", "a"], labs, paths, {"a": (40, 20), "b": (40, 20)}, ["crack"])
    d = json.loads((tmp_path / "out/_annotations.coco.json").read_text(encoding="utf-8"))
    assert r == {"images": 2, "boxes": 1} and [c["name"] for c in d["categories"]] == ["crack"]
    assert d["annotations"][0]["bbox"] == [1, 2, 3, 4] and (tmp_path / "out/a.jpg").exists()


def test_adapter_contract(tmp_path, monkeypatch):
    w = world(tmp_path / "w")
    seen = {}

    class FakeDetr:
        def __init__(self, pretrain_weights):
            seen["pw"] = pretrain_weights

        def train(self, dataset_dir, output_dir, epochs, **kw):
            seen.update(ds=dataset_dir, epochs=epochs)
            with open(f"{output_dir}/checkpoint_best_total.pth", "wb") as fh:
                fh.write(b"w")

    fake = types.SimpleNamespace(RFDETRSmall=FakeDetr, __version__="fake")
    monkeypatch.setitem(sys.modules, "rfdetr", fake)
    import torch
    monkeypatch.setattr(torch.cuda, "reset_peak_memory_stats", lambda: None)
    monkeypatch.setattr(torch.cuda, "max_memory_reserved", lambda: 0)
    paths = {i: _img(tmp_path / f"{i}.jpg") for i in ("a", "b", "c")}
    labels = [{"annotation_id": "x1", "image_id": "a", "class_id": "crack", "bbox": [1, 1, 5, 5]}]
    man = {"classes": [{"class_id": "crack", "definition_version": 1}], "created_at": "2026-10-20T00:00:00",
           "box_branch": {"images": ["a", "b", "c"], "annotations": ["x1"]}}
    ad = stage2_rfdetr.RFDetrBoxAdapter(w["store"], labels, paths, {i: (40, 20) for i in paths})
    r = ad.train(man, init="from_public_pretrain", seed=0, config={"epochs": 1, "pretrain_weights": "pw.pth", "valid_frac": 0.34})
    assert r["weights_relpath"].endswith("checkpoint_best_total.pth") and r["mask_match_iou"] == 0.5 and seen["epochs"] == 1
    assert w["store"].path("models", r["weights_relpath"]).exists() and r["conf_threshold"] == 0.35
