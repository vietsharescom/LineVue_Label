# src/pipeline/p0_ingestion\l0_input.py
# Stage:    L0_INPUT
# Role:     Accept raw input only. No processing. Preserve immutability.
# Req:      SRS-L0-001 -- see docs/cl08_operation/SRS.md
# Design:   docs/cl08_operation/SOFTWARE_DESIGN.md
# Standard: ISO/IEC 42001:2023 Clause 8.5
# Version:  v1.0 -- STUB (implement via approved FID)

from typing import Any, Dict

# @req SRS-L0-001 -- Accept raw input only. No processing. Preserve immutability.
def handle(payload: Any) -> Dict[str, Any]:
    """STUB for L0_INPUT. Implement via approved FID."""
    return {"ok": True, "data": payload, "stage": "L0_INPUT", "message": "stub -- implement via FID"}
