# test_governance.py
# @standard ISO/IEC 42001:2023 Clause 5.3 + 8.2 + 9.3

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.governance.critical_control_point import CCPRegistry, CriticalControlPoint
from src.governance.human_gate import HumanGate, ApprovalDecision
from src.governance.accountability import (
    AccountabilityTracker, DecisionMaker
)


# ----------------------------------------------------------------
# Critical Control Points Tests
# ----------------------------------------------------------------

def test_ccp_registry_has_l4_and_l6():
    """@verifies SRS-GOV-001 -- L4 and L6 are registered CCPs."""
    assert CCPRegistry.is_ccp("L4_DECISION_AUTHORITY")
    assert CCPRegistry.is_ccp("L6_AGENT")


def test_ccp_non_ccp_stage():
    """@verifies SRS-GOV-002 -- L0 is not a CCP."""
    assert not CCPRegistry.is_ccp("L0_INPUT")
    assert not CCPRegistry.is_ccp("L1_SEMANTIC")


def test_ccp_requires_human_l4():
    """@verifies SRS-GOV-003 -- L4 requires human approval."""
    assert CCPRegistry.requires_human("L4_DECISION_AUTHORITY") is True


def test_ccp_breach_detection():
    """@verifies SRS-GOV-004 -- Breach detected when risk exceeds threshold."""
    ccp = CCPRegistry.get("L4_DECISION_AUTHORITY")
    assert ccp is not None
    # L4 threshold = 5
    assert ccp.is_breached(6) is True
    assert ccp.is_breached(3) is False


def test_ccp_action_on_breach():
    """@verifies SRS-GOV-005 -- CCP returns correct action on breach."""
    action = CCPRegistry.check_breach("L4_DECISION_AUTHORITY", risk_score=9)
    assert action == "halt"


def test_ccp_no_breach_below_threshold():
    """@verifies SRS-GOV-006 -- No action when risk below threshold."""
    action = CCPRegistry.check_breach("L4_DECISION_AUTHORITY", risk_score=2)
    assert action is None


def test_ccp_summary_structure():
    """@verifies SRS-GOV-007 -- CCP summary has correct structure."""
    summary = CCPRegistry.summary()
    assert len(summary) >= 2
    for item in summary:
        assert "stage" in item
        assert "risk_threshold" in item
        assert "action_on_breach" in item


# ----------------------------------------------------------------
# Human Gate Tests
# ----------------------------------------------------------------

def test_human_gate_auto_approve():
    """@verifies SRS-GOV-008 -- HumanGate auto-approves in dev mode."""
    gate = HumanGate()
    decision = gate.request_approval(
        stage="L4_DECISION_AUTHORITY",
        reasons=["Risk exceeded threshold"],
        context={"payload": "test"},
    )
    assert decision.approved is True
    assert decision.stage == "L4_DECISION_AUTHORITY"


def test_human_gate_callback_approve():
    """@verifies SRS-GOV-009 -- HumanGate callback returns correct decision."""
    gate = HumanGate(
        approval_callback=lambda stage, reasons, ctx: (True, "Andy Phan", "Approved")
    )
    decision = gate.request_approval("L6_AGENT", ["CCP stage"], {})
    assert decision.approved is True
    assert decision.approver == "Andy Phan"


def test_human_gate_callback_reject():
    """@verifies SRS-GOV-010 -- HumanGate callback can reject."""
    gate = HumanGate(
        approval_callback=lambda stage, reasons, ctx: (False, "Andy Phan", "Too risky")
    )
    decision = gate.request_approval("L6_AGENT", ["Risk critical"], {})
    assert decision.approved is False
    assert decision.notes == "Too risky"


def test_human_gate_records_all_decisions():
    """@verifies SRS-GOV-011 -- HumanGate records all decisions."""
    gate = HumanGate()
    gate.request_approval("L4_DECISION_AUTHORITY", ["reason1"], {})
    gate.request_approval("L6_AGENT", ["reason2"], {})
    assert len(gate.get_all_decisions()) == 2


def test_human_gate_audit_log():
    """@verifies SRS-GOV-012 -- HumanGate generates audit log."""
    gate = HumanGate()
    gate.request_approval("L4_DECISION_AUTHORITY", ["test"], {})
    log = gate.audit_log()
    assert len(log) == 1
    assert "decision_id" in log[0]
    assert "timestamp" in log[0]
    assert "approved" in log[0]


def test_human_gate_decision_id_unique():
    """@verifies SRS-GOV-013 -- Each HumanGate decision has unique ID."""
    gate = HumanGate()
    d1 = gate.request_approval("L4_DECISION_AUTHORITY", [], {})
    d2 = gate.request_approval("L6_AGENT", [], {})
    assert d1.decision_id != d2.decision_id


# ----------------------------------------------------------------
# Accountability Tracker Tests
# ----------------------------------------------------------------

def test_accountability_records_ai_decision():
    """@verifies SRS-GOV-014 -- AccountabilityTracker records AI decisions."""
    tracker = AccountabilityTracker()
    record = tracker.record_ai_decision(
        stage="L1_SEMANTIC",
        decision="extracted_intent",
        ai_model="gpt-4",
        confidence=0.9,
    )
    assert record.decision_maker == DecisionMaker.AI_AUTOMATIC
    assert record.stage == "L1_SEMANTIC"


def test_accountability_records_human_decision():
    """@verifies SRS-GOV-015 -- AccountabilityTracker records human decisions."""
    tracker = AccountabilityTracker()
    record = tracker.record_human_decision(
        stage="L4_DECISION_AUTHORITY",
        decision="allow",
        human_identity="Andy Phan",
        is_ccp=True,
    )
    assert record.decision_maker == DecisionMaker.HUMAN_ONLY
    assert record.human_identity == "Andy Phan"
    assert record.is_human_accountable() is True


def test_accountability_ccp_requires_human():
    """@verifies SRS-GOV-016 -- CCP decisions without human = non-compliant."""
    tracker = AccountabilityTracker()
    # AI decision at CCP (no human) = non-compliant
    tracker.record_ai_decision(
        stage="L4_DECISION_AUTHORITY",
        decision="allow",
        is_ccp=True,
    )
    compliance = tracker.compliance_check()
    assert not compliance["compliant"]
    assert compliance["ccp_missing_human"] == 1


def test_accountability_compliant_when_human_at_ccp():
    """@verifies SRS-GOV-017 -- Compliant when human involved at all CCPs."""
    tracker = AccountabilityTracker()
    tracker.record_human_decision(
        stage="L4_DECISION_AUTHORITY",
        decision="allow",
        human_identity="Andy Phan",
        is_ccp=True,
    )
    compliance = tracker.compliance_check()
    assert compliance["compliant"]
    assert compliance["ccp_missing_human"] == 0


def test_accountability_ai_assisted_is_human_accountable():
    """@verifies SRS-GOV-018 -- AI-assisted decisions are human-accountable."""
    tracker = AccountabilityTracker()
    record = tracker.record_ai_assisted_decision(
        stage="L6_AGENT",
        decision="execute_task",
        ai_model="claude-3",
        human_identity="Andy Phan",
        is_ccp=True,
    )
    assert record.is_human_accountable() is True
    assert record.decision_maker == DecisionMaker.AI_ASSISTED


def test_accountability_rule_decision_not_overridable():
    """@verifies SRS-GOV-019 -- Rule decisions cannot be overridden."""
    tracker = AccountabilityTracker()
    record = tracker.record_rule_decision(
        stage="L2_ENFORCER",
        decision="reject_invalid_schema",
        rule_id="SR-001",
    )
    assert record.overridable is False
    assert record.decision_maker == DecisionMaker.RULE_ENGINE


def test_accountability_audit_report_structure():
    """@verifies SRS-GOV-020 -- Audit report has correct structure."""
    tracker = AccountabilityTracker()
    tracker.record_ai_decision("L1_SEMANTIC", "extracted", confidence=0.9)
    report = tracker.audit_report()
    assert len(report) == 1
    assert "record_id" in report[0]
    assert "decision_maker" in report[0]
    assert "timestamp" in report[0]
    assert "human_accountable" in report[0]
