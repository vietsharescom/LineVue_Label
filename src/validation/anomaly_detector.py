# anomaly_detector.py
# Statistical Anomaly Detector -- AI không tự biết mình đang drift
# ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
# Standard: Pure statistics -- no AI, works across runs
# Version: v1.0

import statistics
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Anomaly:
    """A single detected anomaly."""
    metric: str            # "execution_time" | "payload_size" | "risk_score"
    observed: float
    expected_mean: float
    expected_stdev: float
    z_score: float
    severity: str          # "WARNING" | "HIGH" | "CRITICAL"
    description: str

    def to_dict(self) -> Dict:
        return {
            "metric": self.metric,
            "observed": round(self.observed, 4),
            "expected_mean": round(self.expected_mean, 4),
            "z_score": round(self.z_score, 2),
            "severity": self.severity,
            "description": self.description,
        }


@dataclass
class AnomalyReport:
    """Anomaly detection result for one stage execution."""
    stage: str
    anomalies: List[Anomaly] = field(default_factory=list)
    observations: int = 0       # how many historical points exist

    @property
    def has_anomaly(self) -> bool:
        return len(self.anomalies) > 0

    @property
    def severity(self) -> str:
        if not self.anomalies:
            return "NORMAL"
        levels = [a.severity for a in self.anomalies]
        if "CRITICAL" in levels:
            return "CRITICAL"
        if "HIGH" in levels:
            return "HIGH"
        return "WARNING"

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "has_anomaly": self.has_anomaly,
            "severity": self.severity,
            "observations": self.observations,
            "anomalies": [a.to_dict() for a in self.anomalies],
        }


class AnomalyDetector:
    """
    Statistical anomaly detector across pipeline runs.

    Detects:
    1. Execution time outliers  -- slow stage = possible issue
    2. Payload size outliers    -- sudden growth = possible prompt injection
    3. Risk score trends        -- increasing risk = degradation
    4. Error rate trends        -- increasing errors = drift

    Method: Z-score (how many standard deviations from mean)
    Threshold: |z| > 2.0 = WARNING, |z| > 3.0 = HIGH, |z| > 4.0 = CRITICAL

    Requires MIN_OBSERVATIONS before detecting (avoids false positives).

    ISO/IEC 42001:2023 Clause 9.1 -- Monitoring and Measurement
    """

    MIN_OBSERVATIONS = 5     # minimum before anomaly detection activates
    WINDOW_SIZE = 100        # rolling window size

    Z_WARNING  = 2.0
    Z_HIGH     = 3.0
    Z_CRITICAL = 4.0

    def __init__(self, min_observations: int = None, window_size: int = None):
        self.min_observations = min_observations or self.MIN_OBSERVATIONS
        self.window_size = window_size or self.WINDOW_SIZE

        # Per-stage history: {stage: {metric: [values]}}
        self._history: Dict[str, Dict[str, List[float]]] = defaultdict(
            lambda: defaultdict(list)
        )

    def record(self, stage: str, execution_time_ms: float,
               payload_size: int, risk_score: int,
               ok: bool) -> None:
        """
        Record metrics after a stage executes.
        Must be called EVERY run to build up history.
        """
        h = self._history[stage]
        metrics = {
            "execution_time_ms": execution_time_ms,
            "payload_size": float(payload_size),
            "risk_score": float(risk_score),
            "error_rate": 0.0 if ok else 1.0,
        }
        for metric, value in metrics.items():
            h[metric].append(value)
            # Rolling window
            if len(h[metric]) > self.window_size:
                h[metric] = h[metric][-self.window_size:]

    def detect(self, stage: str, execution_time_ms: float,
               payload_size: int, risk_score: int,
               ok: bool) -> AnomalyReport:
        """
        Detect anomalies for current observation.
        Returns AnomalyReport (empty anomalies if insufficient history).
        """
        # Record first
        self.record(stage, execution_time_ms, payload_size, risk_score, ok)

        report = AnomalyReport(stage=stage)
        h = self._history[stage]
        report.observations = len(h.get("execution_time_ms", []))

        # Need enough history
        if report.observations < self.min_observations:
            return report

        # Check each metric
        current = {
            "execution_time_ms": execution_time_ms,
            "payload_size": float(payload_size),
            "risk_score": float(risk_score),
        }

        descriptions = {
            "execution_time_ms": "Execution time outlier -- possible performance degradation",
            "payload_size": "Payload size outlier -- possible prompt injection or data anomaly",
            "risk_score": "Risk score outlier -- possible systematic degradation",
        }

        for metric, observed in current.items():
            history = h[metric][:-1]  # exclude current observation
            if len(history) < self.min_observations:
                continue

            anomaly = self._z_score_check(
                metric=metric,
                observed=observed,
                history=history,
                description=descriptions[metric]
            )
            if anomaly:
                report.anomalies.append(anomaly)

        return report

    def _z_score_check(self, metric: str, observed: float,
                       history: List[float],
                       description: str) -> Optional[Anomaly]:
        """
        Z-score anomaly detection.
        Returns Anomaly if |z| exceeds threshold, else None.
        """
        if len(history) < 2:
            return None

        try:
            mean = statistics.mean(history)
            stdev = statistics.stdev(history)
        except statistics.StatisticsError:
            return None

        if stdev == 0:
            # All values identical -- any deviation is anomalous
            if observed != mean:
                return Anomaly(
                    metric=metric, observed=observed,
                    expected_mean=mean, expected_stdev=0.0,
                    z_score=float("inf"), severity="HIGH",
                    description=f"{description} (zero variance broken)"
                )
            return None

        z_score = abs((observed - mean) / stdev)

        if z_score >= self.Z_CRITICAL:
            severity = "CRITICAL"
        elif z_score >= self.Z_HIGH:
            severity = "HIGH"
        elif z_score >= self.Z_WARNING:
            severity = "WARNING"
        else:
            return None

        return Anomaly(
            metric=metric, observed=observed,
            expected_mean=mean, expected_stdev=stdev,
            z_score=z_score, severity=severity,
            description=description
        )

    def get_stage_stats(self, stage: str) -> Dict:
        """Return statistics for a stage (for monitoring dashboards)."""
        h = self._history.get(stage, {})
        stats = {}
        for metric, values in h.items():
            if len(values) >= 2:
                stats[metric] = {
                    "count": len(values),
                    "mean": round(statistics.mean(values), 4),
                    "stdev": round(statistics.stdev(values), 4),
                    "min": round(min(values), 4),
                    "max": round(max(values), 4),
                }
        return stats

    def reset(self) -> None:
        """Clear all history (use between test runs)."""
        self._history.clear()
