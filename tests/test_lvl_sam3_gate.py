"""LVL-FID-004 v1.0 §4 — T1 cong licence, T6 co lap + truy vet, T8 dau vao hong + mot–mot, T9 phan adapter (diem),
T10 doi model bang cau hinh. Segmenter GIA LAP (khong GPU, khong nap SAM 3 that)."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl import geometry, sam3_run  # noqa: E402
from lvl.sam3_run import LicenceError, Segmenter, SegmenterError  # noqa: E402
from lvl.store import IsolationError, ProjectStore  # noqa: E402

H, W = 60, 80
REV = "abc123rev"


class FakeSeg(Segmenter):
    """Segmenter gia lap cung giao dien: box -> mask lap day box; diem -> 3 mask, diem so cho truoc."""
    name = "fake_a"
    licence_key = "fake"
    supports = frozenset({"box", "point"})
    file_prefix = "fake"

    def __init__(self, cfg=None, point_scores=(0.2, 0.9, 0.5), drop_one=False, empty=False):
        super().__init__(cfg or {})
        self.loaded, self.unloaded, self.calls = 0, 0, []
        self.point_scores, self.drop_one, self.empty = point_scores, drop_one, empty

    def load(self):
        self.loaded += 1

    def unload(self):
        self.unloaded += 1

    def _predict(self, state, kind, coords):
        self.calls.append((kind, [list(c) for c in coords]))
        masks, scores = [], []
        for c in coords:
            if kind == "box":
                m = np.zeros((1, H, W), bool)
                if not self.empty:
                    x1, y1, x2, y2 = (int(round(v)) for v in c)
                    m[0, y1:y2, x1:x2] = True
                masks.append(m)
                scores.append([0.88])
            else:
                x, y = int(c[0]), int(c[1])
                m = np.zeros((3, H, W), bool)
                m[0, y, x] = True                                   # mot phan vat
                m[1, max(0, y - 5):y + 5, max(0, x - 5):x + 5] = True
                m[2, 0:5, 0:5] = True                               # mask lech cho
                masks.append(m)
                scores.append(list(self.point_scores))
        if self.drop_one:
            masks, scores = masks[:-1], scores[:-1]
        return masks, scores


class FakeBoxOnly(FakeSeg):
    name = "fake_b"
    licence_key = "fake_b"
    supports = frozenset({"box"})
    file_prefix = "fakeb"


def _licence(tmp_path, key="fake", **over):
    md = tmp_path / f"model_{key}"
    (md / ".cache" / "huggingface" / "download").mkdir(parents=True, exist_ok=True)
    (md / "LICENSE").write_text("SAM License (gia lap)\n", encoding="utf-8")
    (md / ".cache" / "huggingface" / "download" / "model.safetensors.metadata").write_text(f"{REV}\netag\n1.0\n")
    block = {"accepted_by": "Andy Phan", "date": "2026-10-12", "license_name": "SAM License", "license_date": "2025-11-19",
             "license_file_sha256": hashlib.sha256((md / "LICENSE").read_bytes()).hexdigest().upper(),
             "model_revision": REV, "end_use_checked": True, "end_use_note": "test"}
    block.update(over)
    return md, block


def _project(tmp_path, blocks=None):
    return {"schema_version": 1, "project_id": "ps", "classes": [{"class_id": "crack", "definition_version": 1,
                                                                   "type": "box", "prompts": ["crack"]}],
            "model_licences": blocks or {}}


def _img(tmp_path, name="a.png", color=0):
    p = tmp_path / name
    Image.fromarray(np.full((H, W, 3), color, np.uint8)).save(p)
    return p


def _setup(tmp_path, preds, seg=None, **lic_over):
    md, block = _licence(tmp_path, **lic_over)
    store = ProjectStore(tmp_path / "projects", "ps")
    cfg = _project(tmp_path, {"fake": block})
    items = [{"image_id": "a", "path": _img(tmp_path), "predictions": preds}]
    return store, cfg, {"name": "fake_a", "model_dir": str(md), "model_id": "fake/model"}, items, seg or FakeSeg()


def _read(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines()]


# ----------------------------------------------------------------------------- T1
@pytest.mark.parametrize("case", ["no_block", "missing_field", "end_use_false", "licence_changed", "revision_changed",
                                  "no_model_dir"])
def test_t1_licence_gate_stops_before_load(tmp_path, case):
    store, cfg, sc, items, seg = _setup(tmp_path, [{"prediction_id": "p1", "box": [10, 10, 20, 10]}])
    if case == "no_block":
        cfg["model_licences"] = {}
    elif case == "missing_field":
        del cfg["model_licences"]["fake"]["model_revision"]
    elif case == "end_use_false":
        cfg["model_licences"]["fake"]["end_use_checked"] = "yes"
    elif case == "licence_changed":
        (Path(sc["model_dir"]) / "LICENSE").write_text("ban khac\n", encoding="utf-8")
    elif case == "revision_changed":
        cfg["model_licences"]["fake"]["model_revision"] = "khac"
    elif case == "no_model_dir":
        sc = {k: v for k, v in sc.items() if k != "model_dir"}
    with pytest.raises(LicenceError):
        sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                     run_id="r1", segmenter=seg)
    assert seg.loaded == 0                                          # ham nap model khong duoc goi
    assert not store.path("preds", "crack").exists() or not any(store.path("preds", "crack").iterdir())


def test_t1_real_hydro_block_passes_gate():
    """Khoi sam3 cua hydro_sim khop LICENSE + revision trong so dang co (chi doc D:/Auto_Label/models/sam3)."""
    import yaml
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((root / "configs/projects/hydro_sim.project.yaml").read_text(encoding="utf-8"))
    md = Path("D:/Auto_Label/models/sam3")
    if not md.exists():
        pytest.skip("khong co trong so SAM 3 tren may nay")
    snap = sam3_run.check_licence(cfg, "sam3", md)
    assert snap["model_revision_checked"] == cfg["model_licences"]["sam3"]["model_revision"]
    json.dumps(snap)                                                # YAML doc `date:` thanh kieu ngay -> van ghi JSON duoc


def test_licence_snapshot_with_yaml_dates_is_json(tmp_path):
    import datetime
    store, cfg, sc, items, seg = _setup(tmp_path, [{"prediction_id": "p1", "box": [10, 10, 20, 10]}])
    cfg["model_licences"]["fake"].update(date=datetime.date(2026, 10, 11), license_date=datetime.date(2025, 11, 19))
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=seg)
    assert _read(out["path"])[0]["licence"]["date"] == "2026-10-11"


# ----------------------------------------------------------------------------- T6
def test_t6_output_header_usage_and_isolation(tmp_path):
    store, cfg, sc, items, seg = _setup(tmp_path, [{"prediction_id": "p1", "box": [10, 10, 20, 10]}])
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=seg)
    rows = _read(out["path"])
    head, body, tail = rows[0], rows[1:-1], rows[-1]
    for k in ("run_id", "project_id", "class_id", "definition_version", "prompt_source", "model_id", "model_revision",
              "precision", "postprocess", "postprocess_hash", "geometry_version", "licence", "dataset_manifest_hash"):
        assert k in head, k
    assert head["project_id"] == "ps" and head["licence"]["accepted_by"] == "Andy Phan"
    assert out["path"] == store.path("preds", "crack/fake_r1.jsonl")
    assert len(body) == 1 and tail["type"] == "summary" and seg.loaded == 1 and seg.unloaded == 1
    use = store.path("logs", sam3_run.USAGE_FILE).read_text(encoding="utf-8").splitlines()
    assert len(use) == 1 and json.loads(use[0])["run_id"] == "r1"
    sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items, run_id="r2",
                 segmenter=FakeSeg())
    assert len(store.path("logs", sam3_run.USAGE_FILE).read_text(encoding="utf-8").splitlines()) == 2   # dung 1 dong / luot
    with pytest.raises(SegmenterError):                             # cung run_id -> khong ghi de
        sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                     run_id="r1", segmenter=FakeSeg())


def test_t6_gold_and_other_project_refused(tmp_path):
    store, cfg, sc, items, seg = _setup(tmp_path, [{"prediction_id": "p1", "box": [10, 10, 20, 10]}])
    with pytest.raises(IsolationError):
        sam3_run.load_prompts(store, "gold", "crack/v1/annotations.json")
    with pytest.raises(IsolationError):
        sam3_run.load_prompts(store, "preds", "../../other/preds/x.json")
    with pytest.raises(SegmenterError):
        sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="gold", items=items,
                     run_id="r1", segmenter=seg)
    assert seg.loaded == 0


# ----------------------------------------------------------------------------- T8
def test_t8_bad_inputs_invalid_without_model_call(tmp_path):
    preds = [{"prediction_id": "ok", "box": [10, 10, 20, 10]},
             {"prediction_id": "zero", "box": [10, 10, 0, 5]},
             {"prediction_id": "out", "box": [500, 10, 5, 5]},
             {"prediction_id": "neg", "box": [-50, -50, 10, 10]},
             {"prediction_id": "nan", "box": [float("nan"), 1, 5, 5]},
             {"prediction_id": "pt_out", "box": [200, 5, 0, 0]}]
    store, cfg, sc, items, seg = _setup(tmp_path, preds)
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=seg)
    rows = {r["source_prediction_id"]: r for r in _read(out["path"])[1:-1]}
    assert rows["ok"]["mask_status"] == "valid"
    for k in ("zero", "out", "neg", "nan"):
        assert (rows[k]["mask_status"], rows[k]["invalid_reason"]) == ("invalid", "bad_box"), k
        assert rows[k]["mask_rle"] is None and rows[k]["mask_obb"] is None
    assert (rows["pt_out"]["mask_status"], rows["pt_out"]["invalid_reason"]) == ("invalid", "bad_point")
    assert seg.calls == [("box", [[10.0, 10.0, 30.0, 20.0]])]        # chi prompt hop le duoc goi model
    s = _read(out["path"])[-1]["by_class"]["crack"]
    assert s["valid"] == 1 and s["invalid_by_reason"] == {"bad_box": 4, "bad_point": 1}


def test_t8_count_mismatch_raises(tmp_path):
    preds = [{"prediction_id": "a", "box": [10, 10, 20, 10]}, {"prediction_id": "b", "box": [40, 20, 10, 10]}]
    store, cfg, sc, items, _ = _setup(tmp_path, preds)
    seg = FakeSeg(drop_one=True)
    with pytest.raises(SegmenterError):
        sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                     run_id="r1", segmenter=seg)
    assert seg.unloaded == 1                                        # van giai phong model khi loi


def test_t8_empty_mask_invalid(tmp_path):
    store, cfg, sc, items, _ = _setup(tmp_path, [{"prediction_id": "a", "box": [10, 10, 20, 10]}])
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=FakeSeg(empty=True))
    r = _read(out["path"])[1]
    assert (r["mask_status"], r["invalid_reason"], r["mask_obb"]) == ("invalid", "empty_mask", None)


# ----------------------------------------------------------------------------- T9 (adapter)
def test_t9_point_prompt_chooses_highest_score(tmp_path):
    store, cfg, sc, items, seg = _setup(tmp_path, [{"prediction_id": "pt", "box": [30, 25, 0, 0]},
                                                   {"prediction_id": "bx", "box": [10, 10, 20, 10]}])
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=seg)
    rows = {r["source_prediction_id"]: r for r in _read(out["path"])[1:-1]}
    pt = rows["pt"]
    assert ("point", [[30.0, 25.0]]) in seg.calls                   # toa do pixel goc, khong doi
    assert pt["prompt_type"] == "point" and pt["prompt_point"] == [30.0, 25.0]
    assert pt["multimask_scores"] == [0.2, 0.9, 0.5] and pt["chosen_mask_index"] == 1 and pt["sam3_iou_score"] == 0.9
    assert pt["point_in_mask"] is True and pt["mask_area_px"] == 100
    assert pt["fill_ratio"] is None and pt["outside_ratio"] is None and pt["touches_edge"] is None
    bx = rows["bx"]
    assert bx["prompt_type"] == "box" and bx["fill_ratio"] == 1 and bx["multimask_scores"] is None
    assert bx["mask_obb"]["w"] >= bx["mask_obb"]["h"]


def test_t9_point_outside_chosen_mask(tmp_path):
    store, cfg, sc, items, _ = _setup(tmp_path, [{"prediction_id": "pt", "box": [30, 25, 0, 0]}])
    out = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                       run_id="r1", segmenter=FakeSeg(point_scores=(0.1, 0.2, 0.95)))
    r = _read(out["path"])[1]
    assert r["chosen_mask_index"] == 2 and r["point_in_mask"] is False


# ----------------------------------------------------------------------------- T10
def test_t10_second_segmenter_same_schema(tmp_path):
    preds = [{"prediction_id": "a", "box": [10, 10, 20, 10]}]
    store, cfg, sc, items, seg = _setup(tmp_path, preds)
    a = sam3_run.run(store, cfg, sc, class_id="crack", definition_version=1, prompt_source="vlm", items=items,
                     run_id="r1", segmenter=seg)
    md_b, block_b = _licence(tmp_path, key="fake_b")
    cfg["model_licences"]["fake_b"] = block_b
    b = sam3_run.run(store, cfg, {"name": "fake_b", "model_dir": str(md_b)}, class_id="crack", definition_version=1,
                     prompt_source="vlm", items=items, run_id="r2", segmenter=FakeBoxOnly())
    ra, rb = _read(a["path"])[1], _read(b["path"])[1]
    assert set(ra) == set(rb)
    for k in ("mask_rle", "mask_aabb", "mask_obb", "fill_ratio", "outside_ratio", "touches_edge", "n_parts"):
        assert ra[k] == rb[k], k
    assert _read(b["path"])[0]["segmenter"] == "fake_b"


def test_t10_unsupported_point_and_missing_licence(tmp_path):
    store, cfg, sc, items, _ = _setup(tmp_path, [{"prediction_id": "pt", "box": [30, 25, 0, 0]}])
    md_b, block_b = _licence(tmp_path, key="fake_b")
    cfg["model_licences"]["fake_b"] = block_b
    seg = FakeBoxOnly()
    with pytest.raises(SegmenterError):                             # model khong ho tro diem + lo co diem
        sam3_run.run(store, cfg, {"name": "fake_b", "model_dir": str(md_b)}, class_id="crack", definition_version=1,
                     prompt_source="vlm", items=items, run_id="r1", segmenter=seg)
    assert seg.loaded == 0
    del cfg["model_licences"]["fake_b"]
    items[0]["predictions"] = [{"prediction_id": "bx", "box": [10, 10, 20, 10]}]
    with pytest.raises(LicenceError):                               # doi model ma thieu khoi licence cua model moi
        sam3_run.run(store, cfg, {"name": "fake_b", "model_dir": str(md_b)}, class_id="crack", definition_version=1,
                     prompt_source="vlm", items=items, run_id="r1", segmenter=seg)
    assert seg.loaded == 0


# ----------------------------------------------------------------------------- combo (FID-012 v1.3 §3.7 / §5)
class FakeCombo(FakeSeg):
    """combo: co box -> 1 mask (lap day box); khong box -> 2 mask, diem so (0,3, 0,7)."""
    supports = frozenset({"box", "point", "combo"})

    def _predict(self, state, kind, coords):
        if kind != "combo":
            return super()._predict(state, kind, coords)
        self.calls.append(("combo", [dict(c) for c in coords]))
        ms, ss = [], []
        for c in coords:
            if c.get("xyxy"):
                m = np.zeros((1, H, W), bool)
                x1, y1, x2, y2 = (int(v) for v in c["xyxy"])
                m[0, y1:y2, x1:x2] = True
                ms.append(m), ss.append([0.8])
            else:
                m = np.zeros((2, H, W), bool)
                x, y = (int(v) for v in c["points"][0])
                m[0, y, x], m[1, y:y + 3, x:x + 3] = True, True
                ms.append(m), ss.append([0.3, 0.7])
        return ms, ss


def test_combo_routes_each_prompt_and_keeps_box_point():
    seg = FakeCombo()
    img = Image.new("RGB", (W, H))
    out = seg.segment(img, [{"type": "point", "xy": [30, 25]},
                            {"type": "combo", "points": [[30, 25], [30, 10], [30, 40]], "labels": [1, 0, 0]},
                            {"type": "combo", "points": [[30, 25]], "labels": [1], "xyxy": [20, 20, 40, 30]},
                            {"type": "box", "xyxy": [10, 10, 20, 20]}])
    kinds = [k for k, _ in seg.calls]
    assert kinds == ["box", "point", "combo"]                       # box / point cu khong doi, combo gop mot luot goi
    assert out[0]["chosen_index"] == 1 and out[1]["chosen_index"] == 1 and out[1]["note"] is None
    assert out[2]["mask"].sum() == 200 and out[3]["mask"].sum() == 100
    assert seg.calls[2][1][0]["labels"] == [1, 0, 0]               # nhan 1 / 0 di nguyen toi adapter


@pytest.mark.parametrize("bad", [{"points": [[1, 2]], "labels": []}, {"points": [], "labels": []},
                                 {"points": [[1, 2]], "labels": [2]}])
def test_combo_bad_input_raises_before_embed(bad):
    seg = FakeCombo()
    with pytest.raises(SegmenterError):
        seg.segment(Image.new("RGB", (W, H)), [{"type": "combo", **bad}])
    assert seg.calls == []


def test_combo_unsupported_by_old_segmenter():
    with pytest.raises(SegmenterError):
        FakeSeg().segment(Image.new("RGB", (W, H)), [{"type": "combo", "points": [[1, 2]], "labels": [1]}])


def test_build_by_config():
    assert isinstance(sam3_run.build({"name": "sam3_tracker", "model_dir": "x"}), sam3_run.Sam3TrackerSegmenter)
    with pytest.raises(SegmenterError):
        sam3_run.build({"name": "khong_co"})


def test_reference_point_is_geometry_rule():
    assert "gan tam khoi" in geometry.REFERENCE_POINT_RULE
