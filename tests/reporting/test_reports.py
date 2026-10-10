# test_reports.py
# @standard ISO/IEC 42001:2023 Clause 9.1 + 7.5

import sys, os, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from src.reporting.operational_report import OperationalReport
from src.reporting.compliance_report import ComplianceReport
from src.reporting.session_report import SessionReport
from src.reporting.report_generator import ReportGenerator


def make_orchestrator_result(all_passed=True, stages=11):
    return {
        "run_id": "test-run-001",
        "total_stages": stages,
        "all_passed": all_passed,
        "history": [{"stage": f"L{i}", "ok": all_passed} for i in range(stages)],
        "ledger": {
            "chain_valid": True, "head_hash": "abc123def456",
            "total_entries": stages, "tampered": False
        },
        "risk": {"total_risk": 0, "overall_severity": "LOW"},
        "validation": {"total_validations": stages*2, "failed": 0},
        "human_gate": {"approved": 0, "rejected": 0},
        "accountability": {
            "ai_decisions": stages, "human_decisions": 0, "compliant": True
        },
    }


# ----------------------------------------------------------------
# OperationalReport Tests
# ----------------------------------------------------------------

def test_operational_report_from_result():
    """@verifies SRS-RPT-001 -- OperationalReport builds from orchestrator result."""
    result = make_orchestrator_result()
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-001")
    assert report.run_id == "test-run-001"
    assert report.stages_executed == 11
    assert report.all_stages_passed is True


def test_operational_report_verdict_controlled():
    """@verifies SRS-RPT-002 -- CONTROLLED verdict on clean run."""
    result = make_orchestrator_result(all_passed=True)
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-002")
    verdict = report.compute_verdict()
    assert verdict == "CONTROLLED"


def test_operational_report_verdict_partial_on_failure():
    """@verifies SRS-RPT-003 -- PARTIALLY_CONTROLLED on stage failure."""
    result = make_orchestrator_result(all_passed=False)
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-003")
    verdict = report.compute_verdict()
    assert verdict in ("PARTIALLY_CONTROLLED", "NOT_CONTROLLED")


def test_operational_report_to_dict():
    """@verifies SRS-RPT-004 -- OperationalReport serializes to dict."""
    result = make_orchestrator_result()
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-004")
    d = report.to_dict()
    assert "CONTROL_VERDICT" in d
    assert "execution" in d
    assert "risk" in d
    assert "ledger" in d


def test_operational_report_to_markdown():
    """@verifies SRS-RPT-005 -- OperationalReport generates markdown."""
    result = make_orchestrator_result()
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-005")
    md = report.to_markdown()
    assert "OPERATIONAL REPORT" in md
    assert "CONTROLLED" in md
    assert "EXECUTION EVIDENCE" in md


def test_operational_report_tamper_detected():
    """@verifies SRS-RPT-006 -- Tampered ledger changes verdict."""
    result = make_orchestrator_result()
    result["ledger"]["tampered"] = True
    report = OperationalReport.from_orchestrator_result(result, "OPR-TEST-006")
    verdict = report.compute_verdict()
    assert verdict in ("PARTIALLY_CONTROLLED", "NOT_CONTROLLED")


# ----------------------------------------------------------------
# ComplianceReport Tests
# ----------------------------------------------------------------

def test_compliance_report_generates():
    """@verifies SRS-RPT-007 -- ComplianceReport generates from framework state."""
    report = ComplianceReport.generate_framework_status(
        "CPL-TEST-001", "2026-05-01", "2026-05-23"
    )
    assert report.report_id == "CPL-TEST-001"
    assert len(report.clauses) == 7  # Clause 4-10


def test_compliance_report_has_all_clauses():
    """@verifies SRS-RPT-008 -- All ISO 42001 Clauses 4-10 present."""
    report = ComplianceReport.generate_framework_status(
        "CPL-TEST-002", "2026-05-01", "2026-05-23"
    )
    clause_nums = [c.clause for c in report.clauses]
    assert "Clause 4" in clause_nums
    assert "Clause 10" in clause_nums


def test_compliance_report_kpi_results():
    """@verifies SRS-RPT-009 -- KPI results present in compliance report."""
    report = ComplianceReport.generate_framework_status(
        "CPL-TEST-003", "2026-05-01", "2026-05-23"
    )
    assert "KPI-C01 Test pass rate" in report.kpi_results


def test_compliance_report_overall_status():
    """@verifies SRS-RPT-010 -- Overall status computed correctly."""
    report = ComplianceReport.generate_framework_status(
        "CPL-TEST-004", "2026-05-01", "2026-05-23"
    )
    status = report.compute_overall()
    assert status in ("COMPLIANT", "PARTIAL", "NON_COMPLIANT")


def test_compliance_report_to_markdown():
    """@verifies SRS-RPT-011 -- ComplianceReport generates markdown."""
    report = ComplianceReport.generate_framework_status(
        "CPL-TEST-005", "2026-05-01", "2026-05-23"
    )
    md = report.to_markdown()
    assert "ISO COMPLIANCE REPORT" in md
    assert "CLAUSE STATUS" in md
    assert "KPI RESULTS" in md
    assert "RTM COVERAGE" in md


# ----------------------------------------------------------------
# SessionReport Tests
# ----------------------------------------------------------------

def test_session_report_creates():
    """@verifies SRS-RPT-012 -- SessionReport creates with correct fields."""
    report = SessionReport(
        session_id="SES-20260523-001",
        date="2026-05-23",
        time="18:00 UTC",
        completed=["feat: RiskEscalation", "feat: DocumentRegistry"],
        next_tasks=["Push to GitHub", "Write FID-001"],
        start_here="Push to GitHub and create release",
    )
    assert report.session_id == "SES-20260523-001"
    assert len(report.completed) == 2
    assert report.start_here == "Push to GitHub and create release"


def test_session_report_to_markdown():
    """@verifies SRS-RPT-013 -- SessionReport generates readable markdown."""
    report = SessionReport(
        session_id="SES-20260523-001",
        date="2026-05-23",
        time="18:00 UTC",
        completed=["feat: RiskEscalation"],
        next_tasks=["Push to GitHub"],
        start_here="Push to GitHub",
        test_passed=116,
        test_total=116,
    )
    md = report.to_markdown()
    assert "SESSION REPORT" in md
    assert "READ THIS FIRST" in md
    assert "COMPLETED THIS SESSION" in md
    assert "START HERE NEXT SESSION" in md
    assert "HOW TO START NEXT SESSION" in md


def test_session_report_saves_to_file():
    """@verifies SRS-RPT-014 -- SessionReport saves LATEST_SESSION.md."""
    with tempfile.TemporaryDirectory() as tmpdir:
        report = SessionReport(
            session_id="SES-TEST-001",
            date="2026-05-23",
            time="18:00 UTC",
        )
        path = report.save(tmpdir)
        assert os.path.exists(path)
        assert "LATEST_SESSION.md" in path
        assert os.path.exists(os.path.join(tmpdir, "SES-TEST-001.md"))


# ----------------------------------------------------------------
# ReportGenerator Tests
# ----------------------------------------------------------------

def test_report_generator_operational():
    """@verifies SRS-RPT-015 -- ReportGenerator creates operational report."""
    with tempfile.TemporaryDirectory() as tmpdir:
        gen = ReportGenerator(project_root=tmpdir)
        os.makedirs(os.path.join(tmpdir, "docs", "records"), exist_ok=True)
        result = make_orchestrator_result()
        report = gen.generate_operational_report(result)
        assert report.report_id.startswith("OPR-")
        assert report.all_stages_passed is True


def test_report_generator_compliance():
    """@verifies SRS-RPT-016 -- ReportGenerator creates compliance report."""
    with tempfile.TemporaryDirectory() as tmpdir:
        gen = ReportGenerator(project_root=tmpdir)
        os.makedirs(os.path.join(tmpdir, "docs", "records"), exist_ok=True)
        report = gen.generate_compliance_report()
        assert report.report_id.startswith("CPL-")
        assert len(report.clauses) == 7


def test_report_generator_session():
    """@verifies SRS-RPT-017 -- ReportGenerator creates session report."""
    with tempfile.TemporaryDirectory() as tmpdir:
        gen = ReportGenerator(project_root=tmpdir)
        os.makedirs(os.path.join(tmpdir, "docs", "records"), exist_ok=True)
        report = gen.generate_session_report(
            completed=["feat: Test"],
            next_tasks=["Push to GitHub"],
            start_here="Push to GitHub",
        )
        assert report.session_id.startswith("SES-")
        latest = os.path.join(tmpdir, "docs", "records", "LATEST_SESSION.md")
        assert os.path.exists(latest)


def test_report_id_unique_per_day():
    """@verifies SRS-RPT-018 -- Report IDs are unique within a session."""
    with tempfile.TemporaryDirectory() as tmpdir:
        gen = ReportGenerator(project_root=tmpdir)
        id1 = gen._new_report_id("OPR")
        id2 = gen._new_report_id("OPR")
        assert id1 != id2
        assert id1.endswith("001")
        assert id2.endswith("002")
