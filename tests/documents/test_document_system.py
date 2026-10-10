# test_document_system.py
# @standard ISO/IEC 42001:2023 Clause 7.5 + ISO 9001:2015 Clause 7.5

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.documents.document_registry import (
    DocumentRegistry, DocumentID, DocumentType, DocumentStatus
)
from src.documents.document_ledger import DocumentLedger
from src.documents.change_control import (
    ChangeControl, ChangeType, ChangeStatus
)


# ----------------------------------------------------------------
# DocumentID Tests
# ----------------------------------------------------------------

def test_document_id_create():
    """@verifies SRS-DOC-001 -- DocumentID creates correct format."""
    doc_id = DocumentID.create(8, "SRS", "PIPELINE")
    assert doc_id == "DOC-08-SRS-PIPELINE-v1.0"


def test_document_id_validate_correct():
    """@verifies SRS-DOC-002 -- Valid doc_id passes validation."""
    assert DocumentID.validate("DOC-08-SRS-PIPELINE-v1.0") is True
    assert DocumentID.validate("DOC-06-RISK-AI-v2.1") is True


def test_document_id_validate_incorrect():
    """@verifies SRS-DOC-003 -- Invalid doc_id fails validation."""
    assert DocumentID.validate("PIPELINE-SRS-v1.0") is False
    assert DocumentID.validate("DOC-8-SRS-PIPELINE-v1.0") is False  # needs 2-digit
    assert DocumentID.validate("") is False


def test_document_id_parse():
    """@verifies SRS-DOC-004 -- DocumentID parses into components."""
    parts = DocumentID.parse("DOC-08-SRS-PIPELINE-v1.0")
    assert parts["clause"] == 8
    assert parts["doc_type"] == "SRS"
    assert parts["domain"] == "PIPELINE"
    assert parts["major"] == 1
    assert parts["minor"] == 0


def test_document_id_bump_minor():
    """@verifies SRS-DOC-005 -- Minor version bump works correctly."""
    new_id = DocumentID.bump_minor("DOC-08-SRS-PIPELINE-v1.0")
    assert new_id == "DOC-08-SRS-PIPELINE-v1.1"


def test_document_id_bump_major():
    """@verifies SRS-DOC-006 -- Major version bump resets minor."""
    new_id = DocumentID.bump_major("DOC-08-SRS-PIPELINE-v1.3")
    assert new_id == "DOC-08-SRS-PIPELINE-v2.0"


# ----------------------------------------------------------------
# DocumentRegistry Tests
# ----------------------------------------------------------------

def test_registry_register_document():
    """@verifies SRS-DOC-007 -- DocumentRegistry registers new document."""
    registry = DocumentRegistry()
    doc = registry.register(
        doc_id="DOC-08-SRS-PIPELINE-v1.0",
        title="System Requirements Specification",
        file_path="docs/cl08_operation/SRS.md",
        iso_clause="Clause 8.4",
        doc_type=DocumentType.SRS,
        domain="PIPELINE",
        author="Andy Phan",
    )
    assert doc.doc_id == "DOC-08-SRS-PIPELINE-v1.0"
    assert doc.status == DocumentStatus.DRAFT


def test_registry_rejects_duplicate():
    """@verifies SRS-DOC-008 -- Registry rejects duplicate doc_id."""
    registry = DocumentRegistry()
    registry.register(
        "DOC-08-SRS-PIPELINE-v1.0", "SRS", "docs/SRS.md",
        "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
    )
    try:
        registry.register(
            "DOC-08-SRS-PIPELINE-v1.0", "SRS Again", "docs/SRS.md",
            "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
        )
        assert False, "Should have raised"
    except ValueError:
        assert True


def test_registry_rejects_invalid_id():
    """@verifies SRS-DOC-009 -- Registry rejects malformed doc_id."""
    registry = DocumentRegistry()
    try:
        registry.register(
            "INVALID-ID", "Test", "path",
            "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
        )
        assert False, "Should have raised"
    except ValueError:
        assert True


def test_registry_approve():
    """@verifies SRS-DOC-010 -- Approved document is immutable."""
    registry = DocumentRegistry()
    registry.register(
        "DOC-08-SRS-PIPELINE-v1.0", "SRS", "docs/SRS.md",
        "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
    )
    doc = registry.approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")
    assert doc.status == DocumentStatus.APPROVED
    assert doc.is_immutable() is True


def test_registry_create_new_version():
    """@verifies SRS-DOC-011 -- New version deprecates old version."""
    registry = DocumentRegistry()
    registry.register(
        "DOC-08-SRS-PIPELINE-v1.0", "SRS v1.0", "docs/SRS.md",
        "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
    )
    registry.approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")

    new_doc = registry.create_new_version(
        old_doc_id="DOC-08-SRS-PIPELINE-v1.0",
        new_doc_id="DOC-08-SRS-PIPELINE-v1.1",
        title="SRS v1.1",
        file_path="docs/SRS.md",
        author="Andy Phan",
        change_id="CHG-0001",
    )

    old = registry.get("DOC-08-SRS-PIPELINE-v1.0")
    assert old.status == DocumentStatus.DEPRECATED
    assert old.superseded_by == "DOC-08-SRS-PIPELINE-v1.1"
    assert new_doc.status == DocumentStatus.DRAFT


def test_registry_compliance_report():
    """@verifies SRS-DOC-012 -- Compliance report detects drafts."""
    registry = DocumentRegistry()
    registry.register(
        "DOC-08-SRS-PIPELINE-v1.0", "SRS", "docs/SRS.md",
        "Clause 8", DocumentType.SRS, "PIPELINE", "Andy Phan"
    )
    report = registry.compliance_report()
    assert report["draft"] == 1
    assert not report["compliant"]


# ----------------------------------------------------------------
# DocumentLedger Tests
# ----------------------------------------------------------------

def test_ledger_log_create():
    """@verifies SRS-DOC-013 -- Ledger logs CREATE event."""
    ledger = DocumentLedger()
    event = ledger.log_create("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan", "SRS")
    assert event.action == "CREATE"
    assert event.doc_id == "DOC-08-SRS-PIPELINE-v1.0"


def test_ledger_chain_valid():
    """@verifies SRS-DOC-014 -- Ledger hash chain is valid."""
    ledger = DocumentLedger()
    ledger.log_create("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan", "SRS")
    ledger.log_approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")
    assert ledger.verify_chain() is True
    assert ledger.is_tampered() is False


def test_ledger_tamper_detection():
    """@verifies SRS-DOC-015 -- Ledger detects tampering."""
    ledger = DocumentLedger()
    ledger.log_create("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan", "SRS")
    ledger.log_approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")
    ledger._events[0].action = "TAMPERED"
    assert ledger.is_tampered() is True


def test_ledger_invalid_action():
    """@verifies SRS-DOC-016 -- Ledger rejects invalid action."""
    ledger = DocumentLedger()
    try:
        ledger.log("DOC-08-SRS-PIPELINE-v1.0", "INVALID_ACTION", "Andy Phan")
        assert False, "Should have raised"
    except ValueError:
        assert True


def test_ledger_get_history():
    """@verifies SRS-DOC-017 -- Ledger returns correct document history."""
    ledger = DocumentLedger()
    ledger.log_create("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan", "SRS")
    ledger.log_approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")
    ledger.log_create("DOC-06-RISK-AI-v1.0", "Andy Phan", "Risk")
    history = ledger.get_history("DOC-08-SRS-PIPELINE-v1.0")
    assert len(history) == 2
    assert all(e.doc_id == "DOC-08-SRS-PIPELINE-v1.0" for e in history)


def test_ledger_audit_summary():
    """@verifies SRS-DOC-018 -- Ledger audit summary is correct."""
    ledger = DocumentLedger()
    ledger.log_create("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan", "SRS")
    ledger.log_approve("DOC-08-SRS-PIPELINE-v1.0", "Andy Phan")
    summary = ledger.audit_summary()
    assert summary["total_events"] == 2
    assert summary["chain_valid"] is True


# ----------------------------------------------------------------
# ChangeControl Tests
# ----------------------------------------------------------------

def test_change_control_request():
    """@verifies SRS-DOC-019 -- Change request created correctly."""
    cc = ChangeControl()
    chg = cc.request_change(
        doc_id="DOC-08-SRS-PIPELINE-v1.0",
        change_type=ChangeType.MINOR_UPDATE,
        from_version="v1.0",
        to_version="v1.1",
        reason="Added L10 requirement",
        description="Added SRS-L10-003",
        requested_by="Andy Phan",
        related_risk_id="R-A04",
        iso_clause="Clause 9.1",
    )
    assert chg.change_id == "CHG-0001"
    assert chg.status == ChangeStatus.REQUESTED


def test_change_control_approve():
    """@verifies SRS-DOC-020 -- Change request approved."""
    cc = ChangeControl()
    chg = cc.request_change(
        "DOC-08-SRS-PIPELINE-v1.0", ChangeType.MINOR_UPDATE,
        "v1.0", "v1.1", "reason", "desc", "Andy Phan"
    )
    cc.approve(chg.change_id, "Andy Phan")
    assert chg.status == ChangeStatus.APPROVED
    assert chg.approved_by == "Andy Phan"


def test_change_control_reject():
    """@verifies SRS-DOC-021 -- Change request rejected."""
    cc = ChangeControl()
    chg = cc.request_change(
        "DOC-08-SRS-PIPELINE-v1.0", ChangeType.MAJOR_UPDATE,
        "v1.0", "v2.0", "reason", "desc", "Andy Phan"
    )
    cc.reject(chg.change_id, "Andy Phan", "Scope too large")
    assert chg.status == ChangeStatus.REJECTED
    assert chg.rejection_reason == "Scope too large"


def test_change_control_apply():
    """@verifies SRS-DOC-022 -- Applied change records new doc_id."""
    cc = ChangeControl()
    chg = cc.request_change(
        "DOC-08-SRS-PIPELINE-v1.0", ChangeType.MINOR_UPDATE,
        "v1.0", "v1.1", "reason", "desc", "Andy Phan"
    )
    cc.approve(chg.change_id, "Andy Phan")
    cc.mark_applied(chg.change_id, "DOC-08-SRS-PIPELINE-v1.1")
    assert chg.status == ChangeStatus.APPLIED
    assert chg.new_doc_id == "DOC-08-SRS-PIPELINE-v1.1"


def test_change_control_emergency():
    """@verifies SRS-DOC-023 -- Emergency change bypasses review."""
    cc = ChangeControl()
    chg = cc.emergency_change(
        "DOC-08-SRS-PIPELINE-v1.0", "v1.0", "v1.1",
        "Critical security fix",
        requested_by="Andy Phan", approved_by="Andy Phan"
    )
    assert chg.status == ChangeStatus.APPROVED
    assert chg.change_type == ChangeType.EMERGENCY_FIX


def test_change_control_compliance():
    """@verifies SRS-DOC-024 -- Compliance report detects pending changes."""
    cc = ChangeControl()
    cc.request_change(
        "DOC-08-SRS-PIPELINE-v1.0", ChangeType.MINOR_UPDATE,
        "v1.0", "v1.1", "reason", "desc", "Andy Phan"
    )
    report = cc.compliance_report()
    assert report["pending_review"] == 1
    assert not report["compliant"]
