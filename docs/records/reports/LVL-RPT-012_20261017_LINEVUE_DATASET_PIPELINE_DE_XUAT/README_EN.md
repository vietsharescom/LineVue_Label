# LVL-RPT-012 (EN) — New LineVue dataset: survey + lessons from hydro_sim + proposed pipeline + experiment plan (session handover)
ID: LVL-RPT-012 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: SRS-P1-001 · SRS-P1-002 · SRS-CS-001 · SRS-CS-005 · SRS-CS-007 · SRS-ST1-002 · SRS-ST1-004 · SRS-ST1-005 · SRS-ST2-001 · SRS-ST2-005 · owner sources 2026-10-16 / 17 (no classes · full pipeline · Stage 0 discovery) · measurements: LVL-RPT-011 v0.9 · EXP-002 · 004 · 006 · 009 · 010 · 011 · 012 · 013 · 014 · plan: EXP-015 (draft) · CA-016 · CA-017 · consultation LVL-CONS-024
Owner: Andy Phan | Author: Claude

> Evidence levels: **V0** = read / counted directly in the 2026-10-16 / 17 session; **V2** = general knowledge, not looked up; **V3** = estimate / hypothesis. LineVue data is **client data**: outside git, not pooled with Hydro (at the time also not sent to external AI; later decision 36 allowed it).

## 0. One-page summary
| Question | Short answer |
|---|---|
| What is the new dataset? | 2,241 JPG images (2,230 distinct) of power cable taken by a line robot — **image-level labels only** `anomaly` (1,250) / `good` (991); **no** box / mask / point / class names (V0, §2) |
| How does it differ from Hydro? | Same kind of scene, **0 exact duplicates** with the 4,798 Hydro images; no expert classes, no independent units declared by the client (V0) |
| Main lessons from hydro_sim? | (1) asking Qwen **without classes** is far better than per class · (2) **point to find**, **box for SAM 3 to draw** · (3) a model **trained on human labels** far exceeds zero-shot · (4) **masks and thin / strand defects** are weak points (V0, §3) |
| Proposed pipeline? | Stage 0 discovery (machine proposes classes, person decides) → Stage 1 person fixes drafts in CVAT → Stage 2 RF-DETR + Mask2Former; separate branch for thin defects (§4) |
| Strongest counter-argument? | Thin evidence base (one substitute dataset, 9 independent groups when scoring gold), zero-shot recall 0.38, 3 Stage 0 steps **not measured**, an untried direction: **anomaly detection learned on `good` images** (§5) |
| What first? | P0 dataset card DS-002 + split (CPU) → P1 image-level test on LineVue: Qwen vs anomaly baseline (GPU ~1–2 h) → P2 person groups ~100 defect clusters and names classes → P3 LineVue gold → P5 CVAT pilot (§6) |
| Owner decisions needed? | 11 points in §7 (licence / data source, independent unit, Stage 0, test order, sending CONS-024…) |

## 1. Context and source of requirements
- Original brief: James's three slides of 9 Oct. Slide 1 cold start (Define class → Gold → VLM → SAM 3 → Good enough?), slide 2 two-stage loop, slide 3 Phase 1 (GPT ~50 LineVue images, local Qwen, single-user pipeline). Slide 1 says *"Classes join the loop at different times"*.
- Owner's new requirements 2026-10-16 / 17:
  1. A new client **has no classes** → measure the "find every defect" problem (done: EXP-014).
  2. Try the **whole pipeline** zero-shot Qwen → SAM 3 → train RF-DETR + Mask2Former (plan EXP-015, draft).
  3. **Stage 0**: the client only gives images + a description of company / industry / product / defects; the system **recognises, names, counts similar names and proposes** defect types over time; **a person reviews and decides**, the machine does not decide.
- Hydro's 7 classes are **only a reference** for the cable project; other clients will have other defect types (owner #512).

## 2. LineVue dataset — survey (V0, read-only, 2026-10-16)
Location: `data/raw/LineVue data/` (outside git). Dataset card LVL-DS-002 not yet written at the time (P0).

### 2.1 Numbers
| Item | Result |
|---|---|
| Files | 2,241 JPG, ~1.0 GB; **2,230 distinct contents** (11 duplicate files within the set) |
| Structure | `anomaly/` 1,250 · `good/` 991 — the only label is **image level** |
| Groups by file name | `anomaly`: 1,209 `new_inspection_<NN>` (13 inspection runs: 04, 05, 09, 14, 15, 19, 20, 22, 29, 40, 46, 47, 49) + 39 `old_old_defect_folder` + 2 `cable_deform` · `good`: 791 `new_inspection_<NN>` (8 runs: 04, 05, 09, 14, 15, 19, 29, 40) + 200 `old_old_video` (no run) |
| Defect names | almost none: `unspecified` (1,248) · `cable_deform` (2) |
| Size | 1920 × 1080 (video frames); the 39 `old_defect_folder` images ~1,650–1,800 × 930–940, each different, stored RGBA with alpha all 255 |
| Video frames | frame number in the name (`f000xxxxx`); defects appear as **clusters of consecutive frames** |
| Independent defects (estimate) | **~100 clusters** in 1,209 defect images (frame gap > 30 → new cluster: 107; > 100: 100; > 300: 97) → ~12 frames / defect — **estimate, not confirmed by the client** (OPN-08) |
| Overlap with Hydro | **0** exact duplicates (md5) with 4,798 images of `data/raw/cableinspect_ad`; near duplicates **not checked** |
| Content (~20 thumbnails viewed) | vertical cable in the middle, horizontal robot frame, background soil / grass / vehicles; small defects on strands (scratches, fraying, dirt) — **same kind of scene as Hydro** |
| File-name prefix `val_` | may only be the validation part of a larger set — **ask the client** |

### 2.2 Assessment
- This is exactly the case **"new client, no classes, no location labels"** — the Stage 0 problem.
- **Advantages:** image-level `anomaly` / `good` labels allow **testing right away without labeling** (image-level test, P1); the `good` folder measures false alarms, serves as negatives in training, and as input to anomaly methods trained on good images.
- **Risks:** (a) only ~100 independent defects → very small gold per class, many classes < 5 defects (rule #70 → describe only); (b) independent units only estimated → a wrong split leaks; (c) the 2 `old` groups have no run / frame → cannot be placed in the split; (d) licence / usage rights unknown; (e) the classes the client wants are unknown.
- **Proposal for the `old` groups:** keep **outside the main split**; the 39 defect images can serve as example images (anchors / illustration when defining classes); the 200 good images as extra negatives — owner's choice (§7).
- **`old` group figures (v0.2, owner #531 / #532)** — contact sheets from `scripts/linevue_contact_sheets.py`. Observations (V0 from thumbnails; defect types **not yet distinguishable**): the 39 defect images share a layout (vertical cable, horizontal clamp bar) with very different backgrounds (grass / soil / autumn leaves) → many runs / seasons; 2 images have a black left border; a few show marks on the cable. The 200 good images come from **4 videos on the same day 2024-06-17** (73 / 65 / 40 / 22 images), background changes from soil with trucks to bushes; cable shifted left. 3 pairs among the 39 defect images are exact duplicates. **Consequence:** an anomaly model trained on these 200 images may learn "old video / background" instead of "normal cable"; the 39 defect images have different crop sizes → a model could recognise defects by image size → both groups tagged `group_unknown`, not used for fitting / main scoring (FID-011 S0-A).
- **`good` images suspected of having defects (v0.3, owner #538)** — `scripts/linevue_good_suspects.py`: 71 / 791 candidates shown as [good | nearest defect image] pairs. Owner #539 circled a mark on defect image f670: "very light scratch, does not affect quality" → the client's `anomaly` label may include **acceptable** marks (matches question #1 to James: anomaly = confirmed defect or just "unusual"). Owner #540 circled 4 defect images: "clearly anomaly, not doubtful"; f670 "harder to tell" → the `good` images on the left of these pairs are **not** suspicious (dHash only captures layout); defect labels vary in clarity (clear → very light).

![Owner's markup: very light scratch on defect image f670](figs/andy_markup_insp05_f670_light_scratch.png)
![Owner's markup: clear anomalies on sheet 3](figs/andy_markup_good_suspects_3_clear_anomaly.png)

### 2.3 Questions for the client (via the owner)
1. Source, **licence**, usage rights (train a model? deliver a model?). Is this the whole set or only the `val` part?
2. Where do the `old_old_defect_folder` (39) and `old_old_video` (200) groups come from, may they be used?
3. Which **defect types** does the client care about? Any internal names?
4. **Independent unit** (OPN-08): is "inspection run + consecutive frames" = one physical defect? Is one run one cable / one day / one robot?
5. What is "good enough" for the client (acceptable misses, acceptable false alarms)?

## 3. Lessons from the hydro_sim experiments (V0 — details in RPT-011 v0.9)
Same hydro_sim gold v1: 289 frames, 494 defects (105 with expert masks); box / mask match at IoU ≥ 0.3; a point matches when inside the gold box. **7 classes** = find + name the right class; **1 class** = only find where defects are.

| # | Lesson | Numbers (V0) | Source |
|---|---|---|---|
| L1 | Asking Qwen **per class** is almost useless | F1 0.07–0.13; precision 0.04–0.08 (2B / 4B, box / point) | EXP-002 / 004 |
| L2 | Asking Qwen **once without classes** is much better; **point > box** | 2B point P **0.66** / R **0.38** / F1 **0.49** (CI 0.38–0.58); 2B box 0.41 / 0.27 / 0.33; 4B ≈ 2B | EXP-014 |
| L3 | **SAM 3 works better with a box than a point** | expert prompts: mean mask IoU 0.47 vs 0.31; box better on 7 / 7 classes; same 8 defects: box 0.48 vs point 0.08 | EXP-006 / 005 / 008 |
| L4 | SAM 3 **cannot fix** Qwen's detection errors | James 7 classes: mask F1 0.02–0.04; box from mask 0.05–0.09 ≈ Qwen box | EXP-011 |
| L5 | Point → SAM 3 often yields **a mask of the whole strand** (rule "highest score") | example: 3 masks scores 0.14 / 0.72 / 0.14 → picks 548,007 px (whole cable) | EXP-003 S0 |
| L6 | A model **trained on human labels** far exceeds zero-shot | RF-DETR box F1 **0.64–0.65** (7 classes), **0.70** (1 class) — **upper bound** (expert labels, no Qwen / SAM 3 before it) | EXP-010 |
| L7 | **Masks are weak** even after training | Mask2Former mask F1 0.16–0.45, end-to-end IoU 0.11–0.28 | EXP-010 |
| L8 | **Thin / strand defects** fail | long scratch box 0.16–0.20, mask **0** (1 predicted mask / 16 gold); bent box 0–0.07, mask 0; SAM 3 with expert box only 0.29–0.36 | EXP-010 / 006 |
| L9 | **How many labels are enough** | 7 classes pooled: 200 images / class reach 0.66–0.68 (full EXP-010 0.69–0.72) · by independent defects: 5 / class 0.54–0.64, 10 / class 0.60–0.63 (train-val, EXP-013 raw) | EXP-012 / 013 |
| L10 | The Auto_Label recipe is **reproducible** | same 44 clean gold frames, 1-class box: Auto_Label 0.64 vs LVL 0.58–0.67; Auto_Label's old 0.80 was optimistic (adjacent-frame leakage + threshold chosen on the test set) | EXP-009 / 010 |
| L11 | "Mask is the source, box / point / OBB derived from it" has **pros and cons** | bad mask → every output bad (box from mask with point prompt 0.05–0.06 < Qwen box 0.07–0.09); needs a fallback | RPT-011 design note |
| L12 | Reports must state the **real inputs** of every number | CA-016 (inconsistent scoring), CA-017 (EXP-010 presented as "James + RF-DETR chained") | project status |

## 4. Proposed pipeline (not approved — design changes require FID-002 / 004 / 006 / 007 edits + owner approval)
### 4.1 Main flow
| # | Step (James box) | Proposal | Basis | Status |
|---|---|---|---|---|
| 0a | Intake | images + the client's **free description** (company, industry, product, common defects if any) | owner #511 | new requirement |
| 0b | Question | build "defect on the **<product>**" (+ hints from the description) | L2 | measured (hydro_sim) |
| 0c | **Find** (box 3) | **Qwen 2B, point, once, no classes** | L1, L2 | measured |
| 0d | **Name** | ask Qwen "what is this defect?" on the found region | owner #512 | **not measured** |
| 0e | **Group + count** | group similar names (+ possibly by image), count per independent defect, most frequent name, example images | owner #512 | **not measured** |
| 0f | **Person decides** (box 1) | accept / merge / rename / drop → official class (`definition_version`); machine **does not** decide; repeat each batch (classes join at different times) | slide 1, owner #512 | design |
| 1 | Gold (box 2) | person labels point + box (+ some masks) on the evaluation pool, frozen (FID-003) | slide 1 | process exists |
| 2 | Box for the point | keep the Qwen box containing the Qwen point | L2, L3 | **not measured** (EXP-015 C) |
| 3 | **Draw** (box 4) | **SAM 3 takes the box** → mask → OBB / box / point | L3 | measured |
| 4 | Fallback | flagged mask (overflows box, too large, many parts) → keep Qwen box / point | L11 | **not measured** (CPU) |
| 5 | Good enough? (box 5) | per class; provisional bar precision ≥ 0.5 **+ CVAT pilot measuring minutes** | L1–L2 | bar is an assumption |
| 6 | Stage 1 | person **assigns classes** + fixes drafts in CVAT | slide 2, L1 | matches slide |
| 7 | Enough labels? (box 11) | ~5–10 independent defects / class, ~100–200 images / class (provisional) | L9 | measured on hydro_sim |
| 8 | Stage 2 | RF-DETR → box (7 classes) · Mask2Former → mask · RF-DETR-Seg as a flag · point / OBB from mask + fallback · keep the model only if better on gold | L6, L7 | upper bound measured |

### 4.2 Branch for thin / strand defects (tag `shape: thin` when declaring a class — proposal)
- Deliver **box + point + OBB**; mask drawn by a person or left empty with a flag (FID-007 step 10 "model box, person draws mask").
- Try separately (not measured): 768 px images / tiling; score with clDice (length coverage); several positive / negative points along the defect for SAM 3 (CT-019).
- More independent defects are needed — algorithms cannot make up for missing data (bent: 1–10 defects).

## 5. Main counter-arguments (owner #513)
| # | Counter-argument | Evidence |
|---|---|---|
| R1 | Thin evidence base: one substitute dataset, gold 289 frames, bootstrap with only **9 independent groups**; wide confidence intervals | V0 |
| R2 | Zero-shot recall 0.38 → discovery **misses rare / thin defects** — exactly those the client cares about | V0 |
| R3 | Stage 0 discovery has **3 unmeasured layers** in series (find → name → group) → errors multiply | V3 |
| R4 | At ~100 defects, **a person browsing ~100 clusters** (~1–2 h, V3) may be cheaper and more reliable than building a naming system | V3 |
| R5 | The fastest path to quality is **early human labeling + training** (L6, L9), not optimising zero-shot | V0 (upper bound) |
| R6 | The precision 0.5 bar assumes operations equal time — no CVAT pilot yet | not measured |
| R7 | **Unsupervised anomaly detection not tried yet** (learned on `good`, e.g. PatchCore family) — fits the `anomaly` / `good` data; gives heat maps of defect location without classes / prompts; outside James's slides | V2, not tried |
| R8 | "Machine does not decide" → human review load not estimated | — |

**Alternatives considered:** group by **image** (not by name) + a person names; compare Qwen with an anomaly baseline on LineVue before choosing; label by humans early, use zero-shot only for classes that pass the bar; CVAT pilot before setting the bar.

## 6. Experiment plan (proposed order — each EXP needs an approved README before running)
| # | Task | Data | Question | Output | Resources (V3) | Depends on |
|---|---|---|---|---|---|---|
| **P0** | Dataset card **LVL-DS-002** + `linevue.project.yaml` + split by inspection run / frame cluster, buffer, TEST locked (FID-009) | LineVue | — | card, `projects/linevue/split/v1` | CPU, ~1 h | owner: licence, `old` groups, unit |
| **P1** | **EXP-017** image-level test: Qwen 2B point "defect on the cable" (once) **and** an anomaly baseline trained on `good` (TRAIN) → precision / recall separating `anomaly` / `good` on VAL | LineVue | does a VLM or an anomaly baseline find defects better on real data? | image-level P / R / F1 + sample heat maps | GPU ~1–2 h | P0; baseline licence |
| **P2** | **Clusters for a person**: export image sheets per frame cluster (+ optional grouping by image features); owner / client browse ~100 clusters, name classes | LineVue | which defect types, how many defects per type? | class list v1 + independent defects / class | CPU + person ~1–2 h | P0 |
| **P3** | **LineVue gold**: 1–3 frames / defect in the evaluation pool (~30–45 defect images) + ~15–30 `good`; point + box (+ some masks) + class; frozen | LineVue | — | gold v1 | person, a few hours | P0, P2 |
| **P4** | **Stage 0 on LineVue gold**: Qwen point → box containing the point → SAM 3 box → mask; scored per class + 1 class | LineVue | which classes get usable zero-shot drafts? | tables like RPT-011 Tables 1 / 3 | GPU ~1 h | P3 |
| **P5** | **CVAT pilot**: owner fixes drafts vs labels from scratch, measuring minutes (FID-006 step 2b) | LineVue | real "good enough" bar | minutes / image, drafts vs scratch | person ~1–2 h | P4 |
| **P6** | LineVue Stage 2: train RF-DETR + Mask2Former on fixed labels once ~5–10 defects / class | LineVue | how good is the project model | box / mask F1 on gold | GPU, hours / run | P5 |
| H1 | Re-score EXP-010 in 1-class mode (point / mask / OBB) → complete the upper bound | hydro_sim | — | RPT-011 Table 4 | CPU minutes | — |
| H2 | Fallback rule for bad masks + mask-selection rule for points (smallest containing the point) — re-score EXP-011 / 006 data | hydro_sim | L11, L5 | rule comparison | CPU | — |
| H3 | **EXP-015 variant C** (point filters box → SAM 3 → train on drafts, no person) | hydro_sim | floor of the whole pipeline | Table 6 "Floor" row | GPU ~8 h | owner approval |
| H4 | **EXP-016** class discovery (steps 0c–0e) on hydro_sim: how many of the 7 classes are recovered, are groups clean; with / without free description | hydro_sim | is Stage 0 discovery feasible | class coverage, group purity | GPU ~1–2 h | owner approval; after P2 to compare with a person |
| H5 | Thin-defect branch: 768 px / tiling, clDice, several points (CT-019) | hydro_sim | L8 | — | GPU, hours | after H2 |
| H6 | EXP-013 report (README §4–§7 + Word) | hydro_sim | — | complete record set | CPU | — |

**Proposed order:** P0 → (H1, H2, H6 in parallel on CPU) → P1 → P2 → P3 → P4 → P5 → P6; H3 / H4 / H5 when the GPU is free and approved. Reason: P0–P2 are cheap and give **the first real numbers on LineVue** and a class list; any automated Stage 0 design (H4) should be compared with what a person does in P2.

## 7. Owner decisions needed (at the time)
1. Licence / usage rights of LineVue data; whole set or only `val` (ask the client).
2. `old` groups (39 + 200): exclude from the split, use as extra examples, or drop.
3. Independent unit: provisionally "inspection run + frame cluster (gap > 30 frames)" until the client answers?
4. Approve the **Stage 0 discovery** direction (machine proposes, person decides) → write a new FID.
5. Try an **anomaly-detection baseline** (outside James's slides) in P1?
6. Experiment order of §6 (or another priority).
7. Approve EXP-015 (A / C), EXP-016.
8. Send **CONS-024** to GPT / Grok / Copilot (aggregate numbers only, **no client images**).
9. Unified scoring protocol (FID-005: 7 classes / 1 class, IoU 0.3 + 0.5, point inside box / inside mask, end-to-end IoU always with F1).
10. Commit + push.
11. RPT-011: which versions to keep, Q1 conclusion, add "Lessons" / Auto_Label row.

## 8. Related open records (V0 2026-10-17)
- EXP-012 v1.3 done · EXP-014 v1.1 done · EXP-013 **run, report pending** · EXP-015 v0.1 draft.
- RPT-011 v0.9 (summary tables 1–6, key finding, design note).
- CA-015 (R4 / R5 open), CA-016, CA-017 open. CT-019 (SAM 3 several points) later.
- AIMS v2.2 draft (E7–E9).

| Version | Date | Change |
|---|---|---|
| v0.1 | 2026-10-17 | First version (owner #514): LineVue survey + hydro_sim lessons L1–L12 + proposed pipeline + thin-defect branch + counter-arguments + plan P0–P6 / H1–H6 + owner decisions + next-session guide |
| v0.2 | 2026-10-17 | §2.2 contact sheets of the 2 `old` groups + observations + consequence for FID-011 (owner #531 / #532) |
| v0.3 | 2026-10-17 | §2.2 corrected "4 videos" + 3 duplicate pairs; added suspected `good` images (9 sheets + json + 1 zoom, owner #538) |
