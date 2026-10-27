"""@verifies SRS-P1-005 SRS-P1-006 SRS-P1-007 — LVL-FID-019 v1.1 §4 (i) / §5: test tich hop trọn `Pipeline` LineVue (du lieu gia,
khong GPU / CVAT / API): select (so vai tro + canary) -> draft (LineVueDraftSource gia + provenance) -> push (thuoc tinh ten_goi_y /
needs_review, canary ve mu) -> pull -> monitor -> enough -> train -> register -> keep qua so ung vien ra du KEPT / REJECTED /
INCONCLUSIVE -> MAX_READS_REACHED + shadow -> luat dung -> rollback; khoi phuc loi CVAT (push mot phan · pull mat ket noi · sua sau
pull · keep bi ngat)."""
import copy
from pathlib import Path

import pytest
import yaml
from _lvl_world import H, W, rect
from PIL import Image
from test_lvl_pipeline import BATCH_IMGS, BY, META, PROT, SIZES, FakeClient, _Task, ready
from test_lvl_stage2 import FR, FakeAdapter, cnt, imgs, pretrain, side

from lvl import batch_select, pipeline, promotion, provenance, stage1, stage2
from lvl.geometry import encode_rle
from lvl.linevue_source import LineVueDraftSource
from lvl.pipeline import Blocked, PipelineError

ROOT = Path(__file__).resolve().parents[1]
LV = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
ROWS = [{"image_id": i, "role": "train_fit", "run": f"v{k}"} for k, i in enumerate(sorted(BATCH_IMGS))]
GOOD, BAD = cnt(1, 0, 0), cnt(0, 1, 1)


def s2cfg():
    """Khoi stage2 THAT cua linevue.project.yaml (min_gain 0 · max_reads 3 · block 120), chi thu nho co lo cho du an gia."""
    c = copy.deepcopy(LV)
    c["stage2"]["batch"] = {"size": 3, "canary_per_batch": 1, "targeted_max_frac": 0.30}
    return promotion.load_cfg(c)


def lv(tmp_path):
    w, pl = ready(tmp_path)
    pl.s2 = s2cfg()
    return w, pl


def draft_prov(tmp_path):
    p = provenance.build("draft_source", git_sha="test", video_scope="train_fit", ontology_version="1.5", source_id="o5A",
                         detector_version="rfdetr-r1-tile-last", weights_sha256="abc", classifier_version="anchors-k1",
                         anchor_set_version="a1", prompt_version="p1", experiment_config_hash="c1", checkpoint="last.ckpt",
                         checkpoint_history={"chosen": "last.ckpt"}, full_strip_rule={"frac": 0.8, "applied": False},
                         tile={"size": 512}, top_k=10, score_threshold=0.0, sam3_mode="M0", cable_segmentation="s0")
    return provenance.write(tmp_path / "draft_source.provenance.json", p)


def source(tmp_path, ch, prov=None):
    """Detector gia: 1 box / o · namer: t0 -> crack (lop dang nhap), con lai -> bent (chua bat) -> REGION + needs_review."""
    def det(_):
        return [([10.0, 10.0, 20.0, 10.0], 0.9, 0)]

    def namer(im, box):
        return [("crack", 0.7), ("bent", 0.2), ("x", 0.1)] if im.info.get("id") == "t0" else [("bent", 0.6), ("crack", 0.3)]

    def masker(im, box):
        return encode_rle(rect(10, 10, 20, 10)), [[10, 10], [30, 10], [30, 20], [10, 20]]

    def open_image(p):
        im = Image.new("RGB", (W, H))
        im.info["id"] = Path(p).stem
        return im
    meta = {**META, "config_hash": ch, "provenance": str(prov or draft_prov(tmp_path))}
    return LineVueDraftSource(detector=det, namer=namer, masker=masker, image_paths={i: f"{i}.jpg" for i in BATCH_IMGS},
                              crops={i: [0, 0, W, H] for i in BATCH_IMGS}, meta=meta, open_image=open_image,
                              raw_out=tmp_path / "raw.jsonl", apply_full_strip=False)


@pytest.fixture
def cvat(monkeypatch):
    """CVAT gia: nguoi doi `vung_nghi` -> crack, giu hinh; checklist theo shape (anh ve mu khong shape -> khong co vat)."""
    st = {"shapes": None, "pushed": 0, "fail_push": False, "fail_pull": False}

    def push(client, name, paths, classes, shapes):
        st["pushed"] += 1
        client._t.append(_Task(100 + st["pushed"], name))
        st["shapes"] = [dict(s, attributes=dict(s["attributes"])) for s in shapes]
        if st["fail_push"]:
            st["fail_push"] = False
            raise RuntimeError("CVAT timeout sau khi tao task")
        return {"task_id": 100 + st["pushed"], "frames": [str(p) for p in paths]}

    def pull(client, task_id):
        if st["fail_pull"]:
            raise ConnectionError("mat ket noi giua chung")
        shapes = [dict(s, label="crack" if s["label"] == stage1.REGION_LABEL else s["label"]) for s in st["shapes"]]
        fr = {s["frame"] for s in shapes}
        tags = [{"frame": k, "label": stage1.CHECKLIST_LABEL,
                 "attributes": {"crack": "object_present" if k in fr else "no_object_confirmed", "bent": "no_object_confirmed"}}
                for k in range(len(BATCH_IMGS))]
        return {"shapes": shapes, "tags": tags}
    monkeypatch.setattr(stage1, "push_task", push)
    monkeypatch.setattr(stage1, "pull_task", pull)
    return st


def gate_open(pl, meta_model="qwen3vl-4b"):
    """Cong GP5 (FID-008 v1.2 §3.10d) cho nhap khong lop: khoa cau hinh + ket qua cong pilot (o 5 A)."""
    conf = {"source": "linevue_rfdetr_tile", "prep": {"crop": "cable_strip"}, "prompt": "p1", "model": meta_model, "revision": "r1",
            "sam3": {"resize_mode": "M0"}}
    g = {"outcome": "PASS", "p_min": 0.5, "r_min": 0.3, "kind": "pilot_threshold"}
    ch = pl.lock_config(conf, {k: v for k, v in g.items() if k != "outcome"}, "andy_v1", BY, "o 5 A")["config_hash"]
    pl.record_gate(ch, g, "gold_dev", "andy_v1", BY, "o 5 A", pilot=True)
    return ch


def to_cvat(tmp_path, pl, client):
    pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY)
    ch = gate_open(pl)
    pl.draft("b001", source(tmp_path, ch), BY)
    return pl.push("b001", client, {i: f"{i}.jpg" for i in BATCH_IMGS}, BY)


def mprov(mid, wsha):
    return {"model_id": mid, "weights_sha256": wsha, "detector_version": f"det-{mid}", "video_scope": "train_fit",
            "ontology_version": "1.5", "git_sha": "test", "train_images": ["t0", "t1"], "train_videos": ["v0", "v1"],
            "train_blocks": ["k0"], "experiment_config_hash": "c1", "anchor_set_version": "a1", "checkpoint": "last.ckpt",
            "checkpoint_history": {"chosen": "last.ckpt"}, "n_negative": 0, "selection_source_counts": {"random_video": 2},
            "eval_reads": {"VALID": 1}}


def fake_model(st, k):
    """Ung vien vong sau (train vong sau gia): chi record trong so model."""
    mid = f"pw/fake/v{k}"
    st.write_json("models", f"stage2/fake/v{k}/record.json", {"model_id": mid, "weights_sha256": f"w{k}"})
    return mid


def register(pl, mid, k="k1"):
    rec = pl._model_record(mid)
    return pl.register(mid, hypothesis=f"{mid} > moc tren I-gold", detector_version=f"det-{mid}", classifier_version=k,
                       prov=mprov(mid, rec["weights_sha256"]), by=BY)


def keep(pl, mid, cand, cur, cur_id="moc"):
    return pl.keep(cfg=None, frames=FR, candidate=side(mid, cand), current=side(cur_id, cur),
                   class_groups={"crack": 9, "bent": 2}, reason=f"doc I-gold cho {mid}", by=BY, n_boot=100)


def stage2_ready(tmp_path, cvat):
    w, pl = lv(tmp_path)
    client = FakeClient()
    to_cvat(tmp_path, pl, client)
    pl.pull("b001", client, SIZES, BY)
    blind = pl._canary("b001")
    pl.enough("crack", BY, "o 11 Andy", "lo 1")
    images = imgs(3, clean=())
    for i in blind:
        images[i]["no_object_confirmed"] = True
    tr = pl.train(FakeAdapter(w["store"]), images=images, protected={"image_sha256": set(), "units": set(), "frames": []},
                  buffer_frames=0, pretrain=pretrain(w["store"]), family="fake", seed=0, config={"e": 1}, by=BY, client_project=False)
    promotion.lock_classifier(w["store"], "k1", BY)
    return w, pl, client, tr["model_id"]


# ---------------------------------------------------------------- §4 (i) tron vong + 3 duong + rollback
def test_full_loop_three_paths_max_reads_shadow_stop_rollback(tmp_path, cvat):
    w, pl = lv(tmp_path)
    client = FakeClient()
    r = to_cvat(tmp_path, pl, client)
    led = batch_select.ledger(w["store"])
    blind = pl._canary("b001")
    assert len(blind) == 1 and r["n_blind"] == 1 and all(led[i]["selection_source"] == "random_video" for i in BATCH_IMGS)
    # push: nhap co goi y ten; anh canary khong nhap; lop chua bat -> vung_nghi + chua_ho_tro + needs_review (H24)
    frame_of = w["store"].read_json("reports", "pipeline/cvat/b001.json")["frame_of"]
    assert {s["frame"] for s in cvat["shapes"]} == {frame_of[i] for i in BATCH_IMGS if i not in blind}
    by_frame = {s["frame"]: s for s in cvat["shapes"]}
    for i in set(BATCH_IMGS) - blind:
        a = by_frame[frame_of[i]]["attributes"]
        if i == "t0":
            assert by_frame[frame_of[i]]["label"] == "crack" and a["ten_goi_y"] == "crack 0.70; bent 0.20; x 0.10"
            assert a["needs_review"] == "false" and a["nguon"] == "rfdetr_tile"
        else:
            assert by_frame[frame_of[i]]["label"] == stage1.REGION_LABEL
            assert a["ten_goi_y"] == stage1.UNSUPPORTED and a["needs_review"] == "true"
    spec = stage1.cvat_labels_spec(["crack"], hints=True)[0]["attributes"]
    assert [n for n, _, _ in spec] == ["annotation_id", "annotation_source", "ten_goi_y", "needs_review", "nguon"]
    # pull: round-trip giu hinh + top-3 + OBB (draft_hint); nhap anh ve mu KHONG tinh 'deleted'
    p = pl.pull("b001", client, SIZES, BY)
    assert p["labels"] == len(BATCH_IMGS) - 1 and p["deleted"] == 0
    labs, _ = pl.labels()
    assert all(l["draft_hint"]["obb"] and l["bbox"] == [10.0, 10.0, 20.0, 10.0] for l in labs)
    assert all(l["needs_review_cvat"] == (l["image_id"] != "t0") for l in labs)
    t0 = [l for l in labs if l["image_id"] == "t0"]
    assert not t0 or [x["class_id"] for x in t0[0]["draft_hint"]["ten_goi_y"]] == ["crack", "bent", "x"]
    # monitor
    m = pl.monitor("b001", [{"n_draft": 1, "n_kept": 1, "canary": False}] * 2 + [{"canary": True, "canary_n_vet": 1, "canary_n_tp": 1}],
                   BY, safety_flags={"new_video": []})
    assert m["drift"]["uncalibrated"] and not m["manual_first"]
    with pytest.raises(PipelineError, match="khong ghi de"):
        pl.monitor("b001", [], BY, safety_flags={"crop_lost": ["t1"]})
    # Stage 2 qua so ung vien — chua dang ky -> blocked, khong doc gold
    pl2_w, pl, client, mid = stage2_ready(tmp_path / "s2", cvat)
    st = pl2_w["store"]
    with pytest.raises(Blocked, match="chua dang ky"):
        keep(pl, mid, {"crack": GOOD}, {"crack": BAD})
    assert stage2.gold_reads(st) == 0
    with pytest.raises(PipelineError, match="khoa trong project.yaml"):
        pl.keep(cfg={"min_gain": 0.5, "gold_decision_max_reads": 99}, frames=FR, candidate=side(mid, {"crack": GOOD}),
                current=side("moc", {"crack": BAD}), class_groups={"crack": 9}, reason="doi cong", by=BY)
    with pytest.raises(Blocked, match="khong khop"):
        pl.register(mid, hypothesis="h", detector_version=f"det-{mid}", classifier_version="k1", prov=mprov(mid, "sai"), by=BY)
    bad_prov = {k: v for k, v in mprov(mid, pl._model_record(mid)["weights_sha256"]).items() if k != "train_blocks"}
    with pytest.raises(Blocked, match="thieu"):
        pl.register(mid, hypothesis="h", detector_version=f"det-{mid}", classifier_version="k1", prov=bad_prov, by=BY)
    assert register(pl, mid)["status"] == "registered"
    assert provenance.load(st.path("models", "stage2/fake/v1/provenance.json"), "model")["model_id"] == mid
    k1 = keep(pl, mid, {"crack": GOOD, "bent": GOOD}, {"crack": BAD, "bent": BAD})
    assert k1["outcome"] == "KEPT" and k1["candidate_model_status"] == "KEPT"
    assert k1["class_enablement"] == {"crack": "DISABLED", "bent": "INSUFFICIENT_EVIDENCE"} and k1["not_validated_for_class"] == ["bent"]
    assert stage2.active_model(pl.log) == mid
    v2, v3, v4 = (fake_model(st, k) for k in (2, 3, 4))
    register(pl, v2)
    assert keep(pl, v2, {"crack": BAD}, {"crack": GOOD}, mid)["outcome"] == "REJECTED"
    register(pl, v3)
    assert keep(pl, v3, {"crack": GOOD}, {"crack": GOOD}, mid)["outcome"] == "INCONCLUSIVE"
    assert stage2.gold_reads(st) == 3 and [e["to"] for e in pl.log.events].count("MAX_READS_REACHED") == 1
    assert stage2.active_model(pl.log) == mid                       # REJECTED / INCONCLUSIVE khong doi model
    assert register(pl, v4)["status"] == "shadow"
    with pytest.raises(Blocked, match="SHADOW"):
        keep(pl, v4, {"crack": GOOD}, {"crack": BAD}, mid)
    assert stage2.gold_reads(st) == 3
    s = pl.status()["stage2"]
    assert s["candidates"] == {mid: "evaluated", v2: "evaluated", v3: "evaluated", v4: "shadow"}
    assert s["gold_reads"]["exhausted"] and s["stop"]["paused"] and len(s["stop"]["why"]) == 2
    with pytest.raises(PipelineError, match="stop_reason"):
        pl.stop("bao_hoa", BY, "x")
    pl.stop("het_gold", BY, "3 / 3 lan doc I-gold")
    assert pl.status()["stage2"]["stop"]["stop_reason"] == "het_gold"
    # rollback: tra model cu, KHONG doi nhan nguoi da duyet, khong xoa lich su
    before = pl.labels()
    rb = pl.rollback(BY, "nhap v1 hong o lo 2")
    assert rb["rolled_back"] == mid and rb["active_model"] is None and stage2.active_model(pl.log) is None
    assert pl.labels() == before and any(e.get("to") == "MODEL_KEPT" and e.get("model_id") == mid for e in pl.log.events)
    with pytest.raises(Blocked, match="khong co active_model"):
        pl.rollback(BY, "lan 2")


def test_shadow_drafts_not_pushed_and_canary_blind(tmp_path, cvat):
    w, pl, client, mid = stage2_ready(tmp_path, cvat)
    st = w["store"]
    for k in (2, 3):
        register(pl, fake_model(st, k))
    register(pl, mid)
    for m in (mid, "pw/fake/v2", "pw/fake/v3"):
        keep(pl, m, {"crack": GOOD}, {"crack": BAD}, "moc")
    v4 = fake_model(st, 4)
    assert register(pl, v4)["status"] == "shadow"
    pl.batch("b002", BATCH_IMGS, PROT, BY)
    pf = tmp_path / "preds.jsonl"
    pf.write_text("\n".join(__import__("json").dumps({"image_id": i, "image_sha256": BATCH_IMGS[i]["sha256"], "class_id": "crack",
                                                      "box": [10, 10, 20, 10], "score": 0.8}) for i in ("t0", "t1")), encoding="utf-8")
    src = pipeline.StoredStage2Source(pf, v4, META)
    with pytest.raises(Blocked, match="chua enable"):                # shadow khong bao gio enable -> chi trial (luu so)
        pl.draft("b002", src, BY)
    pl.draft("b002", src, BY, trial=True, reason="shadow: sinh nhap luu so")
    n = cvat["pushed"]
    with pytest.raises(Blocked, match="SHADOW"):
        pl.push("b002", client, {i: f"{i}.jpg" for i in BATCH_IMGS}, BY)
    assert cvat["pushed"] == n


def test_provenance_missing_blocks_draft(tmp_path, cvat):
    w, pl = lv(tmp_path)
    pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY)
    ch = gate_open(pl)
    bad = tmp_path / "bad.provenance.json"
    bad.write_text('{"kind": "draft_source", "created_at": "x"}', encoding="utf-8")
    with pytest.raises(Blocked, match="provenance"):
        pl.draft("b001", source(tmp_path, ch, prov=bad), BY)
    assert not w["store"].path("data", "drafts/b001.json").exists()


def test_select_role_ledger_and_rerun(tmp_path):
    w, pl = lv(tmp_path)
    with pytest.raises(Blocked, match="targeted chi tu vong 2"):
        pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY,
                  targeted=[("t0", "fn_mold")])
    with pytest.raises(Blocked, match="pool chi con"):              # anh giao I-gold / VALID -> loai khoi pool
        pl.select("b009", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=["t0"], train_count_by_video={}, by=BY)
    a = pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY)
    b = pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY)
    assert a["n"] == 3 and a["n_canary"] == 1 and b["skipped"] and b["batch"]["skipped"]
    assert sum(1 for r in batch_select._rows(w["store"]) if r["role"] == "batch") == 3          # chay lai khong nhan doi so
    with pytest.raises(PipelineError, match="khoi stage2"):
        ready(tmp_path / "x")[1].select("b1", ROWS, BATCH_IMGS, PROT, round_no=1, seed=0, excluded_ids=[],
                                        train_count_by_video={}, by=BY)


# ---------------------------------------------------------------- §4 (i) khoi phuc loi CVAT (CONS-046 GPT r2 P0-4)
def test_recovery_push_partial_pull_disconnect_edit_after_pull(tmp_path, cvat):
    w, pl = lv(tmp_path)
    client = FakeClient()
    pl.select("b001", ROWS, BATCH_IMGS, PROT, round_no=1, seed=7, excluded_ids=[], train_count_by_video={}, by=BY)
    pl.draft("b001", source(tmp_path, gate_open(pl)), BY)
    paths = {i: f"{i}.jpg" for i in BATCH_IMGS}
    cvat["fail_push"] = True                                         # task da tao tren server, so chua ghi
    with pytest.raises(RuntimeError):
        pl.push("b001", client, paths, BY)
    r = pl.push("b001", client, paths, BY)
    assert r["reused"] and cvat["pushed"] == 1 and len(client.list()) == 1      # khong tao task / annotation trung
    cvat["fail_pull"] = True
    with pytest.raises(ConnectionError):
        pl.pull("b001", client, SIZES, BY)
    assert not w["store"].path("data", f"{stage1.REVIEWED_DIR}/b001.json").exists() and pl.labels() == ([], [])
    assert pl.status()["cvat_tasks"][0]["pulled"] is False                     # khong danh dau hoan tat sai
    cvat["fail_pull"] = False
    pl.pull("b001", client, SIZES, BY)
    saved = w["store"].read_json("data", f"{stage1.REVIEWED_DIR}/b001.json")
    for s in cvat["shapes"]:                                         # nguoi sua CVAT SAU pull
        s["points"] = [p + 1 for p in s["points"]] if s["type"] == "rectangle" else s["points"]
        s["label"] = "bent"
    assert pl.pull("b001", client, SIZES, BY)["skipped"]
    assert w["store"].read_json("data", f"{stage1.REVIEWED_DIR}/b001.json") == saved      # ban da luu khong bi ghi lai
    rec = w["store"].read_json("reports", "pipeline/cvat/b001.json")
    got = stage1.pull_task(client, rec["task_id"])
    b = pl._batch("b001")
    blind = set(rec.get("blind", []))
    d = [x for x in pl._drafts("b001") if x["image_id"] not in blind]
    out = stage1.from_cvat(b, d, got["shapes"], {v: k for k, v in rec["frame_of"].items()}, SIZES, {"crack": 1, "bent": 1}, BY)
    cl = stage1.Checklist(list(b["images"]), rec["classes"])
    cl.from_tags([dict(t, attributes={"crack": "no_object_confirmed", "bent": "object_present" if t["frame"] in
                                      {s["frame"] for s in got["shapes"]} else "no_object_confirmed"}) for t in got["tags"]],
                 {v: k for k, v in rec["frame_of"].items()}, BY)
    with pytest.raises(stage1.Stage1Error, match="khong ghi de"):        # ban moi khong de ban cu (va nguoc lai) — can revision moi
        stage1.save_reviewed(w["store"], b, [dict(l, origin="pipeline", label_revision=0) for l in out["labels"]], cl)


def test_keep_interrupted_active_model_stays_valid(tmp_path, cvat, monkeypatch):
    w, pl, client, mid = stage2_ready(tmp_path, cvat)
    register(pl, mid)
    keep(pl, mid, {"crack": GOOD}, {"crack": BAD})
    assert stage2.active_model(pl.log) == mid
    v2, v3 = fake_model(w["store"], 2), fake_model(w["store"], 3)
    register(pl, v2)
    register(pl, v3)
    real = stage2.record_keep

    def boom(*a, **k):
        raise KeyboardInterrupt("ngat sau khi tinh, truoc khi ghi su kien")
    monkeypatch.setattr(stage2, "record_keep", boom)
    with pytest.raises(KeyboardInterrupt):
        keep(pl, v2, {"crack": GOOD}, {"crack": GOOD}, mid)
    monkeypatch.setattr(stage2, "record_keep", real)
    assert stage2.active_model(pl.log) == mid                        # van tro model hop le cu
    assert pl.status()["project"]["recovery_required"]               # lan chay started khong ended
    with pytest.raises(promotion.PromotionError, match="khong doc lai"):
        promotion.evaluate(w["store"], pl.log, pl.s2, candidate=side(v2, {"crack": GOOD}), current=side(mid, {"crack": GOOD}),
                           frames=FR, class_groups={"crack": 9}, reason="lan 2", by=BY, n_boot=100)
    # ngat GIUA luc cham (sau khi ghi so doc, truoc ket qua) -> 'evaluating' -> cung khong doc lai
    real_ev = stage2.evaluate_keep

    def half(store, **kw):
        stage2._reads_path(store).open("a", encoding="utf-8").write('{"candidate": "x"}\n')
        raise KeyboardInterrupt("ngat giua cham")
    monkeypatch.setattr(stage2, "evaluate_keep", half)
    with pytest.raises(KeyboardInterrupt):
        promotion.evaluate(w["store"], pl.log, pl.s2, candidate=side(v3, {"crack": GOOD}), current=side(mid, {"crack": GOOD}),
                           frames=FR, class_groups={"crack": 9}, reason="v3", by=BY, n_boot=100)
    monkeypatch.setattr(stage2, "evaluate_keep", real_ev)
    assert promotion.candidates(w["store"])[v3]["status"] == "evaluating"
    with pytest.raises(promotion.PromotionError, match="evaluating"):
        promotion.evaluate(w["store"], pl.log, pl.s2, candidate=side(v3, {"crack": GOOD}), current=side(mid, {"crack": GOOD}),
                           frames=FR, class_groups={"crack": 9}, reason="v3 lan 2", by=BY, n_boot=100)
    assert stage2.active_model(pl.log) == mid


def test_open_project_loads_stage2_block(tmp_path):
    from _lvl_world import CFG
    (tmp_path / "configs" / "projects").mkdir(parents=True)
    raw = {**CFG, "stage2": copy.deepcopy(LV["stage2"])}
    (tmp_path / "configs" / "projects" / "pw.project.yaml").write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    pl = pipeline.open_project("pw", root=tmp_path)
    assert pl.s2["gold_decision_max_reads"] == 3 and pl.s2["batch"]["canary_per_batch"] == 8
    raw["stage2"]["min_gain"] = None
    (tmp_path / "configs" / "projects" / "pw.project.yaml").write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    with pytest.raises(promotion.PromotionError):
        pipeline.open_project("pw", root=tmp_path)
    with pytest.raises(PipelineError, match="rfdetr_tile"):
        pipeline.make_adapter(None, {"type": "khac"})
