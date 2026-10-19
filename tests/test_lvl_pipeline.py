"""@verifies SRS-P1-005 SRS-P1-006 SRS-P1-007 — LVL-FID-008 v1.0 P1-P9, P10 (a / b), P11 (du an gia, nguon nhap gia,
CVAT gia, adapter train gia — khong GPU, khong CVAT that; P10 c / P12 = thu that)."""
import json

import pytest
from _lvl_world import H, W, rect, world
from test_lvl_decide import scored
from test_lvl_stage2 import FR, FakeAdapter, cnt, imgs, pretrain, side

from lvl import class_card, decide, pipeline, stage1
from lvl.class_card import CardError
from lvl.geometry import encode_rle
from lvl.pipeline import Blocked, Pipeline, PipelineError, RecoveryRequired
from lvl.stage1 import Stage1Error

BY = "Andy Phan"
PROT = {"image_sha256": {"gsha0", "sha0", "sha1"}, "units": {"ug0"}}
BATCH_IMGS = {f"t{i}": {"sha256": f"tsha{i}", "split": "train", "units": [f"u{i}"]} for i in range(3)}
SIZES = {f"t{i}": (W, H) for i in range(3)}
META = {"model": "qwen3vl-4b", "revision": "r1", "prompt_version": "p1", "config_hash": "c1", "sam_version": "sam3"}


class FakeSource:
    def __init__(self, bad_sha=False):
        self.bad = bad_sha

    def drafts(self, batch, classes):
        out = [{"image_id": i, "image_sha256": "xxx" if self.bad else batch["images"][i], "class_id": "crack",
                "box": [10.0, 10.0, 20.0, 10.0], "mask_rle": encode_rle(rect(10, 10, 20, 10)), "score": 0.7,
                "score_kind": "sam3_iou_pred", "source_run_id": "run-gia"} for i in ("t0", "t1")]
        return out, dict(META)


class _Task:
    def __init__(self, i, name):
        self.id, self.name = i, name


class FakeClient:
    def __init__(self):
        self.tasks = self
        self._t = []

    def list(self):
        return list(self._t)


@pytest.fixture
def cvat(monkeypatch):
    """push_task / pull_task gia: nguoi giu nguyen nhap + danh checklist (crack co o t0 / t1, bent khong o dau)."""
    st = {"shapes": None, "pushed": 0}

    def push(client, name, paths, classes, shapes):
        st["pushed"] += 1
        st["shapes"] = shapes
        client._t.append(_Task(100 + st["pushed"], name))
        return {"task_id": 100 + st["pushed"], "frames": [str(p) for p in paths]}

    def pull(client, task_id):
        tags = [{"frame": k, "label": stage1.CHECKLIST_LABEL,
                 "attributes": {"crack": "object_present" if k < 2 else "no_object_confirmed", "bent": "no_object_confirmed"}}
                for k in range(3)]
        return {"shapes": [dict(s) for s in st["shapes"]], "tags": tags}
    monkeypatch.setattr(stage1, "push_task", push)
    monkeypatch.setattr(stage1, "pull_task", pull)
    return st


def ready(tmp_path):
    w = world(tmp_path)
    eid, _ = scored(w)
    decide.record(w["log"], "crack", 1, "YES", BY, "nhap du tot", "box F1", eid)
    return w, Pipeline(w["store"], w["log"], w["cfg"])


def to_cvat(w, pl, client):
    pl.batch("b001", BATCH_IMGS, PROT, BY)
    pl.draft("b001", FakeSource(), BY)
    pl.push("b001", client, {i: f"{i}.jpg" for i in BATCH_IMGS}, BY)


# ---------------------------------------------------------------- P1 cong
def test_p1_blocked_no_state_change(tmp_path):
    w, pl = ready(tmp_path)
    n = len(w["log"].events)
    with pytest.raises(Blocked, match="chua co nhan"):
        pl.enough("crack", BY, "thu", "x")
    with pytest.raises(Blocked, match="ENOUGH_LABELS"):
        pl.train(FakeAdapter(w["store"]), images={}, protected={}, buffer_frames=0, pretrain={}, family="f", seed=0, config={},
                 by=BY, client_project=False)
    with pytest.raises(Blocked, match="chua co lo"):
        pl.draft("b404", FakeSource(), BY)
    assert len(w["log"].events) == n and not w["store"].path("models", "stage2").exists()
    rows = [r for r in pl.runs.rows() if r["event"] == "ended"]
    assert [r["exit"] for r in rows] == ["blocked"] * 3


def test_p1_batch_needs_decision(tmp_path):
    w = world(tmp_path)
    with pytest.raises(Blocked, match="o 5"):
        Pipeline(w["store"], w["log"], w["cfg"]).batch("b001", BATCH_IMGS, PROT, BY)


# ---------------------------------------------------------------- P2 khong tu quyet
@pytest.mark.parametrize("call", [
    lambda pl: pl.enough("crack", "", "ly do", "x"),
    lambda pl: pl.enough("crack", BY, "  ", "x"),
    lambda pl: pl.decide("crack", "YES", "", "r", "b", "e"),
    lambda pl: pl.keep(cfg={}, frames={}, candidate={}, current=None, class_groups={}, reason="r", by=""),
    lambda pl: pl.enable("crack", "m", {}, "", "r"),
    lambda pl: pl.import_expert("x", [], "", "r"),
])
def test_p2_person_required(tmp_path, call):
    _, pl = ready(tmp_path)
    with pytest.raises(PipelineError, match="P2"):
        call(pl)


# ---------------------------------------------------------------- P3 chay lai
def test_p3_rerun_skips_and_changed_input_reruns(tmp_path):
    w, pl = ready(tmp_path)
    a = pl.batch("b001", BATCH_IMGS, PROT, BY)
    n = len(w["log"].events)
    b = pl.batch("b001", BATCH_IMGS, PROT, BY)
    assert not a["skipped"] and b["skipped"] and len(w["log"].events) == n
    pl.draft("b001", FakeSource(), BY)
    assert pl.draft("b001", FakeSource(), BY)["skipped"]
    assert not pl.draft("b001", FakeSource(), BY, inject_rate=0.5, seed=1, sizes=SIZES)["skipped"]     # doi cau hinh -> chay moi
    other = {**BATCH_IMGS, "t3": {"sha256": "tsha3", "split": "train", "units": ["u3"]}}
    with pytest.raises(PipelineError, match="khong ghi de"):
        pl.batch("b001", other, PROT, BY)


# ---------------------------------------------------------------- P4 truy vet
def test_p4_runlog_trace(tmp_path, cvat):
    w, pl = ready(tmp_path)
    to_cvat(w, pl, FakeClient())
    st = [r for r in pl.runs.rows() if r["event"] == "started"]
    en = {r["run_id"]: r for r in pl.runs.rows() if r["event"] == "ended"}
    for r in st:
        assert r["key"] and r["pipeline_version"] == pipeline.PIPELINE_VERSION and "git_commit" in r and r["by"] == BY
        assert en[r["run_id"]]["exit"] == "ok" and en[r["run_id"]]["outputs"]
    d = w["store"].read_json("data", "drafts/b001.json")
    assert d["meta"]["model"] == "qwen3vl-4b" and all(x["source_run_id"] == "run-gia" and x["score_kind"] for x in d["drafts"])


# ---------------------------------------------------------------- P5 nguon nhap
def test_p5_linevue_blocked_and_stored_source(tmp_path):
    with pytest.raises(Blocked, match="W6"):
        pipeline.LineVueStage0Source().drafts({}, ["x"])
    p = tmp_path / "sam3_exp008_x.jsonl"
    rows = [{"type": "header", "run_id": "exp008_qwen3vl_4b"},
            {"image_id": "t0", "input_image_hash": "tsha0", "mask_status": "valid", "mask_aabb": "[10.0, 10.0, 20.0, 10.0]",
             "mask_rle": str(encode_rle(rect(10, 10, 20, 10))), "sam3_iou_score": "0.69"},
            {"image_id": "t1", "input_image_hash": "tsha1", "mask_status": "invalid", "mask_aabb": "[0, 0, 1, 1]",
             "mask_rle": "None", "sam3_iou_score": "0.1"},
            {"image_id": "g9", "input_image_hash": "gsha0", "mask_status": "valid", "mask_aabb": "[0, 0, 1, 1]",
             "mask_rle": "None", "sam3_iou_score": "0.1"}]
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    src = pipeline.StoredSam3Source({"crack": str(p)}, META)
    d, meta = src.drafts({"images": {"t0": "tsha0", "t1": "tsha1"}}, ["crack"])
    assert [x["image_id"] for x in d] == ["t0"] and d[0]["image_sha256"] == "tsha0" and d[0]["source_run_id"] == "exp008_qwen3vl_4b"
    assert d[0]["score_kind"] == "sam3_iou_pred" and meta["evidence_level"] == "experiment_dev20"
    # P3: doi tep du doan (cung lop) -> lan chay moi, khong bo qua nham
    w, pl = ready(tmp_path / "w")
    pl.batch("b001", BATCH_IMGS, PROT, BY)
    assert not pl.draft("b001", pipeline.StoredSam3Source({"crack": str(p)}, META), BY)["skipped"]
    p2 = tmp_path / "sam3_khac.jsonl"
    p2.write_text("\n".join(json.dumps(r) for r in rows[:2]) + "\n", encoding="utf-8")
    assert not pl.draft("b001", pipeline.StoredSam3Source({"crack": str(p2)}, META), BY)["skipped"]
    assert pl.draft("b001", pipeline.StoredSam3Source({"crack": str(p2)}, META), BY)["skipped"]


# ---------------------------------------------------------------- P7 tron vong + P6 status
def test_p7_full_loop_and_p6_status(tmp_path, cvat):
    w, pl = ready(tmp_path)
    nxt = lambda: {r["class_id"]: r["next"] for r in pl.status()["classes"]}          # noqa: E731
    assert nxt() == {"crack": "batch -> draft -> push", "bent": "gold (Andy gan + xac nhan)"}
    client = FakeClient()
    to_cvat(w, pl, client)
    assert nxt()["crack"].startswith("Andy sua CVAT") and pl.status()["cvat_tasks"][0]["pulled"] is False
    r = pl.pull("b001", client, SIZES, BY, timing={"minutes": 3})
    assert r["labels"] == 2 and nxt()["crack"].startswith("enough")
    assert pl.pull("b001", client, SIZES, BY)["skipped"]                                   # P8: pull lap khong nhan doi
    pl.enough("crack", BY, "du cho pilot", "2 don vi")
    assert nxt()["crack"] == "train"
    st = w["store"]
    images = imgs(3, clean=())
    images["t2"]["no_object_confirmed"] = True
    tr = pl.train(FakeAdapter(st), images=images, protected={"image_sha256": set(), "units": set(), "frames": []}, buffer_frames=0,
                  pretrain=pretrain(st), family="fake", seed=0, config={"e": 1}, by=BY, client_project=False)
    mid = tr["model_id"]
    assert tr["moved_to_stage2"] == ["crack"] and tr["origins"] == ["pipeline"] and nxt()["crack"].startswith("keep")
    k = pl.keep(cfg={"min_gain": 0.0, "gold_decision_max_reads": 50}, frames=FR, candidate=side(mid, {"crack": cnt(1, 0, 0)}),
                current=side("o", {"crack": cnt(0, 1, 1)}), class_groups={"crack": 9}, reason="ung vien 1", by=BY, n_boot=100)
    assert k["outcome"] == "KEPT" and nxt()["crack"].startswith("do thoi gian")
    with pytest.raises(Blocked, match="faster_same_quality"):
        pl.enable("crack", mid, {"class_id": "crack", "verdict": "slower"}, BY, "thu")
    pl.enable("crack", mid, {"class_id": "crack", "verdict": "faster_same_quality"}, BY, "pilot 2b")
    s = pl.status()
    assert s["classes"][0]["enabled_model"] == mid and nxt()["crack"].startswith("due")
    assert pl.due({"crack": 1})["crack"]["new_independent_units"] == 0


# ---------------------------------------------------------------- Q7 / Q8 nguon su kien + nhan
def test_origin_experiment_and_expert_import(tmp_path, cvat):
    w, pl = ready(tmp_path)
    pl.import_experiment("LVL-EXP-010", "KEEP_O16", {"exp010_s0": "KEPT"}, BY, "nhap lich su (Q7)")
    s = pl.status()
    assert s["experiment"][0]["exp_id"] == "LVL-EXP-010" and s["models"] == []                # khong thanh MODEL_*
    with pytest.raises(Blocked, match="experiment khong mo cong"):
        pl.enable("crack", "exp010_s0", {"class_id": "crack", "verdict": "faster_same_quality"}, BY, "thu")
    lab = {"annotation_id": "e1", "image_id": "t2", "unit_id": "u2", "class_id": "crack", "definition_version": 1,
           "bbox": [1, 1, 5, 5], "mask_status": "unknown"}
    pl.import_expert("hydro_train_v3", [lab], BY, "Q8 QD 63")
    labs, _ = pl.labels()
    assert labs[0]["origin"] == "expert_import" and pl.status()["classes"][0]["labels"] == {"pipeline": 0, "expert_import": 1}
    with pytest.raises(PipelineError, match="khong ghi de"):
        pl.import_expert("hydro_train_v3", [lab, lab], BY, "lan 2")
    # label_revision: sua lai nhan da train -> tinh la moi (o 15)
    pl.import_expert("sua_lai", [dict(lab, label_revision=1)], BY, "sua")
    assert pl.due({"crack": 1})["crack"]["new_positive_objects"] == 2


# ---------------------------------------------------------------- P8 phuc hoi + dong thoi + push timeout
def test_p8_recovery_concurrency_push_reuse(tmp_path, cvat):
    w, pl = ready(tmp_path)
    client = FakeClient()
    to_cvat(w, pl, client)
    pl.runs._write({"event": "started", "run_id": "dut", "step": "pull", "class_id": None, "key": "k", "at": "t"})
    assert pl.status()["project"]["recovery_required"][0]["run_id"] == "dut"
    with pytest.raises(RecoveryRequired):
        pl.pull("b001", client, SIZES, BY)
    assert pl.pull("b001", client, SIZES, BY, recover=True)["labels"] == 2
    assert any(r.get("run_id") == "dut" and r.get("exit") == "abandoned" for r in pl.runs.rows())
    # push timeout: task da tao tren server nhung so khong ghi -> lan sau dung lai, khong tao trung
    pl.draft("b001", FakeSource(), BY, inject_rate=0.5, seed=3, sizes=SIZES)
    assert pl.push("b001", client, {i: f"{i}.jpg" for i in BATCH_IMGS}, BY)["reused"] is True and cvat["pushed"] == 1
    # 2 lenh cung luc
    pl.runs.lock.write_text("x")
    with pytest.raises(PipelineError, match="ban"):
        pl.batch("b002", BATCH_IMGS, PROT, BY)
    pl.runs.lock.unlink()


# ---------------------------------------------------------------- P9 chong ro Gold (test am)
def test_p9_gold_leak_blocked(tmp_path):
    w, pl = ready(tmp_path)
    renamed = {"anh_moi": {"sha256": "sha0", "split": "train", "units": ["uX"]}}             # anh gold f0 doi ten / copy
    with pytest.raises(Stage1Error, match="DUNG"):
        pl.batch("b009", renamed, PROT, BY)
    hold = {"h1": {"sha256": "hsha", "split": "hold", "units": ["uh"]}}
    with pytest.raises(Stage1Error, match="DUNG"):
        pl.batch("b010", hold, PROT, BY)
    pl.batch("b001", BATCH_IMGS, PROT, BY)
    with pytest.raises(Stage1Error, match="gan nham"):                                     # nhap mang hash anh khac lo
        pl.draft("b001", FakeSource(bad_sha=True), BY)
    assert not w["store"].path("data", "drafts/b001.json").exists()


# ---------------------------------------------------------------- P10 (a) hinh hoc + (b) cau hinh theo du an
def test_p10_geometry_edges_multi():
    m = rect(0, 0, 10, 8)                                                                  # cham goc tren trai
    m2 = rect(W - 12, H - 6, 12, 6)                                                        # cham goc duoi phai
    for x in (m, m2):
        assert (stage1.cvat_points_mask(stage1.cvat_mask_points(x), H, W) == x).all()
    b = stage1.check_batch("b1", {"t0": {"sha256": "s0", "split": "train", "units": ["u0"]}}, {})
    d = stage1.prepare_drafts(b, [{"image_id": "t0", "image_sha256": "s0", "class_id": "crack", "box": bx, "mask_rle": encode_rle(mm)}
                                  for bx, mm in (([0, 0, 10, 8], m), ([W - 12, H - 6, 12, 6], m2))], {"crack": "drafts"}, META,
                              {"crack": 1})["drafts"]
    out = stage1.from_cvat(b, d, stage1.cvat_shapes(d, {"t0": 0}), {0: "t0"}, {"t0": (W, H)}, {"crack": 1}, BY)
    assert [l["annotation_source"] for l in out["labels"]] == ["draft_accepted"] * 2
    assert out["labels"][1]["bbox"] == [float(W - 12), float(H - 6), 12.0, 6.0]


def test_p10_task_per_project(tmp_path, cvat):
    w, pl = ready(tmp_path)
    to_cvat(w, pl, FakeClient())
    rec = w["store"].read_json("reports", "pipeline/cvat/b001.json")
    assert rec["task_name"] == "pw-b001" and rec["classes"] == ["crack", "bent"]
    names = [l["name"] for l in stage1.cvat_labels_spec(rec["classes"])]
    assert names == ["crack", "bent", stage1.CHECKLIST_LABEL]


# ---------------------------------------------------------------- P11 taxonomy
def card(status="candidate", n_pos=3, n_neg=1, **kw):
    c = {"class_id": "deposit", "name": "Deposit", "onto_id": "CABLE-SURF-DEP-001", "status": status,
         "localization_prompt_type": "box", "definition_version": 1, "prompt_version": 1, "acceptance_rule": "unknown",
         "inclusion_criteria": ["vet nau bam"], "anchors": [{"anchor_id": f"a{i}", "unit": f"u{i}", "source_license": "customer"}
                                                             for i in range(n_pos)],
         "negative_examples": [{"anchor_id": f"n{i}"} for i in range(n_neg)]}
    c.update(kw)
    return c


def test_p11_taxonomy_events(tmp_path):
    w, _ = ready(tmp_path)
    log = w["log"]
    class_card.record_card_event(log, "CLASS_CARD_CREATED", card(), BY, "project_owner", "tu discover", cluster_id="cl-7")
    with pytest.raises(CardError, match="bang chung"):
        class_card.record_card_event(log, "CLASS_CARD_PROVISIONAL", card("provisional", n_pos=2), BY, "project_owner", "xem anh",
                                     old=card())
    ev = class_card.record_card_event(log, "CLASS_CARD_PROVISIONAL", card("provisional"), BY, "project_owner", "xem anh", old=card())
    assert ev["cluster_id"] is None and ev["card_status"] == "provisional" and ev["card_class_id"] == "deposit"
    assert log.state("crack", 1) == "STAGE1_WITH_DRAFTS"                                   # su kien taxonomy khong doi trang thai lop
    with pytest.raises(CardError, match="technical_expert"):
        class_card.record_card_event(log, "CLASS_CARD_APPROVED", card("approved"), BY, "project_owner", "duyet", old=card("provisional"))
    with pytest.raises(CardError, match="bang chung"):                                     # du tham quyen, thieu tu vung + technical_approval
        class_card.record_card_event(log, "CLASS_CARD_APPROVED", card("approved"), "Chuyen gia", "technical_expert", "duyet",
                                     old=card("provisional"), onto_ids=["CABLE-SURF-DEP-001"])
    log2 = type(log)(w["store"], w["cfg"])                                                  # doc lai: chuoi hash con nguyen
    assert sum(1 for e in log2.events if str(e.get("kind", "")).startswith("CLASS_CARD")) == 2
    assert log2.events[-1]["kind"] == "CLASS_CARD_PROVISIONAL"
    assert not class_card.deliverable(card("provisional")) and class_card.deliverable(card("approved"))
    with pytest.raises(CardError, match="phien ban"):
        class_card.record_card_event(log, "CLASS_CARD_RENAMED", card(acceptance_rule="nonconforming_if_x"), BY, "project_owner",
                                     "doi", old=card())
