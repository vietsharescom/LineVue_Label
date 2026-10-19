"""@verifies SRS-ST1-001 SRS-ST1-002 SRS-ST1-003 SRS-ST1-004 SRS-ST1-005 SRS-ST1-006 SRS-ST1-007 — LVL-FID-006 v1.2 T1-T3,
T5-T9 + chuyen doi CVAT (du an gia, khong GPU, khong CVAT; T4 khu hoi da dat bang scripts/cvat_roundtrip.py)."""
import numpy as np
import pytest
from _lvl_world import H, W, rect, world
from test_lvl_decide import scored

from lvl import decide, stage1, stage2
from lvl.geometry import decode_rle, encode_rle
from lvl.stage1 import Stage1Error

META = {"model": "qwen3vl-2b", "revision": "abc", "prompt_version": "p1", "config_hash": "h1", "sam_version": "sam3-1"}
DV = {"crack": 1, "bent": 1}
CLASSES = [{"class_id": "crack", "definition_version": 1}, {"class_id": "bent", "definition_version": 1}]


def ready(tmp_path):
    w = world(tmp_path)
    eid, _ = scored(w)
    decide.record(w["log"], "crack", 1, "YES", "andy", "nhap du tot", "box F1", eid)
    return w


def batch_imgs(n=3):
    return {f"t{i}": {"sha256": f"tsha{i}", "split": "train", "units": [f"u{i}"]} for i in range(n)}


PROT = {"image_sha256": {"gsha0"}, "units": {"ug0"}}


def mk_batch(n=3):
    return stage1.check_batch("b001", batch_imgs(n), PROT)


def raw(img="t0", cls="crack", box=(10, 10, 20, 10), mask=True):
    return {"image_id": img, "image_sha256": f"tsha{img[1:]}", "class_id": cls, "box": list(box), "score": 0.8,
            "score_kind": "sam3_iou_pred", "source_run_id": "run0",
            "mask_rle": encode_rle(rect(*box)) if mask else None}


# ---------------------------------------------------------------- T1
def test_t1_gate(tmp_path):
    w = ready(tmp_path)
    assert stage1.gate(w["log"], CLASSES) == {"crack": "drafts", "bent": "blocked"}
    assert stage1.gate(w["log"], CLASSES, matrix={"crack": "slower"})["crack"] == "scratch"
    out = stage1.prepare_drafts(mk_batch(), [raw(), raw(cls="bent")], stage1.gate(w["log"], CLASSES), META, DV)
    assert [d["class_id"] for d in out["drafts"]] == ["crack"] and out["dropped"] == {"bent:blocked": 1}


# ---------------------------------------------------------------- T2
@pytest.mark.parametrize("bad", [{"split": "val"}, {"sha256": "gsha0"}, {"units": ["ug0"]}])
def test_t2_leak_stops_batch(bad):
    imgs = batch_imgs()
    imgs["t1"].update(bad)
    with pytest.raises(Stage1Error, match="DUNG"):
        stage1.check_batch("b001", imgs, PROT)


def test_t2_unit_two_roles_and_manifest():
    with pytest.raises(Stage1Error, match="2 vai tro"):
        stage1.check_batch("b001", batch_imgs(), PROT, unit_roles={"u2": {"train", "hold"}})
    b = mk_batch()
    assert b["images"]["t0"] == "tsha0" and b["pipeline_version"] == stage1.PIPELINE_VERSION and len(b["manifest_hash"]) == 64


# ---------------------------------------------------------------- T3
def test_t3_traceable_drafts():
    modes = {"crack": "drafts"}
    with pytest.raises(Stage1Error, match="T3"):
        stage1.prepare_drafts(mk_batch(), [raw()], modes, {**META, "prompt_version": ""}, DV)
    with pytest.raises(Stage1Error, match="ngoai lo"):
        stage1.prepare_drafts(mk_batch(), [raw(img="x9")], modes, META, DV)
    d = stage1.prepare_drafts(mk_batch(), [raw(), raw(img="t1")], modes, META, DV)["drafts"]
    assert [x["annotation_id"] for x in d] == ["b001-d00000", "b001-d00001"]
    assert all(x[k] == META[k] for x in d for k in META) and d[0]["definition_version"] == 1


# ---------------------------------------------------------------- CVAT chuyen doi
def _ref_rle(m):                                          # cach cu scripts/cvat_roundtrip.py (T4 da dat) — doi chieu
    ys, xs = np.nonzero(m)
    l, t, r, b = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    runs, cur, n = [], 0, 0
    for v in m[t:b + 1, l:r + 1].astype(np.uint8).ravel():
        if v == cur:
            n += 1
        else:
            runs.append(n)
            cur, n = v, 1
    runs.append(n)
    return [float(x) for x in runs] + [float(l), float(t), float(r), float(b)]


@pytest.mark.parametrize("hole", [False, True])
def test_cvat_mask_roundtrip(hole):
    m = rect(5, 7, 30, 20)
    if hole:
        m[10:15, 10:20] = 0
    pts = stage1.cvat_mask_points(m)
    assert pts == _ref_rle(m)
    assert np.array_equal(stage1.cvat_points_mask(pts, H, W), m)
    with pytest.raises(Stage1Error, match="rong"):
        stage1.cvat_mask_points(np.zeros((H, W), np.uint8))


def test_cvat_shapes_hide_injected_and_meta():
    b = mk_batch()
    d = stage1.prepare_drafts(b, [raw(), raw(img="t1", mask=False)], {"crack": "drafts"}, META, DV)["drafts"]
    d = stage1.inject_errors(d, 0.5, 0, {i: (W, H) for i in b["images"]})
    sh = stage1.cvat_shapes(d, {"t0": 0, "t1": 1, "t2": 2})
    assert {s["type"] for s in sh} == {"mask", "rectangle"} and len(sh) == 3
    for s in sh:
        assert set(s["attributes"]) == {"annotation_id", "annotation_source"} and s["attributes"]["annotation_source"] == "model_draft"


def _flow(edit=None, add=None, delete=()):
    b = mk_batch()
    d = stage1.prepare_drafts(b, [raw(), raw(img="t1", box=(40, 20, 15, 15))], {"crack": "drafts"}, META, DV)["drafts"]
    sh = [s for s in stage1.cvat_shapes(d, {"t0": 0, "t1": 1, "t2": 2}) if s["attributes"]["annotation_id"] not in delete]
    if edit:
        edit(sh)
    sh += add or []
    out = stage1.from_cvat(b, d, sh, {0: "t0", 1: "t1", 2: "t2"}, {i: (W, H) for i in b["images"]}, DV, "andy")
    return b, d, out


def test_from_cvat_sources():
    def move(sh):
        sh[1]["points"] = stage1.cvat_mask_points(rect(42, 20, 15, 15))
    new = {"frame": 2, "label": "crack", "type": "rectangle", "points": [1.0, 1.0, 9.0, 9.0], "rotation": 0.0, "attributes": {}}
    _, _, out = _flow(edit=move, add=[new])
    src = {l["annotation_id"]: l["annotation_source"] for l in out["labels"]}
    assert src == {"b001-d00000": "draft_accepted", "b001-d00001": "draft_edited", "b001-h00000": "human_new"}
    lab = {l["annotation_id"]: l for l in out["labels"]}
    assert lab["b001-d00000"]["bbox"] == [10.0, 10.0, 20.0, 10.0] and lab["b001-d00000"]["mask_status"] == "verified"
    assert lab["b001-h00000"]["mask_status"] == "unknown" and lab["b001-h00000"]["unit_id"] == "u2"
    _, _, out = _flow(delete=("b001-d00001",))
    assert out["deleted"] == ["b001-d00001"]


def test_from_cvat_foreign_id():
    bad = {"frame": 0, "label": "crack", "type": "rectangle", "points": [1.0, 1.0, 9.0, 9.0], "rotation": 0.0,
           "attributes": {"annotation_id": "khac-1"}}
    with pytest.raises(Stage1Error, match="P0-3"):
        _flow(add=[bad])


# ---------------------------------------------------------------- T5
def _lab(img, cls, box, mask=True, aid=None, inj=False):
    return {"annotation_id": aid or f"{img}-{cls}-{box[0]}", "image_id": img, "class_id": cls, "bbox": list(box), "box": list(box),
            "mask_rle": encode_rle(rect(*box)) if mask else None, "injected_error": inj}


def test_t5_ops_cases():
    finals = [_lab("a", "crack", (10, 10, 20, 10)),            # ACCEPT
              _lab("a", "crack", (40, 30, 20, 20)),            # EDIT box (lech)
              _lab("b", "bent", (10, 10, 20, 10)),             # EDIT lop (nhap ghi crack)
              _lab("b", "crack", (50, 40, 10, 10)),            # ADD (sot)
              _lab("c", "crack", (10, 10, 20, 10))]            # invalid mask (nhap khong mask)
    drafts = [_lab("a", "crack", (10, 10, 20, 10)), _lab("a", "crack", (44, 33, 20, 20)),
              _lab("b", "crack", (10, 10, 20, 10)), _lab("b", "crack", (60, 0, 10, 10)),    # DELETE (thua)
              _lab("c", "crack", (10, 10, 20, 10), mask=False)]
    r = stage1.classify_ops(drafts, finals, ["crack", "bent"])["natural_draft"]
    assert r["crack"]["ACCEPT"] == 1 and r["crack"]["EDIT_box"] == 1 and r["crack"]["DELETE"] == 1
    assert r["bent"]["EDIT_class"] == 1 and r["crack"]["ADD"] == 1 and r["crack"]["invalid_mask"] == 1
    assert r["crack"]["EDIT_any"] == 2                          # cap da ghep = EDIT, khong DELETE + ADD


# ---------------------------------------------------------------- T9
def test_t9_injected_separate():
    good = _lab("a", "crack", (10, 10, 20, 10), aid="d0")
    inj = _lab("a", "crack", (50, 10, 20, 10), aid="x0", inj=True)
    r = stage1.classify_ops([good, inj], [dict(good)], ["crack"])
    assert r["natural_draft"]["crack"] == {"ACCEPT": 1}
    assert r["injected_error_audit"] == {"n": 1, "accepted_or_kept": 0, "deleted": 1}
    r = stage1.classify_ops([good, inj], [dict(good), dict(inj)], ["crack"])
    assert r["injected_error_audit"]["accepted_or_kept"] == 1 and r["natural_draft"]["crack"] == {"ACCEPT": 1}


def test_inject_rate_seed():
    b = mk_batch()
    d = stage1.prepare_drafts(b, [raw(img=f"t{i % 3}", box=(5 + i, 5, 10, 10)) for i in range(10)], {"crack": "drafts"}, META, DV)["drafts"]
    a = stage1.inject_errors(d, 0.2, 7, {i: (W, H) for i in b["images"]})
    assert sum(x["injected_error"] for x in a) == 2 and a == stage1.inject_errors(d, 0.2, 7, {i: (W, H) for i in b["images"]})
    assert all(x["mask_rle"] is None for x in a if x["injected_error"])


# ---------------------------------------------------------------- T6
def test_t6_checklist():
    cl = stage1.Checklist(["t0", "t1"], ["crack", "bent"])
    lab = [{"image_id": "t0", "class_id": "crack"}]
    with pytest.raises(Stage1Error, match="not_reviewed"):
        cl.close(lab)
    with pytest.raises(Stage1Error, match="ten nguoi"):
        cl.mark("t0", "bent", "no_object_confirmed", "")
    with pytest.raises(Stage1Error, match="khong hop le"):
        cl.mark("t0", "bent", "not_reviewed", "andy")
    cl.from_tags([{"frame": 0, "label": stage1.CHECKLIST_LABEL, "attributes": {"crack": "object_present", "bent": "no_object_confirmed"}},
                  {"frame": 1, "label": stage1.CHECKLIST_LABEL, "attributes": {"crack": "no_object_confirmed", "bent": "not_reviewed"}}],
                 {0: "t0", 1: "t1"}, "andy")
    with pytest.raises(Stage1Error, match="not_reviewed"):
        cl.close(lab)
    cl.mark("t1", "bent", "object_present", "andy")             # noi co nhung khong co nhan -> lech
    with pytest.raises(Stage1Error, match="lech"):
        cl.close(lab)
    cl.mark("t1", "bent", "no_object_confirmed", "andy")
    assert cl.close(lab)["t1|bent"] == {"status": "no_object_confirmed", "by": "andy"}


# ---------------------------------------------------------------- T7 + T8 + noi Stage 2
def _saved(w):
    b, d, out = _flow()
    cl = stage1.Checklist(list(b["images"]), ["crack"])
    for i, st in (("t0", "object_present"), ("t1", "object_present"), ("t2", "no_object_confirmed")):
        cl.mark(i, "crack", st, "andy")
    ops = stage1.classify_ops(d, out["labels"], ["crack"])
    return b, out, cl, stage1.save_reviewed(w["store"], b, out["labels"], cl, ops=ops)


def test_t7_reviewed_store(tmp_path):
    w = ready(tmp_path)
    b, out, cl, r = _saved(w)
    assert r["labels"] == 2 and not r["reused"] and "gold" not in r["path"].parts
    ops = stage1.classify_ops(stage1.prepare_drafts(b, [raw(), raw(img="t1", box=(40, 20, 15, 15))], {"crack": "drafts"}, META,
                                                    DV)["drafts"], out["labels"], ["crack"])
    assert stage1.save_reviewed(w["store"], b, out["labels"], cl, ops=ops)["reused"] is True       # goi lai y het -> khong loi
    labels, clean = stage1.load_reviewed(w["store"])
    assert {l["annotation_source"] for l in labels} == {"draft_accepted"} and clean == ["t2"]
    assert all(l["project_id"] == "pw" and l["draft_meta"]["model"] == "qwen3vl-2b" for l in labels)
    bad = [dict(out["labels"][0], annotation_source="model_draft")]
    with pytest.raises(Stage1Error, match="T7"):
        cl2 = stage1.Checklist(["t0"], ["crack"])
        cl2.mark("t0", "crack", "object_present", "andy")
        stage1.save_reviewed(w["store"], {**b, "batch_id": "b002", "images": {"t0": "tsha0"}}, bad, cl2)


def test_t7_no_overwrite(tmp_path):
    w = ready(tmp_path)
    b, out, cl, _ = _saved(w)
    moved = [dict(out["labels"][0], bbox=[11.0, 10.0, 20.0, 10.0])] + out["labels"][1:]
    with pytest.raises(Stage1Error, match="khong ghi de"):
        stage1.save_reviewed(w["store"], b, moved, cl)


def test_t8_enough_and_stage2_manifest(tmp_path):
    w = ready(tmp_path)
    _saved(w)
    labels, clean = stage1.load_reviewed(w["store"])
    rep = stage1.enough_report(labels, clean)
    assert rep["classes"]["crack"]["units"] == 2 and rep["classes"]["crack"]["flag"] == "REPORTABLE_LOW_N"
    assert w["log"].state("crack", 1) == "STAGE1_WITH_DRAFTS"            # khong tu chuyen
    stage1.record_enough(w["store"], w["log"], "crack", 1, rep, "andy", "du cho thu", "2 don vi — thu pipeline")
    assert w["log"].state("crack", 1) == "ENOUGH_LABELS"
    images = {f"t{i}": {"sha256": f"tsha{i}", "split": "train", "video": "v9", "seq": 100 * i, "units": [f"u{i}"]} for i in range(3)}
    images["t2"]["no_object_confirmed"] = True
    m = stage2.build_manifest(w["store"], w["log"], labels, images, {"image_sha256": set(), "units": set(), "frames": []},
                              buffer_frames=0)
    assert m["manifest"]["box_branch"]["images"] == ["t0", "t1", "t2"]
    assert sorted(m["manifest"]["mask_branch"]["images"]) == ["t0", "t1", "t2"]
    assert np.array_equal(decode_rle(labels[0]["mask_rle"]), rect(10, 10, 20, 10))
