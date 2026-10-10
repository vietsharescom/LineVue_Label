# IMPACT_ASSESSMENT.md | ISO/IEC 42001:2023 Clause 8.2 / Annex A.5.3 -- MANDATORY | v1.0

## SYSTEM
Name: [PROJECT_NAME] | Version: v1.0 | Use Case: [describe] | Users: [describe]

## IMPACT ASSESSMENT
| ID | Impact Area | Severity | Likelihood | Control | Residual |
|---|---|---|---|---|---|
| IA-001 | Privacy -- personal data | [H/M/L] | [H/M/L] | L0 immutability + L7 access | [H/M/L] |
| IA-002 | Fairness -- biased decisions | [H/M/L] | [H/M/L] | L5_POLICY_ENGINE | [H/M/L] |
| IA-003 | Transparency | Low | Low | ExecutionProof + L10 | Low |
| IA-004 | Safety -- incorrect output | [H/M/L] | [H/M/L] | L2_ENFORCER + L8 | [H/M/L] |
| IA-005 | Human oversight erosion | High | Medium | PipelineGuard + L4 | Low |

## OVERALL RATING: [ ] Low  [ ] Medium  [X] High  [ ] Critical

## KEY MITIGATIONS
1. PipelineGuard -- human oversight enforced (cannot be bypassed)
2. RuntimeAuditHook + ExecutionProof -- full audit trail
3. L6_AGENT only -- AI execution strictly bounded
4. L8_RECOVERY -- all failures handled

Sign-off: [OWNER_NAME] | Date: [DATE] | Review: Annually + on major change

*IMPACT_ASSESSMENT v1.0 | ISO/IEC 42001:2023 Clause 8.2 / Annex A.5.3*
