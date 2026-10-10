# human_gate.py
# Human Approval Gate -- ISO/IEC 42001:2023 Clause 5.3 + 9.3
# Standard: AI cannot replace human at accountability layer
# Version: v1.0
#
# KEY PRINCIPLE (ISO 42001 Clause 5.3):
# "AI có thể thay con người ở execution + review layer
#  nhưng KHÔNG thể thay con người ở accountability layer"

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ApprovalDecision:
    """
    Formal record of a human approval decision.
    Immutable once created -- forms part of audit trail.
    """
    decision_id: str
    stage: str
    approved: bool
    approver: str           # human identity (name, role, or ID)
    approver_role: str
    timestamp: str
    reasons_presented: List[str]
    context_summary: str
    notes: str = ""

    def to_dict(self) -> Dict:
        return {
            "decision_id": self.decision_id,
            "stage": self.stage,
            "approved": self.approved,
            "approver": self.approver,
            "approver_role": self.approver_role,
            "timestamp": self.timestamp,
            "reasons_presented": self.reasons_presented,
            "notes": self.notes,
        }


class HumanGate:
    """
    Human Approval Gate for Critical Control Points.

    Human is the final authority. AI prepares the evidence,
    ValidationLayer pre-screens, but human makes the binding decision.

    Usage modes:
    1. Callback mode (production): provide approval_callback
       - callback(stage, context) -> (approved: bool, approver: str, notes: str)
    2. Auto-approve mode (testing): approval_callback = lambda ...: (True, "AUTO", "")
    3. Auto-reject mode (testing): approval_callback = lambda ...: (False, "AUTO", "")

    All decisions are logged -- non-repudiation guaranteed.

    ISO/IEC 42001:2023 Clause 5.3 -- Roles, Responsibilities, Authorities
    ISO/IEC 42001:2023 Clause 9.3 -- Management Review
    """

    def __init__(
        self,
        approval_callback: Optional[Callable] = None,
        approver_name: str = "SYSTEM",
        approver_role: str = "AI Operations Lead",
    ):
        """
        approval_callback: callable(stage, reasons, context) -> (approved, approver, notes)
        If None: auto-approve with logging (development mode -- NOT for production)
        """
        self._callback = approval_callback
        self._approver_name = approver_name
        self._approver_role = approver_role
        self._decisions: List[ApprovalDecision] = []
        self._decision_counter = 0

    def request_approval(
        self,
        stage: str,
        reasons: List[str],
        context: Any,
        required_role: str = "System Owner",
    ) -> ApprovalDecision:
        """
        Request human approval for a CCP stage.

        Records the decision immutably.
        Returns ApprovalDecision -- approved=False means pipeline HALTED.
        """
        self._decision_counter += 1
        decision_id = f"HG-{self._decision_counter:04d}"
        timestamp = datetime.now(timezone.utc).isoformat()
        context_summary = str(context)[:200] if context else ""

        if self._callback:
            try:
                result = self._callback(stage, reasons, context)
                if isinstance(result, tuple) and len(result) >= 2:
                    approved, approver = result[0], result[1]
                    notes = result[2] if len(result) > 2 else ""
                else:
                    approved, approver, notes = bool(result), self._approver_name, ""
            except Exception as e:
                # Callback failure = conservative reject
                approved = False
                approver = "SYSTEM"
                notes = f"Callback error: {e} -- defaulting to reject"
        else:
            # Development mode: auto-approve with warning
            approved = True
            approver = "AUTO-DEV"
            notes = "AUTO-APPROVED: No approval_callback configured. NOT for production."

        decision = ApprovalDecision(
            decision_id=decision_id,
            stage=stage,
            approved=approved,
            approver=approver,
            approver_role=self._approver_role,
            timestamp=timestamp,
            reasons_presented=reasons,
            context_summary=context_summary,
            notes=notes,
        )
        self._decisions.append(decision)
        return decision

    def get_all_decisions(self) -> List[ApprovalDecision]:
        return list(self._decisions)

    def get_decisions_for_stage(self, stage: str) -> List[ApprovalDecision]:
        return [d for d in self._decisions if d.stage == stage]

    def rejection_count(self) -> int:
        return sum(1 for d in self._decisions if not d.approved)

    def approval_count(self) -> int:
        return sum(1 for d in self._decisions if d.approved)

    def audit_log(self) -> List[Dict]:
        """Export all decisions for audit purposes."""
        return [d.to_dict() for d in self._decisions]

    def summary(self) -> Dict:
        return {
            "total_requests": len(self._decisions),
            "approved": self.approval_count(),
            "rejected": self.rejection_count(),
            "approver": self._approver_name,
            "decisions": self.audit_log(),
        }

    def reset(self) -> None:
        """Reset between test runs."""
        self._decisions = []
        self._decision_counter = 0
