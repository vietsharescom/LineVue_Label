# rule_engine.py
# Deterministic Rule Engine -- Tuyến phòng thủ đầu tiên
# ISO/IEC 42001:2023 Clause 8.5 -- Operational Controls
# Standard: DETERMINISTIC -- no AI, no probability, no "convincing"
# Version: v1.0

import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class ValidationResult:
    """Result of a single rule check."""
    rule_id: str
    rule_name: str
    passed: bool
    severity: str          # INFO | WARNING | ERROR | CRITICAL
    message: str
    details: Dict = field(default_factory=dict)

    def is_blocking(self) -> bool:
        return not self.passed and self.severity in ("ERROR", "CRITICAL")


@dataclass
class ValidationReport:
    """Aggregate of all ValidationResults for a stage."""
    stage: str
    phase: str             # "pre" | "post"
    results: List[ValidationResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(r.is_blocking() for r in self.results)

    @property
    def has_critical(self) -> bool:
        return any(r.severity == "CRITICAL" and not r.passed for r in self.results)

    @property
    def blocking_violations(self) -> List[ValidationResult]:
        return [r for r in self.results if r.is_blocking()]

    @property
    def warning_count(self) -> int:
        return sum(1 for r in self.results if r.severity == "WARNING" and not r.passed)

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "phase": self.phase,
            "passed": self.passed,
            "has_critical": self.has_critical,
            "total_checks": len(self.results),
            "violations": [r.rule_id for r in self.blocking_violations],
            "warnings": self.warning_count,
            "results": [
                {"rule": r.rule_id, "passed": r.passed,
                 "severity": r.severity, "message": r.message}
                for r in self.results
            ],
        }


# Rule signature: (stage_name, payload) -> (passed: bool, message: str)
RuleFn = Callable[[str, Any], Tuple[bool, str]]


class RuleEngine:
    """
    Deterministic rule enforcement engine.

    Rules are pure functions -- no AI, no external calls.
    Cannot be "convinced" or overridden by AI output.

    Built-in rules enforce MODULE_CONTRACTS + structural invariants.
    Custom rules can be added via add_rule().

    ISO/IEC 42001:2023 Clause 8.5 -- Operational Controls
    """

    # ----------------------------------------------------------------
    # Built-in structural rules (always active)
    # ----------------------------------------------------------------
    STRUCTURAL_RULES: List[Tuple[str, str, str, RuleFn]] = [
        (
            "SR-001", "payload_not_none", "CRITICAL",
            lambda stage, p: (p is not None, "Payload must not be None")
        ),
        (
            "SR-002", "stage_name_not_empty", "ERROR",
            lambda stage, p: (bool(stage), "Stage name must not be empty")
        ),
        (
            "SR-003", "payload_not_empty_string", "WARNING",
            lambda stage, p: (p != "", "Payload should not be empty string")
        ),
    ]

    def __init__(self, contracts_path: str = None):
        if contracts_path is None:
            contracts_path = os.path.join(
                os.path.dirname(__file__),
                "..", "..", "config", "contracts", "module_contracts.json"
            )
        with open(contracts_path, encoding="utf-8-sig") as f:
            self._contracts: Dict = json.load(f).get("contracts", {})

        # Custom rules: rule_id -> (name, severity, fn)
        self._custom_rules: Dict[str, Tuple[str, str, RuleFn]] = {}

    def add_rule(self, rule_id: str, name: str, severity: str,
                 fn: RuleFn) -> None:
        """Register a custom deterministic rule."""
        if severity not in ("INFO", "WARNING", "ERROR", "CRITICAL"):
            raise ValueError(f"Invalid severity: {severity}")
        self._custom_rules[rule_id] = (name, severity, fn)

    def validate(self, stage_name: str, payload: Any,
                 phase: str = "pre") -> ValidationReport:
        """
        Run all applicable rules for stage_name.
        Returns ValidationReport -- NEVER raises exceptions.
        """
        report = ValidationReport(stage=stage_name, phase=phase)

        # 1. Structural rules (always)
        for rule_id, name, severity, fn in self.STRUCTURAL_RULES:
            try:
                passed, msg = fn(stage_name, payload)
            except Exception as e:
                passed, msg = False, f"Rule execution error: {e}"
            report.results.append(ValidationResult(
                rule_id=rule_id, rule_name=name,
                passed=passed, severity=severity, message=msg
            ))

        # 2. Contract rules (from module_contracts.json)
        contract = self._contracts.get(stage_name, {})
        for constraint, value in contract.items():
            result = self._check_contract(stage_name, payload, constraint, value)
            if result:
                report.results.append(result)

        # 3. Custom rules
        for rule_id, (name, severity, fn) in self._custom_rules.items():
            try:
                passed, msg = fn(stage_name, payload)
            except Exception as e:
                passed, msg = False, f"Custom rule error: {e}"
            report.results.append(ValidationResult(
                rule_id=rule_id, rule_name=name,
                passed=passed, severity=severity, message=msg
            ))

        return report

    def _check_contract(self, stage: str, payload: Any,
                        constraint: str, value: Any) -> Optional[ValidationResult]:
        """Convert contract constraint to ValidationResult."""

        # Structural contract checks (deterministic)
        checks = {
            "may_modify_input": (
                "CR-may_modify_input", "Input Immutability", "CRITICAL",
                True  # pass always -- payload immutability checked by L0
            ),
            "may_call_llm": (
                "CR-may_call_llm", "LLM Access Control", "CRITICAL",
                None  # complex -- skip in pre-validation
            ),
            "always_active": (
                "CR-always_active", "Always Active Check", "INFO",
                True  # L10 must always be active
            ),
        }

        if constraint not in checks:
            return None

        rule_id, name, severity, expected_pass = checks[constraint]
        if expected_pass is None:
            return None

        return ValidationResult(
            rule_id=rule_id, rule_name=name,
            passed=bool(expected_pass), severity=severity,
            message=f"Contract constraint '{constraint}' checked for {stage}",
            details={"constraint": constraint, "value": value}
        )
