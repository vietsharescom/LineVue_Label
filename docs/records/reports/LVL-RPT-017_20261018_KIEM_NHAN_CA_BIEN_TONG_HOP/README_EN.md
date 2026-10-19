# LVL-RPT-017 (EN) — LineVue Stage 0 after FID-012 P1 + FID-013 round 1: detector results, mixed labels / edge cases, proposed label audit + gold process, conflicts and sequence
ID: LVL-RPT-017 | Version: v0.3 | Status: DRAFT | Date: 2026-10-18 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: LVL-EXP-030 v1.2 · LVL-EXP-031 · LVL-EXP-032 v1.1 · LVL-EXP-033 (plan) · LVL-CONS-030 · owner source 2026-10-18 (label audit / gold / edge cases) · FID-012 v1.1 · FID-013 v0.7 · SRS-CS-002 / 003 · decisions 38 / 39 / 40 / 41 · owner #772–#791
Owner: Andy Phan | Author: Claude | Reader: owner (decision) | Figures: `fig_rpt017.py`

## 0. Summary (1-minute read)
| Question | Answer |
|---|---|
| Tried | 3 experiments on the same `train_dev` 296 images, main metric **within-run AUROC** (decision 39): EXP-030 (baseline + audit), EXP-032 (Qwen-kNN 4 crop / zoom variants), EXP-031 (DINOv2, PatchCore, AnomalyCLIP) |
| Main result | Qwen-kNN baseline **0.612** → cable tile ×2 (C2) **0.721**; **DINOv2-small 0.746 (cable tile) / 0.845 (full frame)**; **AnomalyCLIP zero-shot 0.757**; **PatchCore 0.778** (VRAM above 6 GB). FP on good images drops from 24.5 % to 3–18 % |
| Reading | (1) smaller tokens → Qwen sees subtle defects better; (2) **changing the encoder (DINOv2) helps more than zooming Qwen**; (3) zero-shot already beats the Qwen-kNN baseline. Only **5 / 14 runs** have both labels → wide CIs, chosen on dev — **indicative, not conclusive** |
| New problem (owner) | Client labels **mix** good / anomaly without the client knowing; many defects are **subtle**; the client only has **verbal descriptions** — the real challenge of industrial data |
| Proposal | **Label-audit scan** of `train_fit` + `train_dev` with 3 independent models → 4 groups → a person reviews Keep / Move / Uncertain + edge-case tags → **audited set** (train), **gold** (separate, never trained), **edge-case set** (scored separately). **`hold` + `inspection_14` locked** |
| Conflicts | 3, all manageable: SRS-CS-003 (gold never trained → two separate sets) · FID-012 P1 selection rule needs P0b (→ revise FID-012) · bias of the flagging model (→ several models, blind samples, report original / audited labels) |
| Owner decisions | 5 items — §8 |

## 1. Context
- LineVue v1, 2,230 images, split by physical group (v4): `train_fit` 1,283 (586 good / 697 anomaly) · `train_dev` 296 (139 / 157, 14 runs) · `hold` 424 (validation, never scored) · `inspection_14` 226 (exam, locked).
- EXP-030: knowing only "which run the image belongs to" (without looking at the image) gives pooled AUROC **0.843** → labels are tied to runs → **decision 39**: main metric = within-run AUROC (defect vs good images **of the same run**).
- Main pipeline (FID-012): detector → region grouping → SAM 3 mask → Qwen names → person fixes in CVAT. FID-013: other detectors as benchmarks.

## 2. Detector results (V0 — `results/metrics.json` of EXP-031 / 032)
![Figure 1 — every detector tried on the same set](figs/rpt017_detectors.png)
| Detector | Input | Within-run AUROC (CI) | Δ vs baseline (paired CI) | FP good | Time 880 images |
|---|---|---|---|---|---|
| Qwen-kNN A (baseline, EXP-030) | full frame | 0.612 (0.514–0.736) | — | 24.5 % | — |
| Qwen-kNN C1 (EXP-032) | cable tile 357 px | 0.644 (0.509–0.749) | +0.032 (−0.088 → +0.108) | 2.9 % | 133 s |
| Qwen-kNN **C2** (EXP-032) | cable tile **zoomed ×2** | **0.721** (0.636–0.808) | +0.109 (−0.026 → +0.205) | 7.9 % | 1,029 s |
| DINOv2-small (EXP-031) | cable tile | 0.746 (0.663–0.909) | +0.134 (+0.072 → +0.240) | 18.0 % | 89 s |
| **DINOv2-small** (EXP-031, secondary) | **full frame** | **0.845** (0.784–0.959) | **+0.233** (+0.166 → +0.325) | 7.2 % | 129 s |
| **AnomalyCLIP** zero-shot (EXP-031) | cable tile 518 | 0.757 (0.662–0.867) | +0.145 (+0.020 → +0.257) | 7.2 % | 1,084 s |
| **PatchCore WRN50** (EXP-031) | cable tile 256 | **0.778** (0.700–0.887) | +0.166 (+0.077 → +0.257) | 22.3 % | 1,819 s (VRAM 8 GB — overflow) |
(B1 0.586 · B1-tight 0.680 — EXP-032 §4.3.)

## 3. Meaning
1. **Token resolution matters for Qwen**: a token covers ~46 px of the original (A) → ~32 px (C1) → ~16 px (C2); AUROC 0.612 → 0.644 → 0.721. Subtle defects are "diluted" in large tokens.
2. **The encoder matters more**: DINOv2-small without zoom already reaches 0.746 / 0.845 — suggesting the Qwen "eye" (image–text alignment) is not optimal for small anomalies. Not isolated (different input size, grid).
3. **AnomalyCLIP uses no LineVue images** yet reaches 0.757 → fits the new-client case without good images, and is **independent of mixed labels** (important for §4).
4. **Tight cable cropping cuts FP sharply** (24.5 % → 3–8 %): the full frame looks "unusual" because of background / borders.
5. Limitations: only 5 runs with both labels; client labels may be mixed; location **not scored** (no P0b yet).

## 4. New problem: mixed labels + edge cases (owner #772–#784)
- The client mixed images between the 2 folders without knowing; many differences are very subtle; the client has only descriptions. Two goals: **find mislabeled images** and **keep real edge cases** (subtle true defects, valid variations of good) — the client's main challenge.
- An image flagged by a model is **not assumed mislabeled**; a person chooses **Keep Original / Move / Uncertain**.

![Figure 2 — proposed process](figs/rpt017_flow.png)
| Step | Content |
|---|---|
| Scope | only `train_fit` + `train_dev`; `hold` / `inspection_14` not scanned / viewed / edited; both original folders untouched, decisions written to a separate file |
| Scan | 3 models of different families (proposal: DINOv2 full frame + AnomalyCLIP + PatchCore or Qwen-C2), **out-of-fold** (memory excludes the run / group of the scored image), compared **within run** |
| 4 groups | (1) agree with the label → random check 5–10 % · (2) agree against the label → review first · (3) disagree / overlap → edge case · (4) uncertain |
| Review | in batches, ranked by suspicion, ~10 % random blind images mixed in; Keep / Move / Uncertain + edge-case tag; on anomaly images also circle the location (merges P0b) |
| Output | **audited set** (train / memory) · **gold** separate, never trained · **edge-case set** scored separately · Move rate (label noise) / Uncertain rate (ambiguous to people) |
| Reporting | every number on **original labels v4 and audited labels v5**; the final objective number = scored **once** on `hold` |
Experiment plan: **EXP-033** (draft). External consultation: **CONS-030** (8 questions with sources).

## 5. Is this James's intent?
- James's slides (SRS SL1 / SL2) **include human review**: gold labeled by people, scores every model, **never trained on** (SL1-2, SL1-b) · people fix VLM + SAM 3 drafts in CVAT (Stage 1) · a new model is kept only if better on gold (Stage 2).
- There is **no** step auditing the client's image-level labels → this is an **addition**, serving the slides' goal (trustworthy gold, people only look where needed).
- **Position:** **after splitting** (group split independent of labels) and **after locking `hold` / test** — not in EDA before splitting (would touch `hold`). Standard design for industrial clients: EDA → group split + lock hold / test → **audit the train part's labels** → Stage 0 → James's two-stage loop.

## 6. Conflicts with the current pipeline / experiments
| Item | Conflict? | Handling |
|---|---|---|
| SRS-CS-003 "gold is never trained on" | **yes** if the scanned set is called gold | separate **audited set** (train) ↔ **gold** (scoring only) |
| FID-012 §3.6 P1 selection by 3 rules (rule 3 = pointing on P0b) | **yes** — P0b moved after the label audit (#788) | revise FID-012 (§7 option B) |
| sha256 lock v4 in EXP-031 / 032 | no | v4 numbers kept; audited labels = v5, new EXP |
| Decision 39 within-run AUROC | no — beneficial | fixing labels may increase the number of runs with both labels (now 5 / 14) |
| `hold` / `inspection_14` | no | untouched (#778) |
| Bias (the flagging model scored on the labels it suggested) | **risk** | 3 models, random blind samples, report v4 / v5, final number on `hold` |
| Earlier experiments (EXP-017 … 032) | no | still valid, read as "on client labels v4" |

## 7. How FID-012 is completed
FID-012 v1.1: choosing P1 needs rule 3 (pointing on **P0b circled by the owner**) → P2b, P3, V follow. With the label audit inserted before P0b:
| | A. Keep FID-012 | **B. Revise FID-012 → v1.2 (proposed)** |
|---|---|---|
| P0b | owner circles now (labels unaudited, many `not_visible`) | merged into the EXP-033 review batch |
| Choose P1 | all 3 rules | **provisionally C2** (passes rules 1 + 2, best Qwen); rule 3 after the review batch |
| P2b / P3 | after choosing | run now with provisional C2 (marked "provisional") |
| V (`hold`) | after P2 | last, after confirmation |
Also proposed: **use the best setting of each model** for all further work (fewer factors): Qwen = **C2**, DINOv2 = **full frame**, AnomalyCLIP = cable tile; no more variants on dev (C3 ×4 only if the owner revises the FID, after measuring mark size from P0b — #786).

## 7b. Two ways to use the new detectors — decision 42 (owner #797)
| | Way 1 — **now** | Way 2 — **improvement option** |
|---|---|---|
| What DINOv2 / AnomalyCLIP / PatchCore do | only in the **data-cleaning step** (FID-014): find images suspected of mixed labels + edge cases for review | the **finding step** → score / region → SAM 3 mask → Qwen names |
| James's pipeline (Qwen finds → SAM 3 → person fixes in CVAT → train project model) | **unchanged**, benefits: clean good memory, trustworthy gold | finding step changed; Qwen + SAM 3 remain |
| Conflict | none | departs from SRS-CS-005 "**VLM** finds items" → needs **James's agreement** + a new FID |
| Candidates (EXP-031, dev within-run AUROC) | — | DINOv2-small 0.845 (full frame) / 0.746 (cable tile) · AnomalyCLIP zero-shot 0.757 (needs no good images — fits new clients) · PatchCore WRN50 0.778 · vs Qwen-kNN C2 0.721 |
| Evidence needed before proposing | — | **end-to-end under the same conditions**: each detector → SAM 3 (pointing + mask on locations circled in the FID-014 review); cost / image; licence (decision 40) |
**Question for James (added to the draft email PA-023):** "With data that has only image-level good / anomaly labels and very subtle defects, Qwen-kNN reaches within-run AUROC 0.61–0.72, while anomaly detectors (DINOv2 0.85, zero-shot AnomalyCLIP 0.76) score higher on the same set. Would you accept a non-VLM detector in the finding step (SAM 3 still draws masks, Qwen still names) as an improvement option? What was the original reason for choosing Qwen + SAM 3, so that we keep to it?"

## 8. Sequence + owner decisions
| # | Task | Who | Depends on |
|---|---|---|---|
| 1 | Report EXP-031 (PatchCore done) | Claude | today |
| 2 | **Decide: FID-012 A / B** (#790) + **fix the best setting / set of 3 models** (#789) | **owner** | — |
| 3 | **Send CONS-030** → Claude compares → **FID-014** (label audit + gold + edge cases) | **owner** sends / approves | — |
| 4 | **Approve EXP-033** → 3-model scan → review queue | owner approves, Claude runs | FID-014 approved |
| 5 | First review batch (merged with P0b) | **owner** | after 4 |
| 6 | Clean good memory → re-score P1 / FID-013 on v4 + v5 + pointing | Claude | after 5 |
| 7 | FID-012 P2a (Hydro) — in parallel, independent | Claude | now |
| 8 | P2b → P3 → V (`hold` once) | Claude, owner opens the gate | after 6 |
Owner also decides: C3 (#786) · whether to do P0c (touches `hold`, blind circling) · commit.

## 9. History
| Version | Date | Change |
|---|---|---|
| v0.3 | 2026-10-18 | PatchCore numbers filled in (EXP-031 done: 0.778, VRAM 8 GB) + Figure 1 redrawn |
| v0.2 | 2026-10-18 | Owner #797: §7b two ways (decision 42) + draft question for James |
| v0.1 | 2026-10-18 | Owner #791: synthesis of EXP-030 / 031 / 032 + discussion #772–#790 + 2 figures; EXP-033 plan |
