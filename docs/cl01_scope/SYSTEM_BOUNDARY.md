# SYSTEM_BOUNDARY.md
# AI System Boundary Definition
# ISO/IEC 42001:2023 Clause 1 -- Scope
# Version: v1.0 | Status: TEMPLATE

---

## 1. SYSTEM BOUNDARY

Defines exactly what is INSIDE and OUTSIDE the AI management system.

---

## 2. IN BOUNDARY

| Component | Description | Location |
|---|---|---|
| Pipeline L0-L10 | Full AI execution pipeline | src/pipeline/ |
| Orchestrator | Central execution controller | src/core/orchestrator.py |
| PipelineGuard | Stage order enforcement | src/core/pipeline_guard.py |
| RuntimeAuditHook | Active audit on every stage | src/audit/runtime_hook.py |
| ExecutionProof | Cryptographic run proof | src/audit/execution_proof.py |
| LLM calls | AI model inference (L6 only) | src/adapters/llm_adapter.py |
| Memory operations | Read/write memory (L7) | src/pipeline/p2_decision/l7_memory.py |
| All data processed | Input through output | L0 to L9 |

---

## 3. OUT OF BOUNDARY

| Component | Reason Excluded |
|---|---|
| LLM provider infrastructure | Third-party (covered by supplier agreement) |
| User device / client | Not under organizational control |
| [Other system] | [Reason] |

---

## 4. BOUNDARY DIAGRAM

```
+--------------------------------------------------+
|           [PROJECT_NAME] AIMS BOUNDARY           |
|                                                  |
|  [User] --> L0 --> L1 --> L2 --> L3 --> L4       |
|                                      |           |
|  [Output] <-- L9 <-- L8 <-- L7 <-- L6 <-- L5   |
|                    ^                             |
|  L10_OBSERVABILITY (always active)               |
|                                                  |
|  [LLM Provider] <-- L6_AGENT (bounded call)      |
+---------------------------+----------------------+
                            |
                    OUTSIDE BOUNDARY:
                    LLM infrastructure
                    User device
```

---

*SYSTEM_BOUNDARY v1.0 -- [PROJECT_NAME]*
*ISO/IEC 42001:2023 Clause 1*
