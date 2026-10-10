# validation_layer.py
# Composite Validation Layer -- "Immune System" của AI Governance
# ISO/IEC 42001:2023 Clause 6.1 + 8.5 + 9.1
# Standard: Runs INDEPENDENTLY alongside pipeline
# Version: v1.0

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .rule_engine import RuleEngine, ValidationReport
from .anomaly_detector import AnomalyDetector, AnomalyReport
from .multi_critic import MultiModelCritic, CritiqueReport
from .simulator import SimulationEngine, SimulationResult


@dataclass
class LayerResult:
    """
    Complete validation result from ValidationLayer for one stage.
    Aggregates: Rule + Anomaly + Critic + Simulation results.
    """
    stage: str
    phase: str                              # "pre" | "post"
    can_proceed: bool
    rule_report: Optional[ValidationReport] = None
    anomaly_report: Optional[AnomalyReport] = None
    critique_report: Optional[CritiqueReport] = None
    simulation_result: Optional[SimulationResult] = None
    escalate_to_human: bool = False
    escalation_reasons: List[str] = field(default_factory=list)
    total_time_ms: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "phase": self.phase,
            "can_proceed": self.can_proceed,
            "escalate_to_human": self.escalate_to_human,
            "escalation_reasons": self.escalation_reasons,
            "total_time_ms": round(self.total_time_ms, 2),
            "rule": self.rule_report.to_dict() if self.rule_report else None,
            "anomaly": self.anomaly_report.to_dict() if self.anomaly_report else None,
            "critique": self.critique_report.to_dict() if self.critique_report else None,
            "simulation": self.simulation_result.to_dict() if self.simulation_result else None,
        }


class ValidationLayer:
    """
    Composite Validation Layer.

    Runs 6 independent checks before and after each stage:

    PRE-execution:
    ① Rule Engine     -- deterministic structural rules
    ② Simulator       -- dry-run / mock before committing

    POST-execution:
    ③ Rule Engine     -- output structural check
    ④ Multi-model Critic -- cross-check output from multiple angles
    ⑤ Anomaly Detector   -- statistical drift detection

    ESCALATION:
    ⑥ Escalates to Human when:
       - CRITICAL violation found
       - Critics disagree
       - CRITICAL anomaly detected
       - Simulation failed for CCP stage

    All checks run INDEPENDENTLY -- one failure does not skip others.
    Human is involved ONLY when Validation Layer escalates.

    ISO/IEC 42001:2023 Clause 6.1 + 8.5 + 9.1
    """

    # Stages that are Critical Control Points -- require human on critical issues
    CRITICAL_CONTROL_POINTS = {"L4_DECISION_AUTHORITY", "L6_AGENT"}

    def __init__(
        self,
        rule_engine: Optional[RuleEngine] = None,
        anomaly_detector: Optional[AnomalyDetector] = None,
        multi_critic: Optional[MultiModelCritic] = None,
        simulator: Optional[SimulationEngine] = None,
        escalation_callback=None,
    ):
        self.rule_engine = rule_engine or RuleEngine()
        self.anomaly_detector = anomaly_detector or AnomalyDetector()
        self.multi_critic = multi_critic or MultiModelCritic()
        self.simulator = simulator or SimulationEngine()
        # escalation_callback: callable(stage, reasons, context) -> bool (approved)
        self.escalation_callback = escalation_callback

        self._layer_results: List[LayerResult] = []

    def validate_pre(self, stage: str, handler_path: str,
                     payload: Any) -> LayerResult:
        """
        Pre-execution validation.
        Runs: Rule Engine + Simulator
        Returns: LayerResult with can_proceed verdict
        """
        start = time.perf_counter()
        result = LayerResult(stage=stage, phase="pre", can_proceed=True)
        escalation_reasons = []

        # ① Rule Engine -- deterministic checks
        rule_report = self.rule_engine.validate(stage, payload, phase="pre")
        result.rule_report = rule_report
        if not rule_report.passed:
            result.can_proceed = False
            for v in rule_report.blocking_violations:
                escalation_reasons.append(
                    f"Rule violation [{v.severity}]: {v.message}"
                )

        # ② Simulator -- dry run
        sim_result = self.simulator.simulate(stage, handler_path, payload)
        result.simulation_result = sim_result
        if not sim_result.can_proceed:
            result.can_proceed = False
            escalation_reasons.append(
                f"Simulation failed: {sim_result.reason}"
            )

        # Escalation check
        result = self._check_escalation(result, stage, escalation_reasons, payload)
        result.total_time_ms = (time.perf_counter() - start) * 1000
        self._layer_results.append(result)
        return result

    def validate_post(self, stage: str, input_payload: Any,
                      output_payload: Any, execution_time_ms: float,
                      stage_ok: bool) -> LayerResult:
        """
        Post-execution validation.
        Runs: Rule Engine + Multi-model Critic + Anomaly Detector
        Returns: LayerResult with escalation verdict
        """
        start = time.perf_counter()
        result = LayerResult(stage=stage, phase="post", can_proceed=True)
        escalation_reasons = []

        # ③ Rule Engine -- output structural check
        rule_report = self.rule_engine.validate(stage, output_payload, phase="post")
        result.rule_report = rule_report
        if rule_report.has_critical:
            escalation_reasons.append("CRITICAL rule violation in output")

        # ④ Multi-model Critic -- cross-check
        critique_report = self.multi_critic.critique(stage, input_payload, output_payload)
        result.critique_report = critique_report
        if not critique_report.passed:
            escalation_reasons.append("Multi-model critics failed")
        if critique_report.has_disagreement:
            escalation_reasons.append(
                f"Critics disagree -- {critique_report.disagreements}"
            )

        # ⑤ Anomaly Detector -- statistical drift
        payload_size = len(str(input_payload)) if input_payload else 0
        risk_score = 0  # base risk -- can be enhanced with RiskEngine
        anomaly_report = self.anomaly_detector.detect(
            stage=stage,
            execution_time_ms=execution_time_ms,
            payload_size=payload_size,
            risk_score=risk_score,
            ok=stage_ok
        )
        result.anomaly_report = anomaly_report
        if anomaly_report.severity == "CRITICAL":
            escalation_reasons.append(
                f"CRITICAL anomaly: {[a.metric for a in anomaly_report.anomalies]}"
            )

        # Escalation check
        result = self._check_escalation(
            result, stage, escalation_reasons, output_payload
        )
        result.total_time_ms = (time.perf_counter() - start) * 1000
        self._layer_results.append(result)
        return result

    def _check_escalation(self, result: LayerResult, stage: str,
                          reasons: List[str], context: Any) -> LayerResult:
        """Determine if human escalation is needed."""
        if not reasons:
            return result

        result.escalation_reasons = reasons
        is_ccp = stage in self.CRITICAL_CONTROL_POINTS

        # Escalate if: CCP with any issue, OR any stage with CRITICAL issues
        should_escalate = is_ccp or any(
            "CRITICAL" in r.upper() for r in reasons
        )

        if should_escalate:
            result.escalate_to_human = True
            if self.escalation_callback:
                approved = self.escalation_callback(stage, reasons, context)
                result.can_proceed = approved
            else:
                # No callback -- default: log but allow (non-blocking in test)
                result.can_proceed = result.can_proceed  # keep existing verdict

        return result

    def get_run_summary(self) -> Dict:
        """Summary of all validation results in this run."""
        total = len(self._layer_results)
        failed = sum(1 for r in self._layer_results if not r.can_proceed)
        escalated = sum(1 for r in self._layer_results if r.escalate_to_human)
        return {
            "total_validations": total,
            "passed": total - failed,
            "failed": failed,
            "escalated_to_human": escalated,
            "results": [r.to_dict() for r in self._layer_results],
        }

    def reset(self) -> None:
        """Reset for new run."""
        self._layer_results = []
