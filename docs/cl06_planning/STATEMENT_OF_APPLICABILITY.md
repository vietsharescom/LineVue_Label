# STATEMENT_OF_APPLICABILITY.md | ISO/IEC 42001:2023 Clause 6.1.3 -- MANDATORY | v1.0

## ANNEX A CONTROL APPLICABILITY
| Control | Title | Applicable | Justification | Implemented By |
|---|---|---|---|---|
| A.2.2 | AI system design policy | YES | Core governance | CONSTITUTION.md |
| A.3.3 | Roles and responsibilities | YES | Required | ROLES_RESPONSIBILITIES.md |
| A.4.2 | AI resource documentation | YES | LLM documented | src/adapters/llm_adapter.py |
| A.5.2 | AI system impact assessment | YES | Required | IMPACT_ASSESSMENT.md |
| A.5.3 | AI impact assessment report | YES | MANDATORY | IMPACT_ASSESSMENT.md |
| A.6.1.1 | AI system design process | YES | Pipeline architecture | SOFTWARE_ARCHITECTURE.md |
| A.6.2.3 | Design documentation | YES | Module contracts | SOFTWARE_DESIGN.md |
| A.6.2.6 | Testing | YES | Test plan + tests | TEST_PLAN.md |
| A.6.2.7 | Technical documentation | YES | System documented | AI_SYSTEM_TECHNICAL.md |
| A.7.2 | Data management policy | PARTIAL | Phase 2+ | TBD |
| A.8.2 | Supplier policy | NO | No external AI suppliers v1.0 | N/A |
| A.9.3 | Restrictions on AI use | YES | Enforced via contracts | module_contracts.json |

*SoA v1.0 | ISO/IEC 42001:2023 Clause 6.1.3 -- MANDATORY*
