"""@verifies D-06 D-08 SRS-CS-003 SRS-CS-012 — LVL-FID-011 v1.0 S0-A: ten tep, nhom ung vien, nhom phu, phep chia khong ro,
AD chi fit good train (du lieu gia, khong GPU)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl import manifest as mf  # noqa: E402
from lvl.split import SplitConfig, Splitter  # noqa: E402

NEW_A = "val_anomaly_new_inspection_04_unspecified_f00004393_000744"
NEW_G = "val_normal_new_inspection_19_unspecified_f00000120_000010"
DEFORM = "val_anomaly_new_inspection_09_cable_deform_f00001000_000001"
OLD_V = "val_normal_old_old_video_1_k_655xxx_win_20240617_10_06_12_pro_unspecified_f00016920_000251"
OLD_F = "val_anomaly_old_old_defect_folder_unspecified_idx000112_000112"


def test_parse_names():
    a = mf.parse_name(NEW_A)
    assert (a["label"], a["source"], a["run"], a["frame"], a["defect_type"]) == ("anomaly", "new_inspection", "inspection_04", 4393, "unspecified")
    assert mf.parse_name(NEW_G)["label"] == "good"
    assert mf.parse_name(DEFORM)["defect_type"] == "cable_deform"
    v = mf.parse_name(OLD_V)
    assert (v["source"], v["run"], v["frame"]) == ("old_video", "old_video_1_20240617", 16920)
    f = mf.parse_name(OLD_F)
    assert (f["source"], f["frame"], f["idx"]) == ("old_defect_folder", None, 112)
    assert mf.parse_name("abc")["source"] == "unparsed"


def _row(iid, run, label, frame, source="new_inspection"):
    return {"image_id": iid, "run": run, "label": label, "frame": frame, "source": source, "sha256": f"sha-{iid}"}


def test_groups_gap_and_old_sources_included():
    rows = [_row("a1", "inspection_01", "anomaly", 100), _row("a2", "inspection_01", "anomaly", 130),
            _row("a3", "inspection_01", "anomaly", 161), _row("g1", "inspection_01", "good", 120),
            _row("o1", "", "anomaly", None, "old_defect_folder"), _row("o2", "", "anomaly", None, "old_defect_folder"),
            _row("v1", "old_video_1_x", "good", 5, "old_video"), _row("v2", "old_video_1_x", "good", 20, "old_video")]
    mf.assign_groups(rows)
    g = {r["image_id"]: r["group_id"] for r in rows}
    assert g["a1"] == g["a2"] != g["a3"]                      # 30 khung -> cung cum; 31 -> cum moi
    assert g["g1"] != g["a1"]                                  # good / anomaly khong chung nhom
    assert g["v1"] == g["v2"]                                  # old_video co video + khung -> gom cum nhu luot moi
    assert g["o1"] != g["o2"]                                  # khong luot / khung -> moi anh mot nhom
    r = {x["image_id"]: x for x in rows}
    assert r["o1"]["no_run_frame"] and r["o1"]["independence_status"] == "unknown" and r["o1"]["run"] == "old_defect_folder"
    assert not r["v1"]["no_run_frame"] and r["v1"]["independence_status"] == "estimated"
    assert not any(x["group_unknown"] for x in rows)           # v1.2 (Andy #546): khong tach nhom nao
    ids = {i["image_id"] for i in mf.splitter_images(rows)}
    assert ids == set(r)                                       # moi anh vao phep chia


def _world():
    rows = []
    for run in range(5):
        for k in range(4):                                     # 4 cum loi / luot, cach nhau 1000 khung
            for j in range(3):
                rows.append(_row(f"r{run}a{k}_{j}", f"inspection_{run:02d}", "anomaly", k * 1000 + j * 5))
            rows.append(_row(f"r{run}g{k}", f"inspection_{run:02d}", "good", k * 1000 + 500))
    mf.assign_groups(rows)
    sp = Splitter("t", SplitConfig.from_dict({"salt": "t", "stratify_seed": 0, "domain_field": "run", "buffer_frames": 30}))
    sp.ingest("b1", mf.splitter_images(rows))
    return rows, sp


def test_split_no_group_crosses_and_holdout_run():
    rows, sp = _world()
    assert sp.check_leaks() == []
    hold = sp.s.plan["holdout_domain"]
    assert hold                                                # 5 luot >= 4 -> giu 1 luot lam TEST
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    assert {split[r["image_id"]] for r in rows if r["run"] == hold and r["image_id"] in split} == {"test"}
    per_group = {}
    for r in rows:
        if r["image_id"] in split:
            per_group.setdefault(r["group_id"], set()).add(split[r["image_id"]])
    assert all(len(s) == 1 for s in per_group.values())


def test_break_group_in_two_splits_is_red():
    rows, sp = _world()
    iid = next(i for i, s in sp.s.image_split.items() if s == "train" and i not in sp.s.excluded and "a0_" in i)
    sp.s.image_split[iid] = "test"                             # pha thu: 1 anh cua nhom train dua sang test
    assert sp.check_leaks()


def test_ad_fit_only_good_train():
    rows, sp = _world()
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    fit = mf.ad_fit_images(rows, split)
    assert fit and all(split[i] == "train" for i in fit)
    lab = {r["image_id"]: r["label"] for r in rows}
    assert all(lab[i] == "good" for i in fit)
    split[fit[0]] = "test"                                     # pha thu: anh good cua test khong duoc lot vao tap fit
    assert fit[0] not in mf.ad_fit_images(rows, split)


def test_dev_inside_train_never_hold():
    """CA-018: dev chon nguong nam TRONG train; hold (be gold) va test giu nguyen; cung don vi -> cung vai tro."""
    rows, sp = _world()
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    roles = mf.train_roles(rows, split, "salt-x", "group_id", dev_frac=0.5)
    assert {roles[i] for i, s in split.items() if s == "train"} <= {"train_dev", "train_fit"}
    assert all(roles[i] == s for i, s in split.items() if s != "train")
    per_unit = {}
    for r in rows:
        if r["image_id"] in split:
            per_unit.setdefault(r["group_id"], set()).add(roles[r["image_id"]])
    assert all(len(v) == 1 for v in per_unit.values())
    fit = mf.ad_fit_images(rows, roles)
    assert fit and all(roles[i] == "train_fit" for i in fit)  # dev khong lot vao tap fit


def test_physical_units_merge_across_groups_and_runs():
    rows = [_row("a1", "inspection_01", "anomaly", 100), _row("a2", "inspection_01", "anomaly", 900),
            _row("a3", "inspection_02", "anomaly", 100), _row("a4", "inspection_02", "anomaly", 5000),
            _row("o1", "", "anomaly", None, "old_defect_folder")]
    mf.assign_groups(rows)
    h = {"a1": "00ff00ff00ff00ff", "a2": "00ff00ff00ff00ff", "a3": "00ff00ff00ff00ff", "a4": "ffffffffffffffff",
         "o1": "00ff00ff00ff00ff"}
    for r in rows:
        r["dhash"] = h[r["image_id"]]
    mf.physical_units(rows)
    pu = {r["image_id"]: r["physical_unit_id"] for r in rows}
    assert pu["a1"] == pu["a2"] == pu["a3"] == pu["o1"] != pu["a4"]   # gop khac nhom / khac luot / ca anh khong luot-khung
    assert {r["physical_status"] for r in rows} == {"unverified"}
    sp = Splitter("t", SplitConfig.from_dict({"salt": "t", "stratify_seed": 0, "buffer_frames": 30,
                                              "unit_field": "physical_unit_id"}))
    sp.ingest("b1", mf.splitter_images(rows, "physical_unit_id"))
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    assert len({split[i] for i in ("a1", "a2", "a3") if i in split}) == 1   # cung loi vat ly tam -> cung tap


def test_good_units_never_in_hold():
    """FID-003 v2.1 (Andy #552): gold chi gom khung co loi -> nhom chi co anh good khong vao be hold; luot test giu nguyen."""
    rows, _ = _world()
    sp = Splitter("t", SplitConfig.from_dict({"salt": "t", "stratify_seed": 0, "domain_field": "run", "buffer_frames": 30,
                                              "pool_ratio": {"train": 0.0, "hold": 1.0}}))   # pha thu: hash dua MOI thu vao hold
    sp.ingest("b1", mf.splitter_images(rows, "group_id", "train"))
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    hold_run = sp.s.plan["holdout_domain"]
    lab = {r["image_id"]: (r["label"], r["run"]) for r in rows}
    assert all(split[i] == "train" for i in split if lab[i][0] == "good" and lab[i][1] != hold_run)
    assert all(split[i] == "test" for i in split if lab[i][1] == hold_run)
    assert all(split[i] == "hold" for i in split if lab[i][0] == "anomaly" and lab[i][1] != hold_run)
    assert sp.check_leaks() == []
    ev = [e for e in sp.log.of("split_assignment") if e["assigned_by"] == "label_rule"]
    assert ev and all(lab[e["image_id"]][0] == "good" for e in ev)


def test_good_hold_frac_deterministic_and_bounded():
    """FID-011 v2.0: ~good_hold_frac don vi good vao hold, on dinh theo salt; 0 -> moi good vao train."""
    keys = [f"u{i}" for i in range(2000)]
    share = sum(mf.good_pool_of(k, "s", 0.15) == "hold" for k in keys) / len(keys)
    assert 0.12 < share < 0.18
    assert [mf.good_pool_of(k, "s", 0.15) for k in keys[:50]] == [mf.good_pool_of(k, "s", 0.15) for k in keys[:50]]
    assert all(mf.good_pool_of(k, "s", 0.0) == "train" for k in keys)
    rows, _ = _world()
    imgs = mf.splitter_images(rows, "group_id", "", "s", 0.5)
    assert {i.get("force_pool") for i in imgs if i["image_id"].startswith("r") and "g" in i["image_id"].split("a")[0][2:]} <= {"hold", "train"}
    assert all("force_pool" not in i for i in imgs if "a" in i["image_id"][2:4])   # anh loi khong bi ep be


def test_no_run_frame_images_train_only():
    """FID-011 v2.2: anh khong luot / khung (old_defect_folder) chi vao train, du hash muon dua vao hold."""
    rows, _ = _world()
    extra = [_row(f"o{i}", "", "anomaly", None, "old_defect_folder") for i in range(10)]
    allr = rows + extra
    mf.assign_groups(allr)
    sp = Splitter("t", SplitConfig.from_dict({"salt": "t", "stratify_seed": 0, "domain_field": "run", "buffer_frames": 30,
                                              "pool_ratio": {"train": 0.0, "hold": 1.0}}))   # pha thu: hash -> hold
    sp.ingest("b1", mf.splitter_images(allr, "group_id", no_run_frame_pool="train"))
    split = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    assert all(split[f"o{i}"] == "train" for i in range(10))
    assert sp.check_leaks() == []


def test_dhash_and_near_dup(tmp_path):
    from PIL import Image
    p1, p2 = tmp_path / "a.jpg", tmp_path / "b.jpg"
    Image.new("RGB", (64, 36), (10, 10, 10)).save(p1)
    Image.new("RGB", (64, 36), (10, 10, 10)).save(p2)
    h1, h2 = mf.dhash(p1), mf.dhash(p2)
    assert len(h1) == 16 and h1 == h2
    rows = [{"image_id": "a", "group_id": "x", "dhash": h1}, {"image_id": "b", "group_id": "y", "dhash": h2},
            {"image_id": "c", "group_id": "x", "dhash": h1}]
    pairs = mf.near_duplicates(rows)
    assert ("a", "b", 0) in pairs and all({p[0], p[1]} != {"a", "c"} for p in pairs)
