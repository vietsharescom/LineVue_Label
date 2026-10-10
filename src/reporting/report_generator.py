# report_generator.py
# Centralized Report Generator
# ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
# Standard: All reports in one place, automatic naming, proper storage
# Version: v1.0
#
# REPORT NAMING:
#   Operational: OPR-{YYYYMMDD}-{NNN}.md
#   Compliance:  CPL-{YYYYMMDD}-{NNN}.md
#   Session:     SES-{YYYYMMDD}-{NNN}.md
#   All stored in: docs/records/

import os
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .operational_report import OperationalReport
from .compliance_report import ComplianceReport, ClauseStatus
from .session_report import SessionReport


class ReportGenerator:
    """
    Centralized report generator.

    Generates all report types with correct naming and storage.
    Single entry point for all reporting needs.

    REPORT TYPES:
    1. Operational (OPR): per pipeline run -- evidence of control
    2. Compliance (CPL): per period -- ISO clause status
    3. Session (SES): per AI session -- continuity for next AI

    ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
    """

    RECORDS_DIR_NAME = "docs/records"

    def __init__(self, project_root: str = None):
        if project_root is None:
            # Default: find project root (2 levels up from src/reporting/)
            project_root = os.path.join(
                os.path.dirname(__file__), "..", ".."
            )
        self.project_root = os.path.abspath(project_root)
        self.records_dir = os.path.join(self.project_root, "docs", "records")
        self._report_counter: Dict[str, int] = {}

    def _new_report_id(self, prefix: str) -> str:
        """Generate unique report ID: PREFIX-YYYYMMDD-NNN."""
        today = datetime.now(timezone.utc).strftime("%Y%m%d")
        key = f"{prefix}-{today}"
        self._report_counter[key] = self._report_counter.get(key, 0) + 1
        return f"{key}-{self._report_counter[key]:03d}"

    def _save_report(self, report_id: str, content: str) -> str:
        """Save report to docs/records/ and return path."""
        os.makedirs(self.records_dir, exist_ok=True)
        path = os.path.join(self.records_dir, f"{report_id}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    # ----------------------------------------------------------------
    # 1. Operational Report -- per pipeline run
    # ----------------------------------------------------------------
    def generate_operational_report(
        self, orchestrator_result: Dict
    ) -> OperationalReport:
        """
        Generate operational report from Orchestrator.run() result.
        Saves to docs/records/OPR-YYYYMMDD-NNN.md
        """
        report_id = self._new_report_id("OPR")
        report = OperationalReport.from_orchestrator_result(
            orchestrator_result, report_id
        )
        path = self._save_report(report_id, report.to_markdown())
        report.details = {"saved_to": path} if hasattr(report, 'details') else {}
        return report

    # ----------------------------------------------------------------
    # 2. Compliance Report -- per period
    # ----------------------------------------------------------------
    def generate_compliance_report(
        self,
        period_from: Optional[str] = None,
        period_to: Optional[str] = None,
    ) -> ComplianceReport:
        """
        Generate ISO compliance evidence report.
        Saves to docs/records/CPL-YYYYMMDD-NNN.md
        """
        now = datetime.now(timezone.utc).isoformat()
        report_id = self._new_report_id("CPL")
        report = ComplianceReport.generate_framework_status(
            report_id=report_id,
            period_from=period_from or now,
            period_to=period_to or now,
        )
        self._save_report(report_id, report.to_markdown())
        return report

    # ----------------------------------------------------------------
    # 3. Session Report -- per AI session
    # ----------------------------------------------------------------
    def generate_session_report(
        self,
        completed: List[str] = None,
        files_created: List[str] = None,
        files_modified: List[str] = None,
        next_tasks: List[str] = None,
        start_here: str = "",
        known_gaps: List[Dict] = None,
        decisions_made: List[Dict] = None,
        warnings: List[str] = None,
        current_phase: str = "",
        open_items: List[str] = None,
    ) -> SessionReport:
        """
        Generate AI session continuity report.
        Saves to:
        - docs/records/LATEST_SESSION.md (AI reads at next session start)
        - docs/records/SES-YYYYMMDD-NNN.md (archive)
        """
        now = datetime.now(timezone.utc)
        session_id = self._new_report_id("SES")

        # Get git info
        last_commit = self._get_git_info()

        # Get test results
        test_info = self._get_test_info()

        # Get src modules
        src_modules = self._list_src_modules()
        test_suites = self._list_test_suites()

        report = SessionReport(
            session_id=session_id,
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M UTC"),
            last_commit_hash=last_commit.get("hash", ""),
            last_commit_message=last_commit.get("message", ""),
            test_total=test_info.get("total", 0),
            test_passed=test_info.get("passed", 0),
            test_failed=test_info.get("failed", 0),
            completed=completed or [],
            files_created=files_created or [],
            files_modified=files_modified or [],
            next_tasks=next_tasks or [],
            start_here=start_here,
            known_gaps=known_gaps or [],
            decisions_made=decisions_made or [],
            warnings=warnings or [],
            current_phase=current_phase,
            open_items=open_items or [],
            src_modules=src_modules,
            test_suites=test_suites,
        )

        report.save(self.records_dir)
        return report

    # ----------------------------------------------------------------
    # Helper methods
    # ----------------------------------------------------------------
    def _get_git_info(self) -> Dict:
        """Get last git commit info."""
        try:
            import subprocess
            result = subprocess.run(
                ["git", "log", "--oneline", "-1"],
                capture_output=True, text=True,
                cwd=self.project_root
            )
            if result.returncode == 0 and result.stdout.strip():
                parts = result.stdout.strip().split(" ", 1)
                return {
                    "hash": parts[0] if parts else "",
                    "message": parts[1] if len(parts) > 1 else "",
                }
        except Exception:
            pass
        return {"hash": "", "message": ""}

    def _get_test_info(self) -> Dict:
        """Run pytest and get results."""
        try:
            import subprocess
            result = subprocess.run(
                ["python", "-m", "pytest", "tests\\", "--tb=no", "-q"],
                capture_output=True, text=True,
                cwd=self.project_root
            )
            output = result.stdout + result.stderr
            # Parse "X passed" from output
            import re
            passed = re.search(r"(\d+) passed", output)
            failed = re.search(r"(\d+) failed", output)
            p = int(passed.group(1)) if passed else 0
            f = int(failed.group(1)) if failed else 0
            return {"total": p + f, "passed": p, "failed": f}
        except Exception:
            return {"total": 0, "passed": 0, "failed": 0}

    def _list_src_modules(self) -> List[str]:
        """List src/ modules."""
        modules = []
        src_dir = os.path.join(self.project_root, "src")
        if os.path.exists(src_dir):
            for root, dirs, files in os.walk(src_dir):
                dirs[:] = [d for d in dirs if not d.startswith("__")]
                rel = os.path.relpath(root, self.project_root)
                py_files = [f for f in files if f.endswith(".py") and f != "__init__.py"]
                if py_files:
                    modules.append(f"{rel}/ ({len(py_files)} files)")
        return modules

    def _list_test_suites(self) -> List[str]:
        """List test suites."""
        suites = []
        tests_dir = os.path.join(self.project_root, "tests")
        if os.path.exists(tests_dir):
            for item in sorted(os.listdir(tests_dir)):
                item_path = os.path.join(tests_dir, item)
                if os.path.isdir(item_path) and not item.startswith("__"):
                    test_files = [
                        f for f in os.listdir(item_path)
                        if f.startswith("test_") and f.endswith(".py")
                    ]
                    if test_files:
                        suites.append(f"tests/{item}/ ({len(test_files)} suites)")
        return suites
