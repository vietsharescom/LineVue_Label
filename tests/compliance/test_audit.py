# test_audit.py -- ISO/IEC 42001:2023 Clause 9.2
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.core.orchestrator import Orchestrator
from src.core.pipeline_guard import PipelineGuard
from src.core.graph_resolver import GraphResolver
from src.core.stage_result import StageResult
from src.audit.runtime_hook import RuntimeAuditHook
from src.core.exceptions import AuditViolationError

def test_hook_fires_for_every_stage():
    """@verifies SRS-L10-001 -- Audit hook fires for all 11 stages."""
    hook = RuntimeAuditHook(strict=False)
    orch = Orchestrator(guard=PipelineGuard(), resolver=GraphResolver(), audit_hook=hook)
    orch.run({"input": "test"})
    assert len(hook.get_audit_events()) == 11

def test_hook_clean_on_success():
    """@verifies SRS-L10-002 -- Hook reports CLEAN on successful run."""
    hook = RuntimeAuditHook(strict=False)
    orch = Orchestrator(guard=PipelineGuard(), resolver=GraphResolver(), audit_hook=hook)
    orch.run({"input": "test"})
    assert hook.summary() == "CLEAN"
    assert not hook.has_violation()

def test_hook_reset_between_runs():
    """@verifies SRS-L10-003 -- Hook resets correctly."""
    hook = RuntimeAuditHook(strict=False)
    hook.reset()
    assert len(hook.get_audit_events()) == 0

def test_strict_mode_raises_on_violation():
    """@verifies SRS-L10-004 -- Strict mode raises AuditViolationError."""
    hook = RuntimeAuditHook(strict=True)
    bad = StageResult(stage="L0_INPUT", ok=False, error="test error")
    try:
        hook.on_stage_complete("L0_INPUT", bad)
        assert False, "Should have raised"
    except AuditViolationError:
        assert True
