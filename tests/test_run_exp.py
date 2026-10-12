"""run_exp (AIMS_MANUAL §13.1 E2–E3): tu choi khi chua APPROVED (canary); APPROVED -> chay + ghi RUN_INFO + log."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("run_exp", ROOT / "scripts" / "run_exp.py")
rx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rx)


def _exp(tmp_path, status):
    d = tmp_path / "experiments" / "LVL-EXP-001_20261015_X"
    d.mkdir(parents=True)
    (d / "README.md").write_text(f"# t\nID: LVL-EXP-001 | Version: v1.0 | Status: {status} | Date: 2026-10-15\nTruy vết: SRS-P1-002\n", encoding="utf-8")
    return d


def test_refuses_when_not_approved(tmp_path):
    d = _exp(tmp_path, "DRAFT")
    assert rx.run("LVL-EXP-001", [sys.executable, "-c", "print(1)"], tmp_path) == 3
    assert not (d / "RUN_INFO.json").exists()


def test_approved_runs_and_writes_run_info(tmp_path):
    d = _exp(tmp_path, "APPROVED")
    assert rx.run("LVL-EXP-001", [sys.executable, "-c", "print('ok-run')"], tmp_path) == 0
    info = json.loads((d / "RUN_INFO.json").read_text(encoding="utf-8"))
    assert info["exit_code"] == 0 and info["exp"] == "LVL-EXP-001" and info["started_utc"] and info["ended_utc"]
    assert "ok-run" in (tmp_path / info["log"]).read_text(encoding="utf-8")


def test_second_run_never_overwrites_first_log(tmp_path):
    """CA-010: moi luot mot log rieng + them 1 dong RUN_HISTORY.jsonl."""
    import time
    d = _exp(tmp_path, "APPROVED")
    rx.run("LVL-EXP-001", [sys.executable, "-c", "print('lan-1')"], tmp_path)
    first = json.loads((d / "RUN_INFO.json").read_text(encoding="utf-8"))["log"]
    time.sleep(1.1)
    rx.run("LVL-EXP-001", [sys.executable, "-c", "print('lan-2')"], tmp_path)
    second = json.loads((d / "RUN_INFO.json").read_text(encoding="utf-8"))["log"]
    assert first != second and "lan-1" in (tmp_path / first).read_text(encoding="utf-8")
    assert len((d / "RUN_HISTORY.jsonl").read_text(encoding="utf-8").splitlines()) == 2
