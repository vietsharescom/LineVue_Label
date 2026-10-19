# LVL-RPT-016 (EN) — Summary of consultations on LineVue Stage 0 (Pilot · Grok · GPT): what to do next, what to drop, why
ID: LVL-RPT-016 | Version: v0.1 | Status: DRAFT | Date: 2026-10-17 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: SRS-P1-002 · SRS-CS-005 / 007 · owner #714 / #724 ("listen to the consultants before planning", "use the latest external numbers") · #728 / #729 · LVL-CONS-025 v1.0 (questions §1, comparison §2, synthesis §3; verbatim answers) · LVL-RPT-015 v0.14 · LVL-EXP-029 v1.1 · FID-011 v3.1 · owner decision #634 (Stage 0 Qwen + SAM 3 only)
Reader: owner (internal). Internal numbers = V0 (read from EXP `results/`); external research numbers = **V1** (Claude read the original pages 2026-10-17); consultant opinions without sources = V3.

## 0. Summary
| Question | Answer |
|---|---|
| Asked | 13 questions (measurement · finding · mask drawing · naming · gold · upper bound · 3 next tasks) on zero-shot LineVue Stage 0, requiring the latest research |
| Who answered | **Pilot** (opinion, no sources) · **Grok** (on format, 2 sources with links) · **GPT** (on format, 7 sources, separates lab benchmarks from cables) |
| Agreement 3 / 3 | (1) **Measure first**: check whether AUROC 0.71 is artificial + a human-circled location set before any optimisation · (2) **Split 3 problems** Detect → Localize → Name, **name last** · (3) **Postpone** p(yes), text corpus, combined LLM, masks with names |
| Most important finding | **CableInspect-AD** (NeurIPS 2024) = the project's Hydro dataset; the paper: **Enhanced-PatchCore F1 beats every VLM except CogVLM-17B** (V1) → in the cable domain, "compare with good images" (AD) matches the largest VLM and beats small VLMs |
| Main disagreement | Task 2: more tokens for Qwen (Pilot) · switch to DINOv2 / EfficientAD (Grok) · **compare 3 "eyes" under one protocol** (GPT) |
| Proposal | 3 tasks: **audit 0.71 + location set** → **compare 3 "eyes"** (Qwen-kNN / PatchCore / EfficientAD) → **controlled SAM 3** (Hydro first) — **waiting for owner approval** (touches decision #634, FID-011 §6) |

## 1. Context — why consult
After 8 Stage 0 experiments on LineVue (RPT-015), the best is **AUROC 0.71** (cable separation + comparison with good images, dev number); location only eyeballed on 5 images; **no defect name produced yet**. The owner and Claude listed ~20 directions (tables M / F / S / N / G / T in CONS-025 §1.6). Owner (#714 / #724): **no more trials until the consultants are heard**, and they must use external research.

## 2. Comparison of the 3 sources by question
| Group | Question | Pilot | Grok | GPT | Conclusion |
|---|---|---|---|---|---|
| A Measure | Q1 measure first? | M1 → M2 (30–50 images) | yes, **25–40 images**, Pointing Game + PRO | yes, 30–50 images **≥ 20 groups**, **pointing hit per group** (main), location FP on good images | **3 / 3 agree** |
| | Q2 is AUROC artificial? | — | run, cable position, grey border, lighting | + **label × run table**, **background-only baseline**, AUROC per run, selection bias | extended M1 |
| B Find | Q3 more tokens | **priority** (tight crop + enlarge) | worth trying, **keep a 10–15 px margin** | not alone; **multi-scale with margin** first, ×2 later | keep margins; ablation |
| | Q4 memory | focus on F4 (adjacent frames) | F4 risky | F4 only a secondary test | **2 / 3**: not the main memory |
| | Q5 p(yes) / 2 images | — | drop p(yes), keep 2 images | both small tests only; reverse order | **lower priority of p(yes)** |
| | Q6 which "eye" | — | DINOv2 / EfficientAD | **PatchCore + EfficientAD first**, DINOv2 later; Qwen keeps the naming role | 2 / 2 sources with a view: Qwen is not the best "eye" |
| C Draw | Q7 SAM 3 | — | point → box + smallest mask + negative point | **combined** (heat-map peak → SAM 3), rank masks by location score; flag `mask_unreliable` | S1 baseline + combined |
| D Name | Q8–Q10 | **lower** naming, drop corpus | N4 clustering + N1; corpus not a pillar; postpone N5 | N4 + N1; **postpone** corpus until a taxonomy exists; postpone N5 | **3 / 3 lower / postpone** |
| E Gold | Q11 human-labeled set | M2 30–50 images | **yes**, 40–60 images, relabel 15–20 % | **yes**, "diagnostic set", ≥ 20 groups, include a random sample, relabel 10–20 % | **3 / 3** needed; owner decides |
| | Q12 large VLM as ceiling | — | yes | conditional (budget, locked prompt, held-out) | owner decides (cost) |
| F | Q13 3 tasks | M1 → M2 → F1 | M1 + M2 → F5 → S1 + N1 | audit + M2 → **compare 3 "eyes"** → SAM 3 + correction time | see §5 |
| | (missing) | **time KPI** (minutes / image) | — | CVAT correction time | add the KPI |

## 3. External research evidence (Claude checked the original pages — V1)
| Source | Year / venue | Checked numbers | Domain | Meaning for LineVue |
|---|---|---|---|---|
| **CableInspect-AD** (Mila + Hydro-Québec) | NeurIPS 2024 | 4,798 images, 6,023 anomalies (image / pixel / box); "models struggle to detect all anomalies"; **Enhanced-PatchCore F1 > every VLM except CogVLM-17B** | **power cable, robot** (= hydro_sim) | closest; specialised AD strong on cables |
| PatchCore (Roth et al.) | CVPR 2022 | image AUROC "up to 99.6%" MVTec AD | lab | standard for "good images only" |
| AnomalyDINO (Damm et al.) | WACV 2025 (oral) | 1-shot MVTec-AD AUROC 93.1 → **96.6 %** | lab | DINOv2 + kNN, no training |
| WinCLIP (Jeong et al.) | CVPR 2023 | zero-shot 91.8 % / 85.1 % (MVTec), 78.1 % / 79.6 % (VisA) | lab | text CLIP; weaker on hard data |
| Qwen3-VL Technical Report | arXiv:2511.21631, 2025 | (architecture) | — | source for the token mechanism |
| EfficientAD (Batzner et al.) | WACV 2024 | ~2 ms (in the paper) — **not checked** | lab | light, fits 6 GB |
| SAM 3 (Carion et al.) | 2025 | (segments from text / box / click prompts) — numbers not checked | — | SAM 3 draws from a prompt, **does not find defects by itself** |
**Limitation (GPT, agreed):** no independent benchmark matches LineVue conditions (outdoor stranded cable, ~20 px marks, noisy `good` / `anomaly` labels) → **no external basis to promise** AUROC / location / mask numbers on LineVue in advance.

## 4. Where we may be wrong (merged from the 3 sources)
1. **0.71 is not yet trustworthy:** may come from run / background / cable position / grey border, plus selection bias (~10 settings on the same dev set) — bootstrap does not fix this.
2. **The Qwen "eye"** is trained to align images with text → weaker than self-supervised encoders / specialised AD for surface marks (Grok; consistent with CableInspect-AD).
3. **Expecting too much of "Qwen + SAM 3 only"** to find, localise, draw and name (Grok, GPT).
4. **"The prompt does not help"** is overstated — the prompt cannot recover lost detail, but the decoder still interprets the retained features (GPT) → wording in RPT-015 §5a to fix.
5. **Naming too early** — reliable regions are needed first (3 / 3).
6. **`good` ≠ "confirmed normal"** — report "FP against the client's good label" (GPT).
7. Leakage checks by frame group **do not prove independence** by physical defect / run (GPT).

## 5. Proposal (Claude's synthesis — **not approved, not run**)
| # | Task | Problem | Why | Needs |
|---|---|---|---|---|
| 1 | **Audit 0.71 + location set:** M1 "mask only" + label × run table + background-only baseline + AUROC per run; owner circles **30–60 images, ≥ 20 groups** (with a random sample, `uncertain` / `not_visible`, **timed**); main metric **pointing hit per group** | Detect + Localize (measure) | 3 / 3 sources | owner: circling; decision (b) |
| 2 | **Compare 3 "eyes"** on cable-separated images, same 586-good-image memory / same `train_dev` / same metrics: Qwen-kNN (B2b) · **PatchCore** · **EfficientAD** (anomalib 2.7.0 installed); Qwen branch adds a multi-scale-with-margin ablation | Detect + Localize | GPT; resolves Pilot / Grok disagreement; CableInspect-AD | owner decision (a) — outside #634 |
| 3 | **Controlled SAM 3:** Hydro first (gold masks) — point → box G0–G3 + combined heat-map peak → SAM 3, rank masks by location score; mask IoU + clDice + **correction time**; flag `mask_unreliable` | Localize → mask | Grok + GPT | revise EXP-025 |
| — | **Postpone:** p(yes) (F2), text corpus / combined LLM (N2 / N3 — EXP-029 only notes 4B writes more varied text than 2B), masks with names (N5), adjacent-frame memory (F4 as main memory), mask first (S2 — secondary ablation only) | | 2–3 / 3 sources | — |
| — | **Naming** = cluster regions (N4) + Qwen describes enlarged tiles (N1), **after** tasks 1–3 succeed | Name | 3 / 3 | — |

**Owner decisions needed:**
- **(a)** Run PatchCore / EfficientAD as **research baselines** (product pipeline stays Qwen + SAM 3, #634 unchanged) — or change #634?
- **(b)** The hand-circled set: call it a **"location diagnostic set"** (not gold, FID-011 §6 unchanged) — or change FID-011 §6 to allow non-expert human gold?
- **(c)** Approve the 3 tasks in §5 order → Claude writes FID / README, owner approves, then run.
- **(d)** Large-VLM ceiling (costs money) — after task 1, or not at all?

## 6. Limitations of this synthesis
- All 3 sources are AI; Pilot gives no sources → opinion; Grok / GPT cite sources but most external evidence is from **lab** settings.
- **5 / 7** sources checked V1 (EfficientAD, SAM 3 numbers not checked); the full CableInspect-AD paper (AD vs VLM table) not yet read — read before writing the FID for task 2.
- Licences not reviewed: SAM License (commercial / client delivery), DINOv2 weights, PatchCore backbone.

## 7. History
| Version | Date | Change |
|---|---|---|
| v0.1 | 2026-10-17 | First version — owner #728 / #729: synthesis of CONS-025 v1.0 (3 sources), comparison by question, 7 external sources (5 checked V1), 7 possible errors, 3 proposed tasks + 4 owner decisions |
