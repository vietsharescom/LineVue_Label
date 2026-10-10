# QA_PLAN.md | ISO 9001:2015 Clause 8 + ISO/IEC 12207 | v1.0

## QA GATES
| Gate | Condition | Tool | Blocks |
|---|---|---|---|
| Pre-commit | All tests pass | pytest | Commit |
| Pre-FID-build | FID APPROVED | Manual | Build start |
| Pre-release | KPI-C01=100%, KPI-B01=100% | Manual review | Release |

## QA ACTIVITIES
| Activity | When | Owner |
|---|---|---|
| Code review vs MODULE_CONTRACTS | Per FID | Architecture Lead |
| Test coverage review | Per release | Architecture Lead |
| CHANGELOG audit | Per commit | session_end.ps1 |

*QA_PLAN v1.0 | ISO 9001:2015 Clause 8*
