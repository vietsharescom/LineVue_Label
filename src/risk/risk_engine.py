# risk_engine.py
# Dynamic Risk Engine
# ISO 31000:2018 + NIST AI RMF 1.0 (GOVERN, MAP, MEASURE, MANAGE)
# Version: v1.0

import json
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..core.stage_result import StageResult


@dataclass
class StageRisk:
    """Risk state for a single pipeline stage."""
    stage: str
    base_risk: int
    failure_multiplier: float
    blocking_threshold: int
    propagates_to: List[str]
    current_risk: int = 0
    failed: bool = False
    blocked: bool = False

    def __post_init__(self):
        self.current_risk = self.base_risk

    def on_failure(self) -> None:
        self.failed = True
        self.current_risk = min(
            max(round(self.base_risk * self.failure_multiplier), self.base_risk + 1), 10
        )
        self.blocked = self.current_risk >= self.blocking_threshold

    def reset(self) -> None:
        self.current_risk = self.base_risk
        self.failed = False
        self.blocked = False

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "base_risk": self.base_risk,
            "current_risk": self.current_risk,
            "failed": self.failed,
            "blocked": self.blocked,
            "severity": RiskEngine.get_severity(self.current_risk),
        }


@dataclass
class RiskSummary:
    """Full risk summary for one pipeline run."""
    total_risk: int
    overall_severity: str
    has_blocking: bool
    stage_risks: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "total_risk": self.total_risk,
            "overall_severity": self.overall_severity,
            "has_blocking_risk": self.has_blocking,
            "stage_risks": self.stage_risks,
        }


class RiskEngine:
    """
    Computes, propagates, and evaluates risk per pipeline stage.

    Per ISO 31000:2018:
    - Risk identification: base_risk per stage
    - Risk analysis: failure_multiplier on failure
    - Risk evaluation: blocking_threshold determines blocking
    - Risk treatment: propagation to downstream stages

    Per NIST AI RMF 1.0:
    - MEASURE: quantifies risk score per stage
    - MANAGE: blocks execution when risk exceeds threshold
    """

    SEVERITY_SCALE: List[Tuple[int, int, str]] = [
        (0, 3,  "LOW"),
        (3, 6,  "MEDIUM"),
        (6, 9,  "HIGH"),
        (9, 99, "CRITICAL"),
    ]

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__),
                "..", "..", "config", "risk", "risk_weights.json"
            )
        with open(config_path, encoding="utf-8-sig") as f:
            cfg = json.load(f)

        self._stage_risks: Dict[str, StageRisk] = {}
        self._run_log: List[Dict] = []

        for stage, data in cfg.get("stages", {}).items():
            self._stage_risks[stage] = StageRisk(
                stage=stage,
                base_risk=data["base_risk"],
                failure_multiplier=data["failure_multiplier"],
                blocking_threshold=data["blocking_threshold"],
                propagates_to=data.get("propagates_to", []),
            )

    @staticmethod
    def get_severity(score: int) -> str:
        for low, high, label in RiskEngine.SEVERITY_SCALE:
            if low <= score < high:
                return label
        return "CRITICAL"

    def evaluate_stage(self, stage: str, result: StageResult) -> Dict:
        """
        Evaluate risk after stage executes.
        Propagates risk to downstream stages if failure.
        Returns risk record for this stage.
        """
        sr = self._stage_risks.get(stage)
        if sr is None:
            record = {
                "stage": stage, "risk_score": 0,
                "severity": "LOW", "blocked": False, "failed": False,
            }
            self._run_log.append(record)
            return record

        if not result.ok:
            sr.on_failure()
            self._propagate(stage)

        record = sr.to_dict()
        self._run_log.append(record)
        return record

    def _propagate(self, failed_stage: str) -> None:
        """Propagate elevated risk to downstream stages."""
        failed_sr = self._stage_risks[failed_stage]
        for downstream in failed_sr.propagates_to:
            ds = self._stage_risks.get(downstream)
            if ds:
                addition = failed_sr.current_risk // 2
                ds.current_risk = min(ds.current_risk + addition, 10)
                if ds.current_risk >= ds.blocking_threshold:
                    ds.blocked = True

    def has_blocking_risk(self) -> bool:
        return any(r.get("blocked") for r in self._run_log)

    def total_risk(self) -> int:
        return sum(
            sr.current_risk for sr in self._stage_risks.values()
            if sr.failed
        )

    def summary(self) -> RiskSummary:
        total = self.total_risk()
        return RiskSummary(
            total_risk=total,
            overall_severity=self.get_severity(total),
            has_blocking=self.has_blocking_risk(),
            stage_risks=list(self._run_log),
        )

    def reset(self) -> None:
        """Reset all stage risks for a new run."""
        for sr in self._stage_risks.values():
            sr.reset()
        self._run_log = []
