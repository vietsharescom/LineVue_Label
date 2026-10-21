"""@verifies SRS-P1-005 SRS-P1-006 — LVL-FID-008 v1.2 §3.10a (QD 82 / 83): P17 vai tro du lieu · P24 (phan CONFIG_LOCKED +
K6 bat buoc) · P26 (phan lo du lieu) · P28 gold_final != tap chon model, keep_candidate / final_evaluate."""
import pytest
from _lvl_world import world

from lvl import data_roles as dr
from lvl.data_roles import RolesError

BY = "Andy Phan"
DEV = {f"d{i}": f"dsha{i}" for i in range(3)}
FIN = {f"h{i}": f"hsha{i}" for i in range(3)}
UNITS = {**{f"d{i}": f"ud{i}" for i in range(3)}, **{f"h{i}": f"uh{i}" for i in range(3)}, "h9": "uh9"}
SPLIT = {**{i: "train_dev" for i in DEV}, **{i: "hold" for i in FIN}, "h9": "hold", "t0": "train_fit"}
CONFIG = {"source": "linevue_region", "prep": {"crop": "cable_mask", "tiles": 3, "zoom": 2.5}, "prompt": "p1",
          "model": "Qwen/Qwen3-VL-4B-Instruct", "revision": "r1", "sam3": {"resize_mode": "squash_1008", "on": "tile"}}
GATE = {"p_min": 0.5, "r_min": 0.3, "kind": "pilot_threshold"}


def setup(tmp_path):
    w = world(tmp_path)
    log = w["log"]
    dr.set_roles(log, "gold_dev", "andy_v1", DEV, UNITS, BY, "gold_andy = dev (QD 82 Q11)", split_version="v4")
    dr.set_roles(log, "gold_final", "final_v1", FIN, UNITS, BY, "tach tu hold (Q17)", split_version="v4", forbid_units={"uh9"})
    return w, log


def test_p17_roles_no_state_change_and_clash(tmp_path):
    w = world(tmp_path)
    log = w["log"]
    before = {c: log.state(c, 1) for c in ("crack", "bent")}
    with pytest.raises(RolesError, match="--by"):
        dr.set_roles(log, "gold_dev", "v1", DEV, UNITS, "", "x", split_version="v4")
    with pytest.raises(RolesError, match="vai tro la"):
        dr.set_roles(log, "train", "v1", DEV, UNITS, BY, "x", split_version="v4")
    dr.set_roles(log, "gold_dev", "andy_v1", DEV, UNITS, BY, "dev", split_version="v4")
    assert {c: log.state(c, 1) for c in ("crack", "bent")} == before          # khong chuyen trang thai lop
    with pytest.raises(RolesError, match="vai tro khac"):
        dr.set_roles(log, "gold_final", "final_v1", {"d0": "dsha0"}, UNITS, BY, "x", split_version="v4")
    with pytest.raises(RolesError, match="don vi"):                           # Q17: phan hold giu lai cho FID-012
        dr.set_roles(log, "gold_final", "final_v1", {"h9": "x"}, UNITS, BY, "x", split_version="v4", forbid_units={"uh9"})
    s = dr.summary(log)
    assert s["roles"] == {"gold_dev": 3, "gold_final": 0}


def test_p17_hold_without_role_blocked(tmp_path):
    w, log = setup(tmp_path)
    with pytest.raises(RolesError, match="hold chua ghi vai tro"):
        dr.guard_model_run(log, ["h9"], SPLIT)
    assert dr.guard_model_run(log, ["d0", "t0"], SPLIT) == []                 # dev / train: chay tu do


def test_p24_config_locked_requires_k6_and_gate(tmp_path):
    w, log = setup(tmp_path)
    with pytest.raises(RolesError, match="resize_mode"):
        dr.lock_config(log, {**CONFIG, "sam3": {"on": "tile"}}, GATE, "final_v1", BY, "khoa")
    with pytest.raises(RolesError, match="thieu"):
        dr.lock_config(log, {k: v for k, v in CONFIG.items() if k != "prep"}, GATE, "final_v1", BY, "khoa")
    with pytest.raises(RolesError, match="pilot_threshold"):
        dr.lock_config(log, CONFIG, {**GATE, "kind": "san_pham"}, "final_v1", BY, "khoa")
    n = len(log.events)
    ch = dr.lock_config(log, CONFIG, GATE, "final_v1", BY, "chon A3 tren gold_dev")
    assert dr.locked(log, ch)["gate"]["p_min"] == 0.5 and len(log.events) == n + 1
    assert dr.locked(log, ch)["class_id"] is None                             # khong chuyen trang thai lop


def test_p26_exposure_before_lock(tmp_path):
    w, log = setup(tmp_path)
    assert dr.guard_model_run(log, ["h0"], SPLIT, prep_only=True) == []     # S0 mask cap = chuan bi co dinh
    with pytest.raises(RolesError, match="chua CONFIG_LOCKED"):
        dr.guard_model_run(log, ["h0", "h1"], SPLIT, config_hash="chua_khoa")
    got = dr.guard_model_run(log, ["h0"], SPLIT, accept_exposure=True, by=BY, reason="thu nhanh")
    assert got == ["h0"] and "h0" in dr.exposed(log)
    with pytest.raises(RolesError, match="da lo"):                             # anh lo khong vao gold_final moi
        dr.set_roles(log, "gold_final", "final_v2", {"h0": "hsha0"}, UNITS, BY, "x", split_version="v4")
    ch = dr.lock_config(log, CONFIG, GATE, "final_v1", BY, "khoa")
    assert dr.guard_model_run(log, ["h1"], SPLIT, config_hash=ch) == []     # da khoa -> khong lo
    with pytest.raises(RolesError, match="da lo"):                             # bo final_v1 co h0 lo -> chan cham
        dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash=ch)


def test_p28_final_once_downgrade_and_purpose(tmp_path):
    w, log = setup(tmp_path)
    ch1 = dr.lock_config(log, CONFIG, GATE, "final_v1", BY, "khoa A3")
    with pytest.raises(RolesError, match="keep_candidate chi dung gold_dev"):
        dr.check_gold_use(log, "keep_candidate", "gold_final", "final_v1", config_hash=ch1)
    with pytest.raises(RolesError, match="final_evaluate chi dung gold_final"):
        dr.check_gold_use(log, "final_evaluate", "gold_dev", "andy_v1")
    assert dr.check_gold_use(log, "keep_candidate", "gold_dev", "andy_v1")["independent"] is False
    with pytest.raises(RolesError, match="CONFIG_LOCKED"):
        dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash="khac")
    assert dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash=ch1) == \
        {"independent": True, "label": "gold_final"}
    dr.record_final_scored(log, "final_v1", ch1, "sha_kq", BY, "cham 1 lan")
    with pytest.raises(RolesError, match="lan 2"):
        dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash=ch1)
    ch2 = dr.lock_config(log, {**CONFIG, "prompt": "p2"}, GATE, "final_v1", BY, "thay prompt sau khi thay so")
    with pytest.raises(RolesError, match="GOLD_DOWNGRADED"):                 # khoa moi khong khoi phuc doc lap
        dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash=ch2)
    dr.downgrade(log, "final_v1", BY, "toi uu tiep tren so gold_final")
    assert dr.check_gold_use(log, "final_evaluate", "gold_final", "final_v1", config_hash=ch2) == \
        {"independent": False, "label": "gold_final_exposed"}
    s = dr.summary(log)
    assert s["downgraded"] == ["final_v1"] and len(s["configs_locked"]) == 2
