"""Test lvl.label_audit — LVL-FID-014 v1.0 §2 / §5 giai doan 1 (vai tro nhom, Gold Thiet ke A, giao nhau, kiem quyen)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lvl import label_audit as la  # noqa: E402
from lvl.gold import GoldLeakError  # noqa: E402
from lvl.split import AccessError  # noqa: E402


def _manifest():
    """3 luot x (6 nhom anomaly + 10 nhom good) trong train_fit, moi nhom 3 anh; + dev, hold, test, 1 nhom lan nhan."""
    m = []

    def add(gid, label, run, role, n=3):
        for i in range(n):
            m.append({"image_id": f"{gid}_{label}_{i}", "physical_unit_id": gid, "label": label, "run": run, "role": role})

    for run in ("r1", "r2", "r3"):
        for k in range(6):
            add(f"pu:{run}:a{k}", "anomaly", run, "train_fit")
        for k in range(10):
            add(f"pu:{run}:g{k}", "good", run, "train_fit")
    add("pu:r1:mix", "anomaly", "r1", "train_fit", 2)
    add("pu:r1:mix", "good", "r1", "train_fit", 1)
    add("pu:r4:d0", "anomaly", "r4", "train_dev")
    add("pu:r5:h0", "anomaly", "r5", "hold")
    add("pu:r6:t0", "good", "r6", "test")
    return m


FRAC = {"anomaly": 0.25, "good": 0.10}


def _roles(m=None, calib=(), exposed=(), seed=7):
    return la.assign_roles(m or _manifest(), calib_ids=calib, exposed_ids=exposed, gold_frac=FRAC, seed=seed)


def test_split_roles_mapped_and_locked():
    r = _roles()
    assert r["pu:r4:d0"]["role"] == "dev-select"
    assert r["pu:r5:h0"]["role"] == "locked" and r["pu:r6:t0"]["role"] == "locked"


def test_gold_counts_by_side_and_run_proportional():
    r = _roles()
    gold = [g for g, x in r.items() if x["role"] == "gold"]
    anom = [g for g in gold if r[g]["side"] == "anomaly"]
    good = [g for g in gold if r[g]["side"] == "good"]
    assert len(anom) == round(0.25 * 19) and len(good) == round(0.10 * 30)   # 18 nhom a + 1 nhom lan nhan; 30 nhom g
    assert {r[g]["run"] for g in good} == {"r1", "r2", "r3"}                  # 3 nhom good chia deu 3 luot


def test_mixed_label_group_is_anomaly_side_and_flagged():
    r = _roles()
    assert r["pu:r1:mix"]["side"] == "anomaly" and r["pu:r1:mix"]["mixed_label"]


def test_seed_deterministic_and_changes_with_seed():
    a, b, c = _roles(seed=1), _roles(seed=1), _roles(seed=2)
    pick = lambda r: sorted(g for g, x in r.items() if x["role"] == "gold")
    assert pick(a) == pick(b) and pick(a) != pick(c)


def test_calib_and_exposed_never_gold():
    m = _manifest()
    calib = [x["image_id"] for x in m if x["physical_unit_id"] == "pu:r1:g0"][:1]
    exposed = [x["image_id"] for x in m if x["physical_unit_id"].startswith("pu:r2:a")]
    for s in range(20):
        r = _roles(m, calib, exposed, seed=s)
        assert r["pu:r1:g0"]["role"] == "calib"
        assert all(r[f"pu:r2:a{k}"]["role"] == "audit-train" for k in range(6))


def test_selection_probability_recorded():
    r = _roles()
    good_r1 = [x for g, x in r.items() if x["side"] == "good" and x["run"] == "r1" and x["role"] in ("gold", "audit-train")]
    assert all(abs(x["p_select"] - 1 / 10) < 1e-9 for x in good_r1)


def test_no_score_input_design_a():
    """Thiet ke A: ham khong nhan diem / tang uu tien — chi bien biet truoc."""
    import inspect
    params = set(inspect.signature(la.assign_roles).parameters)
    assert not params & {"scores", "priority", "tier", "rank"}


def test_bad_gold_frac_rejected():
    with pytest.raises(la.AuditError):
        la.assign_roles(_manifest(), calib_ids=(), exposed_ids=(), gold_frac={"anomaly": 0.2}, seed=0)


def test_group_in_two_split_roles_rejected():
    m = _manifest()
    m.append({"image_id": "x", "physical_unit_id": "pu:r1:a0", "label": "anomaly", "run": "r1", "role": "hold"})
    with pytest.raises(la.AuditError):
        _roles(m)


def test_gold_images_capped_with_probability():
    m = _manifest()
    r = _roles(m)
    imgs = la.gold_images(m, r, max_per_group=2, seed=3)
    per = {}
    for x in imgs:
        per[x["group"]] = per.get(x["group"], 0) + 1
        assert abs(x["p_image"] - r[x["group"]]["p_select"] * 2 / 3) < 1e-9 or x["group"] == "pu:r1:mix"
    assert per and max(per.values()) <= 2


def test_check_disjoint_raises_on_overlap():
    m = _manifest()
    r = _roles(m)
    g = next(g for g, x in r.items() if x["role"] == "gold")
    img = next(x["image_id"] for x in m if x["physical_unit_id"] == g)
    assert la.check_disjoint(r, m, memory_ids=["pu:r4:d0_anomaly_0"])
    with pytest.raises(GoldLeakError):
        la.check_disjoint(r, m, memory_ids=[img])


def test_lock_roles_no_overwrite(tmp_path):
    r = _roles()
    p = tmp_path / "group_role.csv"
    h = la.lock_roles(r, p)
    assert len(h) == 64 and p.read_text(encoding="utf-8").startswith("group_id,role")
    with pytest.raises(la.AuditError):
        la.lock_roles(r, p)


def test_guard_denies_locked_and_gold_review_and_logs(tmp_path):
    m = _manifest()
    r = _roles(m)
    log = tmp_path / "audit_log.jsonl"
    guard = la.RoleGuard(r, m, log)
    g = next(g for g, x in r.items() if x["role"] == "gold")
    gimg = next(x["image_id"] for x in m if x["physical_unit_id"] == g)
    a = next(g for g, x in r.items() if x["role"] == "audit-train")
    aimg = next(x["image_id"] for x in m if x["physical_unit_id"] == a)
    assert guard.check(aimg, "review") == "audit-train"
    assert guard.check(gimg, "gold_label") == "gold"
    for img, op in (("pu:r5:h0_anomaly_0", "score"), ("pu:r6:t0_good_0", "review"), (gimg, "review"),
                    (gimg, "memory"), (gimg, "rubric_example"), ("unknown", "review"), (aimg, "teleport")):
        with pytest.raises(AccessError):
            guard.check(img, op)
    recs = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert len(recs) == 9 and sum(x["allowed"] for x in recs) == 2


def test_systematic_no_eligible_group_has_zero_probability():
    """v1.1 R8 / phan bien #896 C3: rut he thong — moi nhom du dieu kien cung pi = k / n > 0."""
    r = _roles()
    elig = [g for g, x in r.items() if x["role"] == "gold" or x["reason"] == "quan the Gold, khong duoc rut"]
    by_side = {s: [r[g]["p_select"] for g in elig if r[g]["side"] == s] for s in ("anomaly", "good")}
    assert all(p > 0 for ps in by_side.values() for p in ps)
    assert all(len(set(ps)) == 1 for ps in by_side.values())


def test_gold_images_carry_two_stage_probabilities():
    m = _manifest()
    r = _roles(m)
    out = la.gold_images(m, r, max_per_group=2, seed=1)
    for x in out:
        assert x["m_g"] == min(2, x["N_g"]) and abs(x["p_image"] - x["pi_g"] * x["m_g"] / x["N_g"]) < 1e-12


def test_exposed_flag_set_for_any_split_role():
    m = _manifest()
    r = _roles(m, exposed=["pu:r4:d0_anomaly_0", "pu:r1:a0_anomaly_0"])
    assert r["pu:r4:d0"]["exposed"] and r["pu:r1:a0"]["exposed"] and not r["pu:r2:a0"]["exposed"]
    assert la.roles_csv(r).splitlines()[0].endswith(",exposed")
