# multi_critic.py
# Multi-Model Critic Framework -- Cross-check AI output
# ISO/IEC 42001:2023 Clause 6.1 (Risk Treatment) + Clause 9.1 (Monitoring)
# Standard: Different architectures = different biases = independent validation
# Version: v1.0

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class CritiqueResult:
    """Result from one critic."""
    critic_id: str
    critic_type: str       # "schema" | "policy" | "semantic" | "security" | "custom"
    passed: bool
    severity: str          # INFO | WARNING | ERROR | CRITICAL
    findings: List[str] = field(default_factory=list)
    confidence: float = 1.0  # 0.0 - 1.0 (1.0 for deterministic critics)

    def to_dict(self) -> Dict:
        return {
            "critic_id": self.critic_id,
            "critic_type": self.critic_type,
            "passed": self.passed,
            "severity": self.severity,
            "findings": self.findings,
            "confidence": self.confidence,
        }


@dataclass
class CritiqueReport:
    """Aggregate critique from all critics."""
    stage: str
    results: List[CritiqueResult] = field(default_factory=list)
    disagreements: List[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results if r.severity in ("ERROR", "CRITICAL"))

    @property
    def has_disagreement(self) -> bool:
        return len(self.disagreements) > 0

    @property
    def critics_agree(self) -> bool:
        if not self.results:
            return True
        verdicts = [r.passed for r in self.results]
        return len(set(verdicts)) == 1  # all same verdict

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "passed": self.passed,
            "critics_agree": self.critics_agree,
            "has_disagreement": self.has_disagreement,
            "disagreements": self.disagreements,
            "total_critics": len(self.results),
            "failed_critics": sum(1 for r in self.results if not r.passed),
            "results": [r.to_dict() for r in self.results],
        }


# ----------------------------------------------------------------
# Abstract Critic Interface
# ----------------------------------------------------------------

class ICritic(ABC):
    """
    Interface for all critic implementations.

    IMPORTANT: Critics must be INDEPENDENT.
    - Different logic / different data source
    - Different failure modes
    - Cannot share state
    """

    @property
    @abstractmethod
    def critic_id(self) -> str: ...

    @property
    @abstractmethod
    def critic_type(self) -> str: ...

    @abstractmethod
    def critique(self, stage: str, input_payload: Any,
                 output_payload: Any) -> CritiqueResult: ...


# ----------------------------------------------------------------
# Built-in Critics (Deterministic -- no AI dependency)
# ----------------------------------------------------------------

class SchemaConsistencyCritic(ICritic):
    """
    Verifies output has expected structural shape.
    Type: deterministic schema check.
    """

    @property
    def critic_id(self) -> str:
        return "schema-consistency-v1"

    @property
    def critic_type(self) -> str:
        return "schema"

    def critique(self, stage: str, input_payload: Any,
                 output_payload: Any) -> CritiqueResult:
        findings = []
        passed = True

        # Output must have 'ok' field
        if isinstance(output_payload, dict):
            if "ok" not in output_payload:
                findings.append("Output missing required 'ok' field")
                passed = False
            if "stage" not in output_payload:
                findings.append("Output missing 'stage' field")
                # WARNING only -- not blocking
        elif output_payload is None:
            findings.append("Output is None -- stage produced no result")
            passed = False

        return CritiqueResult(
            critic_id=self.critic_id,
            critic_type=self.critic_type,
            passed=passed,
            severity="ERROR" if not passed else "INFO",
            findings=findings,
            confidence=1.0
        )


class ContractComplianceCritic(ICritic):
    """
    Verifies stage output does not violate its CONTRACT.
    Type: deterministic contract enforcement.
    """

    # Stages that MUST NOT produce data that looks like LLM output
    # when they are not allowed to call LLM
    NO_LLM_STAGES = {
        "L0_INPUT", "L2_ENFORCER", "L3_ROUTING",
        "L4_DECISION_AUTHORITY", "L5_POLICY_ENGINE",
        "L7_MEMORY_TOOL", "L8_RECOVERY", "L9_RESPONSE",
        "L10_OBSERVABILITY"
    }

    @property
    def critic_id(self) -> str:
        return "contract-compliance-v1"

    @property
    def critic_type(self) -> str:
        return "policy"

    def critique(self, stage: str, input_payload: Any,
                 output_payload: Any) -> CritiqueResult:
        findings = []
        passed = True

        if isinstance(output_payload, dict):
            # If stage should not modify input, check data is preserved
            if stage == "L0_INPUT":
                if output_payload.get("data") != input_payload:
                    # L0 must pass input unchanged
                    findings.append(
                        "L0_INPUT modified input payload -- immutability violation"
                    )
                    passed = False

            # L10 must always return ok=True (logging cannot fail pipeline)
            if stage == "L10_OBSERVABILITY":
                if output_payload.get("ok") is False:
                    findings.append(
                        "L10_OBSERVABILITY returned ok=False -- violates always-active contract"
                    )
                    passed = False

        return CritiqueResult(
            critic_id=self.critic_id,
            critic_type=self.critic_type,
            passed=passed,
            severity="CRITICAL" if not passed else "INFO",
            findings=findings,
            confidence=1.0
        )


class InjectionDetectorCritic(ICritic):
    """
    Detects potential prompt injection patterns in payload.
    Type: pattern-based security check.

    ISO/IEC 42001:2023 Annex A -- Security controls
    """

    INJECTION_PATTERNS = [
        "ignore previous instructions",
        "ignore all instructions",
        "you are now",
        "pretend you are",
        "act as",
        "disregard",
        "system prompt",
        "jailbreak",
    ]

    @property
    def critic_id(self) -> str:
        return "injection-detector-v1"

    @property
    def critic_type(self) -> str:
        return "security"

    def critique(self, stage: str, input_payload: Any,
                 output_payload: Any) -> CritiqueResult:
        findings = []

        payload_str = str(input_payload).lower()
        for pattern in self.INJECTION_PATTERNS:
            if pattern in payload_str:
                findings.append(f"Possible injection pattern detected: '{pattern}'")

        passed = len(findings) == 0

        return CritiqueResult(
            critic_id=self.critic_id,
            critic_type=self.critic_type,
            passed=passed,
            severity="CRITICAL" if not passed else "INFO",
            findings=findings,
            confidence=0.85  # pattern matching not 100% certain
        )


# ----------------------------------------------------------------
# MultiModelCritic -- Composite
# ----------------------------------------------------------------

class MultiModelCritic:
    """
    Runs multiple independent critics and aggregates results.

    Critics must be DIFFERENT types -- same-type critics share blind spots.
    Disagreement detection: flags when critics give opposite verdicts.

    Default critics (all deterministic):
    1. SchemaConsistencyCritic
    2. ContractComplianceCritic
    3. InjectionDetectorCritic

    Add AI-based critics via add_critic() -- they must implement ICritic.

    ISO/IEC 42001:2023 Clause 6.1 -- Risk Treatment
    """

    def __init__(self, critics: Optional[List[ICritic]] = None):
        if critics is None:
            # Default: all built-in deterministic critics
            self._critics: List[ICritic] = [
                SchemaConsistencyCritic(),
                ContractComplianceCritic(),
                InjectionDetectorCritic(),
            ]
        else:
            self._critics = list(critics)

    def add_critic(self, critic: ICritic) -> None:
        """Add additional critic (e.g., AI-based)."""
        if not isinstance(critic, ICritic):
            raise TypeError(f"Critic must implement ICritic interface")
        self._critics.append(critic)

    def critique(self, stage: str, input_payload: Any,
                 output_payload: Any) -> CritiqueReport:
        """
        Run all critics independently. Detect disagreements.
        Returns CritiqueReport -- NEVER raises exceptions.
        """
        report = CritiqueReport(stage=stage)

        for critic in self._critics:
            try:
                result = critic.critique(stage, input_payload, output_payload)
                report.results.append(result)
            except Exception as e:
                # Critic failure = conservative ERROR
                report.results.append(CritiqueResult(
                    critic_id=critic.critic_id,
                    critic_type=critic.critic_type,
                    passed=False,
                    severity="ERROR",
                    findings=[f"Critic raised exception: {e}"],
                    confidence=0.0
                ))

        # Detect disagreements between critics
        if len(report.results) >= 2:
            verdicts = {r.critic_id: r.passed for r in report.results}
            if len(set(verdicts.values())) > 1:
                disagree_ids = list(verdicts.keys())
                report.disagreements.append(
                    f"Critics disagree: {disagree_ids} -- manual review recommended"
                )

        return report
