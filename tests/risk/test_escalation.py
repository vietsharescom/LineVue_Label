# test_escalation.py
# @standard ISO 31000:2018 + NIST AI RMF 1.0 + ISO/IEC 42001:2023 Clause 6.1

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.risk.risk_escalation import RiskEscalationFlow, EscalationLevel
from src.risk.corrective_control import (
    CorrectiveControl, CorrectiveActionType, CorrectiveActionStatus
)


def test_escalation_level_mapping():
    """@verifies SRS-ESC-001 -- Risk scores map to correct escalation levels."""
    flow = RiskEscalationFlow()
    assert flow.evaluate_level(0) == EscalationLevel.AUTO_ACCEPT
    assert flow.evaluate_level(2) == EscalationLevel.AUTO_ACCEPT
    assert flow.evaluate_level(3) == EscalationLevel.AI_CROSS_CHECK
    assert flow.evaluate_level(5) == EscalationLevel.AI_CROSS_CHECK
    assert flow.evaluate_level(6) == EscalationLevel.HUMAN_REVIEW
    assert flow.evaluate_level(8) == EscalationLevel.HUMAN_REVIEW
    assert flow.evaluate_level(9) == EscalationLevel.BLOCK
    assert flow.evaluate_level(10) == EscalationLevel.BLOCK


def test_auto_accept_proceeds():
    """@verifies SRS-ESC-002 -- LOW risk auto-accepts."""
    flow = RiskEscalationFlow()
    result = flow.process("L0_INPUT", risk_score=1, context={})
    assert result.can_proceed is True
    assert result.level == EscalationLevel.AUTO_ACCEPT
    assert result.action_taken == "AUTO_ACCEPTED"


def test_ai_cross_check_no_checker_allows():
    """@verifies SRS-ESC-003 -- MEDIUM risk without critic allows with warning."""
    flow = RiskEscalationFlow(cross_checker=None)
    result = flow.process("L1_SEMANTIC", risk_score=4, context={})
    assert result.can_proceed is True
    assert "SKIPPED" in result.action_taken


def test_ai_cross_check_with_critic():
    """@verifies SRS-ESC-004 -- MEDIUM risk runs MultiModelCritic."""
    from src.validation.multi_critic import MultiModelCritic
    critic = MultiModelCritic()
    flow = RiskEscalationFlow(cross_checker=critic)
    result = flow.process(
        "L1_SEMANTIC", risk_score=4, context={},
        input_payload={"input": "test"},
        output_payload={"ok": True, "data": {}, "stage": "L1_SEMANTIC"},
    )
    assert result.action_taken == "AI_CROSS_CHECK"
    assert "critique" in result.details


def test_human_review_no_gate_blocks():
    """@verifies SRS-ESC-005 -- HIGH risk without HumanGate blocks."""
    flow = RiskEscalationFlow(human_gate=None)
    result = flow.process("L4_DECISION_AUTHORITY", risk_score=7, context={})
    assert result.can_proceed is False
    assert "NO_GATE" in result.action_taken


def test_human_review_with_gate_approve():
    """@verifies SRS-ESC-006 -- HIGH risk with approval proceeds."""
    from src.governance.human_gate import HumanGate
    gate = HumanGate(
        approval_callback=lambda stage, reasons, ctx: (True, "Andy Phan", "OK")
    )
    flow = RiskEscalationFlow(human_gate=gate)
    result = flow.process("L4_DECISION_AUTHORITY", risk_score=7, context={})
    assert result.can_proceed is True
    assert result.action_taken == "HUMAN_REVIEW"


def test_human_review_with_gate_reject():
    """@verifies SRS-ESC-007 -- HIGH risk human rejection blocks."""
    from src.governance.human_gate import HumanGate
    gate = HumanGate(
        approval_callback=lambda stage, reasons, ctx: (False, "Andy Phan", "No")
    )
    flow = RiskEscalationFlow(human_gate=gate)
    result = flow.process("L6_AGENT", risk_score=7, context={})
    assert result.can_proceed is False


def test_critical_risk_blocks():
    """@verifies SRS-ESC-008 -- CRITICAL risk always blocks."""
    flow = RiskEscalationFlow()
    result = flow.process("L6_AGENT", risk_score=9, context={})
    assert result.can_proceed is False
    assert result.level == EscalationLevel.BLOCK
    assert "BLOCKED" in result.action_taken


def test_critical_triggers_corrective_action():
    """@verifies SRS-ESC-009 -- CRITICAL risk triggers corrective action."""
    corrective = CorrectiveControl()
    flow = RiskEscalationFlow(corrective_control=corrective)
    flow.process("L6_AGENT", risk_score=9, context={"input": "bad"})
    assert len(corrective.get_all_actions()) == 1
    assert corrective.get_all_actions()[0].action_type == CorrectiveActionType.MANUAL_REVIEW


def test_escalation_history_recorded():
    """@verifies SRS-ESC-010 -- All escalations recorded in history."""
    flow = RiskEscalationFlow()
    flow.process("L0_INPUT", risk_score=1, context={})
    flow.process("L2_ENFORCER", risk_score=4, context={})
    flow.process("L6_AGENT", risk_score=9, context={})
    assert len(flow.get_history()) == 3


def test_escalation_summary():
    """@verifies SRS-ESC-011 -- Summary counts correctly."""
    flow = RiskEscalationFlow()
    flow.process("L0_INPUT", risk_score=1, context={})
    flow.process("L1_SEMANTIC", risk_score=4, context={})
    flow.process("L6_AGENT", risk_score=9, context={})
    s = flow.summary()
    assert s["auto_accepted"] == 1
    assert s["ai_cross_checked"] == 1
    assert s["blocked"] == 1


def test_on_block_callback_fires():
    """@verifies SRS-ESC-012 -- on_block callback fires on CRITICAL."""
    fired = []
    flow = RiskEscalationFlow(
        on_block=lambda stage, score, ctx: fired.append(stage)
    )
    flow.process("L6_AGENT", risk_score=9, context={})
    assert len(fired) == 1
    assert fired[0] == "L6_AGENT"


# ----------------------------------------------------------------
# Corrective Control Tests
# ----------------------------------------------------------------

def test_corrective_rollback():
    """@verifies SRS-CA-001 -- Rollback creates corrective action."""
    cc = CorrectiveControl()
    action = cc.rollback_execution("run-abc123", "Output incorrect")
    assert action.action_type == CorrectiveActionType.ROLLBACK
    assert action.status == CorrectiveActionStatus.PENDING


def test_corrective_rule_hotfix():
    """@verifies SRS-CA-002 -- Rule hotfix applied and recorded."""
    cc = CorrectiveControl()
    action = cc.apply_rule_hotfix(
        rule_id="SR-001", constraint="max_size",
        new_value=50000, author="Andy Phan", reason="Temp increase"
    )
    assert action.status == CorrectiveActionStatus.COMPLETED
    assert "SR-001" in cc.get_active_hotfixes()


def test_corrective_retrain_signal():
    """@verifies SRS-CA-003 -- Retrain signal queued."""
    cc = CorrectiveControl()
    cc.signal_retrain("L1_SEMANTIC", "Distribution shift detected")
    assert len(cc.get_retrain_signals()) == 1


def test_corrective_quarantine():
    """@verifies SRS-CA-004 -- Execution quarantined."""
    cc = CorrectiveControl()
    cc.quarantine_execution("run-bad-001", "Suspected injection")
    assert cc.is_quarantined("run-bad-001")
    assert not cc.is_quarantined("run-clean-002")


def test_corrective_complete_action():
    """@verifies SRS-CA-005 -- Corrective action completed."""
    cc = CorrectiveControl()
    action = cc.rollback_execution("run-001", "test")
    cc.complete_action(action.action_id, "Done")
    assert action.status == CorrectiveActionStatus.COMPLETED


def test_corrective_compliance_non_compliant_when_pending():
    """@verifies SRS-CA-006 -- Non-compliant when pending actions exist."""
    cc = CorrectiveControl()
    cc.rollback_execution("run-001", "reason")
    report = cc.compliance_report()
    assert report["pending"] == 1
    assert not report["compliant"]
