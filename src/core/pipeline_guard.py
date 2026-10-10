# pipeline_guard.py -- ISO/IEC 42001:2023 Clause 8.5
import json, os
from typing import List
from .exceptions import GuardViolationError

class PipelineGuard:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), "..", "..", "config", "pipeline", "stage_order.json")
        with open(config_path, encoding='utf-8-sig') as f:
            cfg = json.load(f)
        self._order: List[str] = cfg.get("stage_order", [])
        self._executed: List[str] = []

    def validate_entry(self, stage_name: str) -> None:
        if stage_name not in self._order:
            raise GuardViolationError(f"Unknown stage: {stage_name}")
        expected_index = len(self._executed)
        actual_index = self._order.index(stage_name)
        if actual_index != expected_index:
            raise GuardViolationError(f"Order violation: expected {self._order[expected_index]}, got {stage_name}")

    def record_execution(self, stage_name: str) -> None:
        self._executed.append(stage_name)

    def reset(self) -> None:
        self._executed = []

    def get_expected_next(self) -> str:
        idx = len(self._executed)
        return self._order[idx] if idx < len(self._order) else "COMPLETE"
