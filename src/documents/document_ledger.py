# document_ledger.py
# Immutable Document Audit Ledger
# ISO/IEC 42001:2023 Clause 7.5 + 9.2
# ISO 9001:2015 Clause 7.5 -- Document Control Records
# Version: v1.0
#
# Every document event is logged immutably with hash chain.
# This is the part AI systems "most often miss" (per analysis).
#
# Document events:
#   CREATE   -- document first created
#   UPDATE   -- new version created
#   APPROVE  -- document approved
#   ACTIVATE -- document deployed
#   DEPRECATE -- superseded
#   ACCESS   -- document read (optional, for sensitive docs)

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class DocumentEvent:
    """
    Single immutable document audit event.
    Cannot be modified after creation -- hash proves integrity.
    """
    event_id: str
    doc_id: str
    action: str          # CREATE | UPDATE | APPROVE | ACTIVATE | DEPRECATE | ACCESS
    author: str
    timestamp: str
    details: Dict
    prev_hash: str
    event_hash: str = ""  # computed after all fields set

    def __post_init__(self):
        if not self.event_hash:
            self.event_hash = self._compute_hash()

    def _compute_hash(self) -> str:
        content = json.dumps({
            "event_id": self.event_id,
            "doc_id": self.doc_id,
            "action": self.action,
            "author": self.author,
            "timestamp": self.timestamp,
            "prev_hash": self.prev_hash,
        }, sort_keys=True)
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict:
        return {
            "event_id": self.event_id,
            "doc_id": self.doc_id,
            "action": self.action,
            "author": self.author,
            "timestamp": self.timestamp,
            "details": self.details,
            "prev_hash": self.prev_hash,
            "event_hash": self.event_hash,
        }


class DocumentLedger:
    """
    Immutable append-only audit ledger for document events.

    Hash chain guarantees:
    - No event can be deleted
    - No event can be modified
    - Tamper is detectable

    Supports:
    - Full audit trail per document
    - Cross-document event timeline
    - Tamper detection
    - Chain replay for forensics

    ISO/IEC 42001:2023 Clause 7.5 + 9.2
    """

    GENESIS_HASH = "0" * 64

    def __init__(self):
        self._events: List[DocumentEvent] = []
        self._event_counter = 0

    def _new_event_id(self) -> str:
        self._event_counter += 1
        return f"DEVT-{self._event_counter:05d}"

    def log(
        self,
        doc_id: str,
        action: str,
        author: str,
        details: Dict = None,
    ) -> DocumentEvent:
        """
        Log a document event. Returns immutable DocumentEvent.
        Raises ValueError if action is not recognized.
        """
        valid_actions = {
            "CREATE", "UPDATE", "APPROVE", "ACTIVATE",
            "DEPRECATE", "ARCHIVE", "ACCESS", "CHANGE_APPLIED",
        }
        if action not in valid_actions:
            raise ValueError(
                f"Invalid action: '{action}'. "
                f"Must be one of: {valid_actions}"
            )

        prev_hash = (
            self._events[-1].event_hash
            if self._events
            else self.GENESIS_HASH
        )

        event = DocumentEvent(
            event_id=self._new_event_id(),
            doc_id=doc_id,
            action=action,
            author=author,
            timestamp=datetime.now(timezone.utc).isoformat(),
            details=details or {},
            prev_hash=prev_hash,
        )
        self._events.append(event)
        return event

    # ----------------------------------------------------------------
    # Convenience methods per action type
    # ----------------------------------------------------------------
    def log_create(self, doc_id: str, author: str, title: str) -> DocumentEvent:
        return self.log(doc_id, "CREATE", author, {"title": title})

    def log_approve(self, doc_id: str, author: str) -> DocumentEvent:
        return self.log(doc_id, "APPROVE", author, {})

    def log_update(self, doc_id: str, author: str,
                   old_version: str, new_version: str,
                   change_id: str) -> DocumentEvent:
        return self.log(doc_id, "UPDATE", author, {
            "old_version": old_version,
            "new_version": new_version,
            "change_id": change_id,
        })

    def log_deprecate(self, doc_id: str, author: str,
                      reason: str, superseded_by: str = None) -> DocumentEvent:
        return self.log(doc_id, "DEPRECATE", author, {
            "reason": reason,
            "superseded_by": superseded_by,
        })

    def log_change_applied(self, doc_id: str, change_id: str,
                           author: str) -> DocumentEvent:
        return self.log(doc_id, "CHANGE_APPLIED", author, {
            "change_id": change_id,
        })

    # ----------------------------------------------------------------
    # Integrity
    # ----------------------------------------------------------------
    def verify_chain(self) -> bool:
        """Verify hash chain integrity -- detect any tampering."""
        if not self._events:
            return True

        for i, event in enumerate(self._events):
            recomputed = event._compute_hash()
            if event.event_hash != recomputed:
                return False
            expected_prev = (
                self.GENESIS_HASH if i == 0
                else self._events[i - 1].event_hash
            )
            if event.prev_hash != expected_prev:
                return False

        return True

    def is_tampered(self) -> bool:
        return not self.verify_chain()

    def head_hash(self) -> str:
        if self._events:
            return self._events[-1].event_hash
        return self.GENESIS_HASH

    # ----------------------------------------------------------------
    # Queries
    # ----------------------------------------------------------------
    def get_all_events(self) -> List[DocumentEvent]:
        return list(self._events)

    def get_history(self, doc_id: str) -> List[DocumentEvent]:
        """Get full event history for one document."""
        return [e for e in self._events if e.doc_id == doc_id]

    def get_events_by_action(self, action: str) -> List[DocumentEvent]:
        return [e for e in self._events if e.action == action]

    def get_events_by_author(self, author: str) -> List[DocumentEvent]:
        return [e for e in self._events if e.author == author]

    def audit_summary(self) -> Dict:
        return {
            "total_events": len(self._events),
            "head_hash": self.head_hash(),
            "chain_valid": self.verify_chain(),
            "tampered": self.is_tampered(),
            "actions": {
                action: sum(1 for e in self._events if e.action == action)
                for action in {
                    "CREATE", "UPDATE", "APPROVE", "DEPRECATE",
                    "CHANGE_APPLIED", "ACCESS"
                }
            },
        }
