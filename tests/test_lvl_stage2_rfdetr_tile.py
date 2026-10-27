"""Test src/lvl/stage2_rfdetr_tile.py (FID-019 v1.1 §3.4 `train`): checkpoint cuoi (khong best) · du lieu o + mau am ·
adapter chay voi `rfdetr` gia (khong GPU, khong tai trong so)."""
import json
import sys
import types

import pytest
from _lvl_world import world
from PIL import Image

from lvl import stage2_rfdetr_tile as RT


def test_choose_final_checkpoint_never_best(tmp_path):
    for n in ("checkpoint_best_total.pth", "checkpoint_9.ckpt", "checkpoint_14.ckpt", "last.ckpt"):
        (tmp_path / n).write_bytes(b"x")
    p, h = RT.choose_final_checkpoint(tmp_path)
    assert p.name == "last.ckpt" and h["skipped_best"] == ["checkpoint_best_total.pth"]
    (tmp_path / "last.ckpt").unlink()
    assert RT.choose_final_checkpoint(tmp_path)[0].name == "checkpoint_14.ckpt"
    for n in ("checkpoint_9.ckpt", "checkpoint_14.ckpt"):
        (tmp_path / n).unlink()
    with pytest.raises(RuntimeError, match="best"):
        RT.choose_final_checkpoint(tmp_path)                 # chi con best -> loi, khong lui ve best


def _imgs(tmp_path, ids):
    paths = {}
    for i in ids:
        p = tmp_path / f"{i}.png"
        Image.new("RGB", (1920, 1080)).save(p)
        paths[i] = str(p)
    return paths


def test_tile_dataset_negatives_and_single_class(tmp_path):
    paths = _imgs(tmp_path, ["a", "neg"])
    crops = {"a": [900, 0, 1000, 1080], "neg": [900, 0, 1000, 1080]}
    lab = {"a": [{"bbox": [920, 100, 20, 60], "class_id": "mold"}]}
    c = RT.build_tile_dataset(tmp_path / "ds" / "train", ["a", "neg"], lab, paths, crops, ["mold", "crushed"], single_class=True)
    coco = json.loads((tmp_path / "ds" / "train" / "_annotations.coco.json").read_text(encoding="utf-8"))
    assert c["classes"] == ["defect"] and [x["name"] for x in coco["categories"]] == ["defect"]
    assert c["src_images"] == 2 and c["images"] >= 4 and c["boxes"] >= 1
    assert all(i["width"] == 512 for i in coco["images"])
    with pytest.raises(ValueError, match="khung cap"):
        RT.build_tile_dataset(tmp_path / "x", ["a"], lab, paths, {}, ["mold"])


def test_adapter_with_fake_rfdetr(tmp_path, monkeypatch):
    w = world(tmp_path / "w")
    paths = _imgs(tmp_path, ["a", "b", "neg"])
    crops = {i: [900, 0, 1000, 1080] for i in paths}
    labels = [{"annotation_id": "x1", "image_id": "a", "class_id": "crack", "bbox": [920, 100, 20, 60]},
              {"annotation_id": "x2", "image_id": "b", "class_id": "crack", "bbox": [930, 600, 15, 80]}]

    class FakeModel:
        def __init__(self, pretrain_weights):
            self.w = pretrain_weights

        def train(self, dataset_dir, output_dir, **kw):
            from pathlib import Path
            for n in ("checkpoint_best_total.pth", "checkpoint_14.ckpt", "last.ckpt"):
                (Path(output_dir) / n).write_bytes(b"w")
    monkeypatch.setitem(sys.modules, "rfdetr", types.SimpleNamespace(RFDETRSmall=FakeModel, __version__="fake"))
    ad = RT.RFDetrTileAdapter(w["store"], labels, paths, {i: (1920, 1080) for i in paths}, crops, negatives=["neg"])
    man = {"classes": [{"class_id": "crack", "definition_version": 1}], "created_at": "2026-10-26T00:00:00",
           "box_branch": {"annotations": ["x1", "x2"], "images": ["a", "b"]}}
    r = ad.train(man, init="from_public_pretrain", seed=0, config={"pretrain_weights": "p.pth", "epochs": 1, "valid_frac": 0.34})
    assert r["weights_relpath"].endswith("last.ckpt") and r["checkpoint_history"]["chosen"] == "last.ckpt"
    assert r["n_negative"] == 1
    with pytest.raises(ValueError, match="cong khai"):
        ad.train(man, init="from_active_model", seed=0, config={})
