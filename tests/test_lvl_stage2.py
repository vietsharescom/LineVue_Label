"""@verifies SRS-ST2-001 SRS-ST2-002 SRS-ST2-004 SRS-ST2-005 SRS-ST2-006 SRS-CS-003 SRS-CS-012 — LVL-FID-007 v1.1 T1–T14
(du an gia + model gia, khong GPU; T6 v1.1: G1 + point + co)."""
import hashlib

import numpy as np
import pytest
from _lvl_world import world
from test_lvl_decide import scored

from lvl import decide, stage2
from lvl.stage2 import Stage2Error

CFG = {"min_gain": 0.0, "gold_decision_max_reads": 5}


def enough(w, cls="crack"):
    eid, _ = scored(w)
    decide.record(w["log"], cls, 1, "YES", "andy", "thu", "box F1", eid)
    ev = w["store"].write_json("reports", f"enough_{cls}.json", {"n": 1}, class_id=cls, definition_version=1)
    w["log"].transition(cls, 1, "ENOUGH_LABELS", "andy", reason="du nhan", basis={"note": "du"}, evidence=[ev])


def lab(i, cls="crack", **kw):
    d = {"annotation_id": f"a{i}", "project_id": "pw", "image_id": f"t{i}", "unit_id": f"u{i}", "class_id": cls,
         "definition_version": 1, "bbox": [1, 1, 5, 5], "review_status": "reviewed", "annotation_source": "human_new",
         "mask_status": "verified", "mask_source": "human_cvat"}
    d.update(kw)
    return d


def imgs(n=4, clean=("c0",)):
    d = {f"t{i}": {"sha256": f"tsha{i}", "split": "train", "video": "v9", "seq": 100 * i, "units": [f"u{i}"]} for i in range(n)}
    for c in clean:
        d[c] = {"sha256": f"sha_{c}", "split": "train", "video": "v8", "seq": 0, "units": [], "no_object_confirmed": True}
    d["g0"] = {"sha256": "gsha0", "split": "val", "video": "v7", "seq": 0, "units": ["ug0"]}
    return d


PROT = {"image_sha256": {"gsha0"}, "units": {"ug0"}, "frames": [("v7", 0)]}


def pretrain(st, **kw):
    w = st.write_bytes("models", "pretrain/w.pth", b"weights")
    lf = st.write_bytes("models", "pretrain/LICENSE", b"Apache-2.0")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
    b = {"weights": str(w), "source_url": "https://example.org/rf-detr-seg-nano.pth", "version": "1.8.3", "sha256": sha(w),
         "license_file": str(lf), "license_file_sha256": sha(lf), "license_code": "Apache-2.0", "license_weights": "Apache-2.0",
         "allowed_for_client": True, "accepted_by": "Andy", "date": "2026-10-13"}
    b.update(kw)
    return b


class FakeAdapter:
    def __init__(self, st):
        self.st, self.calls = st, 0

    def train(self, man, init, seed, config):
        self.calls += 1
        self.st.write_bytes("models", f"fake/w{self.calls}.bin", f"w{self.calls}".encode())
        return {"weights_relpath": f"fake/w{self.calls}.bin", "conf_threshold": 0.4, "mask_match_iou": 0.5, "seconds": 1}


def man(w, labels=None, images=None, **kw):
    return stage2.build_manifest(w["store"], w["log"], labels or [lab(i) for i in range(4)], images or imgs(), PROT,
                                 buffer_frames=5, **kw)


# ---------------------------------------------------------------- T1 + P1-2
def test_t1_state_gate_and_stage2_per_class(tmp_path):
    w = world(tmp_path)
    with pytest.raises(Stage2Error, match="T1"):
        man(w)
    enough(w)
    m = man(w, labels=[lab(i) for i in range(3)] + [lab(3, cls="bent")])
    assert [c["class_id"] for c in m["manifest"]["classes"]] == ["crack"]       # bent chua ENOUGH_LABELS: khong vao danh sach lop
    r = stage2.train(w["store"], w["log"], m["manifest_hash"], FakeAdapter(w["store"]), pretrain=pretrain(w["store"]),
                     client_project=True, family="rfdetr_seg", seed=0, config={"epochs": 1}, by="claude")
    assert r["moved_to_stage2"] == ["crack"]
    assert w["log"].state("crack", 1) == "STAGE2" and w["log"].state("bent", 1) == "DEFINED"


# ---------------------------------------------------------------- T2
def test_t2_leak_checks(tmp_path):
    w = world(tmp_path)
    enough(w)
    im = imgs()
    im["t0"]["split"] = "val"
    with pytest.raises(Stage2Error, match="vai tro"):
        man(w, images=im)
    im = imgs()
    im["t1"]["sha256"] = "gsha0"                                      # doi ten nhung cung hash gold
    with pytest.raises(Stage2Error, match="hash gold"):
        man(w, images=im)
    im = imgs()
    im["t2"]["units"] = ["ug0"]                                       # don vi gold
    with pytest.raises(Stage2Error):
        man(w, images=im)
    im = imgs()
    im["t3"].update(video="v7", seq=3)                                # trong vung dem 5 khung cua khung gold
    with pytest.raises(Stage2Error, match="vung dem"):
        man(w, images=im)


# ---------------------------------------------------------------- T3 + T10 + T12
def test_t3_t10_t12_reviewed_and_mask_branch(tmp_path):
    w = world(tmp_path)
    enough(w)
    L = [lab(0), lab(1, review_status="draft"), lab(2, mask_status="unknown", mask_source=None),
         lab(3, mask_source="pseudo_sam3")]
    m = man(w, labels=L, near_duplicates=[("t0", "g0", 0.93)])["manifest"]
    assert m["dropped"]["not_reviewed"] == 1 and "a1" not in m["box_branch"]["annotations"]
    assert set(m["box_branch"]["images"]) == {"t0", "t2", "t3", "c0"}
    assert set(m["mask_branch"]["images"]) == {"t0", "c0"}             # unknown + pseudo_sam3 khong vao nhanh mask
    assert m["mask_branch"]["excluded_frames_mask_unknown"] == 2
    assert m["leakage_report"]["near_duplicate_warnings"] == 1        # chi canh bao


# ---------------------------------------------------------------- T4 + T14 (pretrain)
def test_t4_t14_pretrain_gate(tmp_path):
    w = world(tmp_path)
    st = w["store"]
    for bad in (dict(accepted_by=None), dict(sha256="0" * 64), dict(license_file_sha256="0" * 64),
                dict(allowed_for_client=False), dict(source_url="https://x/hydro_sim_rfdetr.pth"),
                dict(trained_on_project="khach_khac")):
        with pytest.raises(Stage2Error):
            stage2.check_pretrain(st, pretrain(st, **bad), client_project=True)
    assert stage2.check_pretrain(st, pretrain(st, allowed_for_client=False), client_project=False)["allowed_for_client"] is False


# ---------------------------------------------------------------- T5 + T13
def test_t5_t13_record_and_manifest_gate(tmp_path):
    w = world(tmp_path)
    enough(w)
    st = w["store"]
    m = man(w)
    ad = FakeAdapter(st)
    kw = dict(pretrain=pretrain(st), client_project=True, family="rfdetr_seg", seed=0, config={"epochs": 1}, by="claude")
    with pytest.raises(Stage2Error, match="T13"):
        stage2.train(st, w["log"], m["manifest"], ad, **kw)                # dict chua kiem -> tu choi
    with pytest.raises(Stage2Error, match="T13"):
        stage2.train(st, w["log"], "0" * 64, ad, **kw)
    r1 = stage2.train(st, w["log"], m["manifest_hash"], ad, **kw)
    r2 = stage2.train(st, w["log"], m["manifest_hash"], ad, **kw)
    assert r1["model_id"].endswith("/v1") and r2["model_id"].endswith("/v2")   # khong ghi de
    rec = st.read_json("models", "stage2/rfdetr_seg/v1/record.json")
    for k in ("manifest_hash", "pretrain", "seed", "config_hash", "weights_sha256", "conf_threshold", "mask_match_iou",
              "counts_by_class", "init"):
        assert rec[k] is not None
    with pytest.raises(Stage2Error, match="parent_model_id"):
        stage2.train(st, w["log"], m["manifest_hash"], ad, **{**kw, "init": "from_active_model"})
    p = st.path("models", f"stage2/manifests/{m['manifest_hash']}.json")
    p.write_text(p.read_text(encoding="utf-8").replace('"t0"', '"t9"'), encoding="utf-8")   # sua manifest sau khi kiem
    with pytest.raises(Stage2Error, match="T13"):
        stage2.train(st, w["log"], m["manifest_hash"], ad, **kw)


# ---------------------------------------------------------------- T6 (v1.1: G1 + point + co)
def _rle(y0, y1, x0, x1, H=100, W=300):
    from lvl import masks
    m = np.zeros((H, W), np.uint8)
    m[y0:y1, x0:x1] = 1
    return masks.canonical_rle(m)


def test_t6_output_contract():
    B = [{"frame_id": "f", "class_id": "crack", "box": (0, 0, 10, 10), "score": 0.9},
         {"frame_id": "f", "class_id": "crack", "box": (50, 50, 10, 10), "score": 0.8}]
    M = [{"frame_id": "f", "class_id": "crack", "mask_rle": _rle(1, 9, 1, 9), "score": 0.7},
         {"frame_id": "f", "class_id": "crack", "mask_rle": _rle(90, 95, 200, 205)}]
    r = stage2.combine_drafts(B, M, box_model_id="pw/box/v1", mask_model_id="pw/seg/v1")
    d0, d1 = r["drafts"]
    assert d0["draft_mask_status"] == "predicted" and d0["mask_model_id"] == "pw/seg/v1" and d0["box_model_id"] == "pw/box/v1"
    assert d0["point_source"] == "mask_ref" and 1 <= d0["point"][0] <= 9 and 1 <= d0["point"][1] <= 9
    assert d1["draft_mask_status"] == "none" and d1["mask_rle"] is None and d1["mask_model_id"] is None
    assert d1["point_source"] == "box_center" and d1["point"] == [55.0, 55.0]
    assert d0["obb_source"] == "mask" and d0["obb"]["w"] >= d0["obb"]["h"] > 0 and d1["obb"] is None   # A10
    assert r["unmatched_masks"] == 1


def test_t6_g1_long_mask_kept_whole():
    """Mask dai vuot box: khung bao mask IoU < 0,3 voi box nhung co diem anh trong box -> G1 ghep, giu tron mask; G0 (bbox) bo."""
    B = [{"frame_id": "f", "class_id": "crack", "box": (0, 40, 20, 20), "score": 0.9}]
    M = [{"frame_id": "f", "class_id": None, "mask_rle": _rle(45, 50, 0, 300)}]           # vet dai 300 px, box chi 20 px
    g1 = stage2.combine_drafts(B, M, box_model_id="b")["drafts"][0]
    assert g1["draft_mask_status"] == "predicted" and g1["mask_rle"] == M[0]["mask_rle"] and g1["match_mode"] == "pixels"
    g0 = stage2.combine_drafts(B, M, box_model_id="b", match_mode="bbox", match_iou=0.3)["drafts"][0]
    assert g0["draft_mask_status"] == "none"


def test_t6_g1_picks_most_pixels_and_flags():
    B = [{"frame_id": "f", "class_id": "crack", "box": (0, 0, 50, 50), "score": 0.9},
         {"frame_id": "f", "class_id": "crack", "box": (30, 0, 50, 50), "score": 0.8}]
    M = [{"frame_id": "f", "class_id": "crack", "mask_rle": _rle(0, 50, 0, 10)},           # 500 px trong box 0
         {"frame_id": "f", "class_id": "crack", "mask_rle": _rle(0, 50, 20, 60)}]          # 1.500 px trong box 0, chung box 1
    S = [{"frame_id": "f", "class_id": None, "mask_rle": _rle(0, 50, 0, 10)}]              # nhanh phu lech mask chinh box 0
    r = stage2.combine_drafts(B, M, box_model_id="b", second_masks=S, disagree_thr=0.5)
    d0, d1 = r["drafts"]
    assert d0["mask_rle"] == M[1]["mask_rle"] and d1["mask_rle"] == M[1]["mask_rle"]       # nhieu diem anh nhat, mot mask 2 box
    assert "MASK_SHARED" in d0["flags"] and "MASK_SHARED" in d1["flags"]
    assert "MASK_DISAGREE" in d0["flags"] and d0["mask_agreement_second"] == 0.0
    assert r["unmatched_masks"] == 1
    other = stage2.combine_drafts(B, [dict(M[1], class_id="bent")], box_model_id="b")["drafts"][0]
    assert other["draft_mask_status"] == "none"                                            # mask lop khac khong ghep


# ---------------------------------------------------------------- T7
def test_t7_count_new():
    L = [lab(0), lab(1), lab(2, image_id="t1"), lab(3, review_status="draft")]
    r = stage2.count_new(L, imgs(), since_annotations={"a0"}, triggers={"crack": 2, "bent": None})
    assert r["crack"]["new_independent_units"] == 2 and r["crack"]["new_reviewed_images"] == 1 and r["crack"]["due"]
    assert r["bent"]["due"] is False                                    # chua co so N (OPN-03) -> khong bao gio den han
    assert stage2.count_new(L, imgs(), {"a0", "a1"}, {"crack": 2})["crack"]["due"] is False


# ---------------------------------------------------------------- T8 + T9
def side(mid, counts, role="decision", ah="h1"):
    return {"model_id": mid, "gold": {c: {"annotation_hash": ah, "gold_role": role, "definition_version": 1} for c in counts},
            "counts": counts}


FR = {f"f{i}": f"u{i}" for i in range(10)}


def cnt(tp, fp, fn):
    return {f: (tp, fp, fn) for f in FR}


def test_t8_keep_rule(tmp_path):
    w = world(tmp_path)
    st = w["store"]
    good, bad = cnt(1, 0, 0), cnt(0, 1, 1)
    kw = dict(frames=FR, reason="ung vien cuoi", n_boot=200, cfg={"min_gain": 0.0, "gold_decision_max_reads": 50})
    with pytest.raises(Stage2Error, match="bat buoc"):
        stage2.evaluate_keep(st, cfg={"gold_decision_max_reads": 5}, frames=FR, candidate=side("c", {"crack": good}),
                             current=side("o", {"crack": bad}), class_groups={"crack": 9}, reason="x")
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": good}), current=side("o", {"crack": bad}),
                             class_groups={"crack": 9}, **kw)
    assert r["outcome"] == "KEPT" and r["metric"].startswith("box F1 @ IoU 0,3 co xet lop")
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": bad}), current=side("o", {"crack": good}),
                             class_groups={"crack": 9}, **kw)
    assert r["outcome"] == "REJECTED"
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": good}), current=side("o", {"crack": good}),
                             class_groups={"crack": 9}, **kw)
    assert r["outcome"] == "INCONCLUSIVE"
    # lop it nhom giam -> bao INSUFFICIENT, khong phu quyet; lop du nhom tang -> gop quyet
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": good, "bent": bad}), current=side("o", {"crack": bad, "bent": good}),
                             class_groups={"crack": 9, "bent": 2}, **kw)
    assert r["classes"]["bent"]["status"] == "INSUFFICIENT_CLASS_EVIDENCE"
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": good, "bent": bad}), current=side("o", {"crack": bad, "bent": good}),
                             class_groups={"crack": 9, "bent": 9}, **kw)
    assert r["outcome"] == "REJECTED" and r["classes"]["bent"]["status"] == "WORSE"
    assert stage2.evaluate_keep(st, candidate=side("c", {"crack": good}), current=None, class_groups={}, **kw)["outcome"] == "NO_VALID_BASELINE"
    with pytest.raises(Stage2Error, match="khac gold"):
        stage2.evaluate_keep(st, candidate=side("c", {"crack": good}), current=side("o", {"crack": bad}, ah="h2"),
                             class_groups={"crack": 9}, **kw)
    base = {**side("o", {"crack": bad}), "kind": "stage1_baseline"}
    with pytest.raises(Stage2Error, match="P0-1"):
        stage2.evaluate_keep(st, candidate=side("c", {"crack": good}), current=base, class_groups={"crack": 9}, **kw)
    r = stage2.evaluate_keep(st, candidate=side("c", {"crack": good}),
                             current={**base, "baseline_frozen": True, "selected_on": "decision gold"}, class_groups={"crack": 9}, **kw)
    assert "khong phai danh gia doc lap" in r["limitation"]
    ev = stage2.record_keep(st, w["log"], r, "claude")
    assert ev["to"] == "MODEL_KEPT" and stage2.active_model(w["log"]) == "c"
    rj = stage2.evaluate_keep(st, candidate=side("d", {"crack": bad}), current=side("c", {"crack": good}),
                              class_groups={"crack": 9}, **kw)
    stage2.record_keep(st, w["log"], rj, "claude")
    assert stage2.active_model(w["log"]) == "c"                         # REJECTED khong doi active_model


def test_t9_gold_reads_and_test_closed(tmp_path):
    w = world(tmp_path)
    st = w["store"]
    kw = dict(frames=FR, reason="ung vien cuoi", n_boot=50, class_groups={"crack": 9})
    with pytest.raises(Stage2Error, match="T9"):
        stage2.evaluate_keep(st, cfg=CFG, candidate=side("c", {"crack": cnt(1, 0, 0)}, role="holdout"),
                             current=side("o", {"crack": cnt(0, 1, 1)}), **kw)
    for _ in range(2):
        stage2.evaluate_keep(st, cfg={"min_gain": 0.0, "gold_decision_max_reads": 2}, candidate=side("c", {"crack": cnt(1, 0, 0)}),
                             current=side("o", {"crack": cnt(0, 1, 1)}), **kw)
    assert stage2.gold_reads(st) == 2
    with pytest.raises(Stage2Error, match="gold_decision_max_reads"):
        stage2.evaluate_keep(st, cfg={"min_gain": 0.0, "gold_decision_max_reads": 2}, candidate=side("c", {"crack": cnt(1, 0, 0)}),
                             current=side("o", {"crack": cnt(0, 1, 1)}), **kw)


# ---------------------------------------------------------------- T11 + T14 (lop chua STAGE2)
def test_t11_drafts_enabled(tmp_path):
    w = world(tmp_path)
    enough(w)
    m = man(w)
    stage2.train(w["store"], w["log"], m["manifest_hash"], FakeAdapter(w["store"]), pretrain=pretrain(w["store"]),
                 client_project=True, family="rfdetr_seg", seed=0, config={}, by="claude")
    log = w["log"]
    assert not stage2.drafts_enabled(log, "crack", 1)                                     # giu model khong tu bat nhap
    assert not stage2.drafts_enabled(log, "crack", 1, {"class_id": "crack", "verdict": "slower"})
    assert stage2.drafts_enabled(log, "crack", 1, {"class_id": "crack", "verdict": "faster_same_quality"})
    assert not stage2.drafts_enabled(log, "bent", 1, {"class_id": "bent", "verdict": "faster_same_quality"})   # chua STAGE2


# ---------------------------------------------------------------- T14
def test_t14_client_isolation(tmp_path):
    w = world(tmp_path)
    enough(w)
    with pytest.raises(Stage2Error, match="T14"):
        man(w, labels=[lab(0), lab(1, project_id="khach_khac")])
    m = man(w)
    assert m["path"].is_relative_to(w["store"].root)                     # manifest trong namespace du an
