# LVL-RPT-019 (EN) — LVL project summary to 19 Oct 2026: brief · work done · key numbers · single-user pipeline · gaps · discussion points
ID: LVL-RPT-019 | Version: v0.3 | Status: DRAFT | Date: 2026-10-19 | Language: English translation of the Vietnamese report (`README.md`)
Owner: Andy Phan | Author: Claude | Numbers: measured from project files (V0) unless marked otherwise

> This file is Part I. The English Word file `LVL-RPT-019_BAO_CAO_TONG_DU_AN_v0.3_EN.docx` is full: Part I + Part II (earlier summary reports RPT-004 / 011 / 012 / 014 / 015 / 016 / 017, from each folder's `README_EN.md`) + Part III (every experiment, summary table + main figures, `PART3_EN.md`).

## 0. One-page summary
| Question | Answer |
|---|---|
| Brief | Two linked topics: **(1) Auto-labeling** — slides 1–2 (cold start per class → two-stage labeling loop with a project-specific pre-label model), tested on the public **Hydro** cable dataset · **(2) LineVue** — slide 3 (real client data, 2,241 images; local Qwen; single-user pipeline). The project builds its own approach where the brief leaves details open |
| Hydro (7 expert classes) | Full loop **in experiments**: SAM 3 masks from expert boxes (welded IoU 0.70) · zero-shot Qwen weak (F1 ≤ 0.25 on 6 / 7 classes; welded 4B point 0.79) · **project pre-label model (Stage 2)** class-aware box F1 **0.64–0.66** (3 seeds, kept) · ~200 images / class for enough labels |
| LineVue (client data, no classes yet) | Qwen asked in text is **near chance** (EXP-017 / 018 / 036) · **DINOv2 compared to good images** separates defect images best: within-run AUROC **0.845** (EXP-031) · no classes, no gold, **defect location not yet measured** |
| Single-user pipeline | **FID-008 v1.0 approved** (reviewed twice by Pilot · Grok · GPT) · code `stage1.py` + `pipeline.py` (36 tests) · **ran for real in CVAT**: batches p10c (3 frames) + b001 (17 frames) → verified labels stored — **first end-to-end Stage 1 loop** |
| Deploy (ADD-11a / 11b) | **11a technical end-to-end: Stage 1 done, Stage 2 inside the pipeline not yet run** (train + keep model needs GPU + experiment plan P12) · 11b model evidence: pooled only; per class INSUFFICIENT (few gold units) |
| Biggest weakness | **Drafts from small VLMs** (Qwen 2B / 4B) — point at the wrong place, SAM 3 then masks the whole cable; on LineVue they do not find defects when asked openly |
| Most important next steps | (1) Stage 2 inside the pipeline (P12) · (2) LineVue **W6**: DINOv2 → suspicious region → box → SAM 3 · (3) measure **draft-correction effort vs drawing from scratch** (FID-006 step 3 = the auto-labeling KPI) |

## 1. Earlier summary reports (reviewed 19 Oct)
| Report | Scope | Version | Status |
|---|---|---|---|
| RPT-001 | end-to-end pipeline diagram | v0.1 (11 Oct) | outdated — before any experiment |
| RPT-004 | project flow + data | v0.6 (13 Oct) | outdated — no LineVue |
| RPT-011 | **Hydro experiment summary** (Word) | v0.9 (16 Oct) | valid for Hydro EXP-001 → 014 |
| RPT-015 | **LineVue Stage 0** Qwen + SAM 3 (Word, many figures) | v0.14 (17 Oct) | stops at 17 Oct |
| RPT-017 | label audit / edge cases LineVue | v0.3 (18 Oct) | valid |
| RPT-018 | **ledger** — auto-generated pipeline map | v1.1 (19 Oct) | current — source of numbers here |
No earlier report covered **the whole project**; RPT-019 fills that gap. Copies of the latest Word file of each are in `bao_cao_tong_cu/`.

## 2. Brief and interpretation (quoted from the slides)
- **Slide 1 — Cold start:** *"first labels for a new class"*; *"Runs once per class, per project. Client data is never pooled, so every project starts here. Classes join the loop at different times."*; box 1 *"Define class — Type, anchors, prompts"* (the three items are **not defined** in the brief — open question OPN-09; the project uses type = box + point and anchors = example images; no prompt format is given — every prompt in the experiments was written by the project); box 4 *"Box prompt → mask → OBB"*.
- **Slide 2 — Labeling loop:** Stage 1 VLM + SAM 3 drafts → people fix in CVAT → "enough labels?" · Stage 2 *"pre-label model drafts, retrained as verified labels grow"* · *"Kept if better on the gold set"*. Keywords: **labels / pre-label / verified** → an **auto-labeling system** that saves human labeling effort.
- **Slide 3 — LineVue:** GPT test on ~50 images (now **turned into a 50-image handover test**, decision 65) · local Qwen + box comparison with proprietary models · build the single-user pipeline.
- **Project owner's view:** a client brings any data without knowing the defect types → **step 1** locate each defect precisely with a mask (type not needed yet) · **step 2** identify the type (contamination / deposit / corrosion …) for repair. This sits **before box 1** of slide 1 (a discovery stage) and lets the auto-labeling platform serve clients who cannot define classes up front.
![The three slides (9 Oct)](../../source/20261009_james_slides/all.jpg)

## 3. Hydro — auto-labeling topic (7 expert classes, internal use, CC BY-NC-SA 4.0)
| Slide step | Main result | EXP |
|---|---|---|
| Gold + data split | gold v2, 289 frames frozen · split v3 | FID-003 / 009 |
| VLM finds items | zero-shot Qwen per class weak: pooled box 4B 30.5 / 2B 33.3; long / thin defects ~0 · asking once (no class) precision 0.60–0.66 > asking 7 times 0.13–0.17 | EXP-001 / 002 / 004 / 014 |
| SAM 3 masks | from **expert boxes**: IoU welded 0.70 · deposit 0.62 · broken 0.61 … bent 0.36 · spaced 0.28 · **box > point** as SAM 3 prompt (gold B0 0.420 vs P0 0.271) | EXP-003 / 006 / 025 |
| Good enough? | owner said YES for all 7 classes, recorded | FID-005 |
| Stage 1 drafts | Qwen + SAM 3 drafts on 20 dev frames: **0 accepted as-is**, mostly deleting extra drafts; only **welded 4B point** useful (F1 0.79) | EXP-005 / 008 / 011 |
| **Stage 2 project model** | RF-DETR 7 classes: class-aware box F1 **0.641–0.655** (3 seeds, kept, pooled) · per class welded 0.89 · spaced 0.83 · broken 0.75 · deposit 0.62 · crushed 0.55 · long scratch 0.18 · bent 0.00 | EXP-010 |
| Enough labels? | pooled 7 classes reach 0.9 × EXP-010 at ~200 images / class; spaced ~100 | EXP-012 / 013 |
| Class-name suggestion | example images (anchors) top-1 0.70 / top-3 0.90 on reference regions · voting per physical defect 0.6 → 0.888 correct | EXP-034 / 035 |
![Stage 2 — F1 per class (EXP-010)](../../../../experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/figs/fig1_per_class.png)
![Learning curve: images per class → F1 (EXP-012)](../../../../experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/figs/fig1_curve_aggregate.png)
**Comment:** the goal of the slides (a project model that drafts well) **is reached on Hydro** once expert labels exist; the weak link is the **initial zero-shot drafts** (Stage 1) — exactly what the project model replaces.

## 4. LineVue — real client data (2,230 clean images, client image-level labels good / anomaly, no classes)
| Approach | Main result | EXP |
|---|---|---|
| Qwen asked in text (point / box, client prompt, open prompt) | near chance: point TPR − FPR 0.27; client prompt Youden 0.05 / open 0.12; **owner-style prompt (find + name, box → SAM 3)**: flags **20 / 20** images (P 0.50 · R 1.00), boxes cover the whole cable (11) or bolts / support bar (6) | EXP-017 / 018 / **036** |
| Qwen visual features vs good images (kNN) | best cable crop + background replacement AUROC 0.71; within-run 0.612 → C2 0.721 | EXP-021 → 024 / 030 / 032 |
| **Text-free detectors** | **DINOv2 full frame within-run AUROC 0.845** · PatchCore 0.778 · AnomalyCLIP 0.757 | EXP-031 |
| Cable segmentation (S0) | 882 + 572 images with cable mask | EXP-022 / 033 |
| Client-label audit + gold | roles locked, sealed scores `d1c322ab`; batch 0 CVAT tasks 26 / 27 waiting for review | EXP-033 |
| Defect location / name | **not measured yet** (needs reference regions from batch 0) · no class card yet | — |
![EXP-031: four detectors (within-run AUROC)](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/figs/e31_results.png)
![EXP-036: owner-style prompt — Qwen box (yellow) + SAM 3 mask (purple) + name](../../../../experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/figs/exp036_20_anh.png)
**Comment:** the owner's order of thinking (locate → mask → name) is right; **the tool for step 1 must be a text-free detector** (DINOv2 inside the cable region), not Qwen. Naming via example images + class card, confirmed by a person. The link **W6** (suspicious region → box → SAM 3) is not built yet.

## 5. Single-user pipeline (P1-005 / 006) — new 18–19 Oct
- **FID-008 v1.0 approved:** one command `python -m lvl.pipeline <project> <step>`, 15 steps following the slides, remembers state **per class**, stops where a person must decide, 3 draft sources (Hydro Qwen + SAM 3 · Stage 2 model · LineVue Stage 0 — currently `blocked`), separates experiment events / pipeline events / imported expert labels.
- **Code:** `stage1.py` (FID-006 T1–T9) + `pipeline.py` (P1–P11) + class-card evidence gates — 36 tests; whole project **348 tests pass**.
- **Run for real in CVAT (Hydro, class welded):**

| Batch | Frames | Result |
|---|---|---|
| p10c (task 28) | 3 | round-trip 3 / 3 masks pixel-identical · owner corrected in 30 min · checklist correctly blocked a missing tag · 2 welded labels + 1 confirmed clean frame |
| b001 (task 29) | 17 | owner 10 min (~35 s / frame) · **2B drafts wrong 16 / 16** (12 whole-cable masks, 4 confused with deposit / scratch) · owner agreed with expert labels 16 / 17 · injected wrong draft deleted 1 / 1 |

- **Key finding:** a **point** prompt to SAM 3 + the rule "pick the highest-scoring mask" often selects **the whole cable** (known since EXP-003 / 008: one correct point → IoU 0.08). The slide specifies **box → SAM 3**.

## 6. Status against Phase 1 (slide 3)
| Requirement | Status |
|---|---|
| P1-001 GPT on ~50 LineVue images | **changed → 50-image handover test**: 25 good + 25 anomaly blind-selected from the locked test split, run only at handover |
| P1-002 local Qwen | ✅ Hydro + LineVue |
| P1-003 local performance | ⚠️ numbers scattered (e.g. Qwen 4B ~3 s / image, 3.6 GB) — automatic summary table not built |
| P1-004 Qwen box vs proprietary model | ✅ Hydro (Qwen 2B 30.6 vs GPT-6 Astra 72.1, EXP-001) |
| P1-005 single-user pipeline | ⚠️ FID-008 + code + Stage 1 run for real; Stage 2 inside the pipeline not yet |
| P1-006 core labeling loop | ⚠️ Stage 1 end-to-end (p10c / b001); train + keep model + round 2 not yet |
| P1-007 infrastructure | ✅ RTX 2060 + CVAT + run_exp + automated checks + 348 tests |

## 7. Remaining work (planned)
1. **Stage 2 inside the pipeline (P12):** `enough` → import expert labels for 6 classes (`expert_import`) → train 1 seed → `keep` → (timing) `enable` — needs experiment plan P12 + GPU.
2. **Better Stage 1 drafts:** Qwen **4B** live · **filter whole-cable masks** · **box** instead of point (as in the slide) · try "find first, classify second".
3. **LineVue W6:** DINOv2 (inside cable mask) → suspicious region → box → SAM 3; scored on batch-0 polygons.
4. **FID-006 step 3:** measure draft-correction effort vs drawing from scratch — **the auto-labeling KPI**.
5. Class cards for the 7 Hydro classes · defect ontology file not created yet.
6. Automatic performance table (CT-036) · keep Word comments when regenerating this report · fix injected-error drafts for full-width boxes.

## 8. Discussion points
### 8a. Owner decisions (internal)
| # | Topic | Proposal |
|---|---|---|
| 1 | **Definition of "deploy"** and a new date | Deploy = ADD-11a complete (Stage 2 inside the pipeline for Hydro) — 1–2 days after plan P12 is approved |
| 2 | Stage 1 draft source for the next batch | Qwen 4B live + filter whole-cable masks + box prompt |
| 3 | Experiment "ask per class" vs "find first, classify second" on Hydro | Yes — measured on gold |
| 4 | LineVue priority: W6 (location) before class cards | W6 first |
| 5 | FID-006 step 3 (correction effort A / B) before deploy | Yes — evidence of auto-labeling value |
| 6 | One b001 frame labeled welded by the owner, deposit by the expert | Fix via a correction batch |
| 7 | Class cards + ontology for Hydro | After P12 |
| 8 | Commit + push of 19 Oct changes | Owner to approve |
### 8b. Questions for James
1. Is the deliverable to the client **verified labels** (auto-labeling with a pre-label model), or a **defect detection / diagnosis** result?
2. Who defines the classes at "Define class" — the client up front, or should the system **discover and propose** defect types when the client does not know them?
3. "Type, anchors, prompts" — what exactly should each contain?
4. For the ~50-image test: does "detect and operate" mean image-level (defect / no defect), or location + mask + defect name?
5. Is the inspection region the cable only, or cable + clamp + support bar? (EXP-036: the model picked bolts / support bar.)
6. Note: the ~50-image GPT test has been turned into a **handover test**.

## 9. History
| Version | Date | Change |
|---|---|---|
| v0.2 | 2026-10-19 | English translation of Part I (owner #1033) |
| v0.3 | 2026-10-19 | Full English Word: + Part II (7 earlier reports translated, `README_EN.md` in each folder) + Part III (`PART3_EN.md`, 32 experiments) (owner #1034) |
