"""@verifies SRS-CS-003 SRS-CS-004 SRS-CS-012 — LVL-FID-009 v1.0 T1–T13 (du lieu gia, khong GPU)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl.split import AccessError, EventLog, LeakError, SplitConfig, SplitError, Splitter  # noqa: E402

CFG = {"salt": "s-test", "stratify_seed": 7, "domain_field": "camera", "buffer_frames": 5}


def mk(cfg=None, log=None):
    return Splitter("p1", SplitConfig.from_dict({**CFG, **(cfg or {})}), log)


def img(iid, units, video="", seq=None, cam="c1", sha=None):
    return {"image_id": iid, "image_sha256": sha or f"sha-{iid}", "units": units, "video_or_pass": video,
            "seq_index": seq, "domains": {"camera": cam}}


def many(n, prefix="u", cam="c1", video_gap=100):
    """n don vi, moi don vi 1 anh, video rieng (khong dinh vung dem)."""
    return [img(f"{prefix}{i}", [f"{prefix}{i}"], video=f"v{prefix}{i}", seq=0, cam=cam) for i in range(n)]


# ---------------------------------------------------------------- T1 khong ro don vi
def test_t1_unit_spans_images_and_videos_same_pool():
    sp = mk()
    imgs = [img(f"a{k}", ["U1"], video=f"v{k % 2}", seq=k * 20) for k in range(5)] + many(30)
    sp.ingest("b1", imgs)
    pools = {sp.s.image_split[f"a{k}"] for k in range(5)}
    assert len(pools) == 1
    assert sp.check_leaks() == []


def test_t1_connected_group_same_pool():
    sp = mk()
    sp.ingest("b1", [img("x1", ["A", "B"]), img("x2", ["B", "C"]), img("x3", ["C"])] + many(20))
    assert len({sp.s.unit_split[u] for u in "ABC"}) == 1


# ---------------------------------------------------------------- T2 on dinh
def test_t2_new_batch_never_moves_old():
    sp = mk()
    sp.ingest("b1", many(40))
    before = dict(sp.s.image_split)
    sp.ingest("b2", many(40, prefix="w") + [img("late_u3", ["u3"], video="vz", seq=0)])
    assert all(sp.s.image_split[k] == v for k, v in before.items())
    assert sp.s.image_split["late_u3"] == sp.s.unit_split["u3"]      # don vi cu -> be cu


def test_t2_later_class_does_not_move_assigned():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", many(8))
    for i in range(4):
        sp.observe_label(f"u{i}", "A", 1, "andy", "gold")
    sp.stratify(["A"])
    locked = {f"u{i}": sp.s.unit_split[f"u{i}"] for i in range(4)}
    for i in range(2, 8):
        sp.observe_label(f"u{i}", "B", 1, "andy", "gold")
    sp.stratify(["B"])
    assert all(sp.s.unit_split[u] == s for u, s in locked.items())


# ---------------------------------------------------------------- T3 kiem ro bat loi
def test_t3_leak_checks_catch():
    sp = mk({"pool_ratio": {"train": 0.5, "hold": 0.5}})
    sp.ingest("b1", many(40))
    tr = next(i for i, s in sp.s.image_split.items() if s == "train")
    ho = next(i for i, s in sp.s.image_split.items() if s == "hold")
    v = sp.check_leaks(gold_ids=[tr], train_label_ids=[ho])
    assert any("gold" in x for x in v) and any("nhan train" in x for x in v)
    # anh trung noi dung khac ten (den sau) -> bi loai 'duplicate', khong vao tap nao
    sp.ingest("b2", [img("dup", ["zz"], sha=f"sha-{tr}")])
    assert sp.s.excluded["dup"] == "duplicate"
    with pytest.raises(LeakError):
        sp.assert_no_leaks(gold_ids=[tr])


# ---------------------------------------------------------------- T4 phan tang
def test_t4_stratify_rare_class_and_groups():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    imgs = many(30) + [img("g2", ["m1", "m2"])]
    sp.ingest("b1", imgs)
    for c in range(7):
        for i in range(c * 4, c * 4 + 4):
            sp.observe_label(f"u{i}", f"C{c}", 1, "andy", "gold")
    sp.observe_label("m1", "C0", 1, "andy", "gold")
    sp.observe_label("m2", "C1", 1, "andy", "gold")
    res = sp.stratify([f"C{c}" for c in range(7)])
    for c in range(7):
        assert res[f"C{c}"]["val"] >= 1 and res[f"C{c}"]["test"] >= 1
    assert sp.s.unit_split["m1"] == sp.s.unit_split["m2"]            # nhom 2 lop khong bi tach


def test_t4_break_without_stratify_is_red():
    """Pha thu: gan het hold vao mot tap (khong phan tang) -> lop hiem don mot tap -> kiem tra bao do."""
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", many(4))
    for i in range(4):
        sp.observe_label(f"u{i}", "R", 1, "andy", "gold")
    imgs = sorted(sp.s.image_split)
    sp._emit("split_transition", unit_keys=[f"u{i}" for i in range(4)], image_ids=imgs, **{"from": "hold"}, to="val",
             reason="pha thu", by="test")
    assert sp.report()["class_status"]["R"]["test_evaluation_status"] != "OK"
    assert sp.report()["class_split_table"]["R"]["test"]["units"] == 0


# ---------------------------------------------------------------- T5 chuyen be dung luat
def test_t5_move_rules():
    sp = mk({"pool_ratio": {"train": 1.0, "hold": 0.0}})
    sp.ingest("b1", many(6))
    sp.move_to_hold("u0", "lop hiem", "andy")
    assert sp.s.unit_split["u0"] == "hold"
    sp.mark_stage1("L1", ["u1"])
    with pytest.raises(SplitError):
        sp.move_to_hold("u1", "lop hiem", "andy")                    # da vao lo Stage 1
    sp.mark_train_started("r1")
    with pytest.raises(SplitError):
        sp.move_to_hold("u2", "lop hiem", "andy")                    # sau luot train dau


# ---------------------------------------------------------------- T6 quyen doc
def test_t6_access():
    sp = mk({"pool_ratio": {"train": 0.5, "hold": 0.5}})
    sp.ingest("b1", many(40))
    tr = next(i for i, s in sp.s.image_split.items() if s == "train")
    ho = next(i for i, s in sp.s.image_split.items() if s == "hold")
    assert sp.access("stage1", tr) == "train"
    with pytest.raises(AccessError):
        sp.access("stage1", ho)
    with pytest.raises(AccessError):
        sp.access("gold_annotator", tr)
    with pytest.raises(AccessError):
        sp.mark_stage1("L1", [sp.s.image_meta[ho]["units"][0]])


# ---------------------------------------------------------------- T7 lop it don vi (bang §3.2)
@pytest.mark.parametrize("n,val,test", [(1, 1, 0), (2, 1, 1), (3, 2, 1), (4, 2, 2)])
def test_t7_few_units_table(n, val, test):
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", many(n))
    for i in range(n):
        sp.observe_label(f"u{i}", "R", 1, "andy", "gold")
    res = sp.stratify(["R"])
    assert (res["R"]["val"], res["R"]["test"]) == (val, test)
    st = sp.report()["class_status"]["R"]
    assert st["gold_evaluation_status"] == "REPORTABLE_LOW_N"
    row = sp.report()["class_split_table"]["R"]
    assert row["val"]["groups"] == val


def test_t7_same_seed_same_list():
    def run():
        sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
        sp.ingest("b1", many(3))
        for i in range(3):
            sp.observe_label(f"u{i}", "R", 1, "andy", "gold")
        sp.stratify(["R"])
        return {u: sp.s.unit_split[u] for u in ("u0", "u1", "u2")}
    assert run() == run()


# ---------------------------------------------------------------- T8 k-fold chi tren TRAIN
def test_t8_kfold_train_only():
    sp = mk({"pool_ratio": {"train": 0.5, "hold": 0.5}})
    sp.ingest("b1", many(40))
    tr = sorted(i for i, s in sp.s.image_split.items() if s == "train")
    ho = next(i for i, s in sp.s.image_split.items() if s == "hold")
    folds = sp.group_kfold(tr, 3)
    assert sorted(x for f in folds for x in f) == tr
    with pytest.raises(LeakError):
        sp.group_kfold(tr + [ho], 3)


# ---------------------------------------------------------------- T9 mien giu lai + thu tu
def test_t9_domain_holdout_four_domains():
    sp = mk()
    imgs = many(40, "a", cam="c1") + many(30, "b", cam="c2") + many(20, "c", cam="c3") + many(10, "d", cam="c4")
    sp.ingest("b1", imgs)
    assert sp.s.plan["holdout_domain"] == "c2"                         # nhieu don vi thu hai
    c2 = [i["image_id"] for i in imgs if i["domains"]["camera"] == "c2"]
    assert all(sp.s.image_split[i] == "test" for i in c2)
    others = [i["image_id"] for i in imgs if i["domains"]["camera"] != "c2"]
    assert all(sp.s.image_split[i] in ("train", "hold") for i in others)  # hash chi tren mien con lai


def test_t9_three_domains_no_holdout_and_customer_choice():
    sp = mk()
    sp.ingest("b1", many(10, "a", cam="c1") + many(10, "b", cam="c2") + many(10, "c", cam="c3"))
    assert sp.s.plan["holdout_domain"] == ""
    assert "test" not in set(sp.s.image_split.values())
    sp2 = mk({"holdout_domain": "c4"})
    sp2.ingest("b1", many(10, "a", cam="c1") + many(9, "b", cam="c2") + many(8, "c", cam="c3") + many(7, "d", cam="c4"))
    assert sp2.s.plan["holdout_domain"] == "c4"


def test_t9_class_not_present_in_test_domain():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", many(8, "a", cam="c1") + many(6, "b", cam="c2") + many(4, "c", cam="c3") + many(2, "d", cam="c4"))
    for i in range(4):
        sp.observe_label(f"a{i}", "A", 1, "andy", "gold")
    sp.stratify(["A"])
    assert sp.report()["class_status"]["A"]["class_not_present_in_test_domain"] is True
    assert sp.report()["limits"]                                       # dong gioi han S6


# ---------------------------------------------------------------- T10 su kien TEST + cau hinh
def test_t10_test_events_and_config():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", many(4))
    for i in range(4):
        sp.observe_label(f"u{i}", "A", 1, "andy", "gold")
    sp.stratify(["A"])
    t_imgs = [i for i, s in sp.s.image_split.items() if s == "test"]
    sp.record_test_labeled(t_imgs, "B", "andy")
    assert sp.test_view_count() == 0
    with pytest.raises(SplitError):
        sp.record_test_result_viewed("m1", "A", "andy", "phat hanh", "", "h", "m")
    e1 = sp.record_test_result_viewed("m1", "A", "andy", "phat hanh", "snap1", "h1", "mc1")
    assert e1["independent"] is True and sp.test_view_count() == 1
    sp.record_test_adapted("m1", "sua prompt", "andy")
    e2 = sp.record_test_result_viewed("m2", "A", "andy", "phat hanh", "snap1", "h1", "mc1")
    assert e2["independent"] is False
    a = SplitConfig.from_dict(CFG).config_hash()
    b = SplitConfig.from_dict({**CFG, "buffer_frames": 6}).config_hash()
    assert a != b and a == SplitConfig.from_dict(dict(CFG)).config_hash()
    with pytest.raises(SplitError):
        SplitConfig.from_dict({"stratify_seed": 1})                    # khong tu sinh salt
    assert sp.apply_similarity([("u0", "u1", 0.999)]) == "off"
    assert sp.report()["similarity_buffer"].startswith("off")


# ---------------------------------------------------------------- T11 lien thong phat hien muon
def test_t11_late_link_quarantine():
    sp = mk({"pool_ratio": {"train": 0.5, "hold": 0.5}})
    sp.ingest("b1", many(40))
    a = next(sp.s.image_meta[i]["units"][0] for i, s in sp.s.image_split.items() if s == "train")
    b = next(sp.s.image_meta[i]["units"][0] for i, s in sp.s.image_split.items() if s == "hold")
    a2 = next(sp.s.image_meta[i]["units"][0] for i, s in sp.s.image_split.items() if s == "train" and sp.s.image_meta[i]["units"][0] != a)
    before = (sp.s.unit_split[a], sp.s.unit_split[b])
    sp.ingest("b2", [img("link", [a, b]), img("joinC", [a, "C_new"]), img("same", [a, a2])])
    assert sp.s.excluded["link"] == "link_conflict"
    assert (sp.s.unit_split[a], sp.s.unit_split[b]) == before
    assert sp.s.unit_split["C_new"] == sp.s.unit_split[a]
    assert "same" not in sp.s.excluded
    assert sp.report()["excluded"]["link_conflict"] == 1
    assert sp.check_leaks() == []
    sp.report_late_duplicate("joinC", next(i for i, s in sp.s.image_split.items() if s == "hold"), "andy")
    assert any("split_conflict" in x for x in sp.check_leaks())


# ---------------------------------------------------------------- T12 so su kien bat bien
def test_t12_event_log_immutable(tmp_path):
    p = tmp_path / "split_events.jsonl"
    sp = mk(log=EventLog(p))
    sp.ingest("b1", many(10))
    lines_before = p.read_text(encoding="utf-8").splitlines()
    snap1 = sp.log.snapshot_id()
    sp.observe_label("u0", "A", 1, "andy", "gold")
    lines_after = p.read_text(encoding="utf-8").splitlines()
    assert lines_after[:len(lines_before)] == lines_before
    sp2 = mk(log=EventLog(p))                                          # dung lai tu so -> cung trang thai
    assert sp2.s.image_split == sp.s.image_split and "A" in sp2.s.unit_classes["u0"]
    assert snap1 != sp.log.snapshot_id()
    bad = lines_after[:]
    rec = json.loads(bad[0])
    rec["split"] = "test" if rec.get("split") != "test" else "train"
    bad[0] = json.dumps(rec, ensure_ascii=False)
    p.write_text("\n".join(bad) + "\n", encoding="utf-8")
    with pytest.raises(SplitError):
        EventLog(p)


# ---------------------------------------------------------------- T13 vung dem moi ranh gioi
def test_t13_buffer_every_boundary_and_counted():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", [img("f0", ["X"], video="V", seq=0), img("f3", ["Y"], video="V", seq=3)] + many(4))
    assert "f3" not in sp.s.excluded                                   # hold / hold: chua phai ranh gioi
    sp.observe_label("X", "A", 1, "andy", "gold")
    sp.observe_label("Y", "A", 1, "andy", "gold")
    sp.stratify(["A"])
    assert {sp.s.unit_split["X"], sp.s.unit_split["Y"]} == {"val", "test"}
    assert sp.s.excluded.get("f3") == "temporal_buffer"               # val / test cach 3 khung -> khung moi hon bi loai
    assert sp.report()["excluded"]["temporal_buffer"] == 1
    assert sp.check_leaks() == []


# ---------------------------------------------------------------- hoi quy: nhom lon truoc (Hydro bent strand 3 + 1 + 1)
def test_stratify_large_group_first():
    sp = mk({"pool_ratio": {"train": 0.0, "hold": 1.0}})
    sp.ingest("b1", [img("g3a", ["A1", "A2"]), img("g3b", ["A2", "A3"]), img("s1", ["A4"], video="x1", seq=0),
                     img("s2", ["A5"], video="x2", seq=0)])
    for u in ("A1", "A2", "A3", "A4", "A5"):
        sp.observe_label(u, "R", 1, "andy", "gold")
    res = sp.stratify(["R"])
    assert (res["R"]["val"], res["R"]["test"]) == (3, 2)


# ---------------------------------------------------------------- T14 Hydro (du lieu that, khong GPU)
def test_t14_hydro_split(tmp_path):
    root = Path(__file__).resolve().parents[1]
    data = root / "data" / "raw" / "cableinspect_ad"
    if not (data / "cable_1.json").exists():
        pytest.skip("chua co du lieu Hydro tai cho (LVL-DS-001)")
    from lvl.hydro_sim import run
    rep, _ = run(root / "configs" / "projects" / "hydro_sim.project.yaml", data, tmp_path)
    assert rep["leak_violations"] == []
    assert rep["t14_bent_strand"]["pass_2_2"], rep["t14_bent_strand"]
    assert rep["domains"]["holdout_domain"] == ""                      # 3 cap < 4 mien (S6)

# ---------------------------------------------------------------- FID-009 §3.5: dataset co nhan -> buoc B tren toan bo
@pytest.mark.parametrize("n,expect", [(12, (8, 2, 2)), (9, (7, 1, 1)), (15, (11, 2, 2)), (3, (1, 1, 1)), (2, (0, 1, 1))])
def test_stratify_dataset_annex_targets(n, expect):
    sp = mk({"mode": "dataset"})
    sp.ingest("b1", many(n))
    assert set(sp.s.unit_split.values()) == {"hold"}                   # khong hash buoc A
    for i in range(n):
        sp.observe_label(f"u{i}", "R", 1, "dataset", "dataset")
    res = sp.stratify_dataset(["R"])
    assert (res["R"]["train"], res["R"]["val"], res["R"]["test"]) == expect
    assert sp.check_leaks() == []


def test_stratify_dataset_keeps_groups_and_customer_mode_refused():
    sp = mk({"mode": "dataset"})
    sp.ingest("b1", [img("g", ["A1", "A2"])] + many(10))
    for u in ["A1", "A2"] + [f"u{i}" for i in range(10)]:
        sp.observe_label(u, "R", 1, "dataset", "dataset")
    sp.stratify_dataset(["R"])
    assert sp.s.unit_split["A1"] == sp.s.unit_split["A2"]
    with pytest.raises(SplitError):
        mk().stratify_dataset(["R"])

def test_stratify_dataset_unlabeled_units_reach_val_and_test():
    """split v2 Hydro: 18 video sach chia hash -> 0 o VAL. v3: khung sach phan tang nhu mot lop -> VAL / TEST co am tinh."""
    sp = mk({"mode": "dataset"})
    sp.ingest("b1", many(6) + [img(f"c{i}", [], video=f"vc{i}", seq=0) for i in range(18)])
    for i in range(6):
        sp.observe_label(f"u{i}", "R", 1, "dataset", "dataset")
    sp.stratify_dataset(["R"])
    clean = [u for u in sp.s.unit_split if u.startswith("vp:")]
    from collections import Counter
    c = Counter(sp.s.unit_split[u] for u in clean)
    assert c["val"] == 3 and c["test"] == 3 and c["train"] == 12        # 18 x 0,15 = 2,7 -> 3