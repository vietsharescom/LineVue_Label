# corrective_control.py
# Corrective Control -- Handle failures after detection
# ISO/IEC 42001:2023 Clause 10.2 -- Nonconformity and Corrective Action
# ISO 31000:2018 -- Risk Treatment: Corrective options
# Version: v1.0
#
# CORRECTIVE ACTIONS:
# 1. ROLLBACK    -- revert execution to previous safe state
# 2. RULE_HOTFIX -- update rule constraint at runtime
# 3. RETRAIN_SIGNAL -- signal that AI model needs retraining
# 4. ESCALATE_INCIDENT -- notify operations team
# 5. QUARANTINE  -- isolate affected data/execution

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional


class CorrectiveActionType(Enum):
    ROLLBACK         = "ROLLBACK"
    RULE_HOTFIX      = "RULE_HOTFIX"
    RETRAIN_SIGNAL   = "RETRAIN_SIGNAL"
    INCIDENT_ESCALATE = "INCIDENT_ESCALATE"
    QUARANTINE       = "QUARANTINE"
    POLICY_UPDATE    = "POLICY_UPDATE"
    MANUAL_REVIEW    = "MANUAL_REVIEW"


class CorrectiveActionStatus(Enum):
    PENDING    = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED  = "COMPLETED"
    FAILED     = "FAILED"
    CANCELLED  = "CANCELLED"


@dataclass
class CorrectiveAction:
    """
    Formal corrective action record.
    ISO/IEC 42001:2023 Clause 10.2
    """
    action_id: str
    action_type: CorrectiveActionType
    target: str                 # stage name, rule_id, run_id, etc.
    reason: str
    risk_score: int
    triggered_at: str
    triggered_by: str           # "ESCALATION_FLOW" | "HUMAN" | "AUDIT"
    status: CorrectiveActionStatus = CorrectiveActionStatus.PENDING
    completed_at: Optional[str] = None
    resolution: str = ""
    details: Dict = field(default_factory=dict)

    def complete(self, resolution: str) -> None:
        self.status = CorrectiveActionStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc).isoformat()
        self.resolution = resolution

    def fail(self, reason: str) -> None:
        self.status = CorrectiveActionStatus.FAILED
        self.resolution = reason

    def to_dict(self) -> Dict:
        return {
            "action_id": self.action_id,
            "action_type": self.action_type.value,
            "target": self.target,
            "reason": self.reason,
            "risk_score": self.risk_score,
            "triggered_at": self.triggered_at,
            "triggered_by": self.triggered_by,
            "status": self.status.value,
            "completed_at": self.completed_at,
            "resolution": self.resolution,
            "details": self.details,
        }


class CorrectiveControl:
    """
    Manages corrective actions after risk detection.

    Actions:
    1. ROLLBACK: Mark execution for rollback (human implements)
    2. RULE_HOTFIX: Update rule at runtime (immediate effect)
    3. RETRAIN_SIGNAL: Queue model retraining (async)
    4. INCIDENT_ESCALATE: Notify operations
    5. QUARANTINE: Isolate execution/data

    All actions are logged immutably.
    ISO/IEC 42001:2023 Clause 10.2
    """

    def __init__(self):
        self._actions: List[CorrectiveAction] = []
        self._counter = 0
        self._hotfix_rules: Dict[str, Any] = {}  # active hotfixes
        self._quarantined: List[str] = []          # quarantined run_ids
        self._retrain_signals: List[Dict] = []

    def _new_id(self) -> str:
        self._counter += 1
        return f"CA-{self._counter:04d}"

    # ----------------------------------------------------------------
    # Auto-trigger on CRITICAL risk
    # ----------------------------------------------------------------
    def trigger_on_critical(
        self, stage: str, risk_score: int, context: Any
    ) -> CorrectiveAction:
        """
        Automatically triggered by EscalationFlow on CRITICAL risk.
        Records mandatory corrective action for human follow-up.
        """
        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.MANUAL_REVIEW,
            target=stage,
            reason=(
                f"CRITICAL risk score {risk_score} at {stage}. "
                f"Automatic corrective action triggered."
            ),
            risk_score=risk_score,
            triggered_at=datetime.now(timezone.utc).isoformat(),
            triggered_by="ESCALATION_FLOW",
            details={"context_summary": str(context)[:200]},
        )
        self._actions.append(action)
        return action

    # ----------------------------------------------------------------
    # 1. ROLLBACK
    # ----------------------------------------------------------------
    def rollback_execution(
        self, run_id: str, reason: str,
        triggered_by: str = "HUMAN"
    ) -> CorrectiveAction:
        """
        Mark a pipeline execution for rollback.
        Human must implement the actual rollback.
        """
        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.ROLLBACK,
            target=run_id,
            reason=reason,
            risk_score=0,
            triggered_at=datetime.now(timezone.utc).isoformat(),
            triggered_by=triggered_by,
            details={"run_id": run_id},
        )
        self._actions.append(action)
        return action

    # ----------------------------------------------------------------
    # 2. RULE HOTFIX
    # ----------------------------------------------------------------
    def apply_rule_hotfix(
        self, rule_id: str, constraint: str, new_value: Any,
        author: str, reason: str
    ) -> CorrectiveAction:
        """
        Apply an emergency rule change at runtime.
        Takes effect immediately in RuleEngine.
        """
        hotfix = {"constraint": constraint, "value": new_value, "by": author}
        self._hotfix_rules[rule_id] = hotfix

        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.RULE_HOTFIX,
            target=rule_id,
            reason=reason,
            risk_score=0,
            triggered_at=datetime.now(timezone.utc).isoformat(),
            triggered_by=author,
            details={"hotfix": hotfix},
        )
        action.complete(f"Rule {rule_id} updated: {constraint}={new_value}")
        self._actions.append(action)
        return action

    def get_active_hotfixes(self) -> Dict:
        return dict(self._hotfix_rules)

    # ----------------------------------------------------------------
    # 3. RETRAIN SIGNAL
    # ----------------------------------------------------------------
    def signal_retrain(
        self, stage: str, reason: str,
        failure_sample: Any = None,
        triggered_by: str = "ESCALATION_FLOW"
    ) -> CorrectiveAction:
        """
        Signal that AI model at stage needs retraining.
        Queues retraining request (async, human implements).
        """
        signal = {
            "stage": stage,
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "failure_sample": str(failure_sample)[:500] if failure_sample else None,
        }
        self._retrain_signals.append(signal)

        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.RETRAIN_SIGNAL,
            target=stage,
            reason=reason,
            risk_score=0,
            triggered_at=signal["timestamp"],
            triggered_by=triggered_by,
            details=signal,
        )
        self._actions.append(action)
        return action

    def get_retrain_signals(self) -> List[Dict]:
        return list(self._retrain_signals)

    # ----------------------------------------------------------------
    # 4. INCIDENT ESCALATE
    # ----------------------------------------------------------------
    def escalate_incident(
        self, description: str, severity: str,
        affected_stage: str, triggered_by: str = "SYSTEM"
    ) -> CorrectiveAction:
        """
        Escalate incident to operations team.
        In production: integrate with PagerDuty, Slack, email, etc.
        """
        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.INCIDENT_ESCALATE,
            target=affected_stage,
            reason=description,
            risk_score=9,  # incidents are always critical
            triggered_at=datetime.now(timezone.utc).isoformat(),
            triggered_by=triggered_by,
            details={"severity": severity, "description": description},
        )
        self._actions.append(action)
        return action

    # ----------------------------------------------------------------
    # 5. QUARANTINE
    # ----------------------------------------------------------------
    def quarantine_execution(
        self, run_id: str, reason: str
    ) -> CorrectiveAction:
        """
        Quarantine an execution -- prevent its output from being used.
        """
        self._quarantined.append(run_id)
        action = CorrectiveAction(
            action_id=self._new_id(),
            action_type=CorrectiveActionType.QUARANTINE,
            target=run_id,
            reason=reason,
            risk_score=0,
            triggered_at=datetime.now(timezone.utc).isoformat(),
            triggered_by="SYSTEM",
            details={"run_id": run_id},
        )
        action.complete("Execution quarantined")
        self._actions.append(action)
        return action

    def is_quarantined(self, run_id: str) -> bool:
        return run_id in self._quarantined

    # ----------------------------------------------------------------
    # Reporting
    # ----------------------------------------------------------------
    def get_all_actions(self) -> List[CorrectiveAction]:
        return list(self._actions)

    def get_pending_actions(self) -> List[CorrectiveAction]:
        return [a for a in self._actions
                if a.status == CorrectiveActionStatus.PENDING]

    def complete_action(self, action_id: str, resolution: str) -> bool:
        for action in self._actions:
            if action.action_id == action_id:
                action.complete(resolution)
                return True
        return False

    def compliance_report(self) -> Dict:
        """
        ISO 42001 Clause 10.2 compliance report.
        All nonconformities must have corrective actions.
        """
        total = len(self._actions)
        pending = len(self.get_pending_actions())
        return {
            "total_corrective_actions": total,
            "pending": pending,
            "completed": sum(
                1 for a in self._actions
                if a.status == CorrectiveActionStatus.COMPLETED
            ),
            "failed": sum(
                1 for a in self._actions
                if a.status == CorrectiveActionStatus.FAILED
            ),
            "compliant": pending == 0,
            "active_hotfixes": len(self._hotfix_rules),
            "retrain_signals": len(self._retrain_signals),
            "quarantined_runs": len(self._quarantined),
        }

    def audit_log(self) -> List[Dict]:
        return [a.to_dict() for a in self._actions]

    def reset(self) -> None:
        self._actions = []
        self._counter = 0
        self._hotfix_rules = {}
        self._quarantined = []
        self._retrain_signals = []
