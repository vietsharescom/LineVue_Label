# AUDIT_PROGRAMME.md | ISO/IEC 42001:2023 Clause 9.2.2 -- MANDATORY | v1.0

## AUDIT SCHEDULE
| Audit ID | Scope | Frequency | Method | Owner |
|---|---|---|---|---|
| AUD-001 | Pipeline execution correctness | Per release | pytest compliance suite | Audit Lead |
| AUD-002 | FID compliance | Per sprint | Manual review | Architecture Lead |
| AUD-003 | MODULE_CONTRACTS compliance | Quarterly | Code review | Architecture Lead |
| AUD-004 | CHANGELOG completeness | Per commit | session_end.ps1 | CI |
| AUD-005 | ISO 42001 clause coverage | Annually | Document review | System Owner |

## AUDIT CRITERIA
Pass when: KPI-C01=100%, KPI-B01=100%, KPI-C03=100%, no CRITICAL findings open.

## RECORDS
Location: docs/records/ | Format: [CODE]-AUD-[NNN]_[YYYYMMDD].md

*AUDIT_PROGRAMME v1.0 | ISO/IEC 42001:2023 Clause 9.2.2*
