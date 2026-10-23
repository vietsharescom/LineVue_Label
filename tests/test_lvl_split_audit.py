"""@verifies SRS-CS-002 SRS-CS-003 SRS-CS-004 — FID-017 v1.2 T0: phan tach du lieu 3 tang, co SPLIT_UNVERIFIED, quyen chay
nguon, cap lang gieng (src/lvl/split_audit.py)."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import pytest

from lvl import split_audit as sa


def _img(i, run, group, dhash, status="estimated"):
    return {"image_id": i, "run": run, "group_id": group, "dhash": dhash, "independence_status": status}


FAR = ["0000000000000000", "ffffffffffffffff", "00000000ffffffff", "ffffffff00000000", "0f0f0f0f0f0f0f0f", "f0f0f0f0f0f0f0f0"]


def _world():
    m = [_img("tf1", "r1", "r1:a", FAR[0]), _img("bk1", "r1", "r1:b", FAR[1]), _img("ca1", "r2", "r2:a", FAR[2]),
         _img("gd1", "r1", "r1:c", FAR[3]), _img("gf1", "r9", "r9:a", FAR[4]), _img("gf2", "r9", "r9:b", FAR[5])]
    roles = {"tf1": "train_fit", "bk1": "normal_bank", "ca1": "normal_calibration", "gd1": "gold_dev",
             "gf1": "gold_final", "gf2": "gold_final"}
    return m, roles


def _record(n=30, same=0, unsure=0):
    dec = ["same_physical"] * same + ["unsure"] * unsure
    dec += ["different"] * (n - len(dec))
    return {"pairs": [{"target": f"t{k}", "other": f"o{k}", "decision": d} for k, d in enumerate(dec)], "by": "andy"}


# ------------------------------------------------------------------ vai tro
def test_assign_one_role_per_image():
    m, roles = _world()
    assert sa.assign(m, roles) == roles
    with pytest.raises(sa.SplitError):
        sa.assign(m, [("tf1", "train_fit"), ("tf1", "gold_dev")])
    with pytest.raises(sa.SplitError):
        sa.assign(m, {"khong_co": "train_fit"})
    with pytest.raises(sa.SplitError):
        sa.assign(m, {"tf1": "la"})
    assert sa.roles_hash(roles) == sa.roles_hash(dict(reversed(list(roles.items()))))


# ------------------------------------------------------------------ 3 tang (3 test am)
def test_clean_world_passes():
    m, roles = _world()
    r = sa.check(m, roles)
    assert r["violations"] == []
    assert r["fallback"] == [("normal_bank", "gold_dev")]                  # bank va gold_dev chung r1 -> lui, nhung sach


def test_tier1_near_duplicate_blocks():
    m, roles = _world()
    m.append(_img("gd2", "r1", "r1:d", FAR[1][:-1] + "e"))                # gan trung bk1 (1 bit)
    roles["gd2"] = "gold_dev"
    v = sa.check(m, roles)["violations"]
    assert any(x["tier"] == 1 and x["kind"] == "near_dhash" and x["roles"] == ["normal_bank", "gold_dev"] for x in v)


def test_tier2_bank_calibration_same_group_blocks():
    m, roles = _world()
    m.append(_img("ca2", "r1", "r1:b", FAR[5]))                           # cung group voi bk1
    roles["ca2"] = "normal_calibration"
    v = sa.check(m, roles)["violations"]
    assert any(x["tier"] == 2 and x["kind"] == "same_group" for x in v)


def test_tier3_train_fit_vs_gold_blocks():
    m, roles = _world()
    m.append(_img("gd3", "r1", "r1:a", "1234123412341234"))               # cung group voi tf1
    roles["gd3"] = "gold_dev"
    v = sa.check(m, roles)["violations"]
    assert any(x["tier"] == 3 and x["kind"] == "same_group" and x["roles"] == ["train_fit", "gold_dev"] for x in v)


# ------------------------------------------------------------------ co SPLIT_UNVERIFIED
def test_flag_off_only_with_run_split_and_valid_review():
    m, roles = _world()
    c = sa.check(m, roles)
    assert sa.split_unverified(m, roles, c, _record())["on"] is False
    assert sa.split_unverified(m, roles, c, None)["on"] is True                    # thieu ban ghi
    assert sa.split_unverified(m, roles, c, _record(same=1))["on"] is True         # 1 cap same_physical
    assert sa.split_unverified(m, roles, c, _record(unsure=3))["on"] is True       # > 2 unsure
    assert sa.split_unverified(m, roles, c, _record(n=29))["on"] is True           # < 30 cap


def test_flag_on_when_unknown_or_fallback():
    m, roles = _world()
    m[4]["independence_status"] = "unknown"
    c = sa.check(m, roles)
    assert any("unknown" in r for r in sa.split_unverified(m, roles, c, _record())["reasons"])
    m, roles = _world()
    m.append(_img("bk2", "r9", "r9:z", "abcdabcdabcdabcd"))               # bank chung run voi gold_final -> lui
    roles["bk2"] = "normal_bank"
    c = sa.check(m, roles)
    out = sa.split_unverified(m, roles, c, _record())
    assert out["on"] is True and any("lui ve" in r for r in out["reasons"])


# ------------------------------------------------------------------ quyen chay nguon
def test_permissions():
    assert sa.permission("TRAIN_DRAFT", "train_fit") == "allowed"
    assert sa.permission("TRAIN_DRAFT", "gold_final") == "blocked"
    assert sa.permission("EVAL_LOCKED", "gold_final", "h1", "h1") == "allowed"
    assert sa.permission("EVAL_LOCKED", "gold_final", "h2", "h1") == "blocked"     # hash khac hash khoa
    assert sa.permission("EVAL_LOCKED", "gold_final", None, None) == "blocked"
    assert sa.permission("EVAL_LOCKED", "train_fit", "h1", "h1") == "blocked"
    assert sa.permission("DEV_EXPLORE", "gold_dev") == "allowed"
    assert sa.permission("DEV_EXPLORE", "hold") == "blocked"
    assert sa.permission("KHAC", "train_fit") == "blocked"


# ------------------------------------------------------------------ cap lang gieng
def test_neighbor_pairs_cross_boundary_sorted():
    m, roles = _world()
    m.append(_img("tf2", "r1", "r1:x", FAR[4][:-1] + "e"))               # gan gf1 (1 bit)
    roles["tf2"] = "train_fit"
    p = sa.neighbor_pairs(m, roles, n=5)
    assert [x["target"] for x in p] == ["gf1", "gf2"]                     # moi anh gold_final 1 dong
    assert p[0]["other"] == "tf2" and p[0]["dhash"] == 1 and p[0]["dhash"] <= p[1]["dhash"]
    assert all(x["other_role"] != "gold_final" for x in p)
