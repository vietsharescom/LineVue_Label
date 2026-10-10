# EXCLUSIONS.md
# AIMS Scope Exclusions
# ISO/IEC 42001:2023 Clause 1 -- Scope
# Version: v1.0 | Status: TEMPLATE

---

## PURPOSE

ISO/IEC 42001 allows exclusions when a requirement does not apply.
All exclusions must be justified. Unjustified exclusions invalidate conformance.

---

## EXCLUSION REGISTER

| ISO 42001 Clause | Requirement | Excluded | Justification |
|---|---|---|---|
| A.7.2 | Data management policy | PARTIAL | Data governance Phase 2+ |
| A.8.2 | Supplier policy for AI | **NO (applies)** | External AI / model suppliers are used: OpenAI (GPT, public data only), Meta (SAM 3, own licence), Alibaba Qwen (licence varies by size), Roboflow RF-DETR (Apache-2.0), Mask2Former checkpoint (licence to verify). To be documented at kickoff |
| Template engine | `src/core`, `src/pipeline/p0…p3`, `prompts/`, `config/pipeline/` (LLM-agent pipeline L0_INPUT…L10_OBSERVABILITY) | NOT USED for labeling | LVL labels images; the labeling pipeline is CAL L0–L6 (D:\Auto_Label, used by tag). Template engine kept only so template tests run; `src/governance/human_gate.py` and `src/audit/` may be reused |
| A.9.2 | Acceptable use policy | PARTIAL | End-user policy Phase 2+ |
| A.10.2 | Third-party reporting | YES | No third parties at v1.0 |

---

## EXCLUSION RULES (ISO 42001:2023)

An exclusion is ONLY permitted when:
1. The requirement does not apply to the organization's activities
2. The exclusion does not affect the ability to ensure responsible AI
3. The exclusion is documented and justified here

**CANNOT be excluded:**
- Clause 4 (Context)
- Clause 5 (Leadership)
- Clause 6 (Planning)
- Clause 9 (Performance evaluation)
- Clause 10 (Improvement)

---

## REVIEW

Exclusions reviewed: Per major release
Last reviewed: [DATE]
Reviewed by: [OWNER_NAME]

---

*EXCLUSIONS v1.0 -- [PROJECT_NAME]*
*ISO/IEC 42001:2023 Clause 1*
