"""Test src/lvl/linevue_source.py (FID-019 v1.1 §2 (2) / §3.4 `draft`): nguon nhap LineVue voi detector / namer / masker gia —
quy ve anh goc, luat ca dai + ban tho, lop chua bat -> REGION + needs_review, thieu khung cap -> needs_s0, tat dinh, qua
`stage1.prepare_drafts` giu goi y ten — khong GPU."""
import json

import pytest
from _lvl_world import world  # noqa: F401 — them src vao sys.path
from PIL import Image

from lvl import stage1
from lvl.linevue_source import LineVueDraftSource, LineVueSourceError

META = {"model": "rfdetr-small-tile", "revision": "v1", "prompt_version": "n/a", "config_hash": "h1", "sam_version": "sam3",
        "provenance": "prov.json"}


def det(arr):
    return [((10.0, 20.0, 15.0, 60.0), 0.9, 0), ((0.0, 0.0, 90.0, 400.0), 0.8, 0)]   # box 2 rong ~ ca dai (90 / 100)


def namer(im, box):
    return [("mold", 0.6), ("deposit", 0.3), ("crushed", 0.1)] if box[3] < 100 else [("crushed", 0.7), ("mold", 0.2)]


def src(tmp_path, **kw):
    a = dict(detector=det, namer=namer, image_paths={"a": "a.png", "b": "b.png"}, crops={"a": [900, 0, 1000, 1080]},
             meta=META, open_image=lambda p: Image.new("RGB", (1920, 1080)), raw_out=tmp_path / "raw.jsonl")
    a.update(kw)
    return LineVueDraftSource(**a)


def batch():
    return {"batch_id": "s1b001", "images": {"a": "sha_a", "b": "sha_b"}}


def test_drafts_rules_and_raw(tmp_path):
    out, meta = src(tmp_path).drafts(batch(), ["crushed"])
    assert meta["needs_s0"] == ["b"] and meta["source_status"] == "partial_needs_s0"
    assert all(d["image_id"] == "a" and d["image_sha256"] == "sha_a" for d in out)
    assert all(d["box"][2] < 80 for d in out)                     # box ca dai bi loc o ban nhap
    assert all(d["class_id"] == stage1.REGION and d["needs_review"] and d["lop_goi_y_top1"] == "mold" for d in out)
    assert [x["class_id"] for x in out[0]["ten_goi_y"]] == ["mold", "deposit", "crushed"]
    rows = [json.loads(x) for x in (tmp_path / "raw.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows[0]["type"] == "header" and any(r.get("dropped_full_strip") for r in rows[1:])   # ban tho giu box bi loc
    out2, _ = src(tmp_path).drafts(batch(), ["crushed"])
    assert out2 == out                                            # cung dau vao -> cung nhap


def test_enabled_class_and_no_filter(tmp_path):
    out, meta = src(tmp_path, apply_full_strip=False).drafts(batch(), ["mold", "crushed"])
    assert {d["class_id"] for d in out} == {"mold", "crushed"} and not any(d.get("needs_review") for d in out)
    assert meta["full_strip_rule"] == {"frac": 0.8, "applied": False}


def test_meta_required_and_prepare_keeps_suggestions(tmp_path):
    with pytest.raises(LineVueSourceError, match="provenance"):
        src(tmp_path, meta={k: v for k, v in META.items() if k != "provenance"})
    with pytest.raises(LineVueSourceError, match="thieu"):
        src(tmp_path, meta={**META, "model": ""})
    raw, meta = src(tmp_path).drafts(batch(), ["mold"])
    prep = stage1.prepare_drafts(batch(), raw, {"mold": "drafts"}, meta, {"mold": 1})
    assert prep["drafts"] and all("ten_goi_y" in d and d["nguon"] == "rfdetr_tile" for d in prep["drafts"])
