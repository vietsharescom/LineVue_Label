# document_registry.py
# Document Identity + Version Control Layer
# ISO/IEC 42001:2023 Clause 7.5 -- Documented Information
# ISO 9001:2015 Clause 7.5 -- Document Control
# Version: v1.0
#
# DOCUMENT ID FORMAT:
#   DOC-{CLAUSE:02d}-{TYPE}-{DOMAIN}-v{MAJOR}.{MINOR}
#
# Examples:
#   DOC-08-SRS-PIPELINE-v1.0   (SRS for pipeline, Clause 8)
#   DOC-06-RISK-AI-v2.1        (Risk register for AI, Clause 6)
#   DOC-05-POLICY-GOVERNANCE-v1.0
#
# VERSION CONTROL RULE:
#   NEVER modify existing version
#   Always create new version: v1.0 → v1.1 → v2.0
#   v1.0 is immutable once APPROVED

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional


class DocumentStatus(Enum):
    DRAFT      = "DRAFT"        # being written
    REVIEW     = "REVIEW"       # under review
    APPROVED   = "APPROVED"     # approved -- immutable
    ACTIVE     = "ACTIVE"       # in use (approved + deployed)
    DEPRECATED = "DEPRECATED"   # superseded by newer version
    ARCHIVED   = "ARCHIVED"     # historical record only


class DocumentType(Enum):
    SRS      = "SRS"       # System Requirements Specification
    ARCH     = "ARCH"      # Architecture
    DESIGN   = "DESIGN"    # Software Design
    RISK     = "RISK"      # Risk Register/Assessment
    POLICY   = "POLICY"    # AI Policy
    SOP      = "SOP"       # Standard Operating Procedure
    TEST     = "TEST"      # Test Plan/Report
    AUDIT    = "AUDIT"     # Audit Report
    RTM      = "RTM"       # Requirements Traceability Matrix
    KPI      = "KPI"       # KPI Metrics
    IMPACT   = "IMPACT"    # Impact Assessment
    SOA      = "SOA"       # Statement of Applicability
    GLOSSARY = "GLOSSARY"  # Terms and Definitions
    SCOPE    = "SCOPE"     # AIMS Scope
    PLAN     = "PLAN"      # Plans (QA, Config, Lifecycle)


@dataclass
class DocumentRecord:
    """
    Registry entry for one document version.
    Once APPROVED, the record is immutable.
    """
    doc_id: str              # DOC-08-SRS-PIPELINE-v1.0
    title: str
    file_path: str           # relative path in repo
    iso_clause: str          # e.g., "Clause 8.4"
    doc_type: DocumentType
    domain: str              # PIPELINE, AI, AUDIT, GOVERNANCE, etc.
    version: str             # v1.0
    author: str
    status: DocumentStatus
    created_at: str
    approved_at: Optional[str] = None
    deprecated_at: Optional[str] = None
    superseded_by: Optional[str] = None   # next version doc_id
    change_ids: List[str] = field(default_factory=list)
    description: str = ""

    def is_immutable(self) -> bool:
        """Document is immutable once APPROVED or beyond."""
        return self.status in (
            DocumentStatus.APPROVED, DocumentStatus.ACTIVE,
            DocumentStatus.DEPRECATED, DocumentStatus.ARCHIVED,
        )

    def to_dict(self) -> Dict:
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "file_path": self.file_path,
            "iso_clause": self.iso_clause,
            "doc_type": self.doc_type.value,
            "domain": self.domain,
            "version": self.version,
            "author": self.author,
            "status": self.status.value,
            "created_at": self.created_at,
            "approved_at": self.approved_at,
            "deprecated_at": self.deprecated_at,
            "superseded_by": self.superseded_by,
            "change_ids": self.change_ids,
        }


class DocumentID:
    """
    Document ID utilities.
    Format: DOC-{CLAUSE:02d}-{TYPE}-{DOMAIN}-v{MAJOR}.{MINOR}
    """

    PATTERN = re.compile(
        r"^DOC-(\d{2})-([A-Z]+)-([A-Z]+)-v(\d+)\.(\d+)$"
    )

    @staticmethod
    def create(clause: int, doc_type: str, domain: str,
               major: int = 1, minor: int = 0) -> str:
        """Create a new document ID."""
        return f"DOC-{clause:02d}-{doc_type.upper()}-{domain.upper()}-v{major}.{minor}"

    @staticmethod
    def validate(doc_id: str) -> bool:
        """Validate document ID format."""
        return bool(DocumentID.PATTERN.match(doc_id))

    @staticmethod
    def parse(doc_id: str) -> Optional[Dict]:
        """Parse document ID into components."""
        match = DocumentID.PATTERN.match(doc_id)
        if not match:
            return None
        clause, dtype, domain, major, minor = match.groups()
        return {
            "clause": int(clause),
            "doc_type": dtype,
            "domain": domain,
            "major": int(major),
            "minor": int(minor),
            "version": f"v{major}.{minor}",
        }

    @staticmethod
    def bump_minor(doc_id: str) -> str:
        """v1.0 → v1.1"""
        parts = DocumentID.parse(doc_id)
        if not parts:
            raise ValueError(f"Invalid doc_id: {doc_id}")
        return DocumentID.create(
            parts["clause"], parts["doc_type"], parts["domain"],
            parts["major"], parts["minor"] + 1
        )

    @staticmethod
    def bump_major(doc_id: str) -> str:
        """v1.3 → v2.0"""
        parts = DocumentID.parse(doc_id)
        if not parts:
            raise ValueError(f"Invalid doc_id: {doc_id}")
        return DocumentID.create(
            parts["clause"], parts["doc_type"], parts["domain"],
            parts["major"] + 1, 0
        )


class DocumentRegistry:
    """
    Master registry of all controlled documents.

    Enforces:
    - Unique document IDs
    - Immutability after APPROVED status
    - Version lineage tracking
    - Supersession chain

    ISO/IEC 42001:2023 Clause 7.5 -- Documented Information
    ISO 9001:2015 Clause 7.5 -- Document Control
    """

    def __init__(self):
        self._documents: Dict[str, DocumentRecord] = {}

    def register(
        self,
        doc_id: str,
        title: str,
        file_path: str,
        iso_clause: str,
        doc_type: DocumentType,
        domain: str,
        author: str,
        description: str = "",
    ) -> DocumentRecord:
        """Register a new document (status=DRAFT)."""
        if not DocumentID.validate(doc_id):
            raise ValueError(
                f"Invalid doc_id format: '{doc_id}'. "
                f"Expected: DOC-{{CLAUSE:02d}}-{{TYPE}}-{{DOMAIN}}-v{{MAJOR}}.{{MINOR}}"
            )
        if doc_id in self._documents:
            raise ValueError(
                f"Document {doc_id} already registered. "
                f"To update, create a new version: {DocumentID.bump_minor(doc_id)}"
            )

        parts = DocumentID.parse(doc_id)
        record = DocumentRecord(
            doc_id=doc_id,
            title=title,
            file_path=file_path,
            iso_clause=iso_clause,
            doc_type=doc_type,
            domain=domain,
            version=parts["version"],
            author=author,
            status=DocumentStatus.DRAFT,
            created_at=datetime.now(timezone.utc).isoformat(),
            description=description,
        )
        self._documents[doc_id] = record
        return record

    def approve(self, doc_id: str, approved_by: str) -> DocumentRecord:
        """Approve document -- makes it immutable."""
        record = self._get_or_raise(doc_id)
        if record.is_immutable():
            raise ValueError(f"Document {doc_id} is already {record.status.value}")
        record.status = DocumentStatus.APPROVED
        record.approved_at = datetime.now(timezone.utc).isoformat()
        record.author = approved_by
        return record

    def activate(self, doc_id: str) -> DocumentRecord:
        """Mark document as ACTIVE (deployed)."""
        record = self._get_or_raise(doc_id)
        if record.status != DocumentStatus.APPROVED:
            raise ValueError(
                f"Document {doc_id} must be APPROVED before ACTIVE "
                f"(current: {record.status.value})"
            )
        record.status = DocumentStatus.ACTIVE
        return record

    def create_new_version(
        self,
        old_doc_id: str,
        new_doc_id: str,
        title: str,
        file_path: str,
        author: str,
        change_id: str,
        description: str = "",
    ) -> DocumentRecord:
        """
        Create a new version of an existing document.
        Old version is deprecated and linked to new version.
        Rule: old version is NEVER modified.
        """
        old = self._get_or_raise(old_doc_id)
        if not DocumentID.validate(new_doc_id):
            raise ValueError(f"Invalid new doc_id: {new_doc_id}")

        # Register new version
        new_record = self.register(
            doc_id=new_doc_id,
            title=title or old.title,
            file_path=file_path,
            iso_clause=old.iso_clause,
            doc_type=old.doc_type,
            domain=old.domain,
            author=author,
            description=description,
        )
        new_record.change_ids.append(change_id)

        # Deprecate old version
        old.status = DocumentStatus.DEPRECATED
        old.deprecated_at = datetime.now(timezone.utc).isoformat()
        old.superseded_by = new_doc_id

        return new_record

    def deprecate(self, doc_id: str, reason: str,
                  deprecated_by: str) -> DocumentRecord:
        """Deprecate a document without creating new version."""
        record = self._get_or_raise(doc_id)
        record.status = DocumentStatus.DEPRECATED
        record.deprecated_at = datetime.now(timezone.utc).isoformat()
        record.description += f" | Deprecated by {deprecated_by}: {reason}"
        return record

    def get(self, doc_id: str) -> Optional[DocumentRecord]:
        return self._documents.get(doc_id)

    def get_all(self) -> List[DocumentRecord]:
        return list(self._documents.values())

    def get_active(self) -> List[DocumentRecord]:
        return [d for d in self._documents.values()
                if d.status in (DocumentStatus.ACTIVE, DocumentStatus.APPROVED)]

    def get_by_clause(self, clause: int) -> List[DocumentRecord]:
        return [d for d in self._documents.values()
                if DocumentID.parse(d.doc_id) and
                DocumentID.parse(d.doc_id)["clause"] == clause]

    def get_by_type(self, doc_type: DocumentType) -> List[DocumentRecord]:
        return [d for d in self._documents.values()
                if d.doc_type == doc_type]

    def compliance_report(self) -> Dict:
        """Document control compliance status."""
        all_docs = self.get_all()
        active = self.get_active()
        draft = [d for d in all_docs if d.status == DocumentStatus.DRAFT]
        return {
            "total_registered": len(all_docs),
            "active": len(active),
            "draft": len(draft),
            "deprecated": sum(
                1 for d in all_docs if d.status == DocumentStatus.DEPRECATED
            ),
            "compliant": len(draft) == 0,   # no documents stuck in DRAFT
            "draft_doc_ids": [d.doc_id for d in draft],
        }

    def _get_or_raise(self, doc_id: str) -> DocumentRecord:
        record = self._documents.get(doc_id)
        if not record:
            raise KeyError(f"Document not found: {doc_id}")
        return record
