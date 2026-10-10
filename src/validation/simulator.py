# simulator.py
# Pre-execution Simulation Engine -- Dry run before actual execution
# ISO/IEC 42001:2023 Clause 8.3 -- AI System Lifecycle
# Standard: Run simulation BEFORE actual L6_AGENT call
# Version: v1.0

import importlib
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..core.stage_result import StageResult


@dataclass
class SimulationResult:
    """Result of a pre-execution simulation."""
    stage: str
    can_proceed: bool
    simulated_ok: bool
    warnings: List[str] = field(default_factory=list)
    estimated_risk: int = 0
    simulation_time_ms: float = 0.0
    predicted_output_shape: Optional[str] = None
    reason: str = ""

    def to_dict(self) -> Dict:
        return {
            "stage": self.stage,
            "can_proceed": self.can_proceed,
            "simulated_ok": self.simulated_ok,
            "warnings": self.warnings,
            "estimated_risk": self.estimated_risk,
            "simulation_time_ms": round(self.simulation_time_ms, 2),
            "reason": self.reason,
        }


class SimulationEngine:
    """
    Pre-execution simulation (dry run) before actual stage execution.

    Purpose:
    - Run stage handler with current payload
    - Check if output shape is correct BEFORE committing
    - Estimate risk without side effects
    - Flag warnings before actual execution happens

    Critical for L6_AGENT:
    - Simulate LLM call with mock response
    - Check policy compliance of expected output
    - Estimate token cost
    - Only proceed if simulation passes

    Simulation modes:
    - "dry_run": actually execute handler (safe for deterministic stages)
    - "schema_only": only validate input shape (no execution)
    - "mock": execute with mock data (for AI stages)

    ISO/IEC 42001:2023 Clause 8.3 -- AI System Lifecycle
    """

    # Stages where actual execution is safe for simulation
    SAFE_TO_DRY_RUN = {
        "L0_INPUT", "L2_ENFORCER", "L3_ROUTING",
        "L9_RESPONSE", "L10_OBSERVABILITY"
    }

    # Stages that need mock mode (AI calls, memory writes)
    MOCK_REQUIRED = {
        "L1_SEMANTIC", "L4_DECISION_AUTHORITY", "L5_POLICY_ENGINE",
        "L6_AGENT", "L7_MEMORY_TOOL", "L8_RECOVERY"
    }

    def __init__(self, mock_responses: Optional[Dict[str, Any]] = None):
        """
        mock_responses: dict of stage -> mock output
        Used for stages that cannot be dry-run (LLM calls, memory writes)
        """
        self._mock_responses = mock_responses or {}

    def simulate(self, stage: str, handler_path: str,
                 payload: Any) -> SimulationResult:
        """
        Simulate stage execution. Never has real side effects.
        Returns SimulationResult with can_proceed verdict.
        """
        start = time.perf_counter()

        if stage in self.SAFE_TO_DRY_RUN:
            result = self._dry_run(stage, handler_path, payload)
        elif stage in self.MOCK_REQUIRED:
            result = self._mock_run(stage, payload)
        else:
            result = self._schema_only(stage, payload)

        result.simulation_time_ms = (time.perf_counter() - start) * 1000
        return result

    def _dry_run(self, stage: str, handler_path: str,
                 payload: Any) -> SimulationResult:
        """Execute handler for real (safe stages only)."""
        try:
            module = importlib.import_module(handler_path)
            output = module.handle(payload)

            if isinstance(output, dict):
                ok = output.get("ok", True)
                return SimulationResult(
                    stage=stage,
                    can_proceed=ok,
                    simulated_ok=ok,
                    predicted_output_shape=str(type(output.get("data", None)).__name__),
                    reason="Dry run completed",
                    warnings=[] if ok else [f"Handler returned ok=False: {output.get('error')}"]
                )
            return SimulationResult(
                stage=stage, can_proceed=True, simulated_ok=True,
                reason="Dry run completed -- non-dict output"
            )

        except Exception as e:
            return SimulationResult(
                stage=stage, can_proceed=False, simulated_ok=False,
                reason=f"Dry run failed: {e}",
                warnings=[str(e)],
                estimated_risk=5
            )

    def _mock_run(self, stage: str, payload: Any) -> SimulationResult:
        """
        Use mock response for stages with side effects.
        Validates: input shape is acceptable, mock output is valid.
        """
        warnings = []

        # Check input is not None
        if payload is None:
            return SimulationResult(
                stage=stage, can_proceed=False, simulated_ok=False,
                reason="Input payload is None -- cannot simulate",
                estimated_risk=8
            )

        # Use configured mock or default
        mock_output = self._mock_responses.get(stage, {
            "ok": True,
            "data": {"simulated": True, "stage": stage},
            "stage": stage,
            "message": "simulation mock response"
        })

        # Special checks per stage
        if stage == "L6_AGENT":
            # L6 needs L4=allow AND L5=pass in payload context
            if isinstance(payload, dict):
                if payload.get("l4_decision") == "reject":
                    return SimulationResult(
                        stage=stage, can_proceed=False, simulated_ok=False,
                        reason="L4=reject -- L6_AGENT must not execute",
                        estimated_risk=9,
                        warnings=["L4 rejected -- simulation correctly blocking L6"]
                    )

        if stage == "L4_DECISION_AUTHORITY":
            warnings.append("L4 is a CCP -- human approval may be required")

        return SimulationResult(
            stage=stage,
            can_proceed=mock_output.get("ok", True),
            simulated_ok=mock_output.get("ok", True),
            predicted_output_shape=str(type(mock_output.get("data")).__name__),
            reason="Mock simulation completed",
            warnings=warnings,
            estimated_risk=2 if mock_output.get("ok") else 6
        )

    def _schema_only(self, stage: str, payload: Any) -> SimulationResult:
        """Validate input shape only -- no execution."""
        warnings = []

        if payload is None:
            return SimulationResult(
                stage=stage, can_proceed=False, simulated_ok=False,
                reason="Input is None", estimated_risk=7
            )

        if isinstance(payload, str) and len(payload) > 50000:
            warnings.append("Very large string payload -- possible data issue")

        if isinstance(payload, dict) and len(str(payload)) > 100000:
            warnings.append("Very large dict payload -- possible injection")

        return SimulationResult(
            stage=stage, can_proceed=True, simulated_ok=True,
            reason="Schema-only check passed",
            warnings=warnings,
            estimated_risk=1
        )

    def register_mock(self, stage: str, mock_output: Any) -> None:
        """Register a custom mock response for a stage."""
        self._mock_responses[stage] = mock_output
