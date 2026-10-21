"""@verifies SRS-P1-005 SRS-P1-006 SRS-P1-007 — LVL-FID-008 v1.1 P1-P9, P10 (a / b), P11, P13-P16 (du an gia, nguon nhap gia,
CVAT gia, adapter train gia — khong GPU, khong CVAT that; P10 c / P12 = thu that). P13-P16 + 2 test GPT (CONS-036 §2d P0-3)
= tieu chi A5 cua LVL-EXP-039: phai xanh TRUOC buoc GPU."""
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


# ---------------------------------------------------------------- P23 / P27 (v1.2 §3.10g) huy lan chay do
def test_p23_cancel_keeps_evidence(tmp_path):
    w, pl = ready(tmp_path)
    st = w["store"]
    pl.runs._write({"event": "started", "run_id": "ce48d368abcd", "step": "train", "class_id": None, "key": "k", "at": "t"})
    tmp = st.path("models", "stage2/runs/rf_s0")
    tmp.mkdir(parents=True)
    (tmp / "checkpoint.pth").write_bytes(b"w")
    log = st.path("reports", "pipeline/train.log")
    log.write_text("log goc", encoding="utf-8")
    n_ev = len(w["log"].events)
    with pytest.raises(PipelineError, match="--by"):
        pl.cancel("ce48d368", "", "x")
    with pytest.raises(PipelineError, match="CANCEL|xoa dau ra tam|khong xoa"):
        pl.cancel("ce48d368", BY, "dung", delete=["reports/pipeline"])
    with pytest.raises(PipelineError, match="khop 0"):
        pl.cancel("zzz", BY, "dung")
    r = pl.cancel("ce48d368", BY, "Andy dung #1239", delete=["models/stage2/runs/rf_s0"], logs=[str(log)])
    assert r["run_id"] == "ce48d368abcd" and r["deleted_files"] == 1 and not tmp.exists() and log.exists()
    row = [x for x in pl.runs.rows() if x.get("exit") == "cancelled"][0]
    assert row["by"] == BY and row["deleted"][0]["sha256"] and row["logs"] == [str(log)]
    assert len(w["log"].events) == n_ev                                   # khong su kien trang thai
    s = pl.status()["project"]
    assert s["recovery_required"] == [] and s["run_outcomes"]["cancelled"] == 1
    with pytest.raises(PipelineError, match="da ended"):
        pl.cancel("ce48d368", BY, "lan 2")


def test_p27_run_outcomes_distinct(tmp_path):
    w, pl = ready(tmp_path)
    with pytest.raises(Blocked):
        pl.enough("crack", BY, "thu", "x")
    pl.batch("b001", BATCH_IMGS, PROT, BY)
    o = pl.run_outcomes()
    assert o["blocked"] == 1 and o["completed"] == 1 and o["failed"] == 0 and o["cancelled"] == 0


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


# ---------------------------------------------------------------- v1.1 §3.9 (P13-P16) — tieu chi A5 LVL-EXP-039
PILOT = {"mode": "pilot_pipeline_validation", "note": "P12 tich hop"}
REC = {"conf_threshold": 0.35, "mask_match_iou": 0.3, "seed": 0, "config": {"epochs": 15}, "thresholds_chosen_on": "train-val"}


def stage2_ready(tmp_path, cvat):
    """Lop crack qua Stage 1 that (gia) -> enough co co pilot -> nhap model thi nghiem."""
    w, pl = ready(tmp_path)
    client = FakeClient()
    to_cvat(w, pl, client)
    pl.pull("b001", client, SIZES, BY)
    pl.enough("crack", BY, "P12 tich hop", PILOT)
    wt = tmp_path / "box_s0.pth"
    wt.write_bytes(b"trong so gia")
    r = pl.import_model(exp_id="LVL-EXP-010", family="rfdetr_m2f", weights={"box": str(wt)}, record=REC,
                        trained_on="TRAIN v3 nhan chuyen gia — khong gom nhan pipeline", by=BY, reason="QD 70")
    return w, pl, client, r["model_id"]


def keep_it(pl, mid, groups):
    return pl.keep(cfg={"min_gain": 0.0, "gold_decision_max_reads": 50}, frames=FR, candidate=side(mid, {"crack": cnt(1, 0, 0)}),
                   current=side("o", {"crack": cnt(0, 1, 1)}), class_groups={"crack": groups}, reason="pilot", by=BY, n_boot=100,
                   scope="pipeline_pilot", claim="development_evidence_only")


def test_p28_keep_purpose_and_gold_final_once(tmp_path, cvat):
    """v1.2 §3.10a (QD 82 / 83): keep_candidate chi gold_dev, final_evaluate chi gold_final + cau hinh khoa, mot lan."""
    w, pl, client, mid = stage2_ready(tmp_path, cvat)
    units = {"d0": "ud0", "h0": "uh0"}
    pl.set_roles("gold_dev", "andy_v1", {"d0": "s"}, units, BY, "gold_andy", split_version="v4")
    pl.set_roles("gold_final", "final_v1", {"h0": "s2"}, units, BY, "tach hold", split_version="v4")
    conf = {"source": "linevue_region", "prep": {"crop": "cable_mask"}, "prompt": "p1", "model": "m", "revision": "r",
            "sam3": {"resize_mode": "squash_1008"}}
    ch = pl.lock_config(conf, {"p_min": 0.5, "r_min": 0.3, "kind": "pilot_threshold"}, "final_v1", BY, "chon tren gold_dev")["config_hash"]
    kw = dict(cfg={"min_gain": 0.0, "gold_decision_max_reads": 50}, frames=FR, candidate=side(mid, {"crack": cnt(1, 0, 0)}),
              current=side("o", {"crack": cnt(0, 1, 1)}), class_groups={"crack": 9}, by=BY, n_boot=100)
    with pytest.raises(Blocked, match="keep_candidate chi dung gold_dev"):
        pl.keep(**kw, reason="sai gold", purpose="keep_candidate", gold_role="gold_final", gold_version="final_v1", config_hash=ch)
    pl.keep(**kw, reason="chon tren dev", purpose="keep_candidate", gold_role="gold_dev", gold_version="andy_v1")
    pl.keep(**kw, reason="danh gia cuoi", purpose="final_evaluate", gold_role="gold_final", gold_version="final_v1", config_hash=ch)
    with pytest.raises(Blocked, match="lan 2"):
        pl.keep(**kw, reason="cham lai", purpose="final_evaluate", gold_role="gold_final", gold_version="final_v1", config_hash=ch)
    d = pl.status()["project"]["data_roles"]
    assert d["roles"] == {"gold_dev": 1, "gold_final": 1} and len(d["gold_final_scored"]) == 1
    kept = [e for e in w["log"].events if e.get("keep_purpose")]
    assert {e["keep_purpose"] for e in kept} == {"keep_candidate", "final_evaluate"}


def region_file(tmp_path, model="Qwen/Qwen3-VL-4B-Instruct"):
    import json as _j
    p = tmp_path / "region.jsonl"
    rows = [{"type": "header", "model": model}] + [
        {"image_id": i, "image_sha256": BATCH_IMGS[i]["sha256"], "class_id": stage1.REGION, "box": [10.0, 10.0, 20.0, 10.0],
         "mask_rle": encode_rle(rect(10, 10, 20, 10)), "score": None, "score_kind": "qwen_region", "source_run_id": "reg-1",
         "merged_from": [{"tile": 0}], "prep_hash": "ph", "degraded": False, "model": model} for i in ("t0", "t1")]
    p.write_text("\n".join(_j.dumps(r) for r in rows), encoding="utf-8")
    return p


def test_p19_region_drafts_cvat_vung_nghi_and_p25_model(tmp_path, cvat):
    """v1.2 §3.10c: nhap khong lop -> CVAT `vung_nghi`; pull chan khi con; Andy gan lop -> nhan co lop, dem REGION_ASSIGNED;
    P25: du doan cua model khac cau hinh -> blocked."""
    w, pl = ready(tmp_path)
    client = FakeClient()
    pl.batch("b001", BATCH_IMGS, PROT, BY)
    conf = {"source": "linevue_region", "prep": {"crop": "cable_mask"}, "prompt": "p1", "model": "Qwen/Qwen3-VL-4B-Instruct",
            "revision": "r", "sam3": {"resize_mode": "squash_1008"}}
    ch = pl.lock_config(conf, {"p_min": 0.5, "r_min": 0.3, "kind": "pilot_threshold"}, "andy_v1", BY, "chon A3")["config_hash"]
    meta = {**META, "model": "Qwen/Qwen3-VL-4B-Instruct", "config_hash": ch}
    with pytest.raises(Blocked, match="khong tu doi model"):
        pl.draft("b001", pipeline.StoredRegionSource(region_file(tmp_path, model="Qwen/Qwen3-VL-2B-Instruct"), meta), BY)
    with pytest.raises(PipelineError, match="--by"):                         # cai sai tren du lieu khach can nguoi + ly do
        pl.draft("b001", pipeline.StoredRegionSource(region_file(tmp_path), meta), BY, inject_rate=0.1, sizes=SIZES)
    pl.draft("b001", pipeline.StoredRegionSource(region_file(tmp_path), meta), BY)
    paths = {i: f"{i}.jpg" for i in BATCH_IMGS}
    with pytest.raises(Blocked, match="chua co ket qua cong"):                # §3.10d cong GP5 truoc CVAT
        pl.push("b001", client, paths, BY)
    g = {"outcome": "INCONCLUSIVE", "p_min": 0.5, "r_min": 0.3, "kind": "pilot_threshold"}
    with pytest.raises(Blocked, match="khac nguong"):
        pl.record_gate(ch, {**g, "p_min": 0.4}, "gold_dev", "andy_v1", BY, "doi nguong")
    pl.record_gate(ch, g, "gold_dev", "andy_v1", BY, "cham dev")
    with pytest.raises(Blocked, match="INCONCLUSIVE"):
        pl.push("b001", client, paths, BY)
    pl.record_gate(ch, {**g, "outcome": "PASS"}, "gold_dev", "andy_v1", BY, "cham dev lai")
    with pytest.raises(Blocked, match="pilot"):
        pl.push("b001", client, paths, BY)
    pl.record_gate(ch, {**g, "outcome": "PASS"}, "gold_dev", "andy_v1", BY, "Andy cho pilot", pilot=True)
    pl.push("b001", client, paths, BY)
    assert {s["label"] for s in cvat["shapes"]} == {stage1.REGION_LABEL}
    with pytest.raises(Stage1Error, match="vung_nghi.*t0"):
        pl.pull("b001", client, SIZES, BY)
    for s in cvat["shapes"]:                                     # Andy doi vung nghi -> lop crack, giu hinh
        s["label"] = "crack"
    r = pl.pull("b001", client, SIZES, BY, recover=True)
    assert r["labels"] == 2
    labs, _ = pl.labels()
    assert all(l["class_id"] == "crack" and l["region_class_assigned"] for l in labs)
    rep = pl.store.read_json("data", f"{stage1.REVIEWED_DIR}/b001.json")
    assert rep["ops"]["natural_draft"]["crack"]["REGION_ASSIGNED"] == 2


def stage2_file(tmp_path, mid, images=("t0", "t1")):
    p = tmp_path / "preds_stage2.jsonl"
    rows = [{"type": "header", "model_id": mid}] + [
        {"image_id": i, "image_sha256": BATCH_IMGS[i]["sha256"], "class_id": "crack", "box": [10, 10, 20, 10],
         "mask_rle": encode_rle(rect(10, 10, 20, 10)), "score": 0.8} for i in images]
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    return p


def test_p13_import_model(tmp_path, cvat):
    w, pl = ready(tmp_path / "a")
    with pytest.raises(PipelineError, match="P2"):
        pl.import_model(exp_id="E", family="f", weights={}, record=REC, trained_on="x", by="", reason="r")
    with pytest.raises(PipelineError, match="trained_on"):
        pl.import_model(exp_id="E", family="f", weights={}, record=REC, trained_on=" ", by=BY, reason="r")
    with pytest.raises(PipelineError, match="record thieu"):
        pl.import_model(exp_id="E", family="f", weights={}, record={"seed": 0}, trained_on="x", by=BY, reason="r")
    with pytest.raises(Blocked, match="thieu tep"):
        pl.import_model(exp_id="E", family="f", weights={"box": str(tmp_path / "khong_co.pth")}, record=REC, trained_on="x",
                        by=BY, reason="r")
    w, pl, _, mid = stage2_ready(tmp_path / "b", cvat)
    rec = w["store"].read_json("models", "stage2/rfdetr_m2f/v1/record.json")
    assert rec["origin"] == "experiment" and rec["exp_id"] == "LVL-EXP-010" and rec["weights"]["box"]["sha256"]
    assert "khong gom nhan pipeline" in rec["trained_on"] and w["log"].state("crack", 1) == "STAGE2"
    k = keep_it(pl, mid, 9)
    assert k["outcome"] == "KEPT" and k["model_origin"] == "experiment"
    m = pl.status()["models"][0]
    assert m["origin"] == "pipeline" and m["model_origin"] == "experiment" and m["keep_scope"] == "pipeline_pilot"


def test_p14_trial_gate_and_insufficient(tmp_path, cvat):
    w, pl, client, mid = stage2_ready(tmp_path, cvat)
    keep_it(pl, mid, 1)                                                                     # 1 don vi -> INSUFFICIENT
    with pytest.raises(Blocked, match="INSUFFICIENT"):
        pl.enable("crack", mid, {"class_id": "crack", "verdict": "faster_same_quality"}, BY, "thu")
    pl.batch("b002", BATCH_IMGS, PROT, BY)
    src = pipeline.StoredStage2Source(stage2_file(tmp_path, mid), mid, META)
    with pytest.raises(Blocked, match="chua enable"):
        pl.draft("b002", src, BY)
    with pytest.raises(PipelineError, match="P2"):
        pl.draft("b002", src, BY, trial=True, reason="")
    n_ev, rev = len(w["log"].events), pl.labels()
    r = pl.draft("b002", src, BY, trial=True, reason="lo do M EXP-039")
    d = w["store"].read_json("data", "drafts/b002.json")
    assert r["trial"] and d["trial"] and d["trial_by"] == BY and d["model_id"] == mid
    assert all(x["trial"] and x["score_kind"] == "stage2_conf" and x["source_run_id"] == mid for x in d["drafts"])
    # GPT P0-3: nhap thu KHONG vao kho nhan da duyet, KHONG doi trang thai lop / so su kien
    assert pl.labels() == rev and len(w["log"].events) == n_ev and w["log"].state("crack", 1) == "STAGE2"
    st = next(r for r in pl.status()["classes"] if r["class_id"] == "crack")
    assert st["enough_mode"] == "pilot_pipeline_validation" and st["enabled_model"] is None


def test_p14_push_pull_error_not_success(tmp_path, cvat, monkeypatch):
    """GPT P0-3: loi o push / pull -> exit = error, khong luu nhan, khong su kien."""
    w, pl = ready(tmp_path)
    client = FakeClient()
    to_cvat(w, pl, client)
    n = len(w["log"].events)

    def boom(*a, **k):
        raise RuntimeError("CVAT timeout")
    monkeypatch.setattr(stage1, "pull_task", boom)
    with pytest.raises(RuntimeError):
        pl.pull("b001", client, SIZES, BY)
    assert [r["exit"] for r in pl.runs.rows() if r["event"] == "ended"][-1] == "error"
    assert len(w["log"].events) == n and pl.labels() == ([], [])


def test_p15_pipeline_over_expert_and_excluded(tmp_path, cvat):
    w, pl = ready(tmp_path)
    client = FakeClient()
    to_cvat(w, pl, client)
    pl.pull("b001", client, SIZES, BY)
    lab = lambda aid, img: {"annotation_id": aid, "image_id": img, "unit_id": f"u-{img}", "class_id": "crack",  # noqa: E731
                            "definition_version": 1, "bbox": [1, 1, 5, 5], "mask_status": "unknown"}
    pl.import_expert("train_v3", [lab("e0", "t0"), lab("e2", "t2"), lab("e9", "t9")], BY, "Q8")
    ids = lambda: sorted(l["annotation_id"] for l in pl.labels()[0] if l["origin"] == "expert_import")  # noqa: E731
    assert ids() == ["e9"]                                                                 # t0 / t2 crack da qua nguoi duyet
    pl.exclude("t9", BY, "bat dong nguoi <-> chuyen gia (QD 73)")
    assert ids() == [] and pl.excluded() == {"t9"}
    pl.release("t9", BY, "Andy phan xu xong")
    assert ids() == ["e9"] and pl.excluded() == set()
    with pytest.raises(PipelineError, match="P2"):
        pl.exclude("t1", BY, "")
    assert len(w["store"].read_json("data", pipeline.EXCLUDED_REL)["entries"]) == 2             # append-only


def test_p16_split_md_and_inject_kinds():
    fr = {f"f{i}": {"positive": i < 10, "main_class": "crack" if i < 10 else None, "n_defects": i % 3 if i < 10 else 0,
                    "video": f"v{i % 4}"} for i in range(21)}
    a, b = pipeline.split_md(fr, 39), pipeline.split_md(fr, 39)
    assert a == b and not set(a["M"]) & set(a["D"]) and set(a["M"]) | set(a["D"]) == set(fr)
    assert abs(len(a["M"]) - len(a["D"])) <= 1 and all(fr[m]["positive"] == fr[d]["positive"] for m, d in a["pairs"])
    imgs4 = {f"t{i}": f"sha{i}" for i in range(4)}
    d = [{"image_id": "t0", "image_sha256": "sha0", "class_id": "crack", "box": [0.0, 0.0, float(W), float(H)],   # box het khung (CT-038)
          "mask_rle": None, "annotation_id": f"b-d{i:05d}", "injected_error": False, "definition_version": 1} for i in range(4)]
    out = stage1.inject_errors(d, 1.0, 0, {i: (W, H) for i in imgs4}, kinds=stage1.INJECT_KINDS, classes={"crack": 1, "bent": 1},
                               negatives={"t3": "sha3"})
    inj = [x for x in out if x["injected_error"]]
    assert sorted(x["inject_kind"] for x in inj) == ["fake_negative", "shift_small", "whole_cable", "wrong_class"]
    by = {x["inject_kind"]: x for x in inj}
    from lvl.score import iou
    assert iou(by["shift_small"]["box"], d[0]["box"]) < 0.3                               # CT-038: khong trung nhap goc
    assert by["wrong_class"]["class_id"] == "bent" and by["fake_negative"]["image_id"] == "t3"
    assert by["fake_negative"]["image_sha256"] == "sha3" and by["whole_cable"]["box"][2] == W
    with pytest.raises(Stage1Error, match="kieu"):
        stage1.inject_errors(d, 1.0, 0, {}, kinds=("xyz",))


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
