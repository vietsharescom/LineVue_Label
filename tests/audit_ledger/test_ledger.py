# test_ledger.py
# @standard ISO/IEC 42001:2023 Clause 9.2 -- Internal Audit
# Tests: ImmutableLedger hash chain + tamper detection + replay

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.audit.ledger import ImmutableLedger, LedgerLockedError, TamperDetectedError
from src.core.stage_result import StageResult


def make_result(ok=True, stage="L0_INPUT", error=None):
    return StageResult(stage=stage, ok=ok, error=error)


def test_ledger_append_and_chain():
    """@verifies SRS-LEDGER-001 -- Ledger appends entries with hash chain."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-1")

    h1 = ledger.append("L0_INPUT", make_result(ok=True, stage="L0_INPUT"))
    h2 = ledger.append("L1_SEMANTIC", make_result(ok=True, stage="L1_SEMANTIC"))

    assert h1 != h2
    assert ledger.total_entries() == 2


def test_ledger_chain_valid_on_clean_run():
    """@verifies SRS-LEDGER-002 -- Chain is valid after clean run."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-2")
    for stage in ["L0_INPUT", "L1_SEMANTIC", "L2_ENFORCER"]:
        ledger.append(stage, make_result(ok=True, stage=stage))
    ledger.finalize()

    assert ledger.verify_chain() is True
    assert ledger.is_tampered() is False


def test_ledger_locked_after_finalize():
    """@verifies SRS-LEDGER-003 -- Cannot append after finalization."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-3")
    ledger.append("L0_INPUT", make_result(ok=True))
    ledger.finalize()

    try:
        ledger.append("L1_SEMANTIC", make_result(ok=True))
        assert False, "Should have raised LedgerLockedError"
    except LedgerLockedError:
        assert True


def test_ledger_tamper_detection():
    """@verifies SRS-LEDGER-004 -- Tamper detection catches modified entries."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-4")
    ledger.append("L0_INPUT", make_result(ok=True, stage="L0_INPUT"))
    ledger.append("L1_SEMANTIC", make_result(ok=True, stage="L1_SEMANTIC"))
    ledger.finalize()

    # Tamper with an entry
    ledger._entries[0].ok = False  # modify after the fact

    assert ledger.is_tampered() is True
    assert ledger.verify_chain() is False


def test_ledger_replay_raises_on_tamper():
    """@verifies SRS-LEDGER-005 -- Replay raises TamperDetectedError if chain invalid."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-5")
    ledger.append("L0_INPUT", make_result(ok=True, stage="L0_INPUT"))
    ledger.finalize()

    ledger._entries[0].ok = False  # tamper

    try:
        ledger.replay()
        assert False, "Should have raised TamperDetectedError"
    except TamperDetectedError:
        assert True


def test_ledger_replay_returns_entries():
    """@verifies SRS-LEDGER-006 -- Replay returns correct entries in order."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-6")
    stages = ["L0_INPUT", "L1_SEMANTIC", "L2_ENFORCER"]
    for s in stages:
        ledger.append(s, make_result(ok=True, stage=s))
    ledger.finalize()

    replayed = ledger.replay()
    assert len(replayed) == 3
    assert [e["stage"] for e in replayed] == stages


def test_ledger_genesis_hash_on_first_entry():
    """@verifies SRS-LEDGER-007 -- First entry references genesis hash."""
    ledger = ImmutableLedger()
    ledger.start_run("test-run-7")
    ledger.append("L0_INPUT", make_result(ok=True))

    first_entry = ledger.get_entry(0)
    assert first_entry["prev_hash"] == ImmutableLedger.GENESIS_HASH


def test_orchestrator_with_ledger():
    """@verifies SRS-LEDGER-008 -- Orchestrator integrates ledger correctly."""
    from src.core.orchestrator import Orchestrator
    from src.core.pipeline_guard import PipelineGuard
    from src.core.graph_resolver import GraphResolver

    ledger = ImmutableLedger()
    orch = Orchestrator(
        guard=PipelineGuard(),
        resolver=GraphResolver(),
        ledger=ledger
    )
    result = orch.run({"input": "test"})

    assert "ledger" in result
    assert result["ledger"]["chain_valid"] is True
    assert result["ledger"]["tampered"] is False
    assert result["ledger"]["total_entries"] == 11
