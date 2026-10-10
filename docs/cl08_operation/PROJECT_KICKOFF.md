# PROJECT_KICKOFF.md | DS-CL08-PKF | ISO/IEC 42001:2023 §4 + §8.1 | Template v1.0
# Mandatory before any new project or major feature initiative starts.
# AI (Claude) fills Sections 1-9. Owner reviews + signs Section 10.
# No FID, no code until Section 10 is signed.
# Updated: 2026-05-31

---

## WHY THIS FORM EXISTS

Industry norm (ISO 9001 §4.1, ISO 42001 §4.2, PMI PMBOK): context analysis before architecture.
MediVoice lesson: VN legal requirements (NĐ13/2023, TT21/2019) were discovered mid-development,
causing architecture rework. This form prevents that.

AI model selection lesson: Choosing a model without cost/legal analysis leads to lock-in.
(Example: cloud LLM OK for Canada, illegal for VN if data leaves country.)

---

## SECTION 1: PROBLEM STATEMENT
*AI fills this from owner's brief. Owner corrects.*

| Field | Value |
|---|---|
| Problem | |
| Who has this problem | |
| Quantified pain (time/money/risk) | |
| What happens if not solved | |
| Why now | |

**Owner brief (paste raw input here):**
```
[Andy pastes or dictates the problem description]
```

---

## SECTION 2: TARGET MARKET

| Field | Value |
|---|---|
| Country / Region | e.g. Vietnam / Canada / EU / USA |
| Language(s) | e.g. VI / EN / FR |
| User type | e.g. Doctor / Patient / Restaurant staff |
| Deployment target | Local device / Cloud SaaS / Hybrid |
| Internet requirement | Required / Optional / Offline-capable |
| Scale (users at launch) | 1-10 / 10-1000 / 1000+ |
| Scale (users at 12 months) | |

---

## SECTION 3: LEGAL & REGULATORY SCAN
*AI MUST research and fill this section before any architecture decision.*
*Claude: search current laws for the target market above. Do not assume.*

### 3a. Data Privacy
| Regulation | Applicable? | Key Obligations | Status |
|---|---|---|---|
| Vietnam NĐ13/2023 (PDPA-VN) | if VN user data | Explicit consent, data residency VN, 72h breach report | ☐ N/A / ☐ Applies |
| EU GDPR | if EU user data | Consent, DPA required for processors, right to erasure | ☐ N/A / ☐ Applies |
| Canada PIPEDA | if Canadian user data | Consent, safeguards, breach notification | ☐ N/A / ☐ Applies |
| USA HIPAA | if US medical data | PHI safeguards, BAA with cloud vendors | ☐ N/A / ☐ Applies |
| Other | | | |

### 3b. Domain-specific regulation
| Domain | Regulation | Impact on Architecture |
|---|---|---|
| Medical | VN: Luật KCB 2023, TT21/2019, QĐ5837/BYT | Bệnh án lưu 10 năm, bác sĩ phê duyệt |
| Medical | CA: Health Canada SaMD classification | AI docs assistant ≠ SaMD if Phase 1 |
| Finance | VN: Luật NHNN, NĐ64/2024 | |
| Food/Beverage | VN: Luật ATTP | |
| Other | | |

### 3c. AI-specific regulation
| Regulation | Applicable? | Notes |
|---|---|---|
| EU AI Act (High Risk?) | if EU market | High Risk = medical, education, employment |
| Vietnam AI Circular (draft 2025+) | if VN market | Monitor — not final yet |
| Data residency requirement | per market | VN: data must stay in Vietnam |

### 3d. Regulatory verdict
- **Blocking before launch** (must resolve): ___
- **Non-blocking** (monitor, plan for Phase 2): ___
- **Not applicable**: ___
- **ISO framework to use** (pre-answer for Section 6): ___

---

## SECTION 4: INPUT DATA ASSESSMENT

| Field | Value |
|---|---|
| Data source | Real production / Kaggle / Synthetic / Public dataset / Mixed |
| Dataset name / URL | |
| Data quality | Clean / Noisy / Mixed |
| Volume | < 1k / 1k–100k / > 100k samples |
| Labels | Fully labeled / Unlabeled / Partial |
| Contains PII? | Yes → Section 3 privacy rules apply / No |
| Patient/user consent? | Required + obtained / Not required |
| Licence | CC BY / Apache 2.0 / MIT / Proprietary / Research only |
| Licence allows commercial use? | Yes / No / Unknown |
| Data freshness | Year of collection: ___ |
| Known biases | Language / demographic / regional |

---

## SECTION 5: USE CASE CLASSIFICATION

| Field | Value |
|---|---|
| Primary use case type | Learning/PoC / Internal testing / Production / Industrial |
| End user action | Read-only / Decision support / Autonomous action |
| Criticality | High (medical/finance/safety) / Medium / Low |
| Failure mode tolerance | Silent degradation OK / Must fail loudly |
| Real-time latency | Batch OK / < 5s / < 1s / < 200ms |
| Accuracy requirement | Best-effort / > 90% / > 95% / > 99% |
| Auditability required | Full trace / Summary / None |
| Human-in-loop required | Always / On flag / Never |

---

## SECTION 6: ISO FRAMEWORK SELECTION
*Based on Sections 2–3.*

| Framework | Select | Rationale |
|---|---|---|
| ISO_EU_CA (D:\ISO_framework) — EU AI Act + GDPR + PIPEDA | ☐ | For EU/Canada dual-market products |
| ISO_VN (D:\ISO_VN) — NĐ13/2023 + Bộ Y Tế + Luật ATTT | ☐ | For Vietnam-first products |
| ISO_CA (D:\ISO_CA) — PIPEDA only, no EU AI Act overhead | ☐ | Canada-only, non-medical Phase 1 |
| Hybrid | ☐ | Specify: ___ |

Selected: ___ | Rationale: ___

---

## SECTION 7: 5M RESOURCE PLANNING

### Man (People)
| Role | Person / Resource | Hours estimated |
|---|---|---|
| Owner / Decision maker | Andy Phan | |
| AI developer | Claude (primary) / Human (review) | |
| Domain expert | e.g. Doctor / Accountant / Chef | |
| Legal advisor | Needed? Yes / No | |
| Tester | Automated (pytest) + Claude | |
| External AI reviewers | ChatGPT + Grok per module | |

### Machine (Infrastructure)
| Resource | Spec | Status |
|---|---|---|
| Dev environment | Local Windows 11 / Cloud Colab / Both | |
| GPU required? | Yes (model ≥ 1B) / No | |
| GPU spec needed | e.g. RTX 3080 10GB / A100 | |
| Storage | < 10GB / 10–100GB / > 100GB | |
| Deployment target | Local / HuggingFace Spaces / Docker / Cloud | |
| Network requirement | Offline / LAN / Internet | |

### Method (Process)
| Item | Value |
|---|---|
| Methodology | Agile (sprint) / Waterfall / Single-developer agile |
| FID required for? | All changes > 50 LOC (MediVoice standard) |
| Minor changes | < 20 LOC → direct commit with test |
| Test coverage | 100% pass before commit |
| Review cycle | Per module: ChatGPT + Grok review |
| Deployment method | Manual / CI/CD |

### Money (Budget)
| Item | Estimate | Notes |
|---|---|---|
| AI model API cost | See Section 8 | Per-token or subscription |
| Cloud compute | $___/month | |
| Dataset licence fee | $0 / $___ | |
| GPU hardware (one-time) | $0 / $___ | |
| Total Phase 1 estimate | $___ | |
| Budget approved | Yes / No / TBD | |

### Material (Data & Tools)
| Item | Value |
|---|---|
| Training / fine-tune data | See Section 4 |
| Base model | See Section 8 options |
| Frameworks | PyTorch / HuggingFace Transformers / FastAPI / other |
| External APIs needed | OpenAI / Google / xAI / Anthropic / None |
| Proprietary licences needed | None / ___ |

---

## SECTION 8: SOLUTION OPTIONS — A / B / C
*AI MUST analyze ≥ 3 options. Never propose only one path.*
*Include cost at 1000 users/month unless project is single-user.*

### Option A — [Name: e.g., Cloud LLM API]
| Field | Value |
|---|---|
| Technology | e.g., GPT-4o / Gemini 2.0 Flash / Claude Haiku |
| Typical cost | e.g., $0.15/M input tokens, $0.60/M output → ~$X/month at 1000 users |
| Data leaves device? | Yes |
| Legal — VN | Data must stay VN → **BLOCKED** unless VN data center |
| Legal — CA | BAA/DPA required → check vendor |
| Legal — EU | DPA required → most cloud providers compliant |
| Pros | Fastest, best capability, no GPU, latest models |
| Cons | Recurring cost, data sovereignty risk, internet required |
| Verdict | Best for: learning/PoC / Canada Phase 1 / non-sensitive |

### Option B — [Name: e.g., Local open-source model via Ollama/vLLM]
| Field | Value |
|---|---|
| Technology | e.g., Ollama + Llama 3.1 8B / Qwen2.5 7B / Mistral 7B |
| Typical cost | Free (model weights) + GPU hardware one-time |
| Data leaves device? | No — fully local |
| Legal — VN | Compliant (data stays on device) |
| Legal — CA | Compliant |
| Legal — EU | Compliant |
| Capacity | ~1000 concurrent requests with 1× A100 |
| Pros | No per-token cost, data private, offline capable, VN legal |
| Cons | Lower capability vs frontier, GPU required, maintenance burden |
| Verdict | Best for: production VN medical / high-privacy / offline |

### Option C — [Name: e.g., Hybrid — local first, cloud escalation]
| Field | Value |
|---|---|
| Technology | Local small model → escalate complex cases to cloud API |
| Typical cost | Low (most queries local) + small cloud cost for escalations |
| Data leaves device? | Only complex cases (configurable threshold) |
| Legal | Configurable: VN mode = local only / CA mode = allow escalation |
| Pros | Best cost-to-capability ratio, adaptable |
| Cons | Two maintenance tracks, routing logic complexity |
| Verdict | Best for: scale + mixed markets |

### Recommendation
- **Recommended option**: ___
- **Rationale**: ___
- **Owner decision**: ___

---

## SECTION 9: LATEST TECHNOLOGY SCAN
*AI MUST scan for breakthroughs before finalizing architecture.*
*Claude: search HuggingFace leaderboards, arXiv (last 3 months), GitHub trending in domain.*
*ISO mandate: AI is EMPOWERED to research — this scan is not optional.*

| Category | Current in project | Latest available (date) | Gap? | Action |
|---|---|---|---|---|
| ASR / STT | | e.g. Whisper v3 Turbo / faster-whisper | | |
| NLP / NER (domain) | | e.g. PhoBERT-v2, BioBERT | | |
| Translation | | e.g. SeamlessM4T v2 | | |
| LLM (generation) | | e.g. Gemini 2.0 Flash, Llama 3.3 | | |
| Embedding / retrieval | | | | |
| Domain dataset | | e.g. new medical VN corpus | | |
| Competing products | | | | |

**Scan verdict:**
- [ ] Current stack is up-to-date — no action needed
- [ ] Recommend upgrade: ___ → ___ (estimated effort: ___)
- [ ] New breakthrough found — evaluate before architecture lock: ___

---

## SECTION 10: APPROVAL GATE

All sections must be filled by AI before owner reviews.

| Checkpoint | Status |
|---|---|
| S1: Problem statement clear | ☐ Draft / ✅ Done |
| S2: Target market defined | ☐ / ✅ |
| S3: Legal scan complete — no blocking issue unresolved | ☐ / ✅ |
| S4: Data assessed + licence confirmed | ☐ / ✅ |
| S5: Use case classified | ☐ / ✅ |
| S6: ISO framework selected | ☐ / ✅ |
| S7: 5M resources estimated | ☐ / ✅ |
| S8: ≥ 3 solution options with cost analysis | ☐ / ✅ |
| S9: Latest tech scan done | ☐ / ✅ |
| Owner reviewed all sections | ☐ Pending / ✅ Approved |
| Legal blocker resolved (if any) | ☐ / ✅ / N/A |

**Decision:**
- [ ] APPROVED — proceed to FID
- [ ] CONDITIONAL — resolve before FID: ___
- [ ] REJECTED — reason: ___

Approved by: ___ | Date: ___

---

## PROCESS NOTE FOR CLAUDE

When Andy gives you a new project brief:
1. Immediately create a filled PROJECT_KICKOFF.md from this template
2. Fill S1 from Andy's brief, S2-S9 from your research
3. For S3 (legal): actively search current regulations — do not assume
4. For S8 (options): always present ≥ 3 — never push a single solution
5. For S9 (tech scan): check HuggingFace, arXiv, GitHub trending — current as of today
6. Present completed form to Andy for S10 approval BEFORE writing any FID

This is EMPOWERMENT, not restriction. ISO framework goal: informed decisions, not gatekeeping.

---

*DS-CL08-PKF | PROJECT_KICKOFF v1.0 | ISO/IEC 42001:2023 §4.1 + §8.1 | 2026-05-31*
*Inspired by: ISO 9001 §4.1 context, PMI PMBOK project charter, ISO 42001 §4.2 interested parties*
