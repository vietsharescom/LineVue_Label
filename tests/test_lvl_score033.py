"""Test LVL-EXP-033 score033.py (buoc 3b cham niem phong): tap cham, fold theo nhom, bo nho, unavailable, chay tiep, niem phong.
Chi CPU — embedding / diem thay bang ham gia (numpy)."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN"))
import score033 as sc  # noqa: E402
from lvl import label_audit as la  # noqa: E402
from lvl.split import AccessError  # noqa: E402


def _world(n_good=4, n_anom=3):
    """2 luot x (n_good nhom good + n_anom nhom anomaly) audit-train, 2 anh / nhom; + gold, calib, dev, mixed, hold, test."""
    spec = {}
    for run in ("r1", "r2"):
        for k in range(n_good):
            spec[f"pu:{run}:g{k}"] = ("audit-train", "train", ["good", "good"])
        for k in range(n_anom):
            spec[f"pu:{run}:a{k}"] = ("audit-train", "train", ["anomaly", "anomaly"])
    spec.update({"pu:r1:gold": ("gold", "train", ["good", "anomaly"]), "pu:r1:cal": ("calib", "train", ["good"]),
                 "pu:r2:dev": ("dev-select", "train", ["good", "anomaly"]), "pu:r1:mix": ("audit-train", "train", ["good", "anomaly"]),
                 "pu:r3:h": ("locked", "hold", ["good"]), "pu:r3:t": ("locked", "test", ["anomaly"])})
    man, roles = [], {}
    for gid, (role, split, labels) in spec.items():
        run = gid.split(":")[1]
        roles[gid] = {"group_id": gid, "role": role, "side": "anomaly" if "anomaly" in labels else "good", "run": run,
                      "n_images": str(len(labels)), "mixed_label": "1" if len(set(labels)) > 1 else "0", "p_select": "0", "reason": ""}
        for i, lab in enumerate(labels):
            iid = f"{gid.replace(':', '_')}_{i}"
            man.append({"image_id": iid, "physical_unit_id": gid, "split": split, "label": lab, "run": run, "frame": i,
                        "role": "train_dev" if role == "dev-select" else ("train_fit" if split == "train" else split),
                        "path": f"{lab}/{iid}.jpg"})
    return man, roles


def _cmap(man, flagged=()):
    return {r["image_id"]: {"image_id": r["image_id"], "crop_sha256": "c", "crop_xyxy": "[0, 0, 4, 4]", "rot90": "False",
                            "flags": "sam3_iou_lt_0.9" if r["image_id"] in flagged else ""} for r in man}


def _cable(tmp, man, skip=()):
    for r in man:
        if r["image_id"] in skip:
            continue
        for sub in ("bgfill", "mask"):
            p = tmp / sub / sc.png(r)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"x")
    return tmp


def _rows(man, roles):
    return [{**r, "_role": roles[r["physical_unit_id"]]["role"]} for r in sc.scoring_rows(man, roles)]


def test_scoring_rows_only_audit_dev_and_refuses_bad():
    man, roles = _world()
    rows = sc.scoring_rows(man, roles)
    assert {roles[r["physical_unit_id"]]["role"] for r in rows} == {"audit-train", "dev-select"}
    assert not any(g in r["physical_unit_id"] for r in rows for g in ("gold", "cal", "r3"))
    roles["pu:r3:t"]["role"] = "dev-select"
    with pytest.raises(la.AuditError, match="split khac 'train'"):
        sc.scoring_rows(man, roles)
    man, roles = _world()
    del roles["pu:r3:h"]
    with pytest.raises(la.AuditError, match="thieu vai tro"):
        sc.scoring_rows(man, roles)


def test_guard_score_and_memory(tmp_path):
    man, roles = _world()
    g = la.RoleGuard(roles, man, tmp_path / "log.jsonl")
    for iid in ("pu_r1_gold_0", "pu_r1_cal_0", "pu_r3_h_0", "pu_r3_t_0"):
        with pytest.raises(AccessError):
            g.check(iid, "score")
    with pytest.raises(AccessError):
        g.check("pu_r2_dev_0", "memory")


def test_memory_excludes_gold_calib_dev_mixed_flagged():
    man, roles = _world()
    mem = sc.memory_rows(man, roles, _cmap(man, flagged={"pu_r1_g0_0"}))
    ids = {r["image_id"] for r in mem}
    assert "pu_r1_g0_0" not in ids and "pu_r1_g0_1" in ids
    assert all(r["label"] == "good" and roles[r["physical_unit_id"]]["role"] == "audit-train" for r in mem)
    assert not any(g in i for i in ids for g in ("gold", "cal", "dev", "mix"))
    no_map = sc.memory_rows(man, roles, {})
    assert no_map == []


def test_folds_by_group_deterministic_balanced():
    man, roles = _world(n_good=6, n_anom=5)
    f1, f2 = sc.assign_folds(roles, 5, 20261018), sc.assign_folds(roles, 5, 20261018)
    audit = {g for g, v in roles.items() if v["role"] == "audit-train"}
    assert f1 == f2 and set(f1) == audit and set(f1.values()) == set(range(5))
    sizes = np.bincount(list(f1.values()))
    assert sizes.max() - sizes.min() <= 1
    # moi anh cua mot nhom cung fold (fold gan theo nhom)
    by_g = {}
    for r in man:
        if r["physical_unit_id"] in f1:
            by_g.setdefault(r["physical_unit_id"], set()).add(f1[r["physical_unit_id"]])
    assert all(len(v) == 1 for v in by_g.values())
    assert sc.assign_folds(roles, 5, 1) != f1


def _backend(man, calls=None, dev_like="pu:r1:g0"):
    """Dac trung = one-hot theo nhom (anh dev giong nhom `dev_like`): khong bo nhom minh -> kc 0, bo -> kc 1."""
    gids = sorted({r["physical_unit_id"] for r in man})
    idx = {g: i for i, g in enumerate(gids)}

    def embed(r):
        if calls is not None:
            calls.append(r["image_id"])
        g = dev_like if "dev" in r["physical_unit_id"] else r["physical_unit_id"]
        f = np.zeros((2, 2, len(gids)), np.float32)
        f[..., idx[g]] = 1
        return f

    def knn(bank, f, excl):
        s, e = excl
        sim = f.reshape(-1, f.shape[-1]) @ bank.T
        if e > s:
            sim[:, s:e] = -np.inf
        return (1 - sim.max(1)).reshape(f.shape[:2])

    return {"embed": embed, "take": lambda flat, i: flat[i], "cat": np.concatenate, "knn": knn,
            "to_score": lambda r, d: (float(d.mean()), "scored")}


@pytest.mark.parametrize("mode", ["logo", "kfold"])
def test_dinov2_excludes_own_group_or_fold(tmp_path, mode):
    man, roles = _world()
    cable = _cable(tmp_path / "cable", man)
    rows, mem = _rows(man, roles), sc.memory_rows(man, roles, _cmap(man))
    folds = sc.assign_folds(roles, 5) if mode == "kfold" else {}
    out = tmp_path / "d.jsonl"
    sc.run_dinov2(rows, mem, roles, mode=mode, folds=folds, backend=_backend(man), out_jsonl=out, cable=cable, log=lambda s: None)
    rec = sc.read_done(out)
    assert set(rec) == {r["image_id"] for r in rows}
    assert rec["pu_r1_g0_0"]["score"] == pytest.approx(1.0)      # bo nhom minh -> khong thay chinh no trong bo nho
    assert rec["pu_r2_dev_0"]["score"] == pytest.approx(0.0)     # dev cham voi toan bo nho
    assert rec["pu_r2_dev_0"]["fold"] == "all"
    if mode == "kfold":
        assert rec["pu_r1_g0_0"]["fold"] == folds["pu:r1:g0"]


def test_unavailable_when_mask_missing_and_memory_empty(tmp_path):
    man, roles = _world(n_good=1, n_anom=1)
    for g in ("pu:r2:g0",):                                       # chi con 1 nhom good trong bo nho
        roles[g]["role"] = "calib"
    cable = _cable(tmp_path / "cable", man, skip={"pu_r1_a0_0"})
    rows, mem = _rows(man, roles), sc.memory_rows(man, roles, _cmap(man))
    assert {r["physical_unit_id"] for r in mem} == {"pu:r1:g0"}
    out = tmp_path / "d.jsonl"
    sc.run_dinov2(rows, mem, roles, mode="logo", folds={}, backend=_backend(man), out_jsonl=out, cable=cable, log=lambda s: None)
    rec = sc.read_done(out)
    assert rec["pu_r1_a0_0"]["status"] == "unavailable" and "thieu" in rec["pu_r1_a0_0"]["reason"]
    assert rec["pu_r1_g0_0"]["status"] == "unavailable" and rec["pu_r1_g0_0"]["score"] is None   # khong lui in-sample
    assert rec["pu_r1_a0_1"]["status"] == "scored"


def test_resume_skips_done(tmp_path):
    man, roles = _world()
    cable = _cable(tmp_path / "cable", man)
    rows, mem = _rows(man, roles), sc.memory_rows(man, roles, _cmap(man))
    out = tmp_path / "d.jsonl"
    sc.run_dinov2(rows[:5], mem, roles, mode="logo", folds={}, backend=_backend(man), out_jsonl=out, cable=cable, log=lambda s: None)
    with out.open("a", encoding="utf-8") as f:
        f.write('{"image_id": "cut')                               # dong hong khi ngat
    calls = []
    sc.run_dinov2(rows, mem, roles, mode="logo", folds={}, backend=_backend(man, calls), out_jsonl=out, cable=cable, log=lambda s: None)
    scored_calls = calls[len(mem):]
    assert not set(scored_calls) & {r["image_id"] for r in rows[:5]}
    assert len(scored_calls) == len(rows) - 5 and len(sc.read_done(out)) == len(rows)
    calls.clear()
    sc.run_dinov2(rows, mem, roles, mode="logo", folds={}, backend=_backend(man, calls), out_jsonl=out, cable=cable, log=lambda s: None)
    assert calls == []                                            # da du -> khong nap model / khong tinh bo nho


def test_finalize_pct_only_runs_with_both_labels():
    recs = {"a": {"image_id": "a", "status": "scored", "score": 0.9, "run": "r1"},
            "b": {"image_id": "b", "status": "scored", "score": 0.1, "run": "r1"},
            "c": {"image_id": "c", "status": "scored", "score": 0.5, "run": "r2"},
            "d": {"image_id": "d", "status": "unavailable", "score": None, "run": "r2"}}
    fin = {d["image_id"]: d for d in sc.finalize(recs, {"a": "anomaly", "b": "good", "c": "good", "d": "anomaly"})}
    assert fin["a"]["rank"] == 1 and fin["c"]["rank"] == 2 and fin["d"]["rank"] is None
    assert fin["a"]["pct_in_run"] == 0.75 and fin["b"]["pct_in_run"] == 0.25
    assert fin["c"]["pct_in_run"] is None                         # r2 chi 1 nhan trong anh scored


def test_seal_refuses_overwrite(tmp_path):
    f = tmp_path / "x.jsonl"
    f.write_text("{}\n", encoding="utf-8")
    seal = sc.write_seal(tmp_path, [f], {"k": 5}, {}, git={"commit": "abc", "dirty": False})
    assert seal["files"]["x.jsonl"] == sc.sha256(f) and seal["git"]["commit"] == "abc" and seal["created_utc"]
    with pytest.raises(SystemExit, match="khong ghi de"):
        sc.write_seal(tmp_path, [f], {}, {})


def test_main_fake_end_to_end(tmp_path, monkeypatch, capsys):
    man, roles = _world()
    cable = _cable(tmp_path / "cable", man, skip={"pu_r1_a0_0"})
    with (cable / "cable_map_full.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["image_id", "crop_sha256", "crop_xyxy", "rot90", "flags"])
        w.writeheader()
        w.writerows(_cmap(man).values())
    mpath, rpath = tmp_path / "manifest.json", tmp_path / "group_role.csv"
    mpath.write_text(json.dumps(man), encoding="utf-8")
    rpath.write_text(la.roles_csv({g: {**v, "n_images": int(v["n_images"]), "mixed_label": v["mixed_label"] == "1", "p_select": 0.0}
                                   for g, v in roles.items()}), encoding="utf-8")
    monkeypatch.setattr(sc, "git_state", lambda root=None: {"commit": "fake", "dirty": True})
    be = {"dinov2": lambda c: {**_backend(man), "info": {"model": "fake-dino"}},
          "anomalyclip": lambda c: {"map": lambda r, cm: np.full((2, 2), 0.123457), "to_score": lambda r, m: (float(m.mean()), "scored"),
                                    "info": {"checkpoint_sha256": "fake"}}}
    args = ["--manifest", str(mpath), "--roles", str(rpath), "--cable", str(cable), "--out", str(tmp_path / "out"),
            "--audit-log", str(tmp_path / "audit.jsonl")]
    sc.main(args + ["--model", "dinov2"], backends=be)
    d = tmp_path / "out" / "v1"
    assert (d / "scores_dinov2.csv").exists() and not (d / "SEAL_MANIFEST.json").exists()   # 1 model -> chua niem phong
    sc.main(args + ["--model", "anomalyclip"], backends=be)
    seal = json.loads((d / "SEAL_MANIFEST.json").read_text(encoding="utf-8"))
    assert {"dinov2.jsonl", "anomalyclip.jsonl", "scores_dinov2.csv", "scores_anomalyclip.csv"} <= set(seal["files"])
    assert seal["config"]["folds"] == "logo" and seal["checkpoints"]["anomalyclip"]["checkpoint_sha256"] == "fake"
    out = capsys.readouterr().out
    assert "0.1234" not in out and "1.0" not in out                                     # khong in diem tung anh
    log = [json.loads(x) for x in (tmp_path / "audit.jsonl").read_text(encoding="utf-8").splitlines()]
    assert all(x["allowed"] for x in log) and {x["op"] for x in log} == {"score", "memory"}
    assert not any(x["role"] in ("gold", "calib", "locked") for x in log)
    with pytest.raises(SystemExit, match="niem phong"):
        sc.main(args, backends=be)
    sc.main(args + ["--limit", "4", "--seal", "--model", "dinov2"], backends=be)                 # thu kho -> dry_v1
    assert (tmp_path / "out" / "dry_v1" / "SEAL_MANIFEST.json").exists()
