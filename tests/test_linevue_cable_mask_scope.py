"""Test scripts/linevue_cable_mask.py --scope missing (LVL-EXP-033 §2.5 buoc 3a): chon anh thieu mask, tu choi vai tro / split,
khong cham artefact EXP-022. Chi CPU — Qwen / SAM 3 thay bang gia."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import linevue_cable_mask as cm  # noqa: E402
from lvl import label_audit as la  # noqa: E402
from lvl.split import AccessError  # noqa: E402


def _world():
    """nhom -> (vai tro, split, nhan, so anh)."""
    spec = {"pu:r1:a0": ("audit-train", "train", "anomaly", 3), "pu:r1:g0": ("audit-train", "train", "good", 2),
            "pu:r1:a1": ("gold", "train", "anomaly", 2), "pu:r1:g1": ("calib", "train", "good", 1),
            "pu:r2:d0": ("dev-select", "train", "anomaly", 2), "pu:r3:h0": ("locked", "hold", "anomaly", 2),
            "pu:r3:t0": ("locked", "test", "good", 1)}
    man, roles = [], {}
    for gid, (role, split, label, n) in spec.items():
        roles[gid] = {"group_id": gid, "role": role, "side": label, "run": gid.split(":")[1], "n_images": str(n),
                      "mixed_label": "0", "p_select": "0", "reason": ""}
        for i in range(n):
            iid = f"{gid.replace(':', '_')}_{i}"
            man.append({"image_id": iid, "physical_unit_id": gid, "split": split, "label": label, "run": gid.split(":")[1],
                        "role": {"train": "train_fit", "hold": "hold", "test": "test"}[split] if role != "dev-select" else "train_dev",
                        "frame": i, "path": f"{label}/{iid}.jpg"})
    return man, roles


def test_select_missing_skips_existing_and_other_roles(tmp_path):
    man, roles = _world()
    (tmp_path / "anomaly").mkdir()
    (tmp_path / "anomaly" / "pu_r1_a0_0.png").write_bytes(b"x")
    sel = [r["image_id"] for r in cm.select_missing(man, roles, tmp_path, done=["pu_r1_a0_1"])]
    assert sel == ["pu_r1_a0_2", "pu_r1_g0_0", "pu_r1_g0_1", "pu_r2_d0_0", "pu_r2_d0_1"]   # khong gold / calib / locked


def test_select_missing_refuses_bad_roles(tmp_path):
    man, roles = _world()
    roles["pu:r3:h0"]["role"] = "audit-train"                   # nhom hold bi gan nham vai tro cham
    with pytest.raises(la.AuditError, match="split khac 'train'"):
        cm.select_missing(man, roles, tmp_path)
    man, roles = _world()
    del roles["pu:r1:a1"]
    with pytest.raises(la.AuditError, match="thieu vai tro"):
        cm.select_missing(man, roles, tmp_path)
    man, roles = _world()
    roles["pu:r1:a1"]["role"] = "whatever"
    with pytest.raises(la.AuditError, match="vai tro la"):
        cm.select_missing(man, roles, tmp_path)


def test_guard_refuses_gold_calib_locked(tmp_path):
    man, roles = _world()
    g = la.RoleGuard(roles, man, tmp_path / "log.jsonl")
    for iid in ("pu_r1_a1_0", "pu_r1_g1_0", "pu_r3_h0_0", "pu_r3_t0_0"):
        with pytest.raises(AccessError):
            g.check(iid, "score")


def test_rows_missing_qa20_seeded_and_logged(tmp_path, monkeypatch):
    man, roles = _world()
    monkeypatch.setattr(cm, "OUT", tmp_path)
    a = SimpleNamespace(qa20=True, limit=0, audit_log=tmp_path / "audit.jsonl")
    s1 = [r["image_id"] for r in cm.rows_missing(man, roles, a)]
    s2 = [r["image_id"] for r in cm.rows_missing(man, roles, a)]
    assert s1 == s2 and len(s1) == 7                             # tap thieu nho hon 20 -> lay het, chi split train
    log = [json.loads(x) for x in (tmp_path / "audit.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {d["op"] for d in log} == {"score"} and all(d["allowed"] for d in log)
    a.limit = 2
    assert len(cm.rows_missing(man, roles, a)) == 2


def _h(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_fake_run_keeps_exp022_artefacts(tmp_path, monkeypatch):
    from PIL import Image
    man, roles = _world()
    clean, out, figs, runs = tmp_path / "clean", tmp_path / "cable", tmp_path / "figs022", tmp_path / "runs033"
    for r in man:
        p = clean / r["path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.full((40, 60, 3), 90, np.uint8)).save(p)
    with (clean / "clean_map.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["clean_path", "action", "raw_path", "raw_sha256", "clean_sha256"])
        for r in man:
            w.writerow([r["path"], "copy", "", "", "c" * 64])
    mpath = tmp_path / "manifest.json"
    mpath.write_text(json.dumps(man), encoding="utf-8")
    rpath = tmp_path / "group_role.csv"
    rpath.write_text(la.roles_csv({g: {**v, "n_images": int(v["n_images"]), "mixed_label": False, "p_select": 0.0}
                                   for g, v in roles.items()}), encoding="utf-8")
    # artefact EXP-022 co san: 1 anh good audit-train da co mask / crop / bgfill
    old = man[3]                                                  # pu_r1_g0_0
    rel = Path(old["path"]).with_suffix(".png")
    for sub in ("crop", "bgfill", "mask"):
        (out / sub / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / sub / rel).write_bytes(b"old-" + sub.encode())
    (out / "cable_map_full.csv").write_text("image_id,flags\n" + old["image_id"] + ",\n", encoding="utf-8")
    (out / "boxes_qwen.json").write_text(json.dumps({"pu_r1_a0_0": {"raw": "", "box_xywh": [10, 5, 20, 30]}}), encoding="utf-8")
    figs.mkdir()
    (figs / "qa20_cable_mask.png").write_bytes(b"old-fig")
    keep = [out / s / rel for s in ("crop", "bgfill", "mask")] + [out / "cable_map_full.csv", out / "boxes_qwen.json",
                                                                  figs / "qa20_cable_mask.png"]
    before = {p: _h(p) for p in keep}

    calls = []

    class Seg:
        def load(self): pass
        def unload(self): pass
        def vram_mb(self): return 0

        def segment(self, img, prompts):
            m = np.zeros((img.height, img.width), bool)
            m[10:30, 20:40] = True
            return [{"mask": m, "scores": [0.95], "chosen_index": 0}]

    monkeypatch.setattr(cm, "ROOT", tmp_path)
    monkeypatch.setattr(cm, "MANIFEST", mpath)
    monkeypatch.setattr(cm, "CLEAN", clean)
    monkeypatch.setattr(cm, "OUT", out)
    monkeypatch.setattr(cm, "FIGS", figs)
    monkeypatch.setattr(cm, "RUNS_033", runs)
    monkeypatch.setattr(cm.vlm_run, "load", lambda cfg, key: (object(), object(), None))
    monkeypatch.setattr(cm.vlm_run, "ask", lambda m, p, src, pr, g: calls.append(src) or {"raw": "[]"})
    monkeypatch.setattr(cm.vlm_run, "parse", lambda rec, fmt: [[5.0, 5.0, 30.0, 25.0]])
    monkeypatch.setattr(cm.vlm_run, "release", lambda: None)
    monkeypatch.setattr(cm.sam3_run, "build", lambda cfg: Seg())

    cm.main(["--scope", "missing", "--roles", str(rpath), "--limit", "3", "--audit-log", str(tmp_path / "a.jsonl")])
    assert {p: _h(p) for p in keep} == before
    mp = out / "cable_map_missing.csv"
    got = [r["image_id"] for r in csv.DictReader(mp.open(encoding="utf-8"))]
    assert got == ["pu_r1_a0_0", "pu_r1_a0_1", "pu_r1_a0_2"]
    assert len(calls) == 2                                        # pu_r1_a0_0 lay box tu cache boxes_qwen.json (chi doc)
    assert json.loads((out / "boxes_qwen_missing.json").read_text(encoding="utf-8")).keys() == set(got)
    # chay tiep + qa20: chi anh con thieu, khong lap, anh ghep + danh sach anh da lo vao runs/LVL-EXP-033
    cm.main(["--scope", "missing", "--roles", str(rpath), "--qa20", "--audit-log", str(tmp_path / "a.jsonl")])
    got = [r["image_id"] for r in csv.DictReader(mp.open(encoding="utf-8"))]
    assert got[3:] == ["pu_r1_g0_1", "pu_r2_d0_0", "pu_r2_d0_1"] and len(set(got)) == len(got)
    assert (runs / "qa20_missing_ids.txt").read_text(encoding="utf-8").split() == got[3:]
    assert list(runs.glob("qa20_cable_mask_missing_*.png"))
    assert {p: _h(p) for p in keep} == before
    assert not any("h0" in i or "t0" in i or "a1" in i or "g1" in i for i in got)


def test_save_new_refuses_overwrite(tmp_path):
    p = tmp_path / "x.png"
    cm.save_new(p, np.zeros((2, 2), np.uint8), "L")
    with pytest.raises(SystemExit, match="khong ghi de"):
        cm.save_new(p, np.zeros((2, 2), np.uint8), "L")
