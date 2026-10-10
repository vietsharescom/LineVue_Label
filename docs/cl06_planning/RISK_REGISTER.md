# RISK_REGISTER.md | ISO/IEC 42001:2023 Clause 6.1 + ISO 31000:2018 -- MANDATORY | v1.0

## ARCHITECTURE RISKS
| ID | Risk | Impact | Likelihood | Control |
|---|---|---|---|---|
| R-A01 | AI self-directs execution | Critical | Likely | PipelineGuard + GraphResolver |
| R-A02 | Stage skipped | High | Possible | Guard enforcement |
| R-A03 | Wrong execution order | High | Possible | graph_registry.json |
| R-A04 | No audit trail | Critical | Likely | StateMachine + RuntimeAuditHook |
| R-A05 | Cannot replay execution | High | Possible | ExecutionProof |

## AI / SEMANTIC RISKS
| ID | Risk | Impact | Likelihood | Control |
|---|---|---|---|---|
| R-S01 | LLM hallucination | Critical | Likely | L2_ENFORCER + L5_POLICY |
| R-S02 | AI exceeds authority | Critical | Possible | L4_DECISION_AUTHORITY |
| R-S03 | Prompt injection | High | Likely | L1_SEMANTIC validation |
| R-S04 | Systematic bias | Medium | Possible | L5_POLICY_ENGINE |

## DATA RISKS
| ID | Risk | Impact | Likelihood | Control |
|---|---|---|---|---|
| R-D01 | Input modification | High | Possible | L0 immutability |
| R-D02 | Schema violation | Medium | Likely | L2 validation |

## GOVERNANCE RISKS
| ID | Risk | Impact | Likelihood | Control |
|---|---|---|---|---|
| R-G01 | Developer bypasses Guard | Critical | Possible | Single entry via Orchestrator |
| R-G02 | Feature without FID | High | Possible | AGENTS.md workflow gate |
| R-G03 | AI over-permissioned | Critical | Likely | module_contracts.json |

## PROJECT-SPECIFIC RISKS
| ID | Risk | Impact | Likelihood | Control |
|---|---|---|---|---|
| R-P01 | Client checkpoint overwritten by a newer, worse model | High | Possible | Per-project `models/` + own production_lock; keep / drop decision recorded via human_gate (approver, reason); CAL FID-703 per-class rule (CALREQ-007) |
| R-P02 | Client data mixed with Hydro or another client's data ("client data is never pooled") | High | Possible | Separate repo per client; data outside git under `data/`; gate blocking reads outside the project data root (CALREQ-005) |
| R-P03 | Runs cannot be audited (who ran what, which result) | High | Possible | RunRecord per run via CAL Orchestrator; template audit ledger; AUDIT_PROGRAMME (cl09) |
| R-P04 | Project cannot be handed over (no stop condition, no delivery package) | Medium | Likely | Stop rule (gold-lock target + low edit rate on 2 batches, or data exhausted) + delivery package: mask labels, derived OBB, lineage, model, gold-lock score table (CAL-RPT-025 Δ16–Δ17) |
| R-P05 | Cannot scale to more clients / core code drifts into two copies | High | Possible | One repo per client from ISO template; core labeling code only in CAL by tag; core split later by a CAL decision when conditions are met (CAL CT-141) |

*R-P01…R-P05 from CAL-RPT-025 §7c.3 (Andy approved §8 Q16, 2026-10-10). The Hydro licence item (R1 / K1) was dropped by Andy: Hydro is public; CC BY-NC-SA is recorded as information only.*

## RESIDUAL RISK: Architecture=Low, AI=Medium, Data=Low, Governance=Low
Overall: ACCEPTABLE for AI production system.

*RISK_REGISTER v1.0 | ISO/IEC 42001:2023 Clause 6.1 + ISO 31000:2018*
