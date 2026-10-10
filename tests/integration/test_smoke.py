# test_smoke.py -- ISO/IEC/IEEE 29119
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.core.orchestrator import Orchestrator
from src.core.pipeline_guard import PipelineGuard
from src.core.graph_resolver import GraphResolver

def test_imports_ok():
    """@verifies SRS-CORE-001 -- Framework imports without error."""
    from src.core.exceptions import PipelineError
    from src.core.stage_result import StageResult
    from src.audit.runtime_hook import RuntimeAuditHook
    assert True

def test_guard_initializes():
    """@verifies SRS-CORE-002 -- PipelineGuard loads stage order."""
    guard = PipelineGuard()
    assert guard.get_expected_next() == "L0_INPUT"

def test_resolver_loads_graph():
    """@verifies SRS-CORE-003 -- GraphResolver loads 11 stages."""
    resolver = GraphResolver()
    stages = resolver.get_stages()
    assert len(stages) == 11
    assert "L0_INPUT" in stages
    assert "L10_OBSERVABILITY" in stages

def test_orchestrator_runs_pipeline():
    """@verifies SRS-CORE-004 -- Orchestrator executes full pipeline."""
    guard = PipelineGuard()
    resolver = GraphResolver()
    orch = Orchestrator(guard=guard, resolver=resolver)
    result = orch.run({"input": "test"})
    assert result["total_stages"] == 11
    assert result["all_passed"] == True
