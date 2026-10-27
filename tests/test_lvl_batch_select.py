"""Test src/lvl/batch_select.py (FID-019 v1.1 §3.4 `batch`, QD 149, EXP-059 v1.0 §2.1 / §2.2): chon lo phan tang video,
targeted <= 30 % chi tu vong 2, canary 8, lo du phong, so vai tro, assertion truoc train — khong GPU."""
import pytest
from _lvl_world import world

from lvl import batch_select as B


def rows():
    r = []
    for v, n in (("vA", 40), ("vB", 40), ("vC", 10)):
        r += [{"image_id": f"{v}_{k}", "role": "train_fit", "run": v} for k in range(n)]
    r += [{"image_id": f"t{k}", "role": "test", "run": "inspection_14"} for k in range(5)]
    return r


def sel(**kw):
    a = dict(round_no=1, n=50, n_canary=8, seed=1, excluded_ids=set(), train_count_by_video={"vA": 30, "vB": 5, "vC": 0})
    a.update(kw)
    return B.select_batch(rows(), **a)


def test_round1_stratified_canary_reserve():
    s = sel(reserve_n=20)
    ids = [b["image_id"] for b in s["batch"]]
    assert len(ids) == 50 == len(set(ids)) and all(not i.startswith("t") for i in ids)
    assert s["videos"]["vC"] == 10                     # video it anh train nhat lay het truoc
    assert s["videos"]["vB"] >= s["videos"]["vA"]
    assert sum(1 for b in s["batch"] if b.get("canary")) == 8
    assert all(b["selection_source"] == "random_video" for b in s["batch"])
    assert len(s["reserve"]) == 20 and not set(ids) & {r["image_id"] for r in s["reserve"]}
    assert sel()["batch"] == sel()["batch"]            # tat dinh theo seed


def test_targeted_rules():
    with pytest.raises(B.BatchError, match="vong 2"):
        sel(targeted=[("vA_1", "mold_sot")])
    with pytest.raises(B.BatchError, match="30"):
        sel(round_no=2, targeted=[(f"vA_{k}", "mold_sot") for k in range(16)])
    with pytest.raises(B.BatchError, match="ngoai pool"):
        sel(round_no=2, targeted=[("t1", "x")])
    s = sel(round_no=2, targeted=[(f"vA_{k}", "mold_sot") for k in range(15)])
    src = [b["selection_source"] for b in s["batch"]]
    assert src.count("targeted:mold_sot") == 15 and src.count("random_video") == 35 and s["n_targeted"] == 15


def test_ledger_and_check_before_train(tmp_path):
    w = world(tmp_path)
    st = w["store"]
    s = sel()
    B.record_batch(st, "s1b001", s, "claude")
    with pytest.raises(B.BatchError, match="lo khac"):
        B.record_batch(st, "s1b002", s, "claude")
    led = B.ledger(st)
    can = [b["image_id"] for b in s["batch"] if b.get("canary")]
    norm = [b["image_id"] for b in s["batch"] if not b.get("canary")]
    assert all("canary" in led[i]["roles"] and led[i]["canary_round"] == 1 for i in can)
    role_of = {r["image_id"]: r["role"] for r in rows()}
    done = {i: True for i in can + norm}
    errs = B.check_before_train(st, can + norm, role_of=role_of, annotation_complete=done, protected_ids=set(),
                                blind_before_draft={})
    assert sum("chua co ban ve mu" in e for e in errs) == 8 and sum("chua do xong" in e for e in errs) == 8
    for i in can:
        B.mark_canary_measured(st, i, 1, "claude")
    assert B.check_before_train(st, can + norm, role_of=role_of, annotation_complete=done, protected_ids=set(),
                                blind_before_draft={i: True for i in can}) == []
    errs = B.check_before_train(st, norm[:2] + ["t1"], role_of=role_of, annotation_complete={norm[0]: True},
                                protected_ids={"t1"}, blind_before_draft={}, anchor_videos={"vA"}, gold_videos={"vA"})
    assert any("chua annotation_complete" in e for e in errs) and any("bao ve" in e for e in errs)
    assert any("khong phai train_fit" in e for e in errs) and any("giao video I-gold" in e for e in errs)
    with pytest.raises(B.BatchError, match="toan anh"):
        B.mark_negative(st, norm[0], whole_image_checked=False, n_defects=0, by="andy")
    with pytest.raises(B.BatchError, match="0 vet"):
        B.mark_negative(st, norm[0], whole_image_checked=True, n_defects=2, by="andy")
    B.mark_negative(st, norm[0], whole_image_checked=True, n_defects=0, by="andy")
    assert B.ledger(st)[norm[0]]["negative"]
