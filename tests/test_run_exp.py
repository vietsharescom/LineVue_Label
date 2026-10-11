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
    assert "ok-run" in (tmp_path / "runs" / "LVL-EXP-001" / "stdout.log").read_text(encoding="utf-8")
