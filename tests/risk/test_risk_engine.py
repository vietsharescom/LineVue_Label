# test_risk_engine.py
# @standard ISO 31000:2018 + NIST AI RMF 1.0
# Tests: RiskEngine scoring, propagation, blocking

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.risk.risk_engine import RiskEngine
from src.core.stage_result import StageResult


def make_result(ok=True, stage="L0_INPUT", error=None):
    return StageResult(stage=stage, ok=ok, error=error)


def test_risk_engine_loads_config():
    """@verifies SRS-RISK-001 -- RiskEngine loads risk_weights.json."""
    engine = RiskEngine()
    assert len(engine._stage_risks) == 11


def test_risk_low_on_success():
    """@verifies SRS-RISK-002 -- Successful stage produces low risk record."""
    engine = RiskEngine()
    record = engine.evaluate_stage("L0_INPUT", make_result(ok=True, stage="L0_INPUT"))
    assert record["failed"] is False
    assert record["blocked"] is False


def test_risk_elevated_on_failure():
    """@verifies SRS-RISK-003 -- Failed stage elevates risk score."""
    engine = RiskEngine()
    record = engine.evaluate_stage("L0_INPUT", make_result(ok=False, stage="L0_INPUT", error="test"))
    assert record["failed"] is True
    assert record["current_risk"] > engine._stage_risks["L0_INPUT"].base_risk


def test_risk_propagates_downstream():
    """@verifies SRS-RISK-004 -- Risk propagates to downstream stages on failure."""
    engine = RiskEngine()
    # L6_AGENT fails -- should propagate to L7_MEMORY_TOOL and L8_RECOVERY
    engine.evaluate_stage("L6_AGENT", make_result(ok=False, stage="L6_AGENT", error="fail"))

    downstream = engine._stage_risks.get("L7_MEMORY_TOOL")
    assert downstream is not None
    assert downstream.current_risk > downstream.base_risk


def test_risk_blocking_on_critical():
    """@verifies SRS-RISK-005 -- Stage is blocked when risk exceeds threshold."""
    engine = RiskEngine()
    # L4_DECISION_AUTHORITY has low blocking_threshold (5) and high multiplier (3.0)
    record = engine.evaluate_stage(
        "L4_DECISION_AUTHORITY",
        make_result(ok=False, stage="L4_DECISION_AUTHORITY", error="auth denied")
    )
    # base_risk=4, multiplier=3.0 -> current=10 > threshold=5 -> blocked
    assert record["blocked"] is True


def test_risk_summary_after_clean_run():
    """@verifies SRS-RISK-006 -- Summary shows LOW risk after all stages pass."""
    engine = RiskEngine()
    stages = ["L0_INPUT", "L1_SEMANTIC", "L2_ENFORCER"]
    for s in stages:
        engine.evaluate_stage(s, make_result(ok=True, stage=s))
    summary = engine.summary()
    assert summary.total_risk == 0
    assert summary.has_blocking is False


def test_risk_reset_between_runs():
    """@verifies SRS-RISK-007 -- Risk engine resets correctly between runs."""
    engine = RiskEngine()
    engine.evaluate_stage("L6_AGENT", make_result(ok=False, stage="L6_AGENT", error="fail"))
    engine.reset()
    assert engine.total_risk() == 0
    assert engine.has_blocking_risk() is False


def test_severity_levels():
    """@verifies SRS-RISK-008 -- Severity levels map correctly to scores."""
    assert RiskEngine.get_severity(0) == "LOW"
    assert RiskEngine.get_severity(3) == "MEDIUM"
    assert RiskEngine.get_severity(6) == "HIGH"
    assert RiskEngine.get_severity(9) == "CRITICAL"


def test_orchestrator_with_risk_engine():
    """@verifies SRS-RISK-009 -- Orchestrator integrates risk engine."""
    from src.core.orchestrator import Orchestrator
    from src.core.pipeline_guard import PipelineGuard
    from src.core.graph_resolver import GraphResolver

    risk = RiskEngine()
    orch = Orchestrator(
        guard=PipelineGuard(),
        resolver=GraphResolver(),
        risk_engine=risk
    )
    result = orch.run({"input": "test"})
    assert "risk" in result
    assert "total_risk" in result["risk"]
    assert "overall_severity" in result["risk"]
