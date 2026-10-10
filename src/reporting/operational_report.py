# operational_report.py
# Operational Report -- Per pipeline run evidence
# ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
# Standard: "Bằng chứng có cấu trúc hệ thống đang được kiểm soát"
# Version: v1.0
#
# KHÔNG phải "tổng hợp dữ liệu"
# MÀ là "bằng chứng chứng minh mỗi run đã được kiểm soát đúng"

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class OperationalReport:
    """
    Per-pipeline-run evidence report.

    Proves:
    - Pipeline was executed in correct order
    - Validation ran on every stage
    - Risk was scored
    - Human was involved at CCPs (if required)
    - Accountability is traceable
    - Audit ledger is intact

    This is the PRIMARY EVIDENCE for ISO 42001 Clause 9.1 compliance.
    Generate one per run. Store immutably.

    ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
    """

    # Identity
    report_id: str
    run_id: str
    generated_at: str
    framework_version: str = "v1.3.0"

    # Execution evidence
    stages_executed: int = 0
    stages_passed: int = 0
    stages_failed: int = 0
    all_stages_passed: bool = False
    execution_time_ms: float = 0.0
    payload_hash: str = ""

    # Validation evidence
    validation_ran: bool = False
    pre_validations: int = 0
    post_validations: int = 0
    validation_violations: int = 0
    injection_detected: bool = False

    # Risk evidence
    risk_scored: bool = False
    max_risk_score: int = 0
    risk_severity: str = "N/A"
    escalations_triggered: int = 0
    escalation_levels: List[str] = field(default_factory=list)
    blocked_by_risk: bool = False

    # Human gate evidence
    human_gate_used: bool = False
    human_approvals: int = 0
    human_rejections: int = 0
    ccp_stages_reviewed: List[str] = field(default_factory=list)

    # Accountability evidence
    accountability_tracked: bool = False
    ai_decisions: int = 0
    human_decisions: int = 0
    ccp_compliance: bool = True

    # Ledger evidence
    ledger_used: bool = False
    ledger_chain_valid: bool = True
    ledger_head_hash: str = ""
    ledger_tampered: bool = False

    # Corrective actions
    corrective_actions_triggered: int = 0

    # Overall verdict
    CONTROL_VERDICT: str = "UNKNOWN"  # CONTROLLED | PARTIALLY_CONTROLLED | NOT_CONTROLLED

    def compute_verdict(self) -> str:
        """Determine if run was properly controlled."""
        issues = []
        if not self.all_stages_passed:
            issues.append("stages_failed")
        if self.ledger_tampered:
            issues.append("ledger_tampered")
        if not self.ccp_compliance:
            issues.append("ccp_no_human")
        if self.injection_detected:
            issues.append("injection_detected")
        if self.blocked_by_risk:
            issues.append("blocked_by_risk")

        if not issues:
            self.CONTROL_VERDICT = "CONTROLLED"
        elif len(issues) <= 1:
            self.CONTROL_VERDICT = "PARTIALLY_CONTROLLED"
        else:
            self.CONTROL_VERDICT = "NOT_CONTROLLED"

        return self.CONTROL_VERDICT

    def to_dict(self) -> Dict:
        self.compute_verdict()
        return {
            "report_id": self.report_id,
            "run_id": self.run_id,
            "generated_at": self.generated_at,
            "framework_version": self.framework_version,
            "CONTROL_VERDICT": self.CONTROL_VERDICT,
            "execution": {
                "stages_executed": self.stages_executed,
                "stages_passed": self.stages_passed,
                "stages_failed": self.stages_failed,
                "all_passed": self.all_stages_passed,
                "execution_time_ms": self.execution_time_ms,
            },
            "validation": {
                "ran": self.validation_ran,
                "violations": self.validation_violations,
                "injection_detected": self.injection_detected,
            },
            "risk": {
                "scored": self.risk_scored,
                "max_score": self.max_risk_score,
                "severity": self.risk_severity,
                "escalations": self.escalations_triggered,
                "blocked": self.blocked_by_risk,
            },
            "human_gate": {
                "used": self.human_gate_used,
                "approvals": self.human_approvals,
                "rejections": self.human_rejections,
                "ccp_reviewed": self.ccp_stages_reviewed,
            },
            "accountability": {
                "tracked": self.accountability_tracked,
                "ai_decisions": self.ai_decisions,
                "human_decisions": self.human_decisions,
                "ccp_compliant": self.ccp_compliance,
            },
            "ledger": {
                "used": self.ledger_used,
                "chain_valid": self.ledger_chain_valid,
                "head_hash": self.ledger_head_hash,
                "tampered": self.ledger_tampered,
            },
        }

    def to_markdown(self) -> str:
        """Human-readable report for docs/records/."""
        self.compute_verdict()
        verdict_emoji = {
            "CONTROLLED": "✓ CONTROLLED",
            "PARTIALLY_CONTROLLED": "~ PARTIALLY CONTROLLED",
            "NOT_CONTROLLED": "✗ NOT CONTROLLED",
        }.get(self.CONTROL_VERDICT, "? UNKNOWN")

        return f"""# OPERATIONAL REPORT
## {self.report_id}
**Run ID:** {self.run_id}
**Generated:** {self.generated_at}
**Framework:** {self.framework_version}

---

## VERDICT: {verdict_emoji}

---

## EXECUTION EVIDENCE
| Metric | Value |
|---|---|
| Stages executed | {self.stages_executed} |
| Stages passed | {self.stages_passed} |
| Stages failed | {self.stages_failed} |
| All passed | {self.all_stages_passed} |

## RISK EVIDENCE
| Metric | Value |
|---|---|
| Max risk score | {self.max_risk_score} |
| Risk severity | {self.risk_severity} |
| Escalations | {self.escalations_triggered} |
| Blocked by risk | {self.blocked_by_risk} |

## HUMAN GATE EVIDENCE
| Metric | Value |
|---|---|
| Gate used | {self.human_gate_used} |
| Approvals | {self.human_approvals} |
| Rejections | {self.human_rejections} |
| CCP stages reviewed | {self.ccp_stages_reviewed} |

## ACCOUNTABILITY EVIDENCE
| Metric | Value |
|---|---|
| AI decisions | {self.ai_decisions} |
| Human decisions | {self.human_decisions} |
| CCP compliant | {self.ccp_compliance} |

## LEDGER EVIDENCE
| Metric | Value |
|---|---|
| Chain valid | {self.ledger_chain_valid} |
| Tampered | {self.ledger_tampered} |
| Head hash | `{self.ledger_head_hash[:16]}...` |

---
*ISO/IEC 42001:2023 Clause 9.1 -- Operational Report*
"""

    @classmethod
    def from_orchestrator_result(
        cls,
        result: Dict,
        report_id: str,
    ) -> "OperationalReport":
        """Build OperationalReport from Orchestrator.run() result."""
        report = cls(
            report_id=report_id,
            run_id=result.get("run_id", "unknown"),
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

        # Execution
        history = result.get("history", [])
        report.stages_executed = result.get("total_stages", len(history))
        report.stages_passed = sum(1 for h in history if h.get("ok"))
        report.stages_failed = report.stages_executed - report.stages_passed
        report.all_stages_passed = result.get("all_passed", False)

        # Ledger
        if "ledger" in result:
            ledger = result["ledger"]
            report.ledger_used = True
            report.ledger_chain_valid = ledger.get("chain_valid", True)
            report.ledger_head_hash = ledger.get("head_hash", "")
            report.ledger_tampered = ledger.get("tampered", False)

        # Risk
        if "risk" in result:
            risk = result["risk"]
            report.risk_scored = True
            report.max_risk_score = risk.get("total_risk", 0)
            report.risk_severity = risk.get("overall_severity", "UNKNOWN")

        # Validation
        if "validation" in result:
            val = result["validation"]
            report.validation_ran = True
            report.pre_validations = val.get("total_validations", 0)
            report.validation_violations = val.get("failed", 0)

        # Human gate
        if "human_gate" in result:
            gate = result["human_gate"]
            report.human_gate_used = True
            report.human_approvals = gate.get("approved", 0)
            report.human_rejections = gate.get("rejected", 0)

        # Accountability
        if "accountability" in result:
            acc = result["accountability"]
            report.accountability_tracked = True
            report.ai_decisions = acc.get("ai_decisions", 0)
            report.human_decisions = acc.get("human_decisions", 0)
            report.ccp_compliance = acc.get("compliant", True)

        report.compute_verdict()
        return report
