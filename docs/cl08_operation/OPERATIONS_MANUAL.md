# OPERATIONS_MANUAL.md | ISO/IEC 42001:2023 Clause 8.5 | v1.0 TEMPLATE

## STARTUP
```powershell
cd [PROJECT_PATH]
.\venv\Scripts\Activate.ps1
python -m pytest tests\ -v
```

## RUNNING THE PIPELINE
```python
from src.core.orchestrator import Orchestrator
from src.core.pipeline_guard import PipelineGuard
from src.core.graph_resolver import GraphResolver
from src.audit.runtime_hook import RuntimeAuditHook

hook = RuntimeAuditHook(strict=False)
orch = Orchestrator(guard=PipelineGuard(), resolver=GraphResolver(), audit_hook=hook)
result = orch.run({"input": "your input"})
print(result)
print(hook.summary())
```

## ADDING A FEATURE
1. Write FID: docs/features/[CODE]-FID-NNN_DATE.md
2. Status = APPROVED
3. Implement in src/pipeline/
4. Write tests with @verifies tags
5. python -m pytest tests\ -v (100% PASS)
6. Update CHANGELOG.md
7. Commit: feat(L{N}): description [FID-NNN]

*OPERATIONS_MANUAL v1.0 | ISO/IEC 42001:2023 Clause 8.5*
