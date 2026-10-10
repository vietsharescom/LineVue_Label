# APPLICABILITY.md
# AI Management System -- Applicability Statement
# ISO/IEC 42001:2023 Clause 1 -- Scope
# Version: v1.0 | Status: TEMPLATE

---

## 1. STANDARD APPLICABILITY

This document records how ISO/IEC 42001:2023 applies to [PROJECT_NAME].

ISO/IEC 42001:2023 specifies requirements for:
- Establishing an AI Management System (AIMS)
- Implementing responsible development and use of AI systems
- Continually improving AI governance

This standard applies to ANY organization that:
- Develops, provides, or uses AI systems
- Seeks to demonstrate responsible AI management

---

## 2. APPLICABILITY TO [PROJECT_NAME]

| ISO 42001 Requirement | Applicable | How Applied |
|---|---|---|
| Establishing AIMS | YES | This framework is the AIMS |
| AI Policy | YES | docs/cl05_leadership/AI_POLICY.md |
| Risk Management | YES | docs/cl06_planning/RISK_REGISTER.md |
| AI System Lifecycle | YES | Pipeline L0-L10 |
| Internal Audit | YES | RuntimeAuditHook + test suite |
| Management Review | YES | docs/cl09_evaluation/MANAGEMENT_REVIEW.md |
| Continual Improvement | YES | docs/cl10_improvement/ |

---

## 3. ORGANIZATION TYPE

[PROJECT_NAME] is a:
- [ ] AI system developer (builds AI systems)
- [ ] AI system provider (offers AI as a service)
- [ ] AI system user (uses AI in operations)
- [ ] All of the above

---

## 4. AI SYSTEM CLASSIFICATION (EU AI Act Reference)

| Risk Category | Description | Applicable |
|---|---|---|
| Unacceptable risk | Prohibited AI | NO |
| High risk | Regulated AI (healthcare, transport, etc.) | [YES/NO] |
| Limited risk | Transparency obligations | [YES/NO] |
| Minimal risk | General AI applications | [YES/NO] |

Classification: [CATEGORY] -- [Justification]

---

*APPLICABILITY v1.0 -- [PROJECT_NAME]*
*ISO/IEC 42001:2023 Clause 1*
