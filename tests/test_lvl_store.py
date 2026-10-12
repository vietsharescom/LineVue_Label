"""@verifies SRS-CS-011 SRS-CS-012 — LVL-FID-002 v1.0 T2 (bang chuyen), T3 (lop vao luc khac nhau), T4 (co lap),
T6 (toan ven trang thai), T8 (don vi lui)."""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl.project import validate_project  # noqa: E402
from lvl.store import GOLD_KEY, IsolationError, ProjectStore, StateLog, StoreError  # noqa: E402

CFG = {"schema_version": 1, "project_id": "pa", "independence_unit": "defect_id",
       "classes": [{"class_id": "crack", "name": "Vết nứt", "prompts": ["crack"]}]}


def setup(tmp_path, cfg=None, pid="pa"):
    cfg = copy.deepcopy(cfg or CFG)
    cfg["project_id"] = pid
    st = ProjectStore(tmp_path, pid)
    v = st.load_config(cfg)
    log = StateLog(st, v)
    log.define_all("andy")
    return st, log, v


def evidence(st, kind, name, cid="crack", dv=1, **extra):
    return st.write_json(kind, name, {"kind": kind, **extra}, class_id=cid, definition_version=dv)


def to_scored(st, log, cid="crack", dv=1, unit_fallback=False):
    g = evidence(st, "data", f"{cid}_gold_manifest.json", cid, dv)
    log.transition(cid, dv, "GOLD_READY", "andy", evidence=[g])
    d = evidence(st, "preds", f"{cid}_draft.json", cid, dv)
    log.transition(cid, dv, "DRAFTED", "andy", evidence=[d])
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()  # noqa: E731
    s = evidence(st, "scores", f"{cid}_score.json", cid, dv, draft_sha256=sha(d), gold_sha256=sha(g), unit_fallback=unit_fallback)
    log.transition(cid, dv, "SCORED", "andy", evidence=[s])
    return s


# ---------------------------------------------------------------- T2
def test_t2_valid_path_and_rejections(tmp_path):
    st, log, _ = setup(tmp_path)
    with pytest.raises(StoreError):
        log.transition("crack", 1, "SCORED", "andy")                          # DEFINED -> SCORED
    with pytest.raises(StoreError):
        log.transition("crack", 1, "GOLD_READY", "andy")                      # thieu bang chung
    other = evidence(st, "data", "x.json", cid="other")
    with pytest.raises(StoreError):
        log.transition("crack", 1, "GOLD_READY", "andy", evidence=[other])    # sai lop
    oldv = evidence(st, "data", "y.json", dv=2)
    with pytest.raises(StoreError):
        log.transition("crack", 1, "GOLD_READY", "andy", evidence=[oldv])     # sai phien ban
    to_scored(st, log)
    dec = evidence(st, "reports", "decision.json")
    with pytest.raises(StoreError):
        log.transition("crack", 1, "STAGE1_WITH_DRAFTS", "andy", reason="", basis={"f1": 0.6}, evidence=[dec])
    with pytest.raises(StoreError):
        log.transition("crack", 1, "STAGE1_WITH_DRAFTS", "andy", reason="tot", basis=None, evidence=[dec])
    log.transition("crack", 1, "STAGE1_WITH_DRAFTS", "andy", reason="nhap du tot", basis={"f1": 0.6}, evidence=[dec])
    en = evidence(st, "reports", "enough.json")
    log.transition("crack", 1, "ENOUGH_LABELS", "andy", reason="du", basis="CT-009", evidence=[en])
    run = evidence(st, "models", "run1.json")
    log.transition("crack", 1, "STAGE2", "andy", evidence=[run])
    with pytest.raises(StoreError):
        log.transition("crack", 1, "ENOUGH_LABELS", "andy", reason="x", basis="y", evidence=[en])   # STAGE2 khong lui
    log.transition("crack", 1, "FROZEN", "andy", reason="dong")
    assert log.state("crack", 1) == "FROZEN"


def test_t2_score_must_point_to_draft_and_gold(tmp_path):
    st, log, _ = setup(tmp_path)
    g = evidence(st, "data", "g.json")
    log.transition("crack", 1, "GOLD_READY", "andy", evidence=[g])
    d = evidence(st, "preds", "d.json")
    log.transition("crack", 1, "DRAFTED", "andy", evidence=[d])
    bad = evidence(st, "scores", "s.json", draft_sha256="0" * 64, gold_sha256="0" * 64)
    with pytest.raises(StoreError):
        log.transition("crack", 1, "SCORED", "andy", evidence=[bad])


# ---------------------------------------------------------------- T3
def test_t3_add_class_later_keeps_old(tmp_path):
    st, log, v = setup(tmp_path)
    to_scored(st, log)
    before_events = st.path("state", "events.jsonl").read_bytes()
    before_files = {p: p.read_bytes() for p in st.root.rglob("*.json")}
    cfg2 = copy.deepcopy(CFG)
    cfg2["classes"].append({"class_id": "bent", "name": "Sợi cong", "prompts": ["bent strand"]})
    v2 = st.load_config(cfg2)
    assert v2["classes"][0]["config_hash"] == v["classes"][0]["config_hash"]
    log2 = StateLog(st, v2)
    log2.define_all("andy")
    after = st.path("state", "events.jsonl").read_bytes()
    assert after.startswith(before_events)                                    # chi noi them
    assert all(p.read_bytes() == b for p, b in before_files.items())
    assert log2.state("crack", 1) == "SCORED" and log2.state("bent", 1) == "DEFINED"


# ---------------------------------------------------------------- T4
def test_t4_isolation_paths(tmp_path):
    st = ProjectStore(tmp_path, "pa")
    for bad in ("../../pb/x.json", str(tmp_path / "pb" / "x.json"), "\\\\server\\share\\x.json"):
        with pytest.raises(IsolationError):
            st.check(st.root / "gold" / bad if not os.path.isabs(bad) else bad)
    other_drive = "Z:\\x.json" if os.name == "nt" else "/x.json"
    with pytest.raises(IsolationError):
        st.check(other_drive)
    with pytest.raises(IsolationError):
        st.path("data", "..", "..", "pb", "data", "x.json")
    with pytest.raises(IsolationError):
        st.path("data", "..", "gold", "x.json")                               # vong qua data/.. vao gold/
    outside = tmp_path / "outside"
    outside.mkdir()
    link = st.root / "cache" / "lnk"
    try:
        os.symlink(outside, link, target_is_directory=True)
    except (OSError, NotImplementedError):
        if os.name != "nt":
            pytest.skip("moi truong khong cho tao symlink")
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)], check=True, capture_output=True)  # junction
    with pytest.raises(IsolationError):
        st.check(link / "x.json")


def test_t4_project_b_cannot_read_a(tmp_path):
    sa = ProjectStore(tmp_path, "pa")
    sb = ProjectStore(tmp_path, "pb")
    for kind, key in (("preds", None), ("gold", GOLD_KEY), ("models", None), ("cache", None)):
        a_file = sa.write_json(kind, "x.json", {"secret": 1}, class_id="crack", definition_version=1, key=key)
        with pytest.raises(IsolationError):
            sb.check(a_file)
        (sb.root / kind / "copied.json").write_bytes(a_file.read_bytes())
        with pytest.raises(IsolationError):
            sb.read_json(kind, "copied.json", key=key)                        # du lieu danh dau du an A
    with pytest.raises(IsolationError):
        sb.read_json("gold", "copied.json")                                   # gold/ khong mo neu khong qua lvl.gold
    cfg_b = dict(copy.deepcopy(CFG), project_id="pb", gold_dir="../pa/gold")
    with pytest.raises(IsolationError):
        sb.load_config(cfg_b)                                                 # cau hinh B tro gold cua A


def test_t4_no_raw_open_on_project_data_outside_store():
    src = Path(__file__).resolve().parents[1] / "src" / "lvl"
    hits = []
    for p in src.glob("*.py"):
        if p.name == "store.py":
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"""["']projects[/\\]""", line):
                hits.append(f"{p.name}:{i}")
    assert hits == []


# ---------------------------------------------------------------- T6
def test_t6_integrity(tmp_path):
    st, log, v = setup(tmp_path)
    p = st.path("state", "events.jsonl")
    lines = p.read_text(encoding="utf-8").splitlines()
    rec = json.loads(lines[0])
    rec["by"] = "mallory"
    p.write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    with pytest.raises(StoreError):
        StateLog(st, v)                                                       # chuoi hash gay -> dung
    p.write_text("{khong phai json\n", encoding="utf-8")
    with pytest.raises(StoreError):
        StateLog(st, v)


def test_t6_idempotent_and_concurrent(tmp_path):
    st, log, v = setup(tmp_path)
    g = evidence(st, "data", "g.json")
    e1 = log.transition("crack", 1, "GOLD_READY", "andy", evidence=[g])
    e2 = log.transition("crack", 1, "GOLD_READY", "andy", evidence=[g])
    assert e1["hash"] == e2["hash"] and len(log.events) == 2
    cfg2 = copy.deepcopy(CFG)
    cfg2["classes"] = [{"class_id": f"c{i}", "name": f"L{i}", "prompts": [f"p{i}"]} for i in range(8)]
    v2 = st.load_config(cfg2)
    errs = []

    def worker(i):
        try:
            StateLog(st, {**v2, "classes": [v2["classes"][i]]}).define_all("andy")
        except Exception as e:                     # noqa: BLE001
            errs.append(e)
    ts = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert errs == []
    final = StateLog(st, v2)
    assert sum(1 for e in final.events if e["to"] == "DEFINED" and re.fullmatch(r"c\d", e["class_id"] or "")) == 8


def test_t6_failure_midway_keeps_old_log(tmp_path, monkeypatch):
    st, log, v = setup(tmp_path)
    p = st.path("state", "events.jsonl")
    before = p.read_bytes()

    def boom(*a, **k):
        raise OSError("dia day")
    g = evidence(st, "data", "g.json")
    monkeypatch.setattr("lvl.store.os.replace", boom)
    with pytest.raises(OSError):
        log.transition("crack", 1, "GOLD_READY", "andy", evidence=[g])
    assert p.read_bytes() == before                                           # loi giua chung -> so cu nguyen ven
    assert not st.path("state", "events.lock").exists()                      # khoa duoc nha


# ---------------------------------------------------------------- T8
def test_t8_unit_fallback(tmp_path):
    cfg = {k: v for k, v in CFG.items() if k != "independence_unit"}
    st, log, v = setup(tmp_path, cfg)
    assert validate_project(dict(cfg, project_id="pa"))["unit_fallback"] is True
    with pytest.raises(StoreError):
        to_scored(st, log, unit_fallback=False)                               # tep cham thieu co unit_fallback
    st2, log2, _ = setup(tmp_path / "b", cfg)
    to_scored(st2, log2, unit_fallback=True)
    dec = evidence(st2, "reports", "decision.json")
    with pytest.raises(StoreError):
        log2.transition("crack", 1, "STAGE1_FROM_SCRATCH", "andy", reason="kem", basis="f1 0.1", evidence=[dec])
    log2.accept_unit_fallback("andy", "khach khong cung cap ma loi")
    log2.transition("crack", 1, "STAGE1_FROM_SCRATCH", "andy", reason="kem", basis="f1 0.1", evidence=[dec])
    assert log2.state("crack", 1) == "STAGE1_FROM_SCRATCH"
