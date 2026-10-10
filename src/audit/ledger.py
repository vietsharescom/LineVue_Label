# ledger.py
# Immutable Audit Ledger with Hash Chain
# ISO/IEC 42001:2023 Clause 9.2 -- Internal Audit
# Standard: Append-only, tamper-evident, replayable
# Version: v1.0

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ..core.stage_result import StageResult
from ..core.exceptions import PipelineError


class LedgerLockedError(PipelineError):
    """Raised when attempting to append to a finalized ledger."""


class TamperDetectedError(PipelineError):
    """Raised when hash chain verification fails."""


class LedgerEntry:
    """Single immutable entry in the audit ledger."""

    def __init__(self, index: int, stage: str, ok: bool,
                 error: Optional[str], metadata: Dict, prev_hash: str):
        self.index = index
        self.stage = stage
        self.ok = ok
        self.error = error
        self.metadata = metadata
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.prev_hash = prev_hash
        # Hash computed AFTER all fields set -- cannot be changed
        self.entry_hash = self._compute_hash()

    def _compute_hash(self) -> str:
        content = json.dumps({
            "index": self.index,
            "stage": self.stage,
            "ok": self.ok,
            "error": self.error,
            "timestamp": self.timestamp,
            "prev_hash": self.prev_hash,
        }, sort_keys=True)
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "stage": self.stage,
            "ok": self.ok,
            "error": self.error,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
        }


class ImmutableLedger:
    """
    Append-only audit ledger with cryptographic hash chain.

    Properties:
    - Append-only: entries cannot be modified or deleted
    - Hash chain: each entry includes hash of previous entry
    - Tamper detection: verify_chain() detects any modification
    - Replay: full execution can be replayed from ledger

    ISO/IEC 42001:2023 Clause 9.2 -- Internal Audit
    """

    GENESIS_HASH = "0" * 64

    def __init__(self):
        self._entries: List[LedgerEntry] = []
        self._finalized = False
        self._run_id: Optional[str] = None

    def start_run(self, run_id: str) -> None:
        """Begin a new execution run."""
        self._run_id = run_id
        self._finalized = False

    def append(self, stage: str, result: StageResult,
               metadata: Dict = None) -> str:
        """
        Append a stage result. Returns entry hash.
        Raises LedgerLockedError if ledger is finalized.
        """
        if self._finalized:
            raise LedgerLockedError(
                f"Ledger finalized -- cannot append stage {stage}"
            )

        prev_hash = (
            self._entries[-1].entry_hash
            if self._entries
            else self.GENESIS_HASH
        )

        entry = LedgerEntry(
            index=len(self._entries),
            stage=stage,
            ok=result.ok,
            error=result.error,
            metadata=metadata or {},
            prev_hash=prev_hash,
        )
        self._entries.append(entry)
        return entry.entry_hash

    def finalize(self) -> str:
        """Lock ledger. Returns head hash of the chain."""
        self._finalized = True
        return self.head_hash()

    def verify_chain(self) -> bool:
        """
        Verify full hash chain integrity.
        Returns False if ANY entry was tampered with.
        """
        if not self._entries:
            return True

        for i, entry in enumerate(self._entries):
            # Recompute hash and compare
            recomputed = entry._compute_hash()
            if entry.entry_hash != recomputed:
                return False

            # Verify chain linkage
            expected_prev = (
                self.GENESIS_HASH if i == 0
                else self._entries[i - 1].entry_hash
            )
            if entry.prev_hash != expected_prev:
                return False

        return True

    def is_tampered(self) -> bool:
        return not self.verify_chain()

    def assert_integrity(self) -> None:
        """Raise TamperDetectedError if chain is invalid."""
        if self.is_tampered():
            raise TamperDetectedError(
                "Ledger integrity check FAILED -- possible tampering detected"
            )

    def replay(self, from_index: int = 0) -> List[Dict]:
        """Replay execution from a given index. Verifies chain first."""
        self.assert_integrity()
        return [e.to_dict() for e in self._entries[from_index:]]

    def get_entry(self, index: int) -> Optional[Dict]:
        if 0 <= index < len(self._entries):
            return self._entries[index].to_dict()
        return None

    def head_hash(self) -> str:
        if self._entries:
            return self._entries[-1].entry_hash
        return self.GENESIS_HASH

    def total_entries(self) -> int:
        return len(self._entries)

    def all_passed(self) -> bool:
        return all(e.ok for e in self._entries)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self._run_id,
            "finalized": self._finalized,
            "total_entries": self.total_entries(),
            "head_hash": self.head_hash(),
            "chain_valid": self.verify_chain(),
            "all_passed": self.all_passed(),
            "entries": [e.to_dict() for e in self._entries],
        }
