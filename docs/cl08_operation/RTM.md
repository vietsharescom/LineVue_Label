# RTM.md -- Requirements Traceability Matrix | ISO/IEC/IEEE 29148:2018 | v1.0

| SRS ID | Requirement | Design Ref | Code Module | Test ID | Status |
|---|---|---|---|---|---|
| SRS-L0-001 | Accept without modification | SOFTWARE_DESIGN.md#L0 | src/pipeline/p0_ingestion/l0_input.py | [FID test] | STUB |
| SRS-L1-001 | Extract intent | SOFTWARE_DESIGN.md#L1 | src/pipeline/p1_processing/l1_semantic.py | [FID test] | STUB |
| SRS-L2-001 | Validate schema | SOFTWARE_DESIGN.md#L2 | src/pipeline/p1_processing/l2_enforcer.py | [FID test] | STUB |
| SRS-L6-001 | Verify L4+L5 before execute | SOFTWARE_DESIGN.md#L6 | src/pipeline/p2_decision/l6_agent.py | [FID test] | STUB |
| SRS-L10-001 | Log every stage | SOFTWARE_DESIGN.md#L10 | src/audit/runtime_hook.py | test_audit::test_hook_fires_for_every_stage | PASS |
| SRS-L10-002 | No interference | SOFTWARE_DESIGN.md#L10 | src/audit/runtime_hook.py | test_audit::test_hook_clean_on_success | PASS |

*RTM v1.0 | ISO/IEC/IEEE 29148:2018*
