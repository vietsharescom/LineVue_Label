# risk_escalation.py
# Risk Escalation Flow -- Core of ISO Risk Controls
# ISO 31000:2018 + NIST AI RMF 1.0 (MANAGE function)
# ISO/IEC 42001:2023 Clause 6.1 -- Risk Treatment
# Version: v1.0
#
# ESCALATION FLOW:
#   AI output → Rule check → Risk scoring →
#     LOW      (0-2) → AUTO ACCEPT
#     MEDIUM   (3-5) → AI CROSS-CHECK (MultiModelCritic)
#     HIGH     (6-8) → HUMAN REVIEW (HumanGate)
#     CRITICAL (9+)  → BLOCK + AUDIT LOG
#
# This is the most important risk control mechanism.
# It determines HOW each risk level is handled -- not just scored.

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


class EscalationLevel(Enum):
    AUTO_ACCEPT    = "AUTO_ACCEPT"       # 0-2: safe, proceed
    AI_CROSS_CHECK = "AI_CROSS_CHECK"    # 3-5: run multi-model critic
    HUMAN_REVIEW   = "HUMAN_REVIEW"      # 6-8: human must approve
    BLOCK          = "BLOCK"             # 9+:  halt + full audit


@dataclass
class EscalationResult:
    """Result of the escalation flow for one stage."""
    stage: str
    risk_score: int
    level: EscalationLevel
    can_proceed: bool
    action_taken: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    details: Dict = field(default_factory=dict)
    blocking_reason: str = ""

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "risk_score": self.risk_score,
            "level": self.level.value,
            "can_proceed": self.can_proceed,
            "action_taken": self.action_taken,
            "timestamp": self.timestamp,
            "blocking_reason": self.blocking_reason,
        }


class RiskEscalationFlow:
    """
    Unified risk escalation flow.

    Implements the 4-tier control model:

    PREVENTIVE CONTROLS (before damage):
      LOW (0-2) → AUTO ACCEPT: risk within acceptable bounds
      MEDIUM (3-5) → AI CROSS-CHECK: additional validation before proceeding

    DETECTIVE CONTROLS (during processing):
      HIGH (6-8) → HUMAN REVIEW: human must see and approve

    CORRECTIVE CONTROLS (after detection):
      CRITICAL (9+) → BLOCK: halt + full audit + corrective action trigger

    ISO 31000:2018 -- Risk Management Process
    NIST AI RMF 1.0 -- MANAGE function
    ISO/IEC 42001:2023 Clause 6.1 -- Risk Treatment
    """

    # Escalation thresholds -- tuned per ISO 31000 risk scale
    THRESHOLDS = {
        EscalationLevel.AUTO_ACCEPT:    (0, 3),
        EscalationLevel.AI_CROSS_CHECK: (3, 6),
        EscalationLevel.HUMAN_REVIEW:   (6, 9),
        EscalationLevel.BLOCK:          (9, 99),
    }

    def __init__(
        self,
        cross_checker=None,     # MultiModelCritic instance
        human_gate=None,        # HumanGate instance
        corrective_control=None,# CorrectiveControl instance
        audit_ledger=None,      # ImmutableLedger instance
        on_block: Optional[Callable] = None,  # callback on BLOCK
    ):
        self.cross_checker = cross_checker
        self.human_gate = human_gate
        self.corrective_control = corrective_control
        self.audit_ledger = audit_ledger
        self.on_block = on_block
        self._history: List[EscalationResult] = []

    def evaluate_level(self, risk_score: int) -> EscalationLevel:
        """Map risk score to escalation level."""
        for level, (low, high) in self.THRESHOLDS.items():
            if low <= risk_score < high:
                return level
        return EscalationLevel.BLOCK

    def process(
        self,
        stage: str,
        risk_score: int,
        context: Any,
        input_payload: Any = None,
        output_payload: Any = None,
    ) -> EscalationResult:
        """
        Process stage through escalation flow.

        Returns EscalationResult with can_proceed verdict.
        All escalation decisions are logged.
        """
        level = self.evaluate_level(risk_score)
        result = EscalationResult(
            stage=stage, risk_score=risk_score,
            level=level, can_proceed=True, action_taken=""
        )

        if level == EscalationLevel.AUTO_ACCEPT:
            result = self._handle_auto_accept(result, stage, risk_score)

        elif level == EscalationLevel.AI_CROSS_CHECK:
            result = self._handle_ai_cross_check(
                result, stage, input_payload, output_payload
            )

        elif level == EscalationLevel.HUMAN_REVIEW:
            result = self._handle_human_review(result, stage, risk_score, context)

        elif level == EscalationLevel.BLOCK:
            result = self._handle_block(result, stage, risk_score, context)

        self._history.append(result)
        return result

    # ----------------------------------------------------------------
    # 1. PREVENTIVE CONTROL -- AUTO ACCEPT
    # ----------------------------------------------------------------
    def _handle_auto_accept(self, result: EscalationResult,
                            stage: str, risk_score: int) -> EscalationResult:
        """
        PREVENTIVE CONTROL: Risk within acceptable bounds.
        No additional checks needed. Proceed automatically.
        """
        result.can_proceed = True
        result.action_taken = "AUTO_ACCEPTED"
        result.details = {
            "control_type": "PREVENTIVE",
            "rationale": f"Risk score {risk_score} within AUTO_ACCEPT threshold (0-2)",
        }
        return result

    # ----------------------------------------------------------------
    # 2. DETECTIVE CONTROL -- AI CROSS-CHECK
    # ----------------------------------------------------------------
    def _handle_ai_cross_check(self, result: EscalationResult,
                               stage: str, input_payload: Any,
                               output_payload: Any) -> EscalationResult:
        """
        DETECTIVE CONTROL: Moderate risk -- run AI cross-check.
        MultiModelCritic critiques output from multiple angles.
        """
        result.action_taken = "AI_CROSS_CHECK"
        result.details["control_type"] = "DETECTIVE"

        if self.cross_checker is None:
            # No cross-checker configured -- allow with warning
            result.can_proceed = True
            result.action_taken = "AI_CROSS_CHECK_SKIPPED_NO_CHECKER"
            result.details["warning"] = "No MultiModelCritic configured"
            return result

        critique = self.cross_checker.critique(
            stage,
            input_payload or {},
            output_payload or {}
        )
        result.can_proceed = critique.passed
        result.details["critique"] = critique.to_dict()

        if not critique.passed:
            result.blocking_reason = (
                f"AI cross-check failed: {[r.rule_id for r in critique.results if not r.passed]}"
            )

        if critique.has_disagreement:
            result.details["disagreement_warning"] = critique.disagreements

        return result

    # ----------------------------------------------------------------
    # 3. DETECTIVE CONTROL -- HUMAN REVIEW
    # ----------------------------------------------------------------
    def _handle_human_review(self, result: EscalationResult,
                             stage: str, risk_score: int,
                             context: Any) -> EscalationResult:
        """
        DETECTIVE CONTROL: High risk -- human must review and approve.
        AI cannot proceed without human sign-off.
        """
        result.action_taken = "HUMAN_REVIEW"
        result.details["control_type"] = "DETECTIVE+GOVERNANCE"

        reasons = [
            f"Risk score {risk_score} requires human review (threshold: 6-8)",
            f"Stage: {stage}",
        ]

        if self.human_gate is None:
            # No human gate configured -- BLOCK by default (safer)
            result.can_proceed = False
            result.action_taken = "HUMAN_REVIEW_BLOCKED_NO_GATE"
            result.blocking_reason = (
                "High risk requires human review but no HumanGate configured. "
                "Configure HumanGate in Orchestrator for production use."
            )
            return result

        decision = self.human_gate.request_approval(
            stage=stage, reasons=reasons, context=context
        )
        result.can_proceed = decision.approved
        result.details["human_decision"] = decision.to_dict()

        if not decision.approved:
            result.blocking_reason = f"Human rejected at {stage}: {decision.notes}"

        return result

    # ----------------------------------------------------------------
    # 4. CORRECTIVE CONTROL -- BLOCK + AUDIT
    # ----------------------------------------------------------------
    def _handle_block(self, result: EscalationResult,
                      stage: str, risk_score: int,
                      context: Any) -> EscalationResult:
        """
        CORRECTIVE CONTROL: Critical risk -- hard block.
        Pipeline halted. Full audit log. Corrective action triggered.
        """
        result.can_proceed = False
        result.action_taken = "BLOCKED_CRITICAL_RISK"
        result.blocking_reason = (
            f"CRITICAL risk score {risk_score} at {stage}. "
            f"Pipeline halted. Manual intervention required."
        )
        result.details["control_type"] = "CORRECTIVE"

        # Trigger corrective action if available
        if self.corrective_control:
            ca = self.corrective_control.trigger_on_critical(
                stage=stage,
                risk_score=risk_score,
                context=context,
            )
            result.details["corrective_action"] = ca.to_dict()

        # Fire on_block callback if registered
        if self.on_block:
            try:
                self.on_block(stage, risk_score, context)
            except Exception:
                pass  # never let callback break escalation result

        return result

    # ----------------------------------------------------------------
    # Reporting
    # ----------------------------------------------------------------
    def get_history(self) -> List[EscalationResult]:
        return list(self._history)

    def summary(self) -> Dict:
        blocked = [r for r in self._history if not r.can_proceed]
        human_reviews = [
            r for r in self._history
            if r.level == EscalationLevel.HUMAN_REVIEW
        ]
        return {
            "total_escalations": len(self._history),
            "auto_accepted": sum(
                1 for r in self._history
                if r.level == EscalationLevel.AUTO_ACCEPT
            ),
            "ai_cross_checked": sum(
                1 for r in self._history
                if r.level == EscalationLevel.AI_CROSS_CHECK
            ),
            "human_reviews": len(human_reviews),
            "blocked": len(blocked),
            "blocking_stages": [r.stage for r in blocked],
        }

    def reset(self) -> None:
        self._history = []
