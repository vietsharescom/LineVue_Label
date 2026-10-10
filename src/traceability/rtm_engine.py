# rtm_engine.py
# Requirements Traceability Matrix Engine
# ISO/IEC/IEEE 29148:2018
# Version: v1.0
#
# Loads RTM.json and verifies:
# - Requirement -> Module -> Test -> Evidence chain
# - Coverage percentage
# - Uncovered requirements (fail CI if any)

import json
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class RequirementRecord:
    """Single requirement with full traceability chain."""
    id: str
    text: str
    layer: str
    module: str
    test_ids: List[str]
    evidence_file: str
    status: str

    def is_covered(self) -> bool:
        """Covered = has at least one test linked."""
        return len(self.test_ids) > 0

    def is_implemented(self) -> bool:
        """Implemented = status is not STUB."""
        return self.status not in ("STUB", "")

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "text": self.text,
            "layer": self.layer,
            "module": self.module,
            "test_ids": self.test_ids,
            "evidence_file": self.evidence_file,
            "status": self.status,
            "covered": self.is_covered(),
            "implemented": self.is_implemented(),
        }


class RTMEngine:
    """
    Requirements Traceability Matrix Engine.

    Chain: SRS Requirement -> Module -> Test ID -> Evidence File

    Usage:
        engine = RTMEngine()
        report = engine.compliance_report()
        assert report["compliant"], report["uncovered_ids"]
    """

    def __init__(self, rtm_path: str = None):
        if rtm_path is None:
            rtm_path = os.path.join(
                os.path.dirname(__file__),
                "..", "..", "config", "contracts", "RTM.json"
            )
        with open(rtm_path, encoding="utf-8-sig") as f:
            data = json.load(f)

        self._requirements: List[RequirementRecord] = [
            RequirementRecord(
                id=r["id"],
                text=r["text"],
                layer=r.get("layer", ""),
                module=r.get("module", ""),
                test_ids=r.get("test_ids", []),
                evidence_file=r.get("evidence_file", ""),
                status=r.get("status", "STUB"),
            )
            for r in data.get("requirements", [])
        ]

    def all(self) -> List[RequirementRecord]:
        return list(self._requirements)

    def covered(self) -> List[RequirementRecord]:
        return [r for r in self._requirements if r.is_covered()]

    def uncovered(self) -> List[RequirementRecord]:
        return [r for r in self._requirements if not r.is_covered()]

    def implemented(self) -> List[RequirementRecord]:
        return [r for r in self._requirements if r.is_implemented()]

    def stubs(self) -> List[RequirementRecord]:
        return [r for r in self._requirements if not r.is_implemented()]

    def coverage_rate(self) -> float:
        if not self._requirements:
            return 0.0
        return len(self.covered()) / len(self._requirements) * 100

    def implementation_rate(self) -> float:
        if not self._requirements:
            return 0.0
        return len(self.implemented()) / len(self._requirements) * 100

    def find(self, req_id: str) -> Optional[RequirementRecord]:
        return next((r for r in self._requirements if r.id == req_id), None)

    def by_layer(self, layer: str) -> List[RequirementRecord]:
        return [r for r in self._requirements if r.layer == layer]

    def compliance_report(self) -> Dict:
        """
        Returns compliance report.
        compliant=True only when ALL requirements have test coverage.
        """
        total = len(self._requirements)
        covered_list = self.covered()
        uncovered_list = self.uncovered()
        stub_list = self.stubs()

        return {
            "total_requirements": total,
            "covered": len(covered_list),
            "uncovered": len(uncovered_list),
            "implemented": len(self.implemented()),
            "stubs": len(stub_list),
            "coverage_rate": round(self.coverage_rate(), 1),
            "implementation_rate": round(self.implementation_rate(), 1),
            "compliant": len(uncovered_list) == 0,
            "uncovered_ids": [r.id for r in uncovered_list],
            "stub_ids": [r.id for r in stub_list],
        }

    def generate_evidence_map(self) -> Dict[str, List[str]]:
        """Map: test_id -> [requirement_ids it covers]."""
        evidence_map: Dict[str, List[str]] = {}
        for req in self._requirements:
            for test_id in req.test_ids:
                evidence_map.setdefault(test_id, []).append(req.id)
        return evidence_map
