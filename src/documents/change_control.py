# change_control.py
# Formal Change Control System
# ISO/IEC 42001:2023 Clause 7.5 + 8.1 -- Change Management
# ISO 9001:2015 Clause 6.3 -- Planning of Changes
# Version: v1.0
#
# CHANGE CONTROL RULE:
#   Every document change requires a formal CHG record.
#   No document may be updated without an approved change request.
#   Change requests are immutable once created.
#
# CHG ID FORMAT: CHG-{NNN:04d}
# Example: CHG-0001, CHG-0042

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional


class ChangeType(Enum):
    MINOR_UPDATE   = "MINOR_UPDATE"    # v1.0 → v1.1 (correction, clarification)
    MAJOR_UPDATE   = "MAJOR_UPDATE"    # v1.x → v2.0 (significant rewrite)
    CORRECTION     = "CORRECTION"      # typo, factual error fix
    COMPLIANCE_FIX = "COMPLIANCE_FIX"  # ISO clause gap fix
    DEPRECATION    = "DEPRECATION"     # document being retired
    EMERGENCY_FIX  = "EMERGENCY_FIX"  # critical fix bypassing normal review


class ChangeStatus(Enum):
    REQUESTED = "REQUESTED"    # submitted, awaiting review
    APPROVED  = "APPROVED"     # approved, ready to implement
    REJECTED  = "REJECTED"     # rejected, not to be implemented
    APPLIED   = "APPLIED"      # implemented in new version
    CANCELLED = "CANCELLED"    # withdrawn by requester


@dataclass
class ChangeRequest:
    """
    Formal change request record.
    Immutable once APPROVED or REJECTED.

    ISO/IEC 42001:2023 Clause 7.5
    ISO 9001:2015 Clause 6.3
    """
    change_id: str            # CHG-0001
    doc_id: str               # document being changed
    change_type: ChangeType
    from_version: str         # e.g., v1.0
    to_version: str           # e.g., v1.1
    reason: str               # why this change is needed
    description: str          # what changes
    requested_by: str
    requested_at: str
    related_risk_id: str = ""  # e.g., R-A04 (risk that triggered this)
    related_ca_id: str = ""    # corrective action that triggered this
    iso_clause: str = ""       # ISO clause driving this change
    status: ChangeStatus = ChangeStatus.REQUESTED
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None
    rejected_by: Optional[str] = None
    rejected_at: Optional[str] = None
    rejection_reason: str = ""
    applied_at: Optional[str] = None
    new_doc_id: Optional[str] = None  # doc_id of new version after applied

    def is_immutable(self) -> bool:
        return self.status in (
            ChangeStatus.APPROVED, ChangeStatus.REJECTED,
            ChangeStatus.APPLIED, ChangeStatus.CANCELLED
        )

    def to_dict(self) -> Dict:
        return {
            "change_id": self.change_id,
            "doc_id": self.doc_id,
            "change_type": self.change_type.value,
            "from_version": self.from_version,
            "to_version": self.to_version,
            "reason": self.reason,
            "description": self.description,
            "requested_by": self.requested_by,
            "requested_at": self.requested_at,
            "related_risk_id": self.related_risk_id,
            "iso_clause": self.iso_clause,
            "status": self.status.value,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at,
            "rejected_by": self.rejected_by,
            "rejection_reason": self.rejection_reason,
            "applied_at": self.applied_at,
            "new_doc_id": self.new_doc_id,
        }


class ChangeControl:
    """
    Formal change request management system.

    Workflow:
    REQUEST → REVIEW → APPROVE/REJECT → APPLY

    Rules:
    - Every document change needs an approved CHG
    - Approved CHG cannot be modified
    - EMERGENCY_FIX bypasses review but still requires logging
    - All changes are auditable

    ISO/IEC 42001:2023 Clause 7.5 + 8.1
    ISO 9001:2015 Clause 6.3
    """

    def __init__(self):
        self._changes: Dict[str, ChangeRequest] = {}
        self._counter = 0

    def _new_id(self) -> str:
        self._counter += 1
        return f"CHG-{self._counter:04d}"

    def request_change(
        self,
        doc_id: str,
        change_type: ChangeType,
        from_version: str,
        to_version: str,
        reason: str,
        description: str,
        requested_by: str,
        related_risk_id: str = "",
        related_ca_id: str = "",
        iso_clause: str = "",
    ) -> ChangeRequest:
        """Submit a change request for review."""
        change_id = self._new_id()
        request = ChangeRequest(
            change_id=change_id,
            doc_id=doc_id,
            change_type=change_type,
            from_version=from_version,
            to_version=to_version,
            reason=reason,
            description=description,
            requested_by=requested_by,
            requested_at=datetime.now(timezone.utc).isoformat(),
            related_risk_id=related_risk_id,
            related_ca_id=related_ca_id,
            iso_clause=iso_clause,
        )
        self._changes[change_id] = request
        return request

    def emergency_change(
        self,
        doc_id: str,
        from_version: str,
        to_version: str,
        reason: str,
        requested_by: str,
        approved_by: str,
    ) -> ChangeRequest:
        """
        Emergency change -- bypasses normal review cycle.
        Both requester and approver must be identified.
        Still creates full audit record.
        """
        change_id = self._new_id()
        now = datetime.now(timezone.utc).isoformat()
        request = ChangeRequest(
            change_id=change_id,
            doc_id=doc_id,
            change_type=ChangeType.EMERGENCY_FIX,
            from_version=from_version,
            to_version=to_version,
            reason=f"[EMERGENCY] {reason}",
            description="Emergency change -- bypassed normal review",
            requested_by=requested_by,
            requested_at=now,
            status=ChangeStatus.APPROVED,
            approved_by=approved_by,
            approved_at=now,
        )
        self._changes[change_id] = request
        return request

    def approve(self, change_id: str, approved_by: str) -> ChangeRequest:
        """Approve a pending change request."""
        chg = self._get_or_raise(change_id)
        if chg.status != ChangeStatus.REQUESTED:
            raise ValueError(
                f"Cannot approve CHG {change_id} "
                f"with status {chg.status.value}"
            )
        chg.status = ChangeStatus.APPROVED
        chg.approved_by = approved_by
        chg.approved_at = datetime.now(timezone.utc).isoformat()
        return chg

    def reject(self, change_id: str, rejected_by: str,
               reason: str) -> ChangeRequest:
        """Reject a pending change request."""
        chg = self._get_or_raise(change_id)
        if chg.status != ChangeStatus.REQUESTED:
            raise ValueError(
                f"Cannot reject CHG {change_id} "
                f"with status {chg.status.value}"
            )
        chg.status = ChangeStatus.REJECTED
        chg.rejected_by = rejected_by
        chg.rejected_at = datetime.now(timezone.utc).isoformat()
        chg.rejection_reason = reason
        return chg

    def mark_applied(self, change_id: str,
                     new_doc_id: str) -> ChangeRequest:
        """Mark change as applied after new document version created."""
        chg = self._get_or_raise(change_id)
        if chg.status != ChangeStatus.APPROVED:
            raise ValueError(
                f"Cannot mark applied: CHG {change_id} "
                f"is not APPROVED (status: {chg.status.value})"
            )
        chg.status = ChangeStatus.APPLIED
        chg.applied_at = datetime.now(timezone.utc).isoformat()
        chg.new_doc_id = new_doc_id
        return chg

    def cancel(self, change_id: str,
               reason: str = "") -> ChangeRequest:
        """Cancel a pending change request."""
        chg = self._get_or_raise(change_id)
        if chg.is_immutable():
            raise ValueError(
                f"Cannot cancel {change_id}: already {chg.status.value}"
            )
        chg.status = ChangeStatus.CANCELLED
        chg.rejection_reason = reason
        return chg

    # ----------------------------------------------------------------
    # Queries
    # ----------------------------------------------------------------
    def get(self, change_id: str) -> Optional[ChangeRequest]:
        return self._changes.get(change_id)

    def get_all(self) -> List[ChangeRequest]:
        return list(self._changes.values())

    def get_pending(self) -> List[ChangeRequest]:
        return [c for c in self._changes.values()
                if c.status == ChangeStatus.REQUESTED]

    def get_approved(self) -> List[ChangeRequest]:
        return [c for c in self._changes.values()
                if c.status == ChangeStatus.APPROVED]

    def get_for_document(self, doc_id: str) -> List[ChangeRequest]:
        return [c for c in self._changes.values() if c.doc_id == doc_id]

    def compliance_report(self) -> Dict:
        """
        ISO 42001 Clause 7.5 document change compliance.
        All pending changes = outstanding risk.
        """
        all_c = self.get_all()
        pending = self.get_pending()
        return {
            "total_changes": len(all_c),
            "pending_review": len(pending),
            "approved": sum(1 for c in all_c if c.status == ChangeStatus.APPROVED),
            "applied": sum(1 for c in all_c if c.status == ChangeStatus.APPLIED),
            "rejected": sum(1 for c in all_c if c.status == ChangeStatus.REJECTED),
            "emergency": sum(
                1 for c in all_c if c.change_type == ChangeType.EMERGENCY_FIX
            ),
            "compliant": len(pending) == 0,
            "pending_change_ids": [c.change_id for c in pending],
        }

    def audit_log(self) -> List[Dict]:
        return [c.to_dict() for c in self._changes.values()]

    def _get_or_raise(self, change_id: str) -> ChangeRequest:
        chg = self._changes.get(change_id)
        if not chg:
            raise KeyError(f"Change not found: {change_id}")
        return chg
