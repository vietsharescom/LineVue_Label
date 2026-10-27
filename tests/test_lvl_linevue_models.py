"""Test src/lvl/linevue_models.py (FID-019 v1.1 D9 buoc 9) — khong GPU: bank anh mau (sha khoa, sua -> tu choi) · AnchorNamer
knn / logistic cung phep tinh EXP-053 `naming` (top-3 giam dan, moi lop co anh mau) · Sam3Masker mask rong -> khong mask ·
build tu choi checkpoint *best* · nhap tu namer that di qua LineVueDraftSource -> prepare_drafts -> cvat_shapes."""
import numpy as np
import pytest
from _lvl_world import H, W, rect
from PIL import Image

from lvl import linevue_models as LM
from lvl import stage1
from lvl.linevue_source import LineVueDraftSource

META = {"model": "rf", "revision": "r", "prompt_version": "none", "config_hash": "c", "sam_version": "s", "provenance": "p.json"}


def bank(tmp_path):
    rng = np.random.default_rng(0)
    base = {"crushed": np.eye(8)[0], "mold": np.eye(8)[1], "deposit": np.eye(8)[2]}
    vecs, rows = {}, []
    for c, v in base.items():
        for k in range(4):
            key = f"{c}{k}"
            vecs[key] = (v + 0.05 * rng.standard_normal(8)).astype(np.float32)
            rows.append({"key": key, "lop": c, "image_id": f"i{c}{k}", "video": f"v{k}"})
    rows.append({"key": "khong_vector", "lop": "mold", "image_id": "x", "video": "v9"})
    info = LM.save_bank(tmp_path / "bank", vecs, rows, {"method": "knn", "embedding": "E-crop0"})
    return base, info


def encoder_for(vec):
    return lambda crops: np.stack([vec for _ in crops])


def test_bank_roundtrip_and_tamper(tmp_path):
    _, info = bank(tmp_path)
    assert info["n_box"] == 12 and info["theo_lop"] == {"crushed": 4, "mold": 4, "deposit": 4}
    assert info["anchor_set_version"].startswith("bank-")
    vecs, cls, got = LM.load_bank(tmp_path / "bank")
    assert vecs.shape == (12, 8) and cls.count("mold") == 4 and got["method"] == "knn"
    np.savez(tmp_path / "bank.npz", keys=np.array(["a"]), cls=np.array(["mold"]), vecs=np.zeros((1, 8), np.float32))
    with pytest.raises(LM.LineVueModelError, match="bi sua"):
        LM.load_bank(tmp_path / "bank")
    with pytest.raises(LM.LineVueModelError, match="rong"):
        LM.save_bank(tmp_path / "b2", {}, [{"key": "z", "lop": "x", "image_id": "i"}], {})


@pytest.mark.parametrize("method", ["knn", "logistic"])
def test_namer_top3_descending(tmp_path, method):
    base, _ = bank(tmp_path)
    vecs, cls, _ = LM.load_bank(tmp_path / "bank")
    n = LM.AnchorNamer(encoder_for(base["mold"]), vecs, cls, method)
    im = Image.new("RGB", (W, H))
    out = n(im, [10, 10, 20, 10])
    assert [c for c, _ in out][0] == "mold" and sorted(c for c, _ in out) == ["crushed", "deposit", "mold"]
    assert [s for _, s in out] == sorted((s for _, s in out), reverse=True)
    if method == "knn":                                                 # cos lon nhat toi anh mau cung lop ~ 1
        assert out[0][1] > 0.9
    with pytest.raises(LM.LineVueModelError, match="method"):
        LM.AnchorNamer(encoder_for(base["mold"]), vecs, cls, "proto")


def test_masker_and_source_chain(tmp_path):
    full = LM.Sam3Masker(lambda im, xyxy: rect(10, 10, 20, 10))
    empty = LM.Sam3Masker(lambda im, xyxy: np.zeros((H, W), np.uint8))
    rle, obb = full(None, [10, 10, 20, 10])
    assert rle["size"] == [H, W] and obb is not None
    assert empty(None, [10, 10, 20, 10]) == (None, None)
    base, _ = bank(tmp_path)
    vecs, cls, _ = LM.load_bank(tmp_path / "bank")
    namer = LM.AnchorNamer(encoder_for(base["crushed"]), vecs, cls, "knn")
    src = LineVueDraftSource(detector=lambda sub: [([10.0, 10.0, 20.0, 10.0], 0.9, 0)], namer=namer, masker=full,
                             image_paths={"a": "a.jpg"}, crops={"a": [0, 0, W, H]}, meta=META,
                             open_image=lambda p: Image.new("RGB", (W, H)), apply_full_strip=False,
                             detector_classes=("crushed", "mold"))
    batch = {"batch_id": "b", "images": {"a": "sa"}}
    d, meta = src.drafts(batch, ["mold"])                               # crushed chua bat -> _region + needs_review
    assert d[0]["class_id"] == stage1.REGION and d[0]["needs_review"] and d[0]["lop_goi_y_top1"] == "crushed"
    prep = stage1.prepare_drafts(batch, d, {"mold": "drafts"}, META, {"mold": 1})["drafts"]
    sh = stage1.cvat_shapes(prep, {"a": 0})
    assert sh[0]["type"] == "mask" and sh[0]["attributes"]["ten_goi_y"] == stage1.UNSUPPORTED
    d2, _ = src.drafts(batch, ["crushed"])
    s2 = stage1.cvat_shapes(stage1.prepare_drafts(batch, d2, {"crushed": "drafts"}, META, {"crushed": 1})["drafts"], {"a": 0})
    assert s2[0]["label"] == "crushed" and s2[0]["attributes"]["ten_goi_y"].startswith("crushed ")


def test_build_rejects_best_checkpoint(tmp_path):
    with pytest.raises(LM.LineVueModelError, match="best"):
        LM.build({"detector": {"ckpt": str(tmp_path / "checkpoint_best_total.pth")}}, {})
