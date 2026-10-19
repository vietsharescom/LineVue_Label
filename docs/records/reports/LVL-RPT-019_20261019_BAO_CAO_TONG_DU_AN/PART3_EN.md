# PART III — Every experiment (EXP-001 → latest): summary table + main figures
English translation of the title, status line, §0 summary table and figure captions of each experiment README (2026-10-19, owner #1034). Full details remain in each experiment folder (Vietnamese README + `report_vX.Y.docx`).

### LVL-EXP-001 — Simulated cold start on Hydro: zero-shot Qwen finds objects per class, scored on gold, compared with GPT
LVL-EXP-001 | Version: v1.3 | Status: DONE | Date: 2026-10-11
| Question | Answer |
|---|---|
| Accuracy | Calibration deviation ≤ 0.04 points for all 6 models; Qwen 2B ran all 784 × 7 queries; per-class conclusion not drawn in this EXP (→ EXP-002) — §5 |
![Measurement process](../../../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/figs/fig0_quy_trinh_do.png)
![Pooled F1 of the models on G-579 + 95 % CI](../../../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/figs/fig1_f1_models.png)
![Precision / recall of the models](../../../../experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/figs/fig2_precision_recall.png)

### LVL-EXP-002 — Qwen3-VL 2B / 4B zero-shot per-class detection, scored on hydro_sim gold v1 (frozen)
LVL-EXP-002 | Version: v1.1 | Status: DONE | Date: 2026-10-12
| Question | Answer |
|---|---|
| Accuracy | Zero-shot per-class boxes of Qwen 2B / 4B are **low**: best broken / deposit F1 ~14–19, welded 4B 48.9 (1 group), long / thin defects ~0–2; pooled 4B 30.5 vs 2B 33.3 (4B not better) — §5 |
![Results of the 2 models — left pooled, right per class](../../../../experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/figs/fig6_results_overview.png)
![Scoring + computing P / R / F1 from TP / FP / FN](../../../../experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/figs/fig7_evaluation.png)
![Gold examples: correct / extra / missed](../../../../experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/figs/fig8_gold_examples.png)

### LVL-EXP-003 — SAM 3: box / point → mask → OBB on hydro_sim (spike S0, VRAM per phase, determinism, two-tier quality)
LVL-EXP-003 | Version: v1.3 | Status: DONE | Date: 2026-10-12
| Question | Answer |
|---|---|
| Accuracy | Expert box → mean mask IoU welded 0.70 · deposit 0.62 · broken 0.61 · crushed 0.49 · long scratch 0.40 · bent 0.36 · spaced 0.28; better than the box-fill baseline on 6 / 7 classes; one oracle point worse than a box on 5 / 7 classes — §5 |
![S0 — 3 expert boxes → 3 SAM 3 masks in the right order (frame C03_A01_frame_000195)](../../../../experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/figs/fig1_s0_box.png)
![S0 — 1 point → 3 masks; the "highest score" rule picks the whole-strand mask](../../../../experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/figs/fig2_s0_point.png)
![T4 — VRAM per phase Qwen → release → SAM 3](../../../../experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/figs/fig3_t4_vram.png)

### LVL-EXP-004 — Qwen3-VL 2B / 4B return POINTS per class on hydro_sim gold v1 — compared with boxes (EXP-002)
LVL-EXP-004 | Version: v1.1 | Status: DONE | Date: 2026-10-12
| Question | Answer |
|---|---|
| Accuracy | Point recall **61.5 / 69.4 %** (2B / 4B) > box 42.7 / 36.2 %; point F1 26.0 / 21.4 < box 33.3 / 30.5 (many extra points) — §5 C2 |
![Point vs box](../../../../experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/figs/fig1_point_vs_box.png)
![Point examples on gold](../../../../experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/figs/fig2_point_examples.png)
![Points per answer](../../../../experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/figs/fig3_points_per_answer.png)

### LVL-EXP-005 — Stage 1 step 2a: 20 DEV frames, Qwen3-VL 2B + 4B return BOXES for all 7 classes → SAM 3 takes BOXES → drafts; automatic count of operations vs expert labels (POINT version: EXP-008)
LVL-EXP-005 | Version: v1.3 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | FID-006 step 2a: create drafts **for all 7 classes** on 20 DEV frames and count **how many operations a person would need** to fix them, before measuring real time in CVAT (step 2b) |
| Metrics | ADD / DELETE / EDIT-box / EDIT-mask / EDIT-class / ACCEPT per class + matched-box IoU bins (< 0.3 · 0.3–0.7 · 0.7–0.9 · ≥ 0.9); operations / frame (median); DELETE on clean frames |
| Input | 20 DEV frames (⊂ TRAIN v3, 15 with defects + 5 clean) × 7 classes × 2 models |
| Output | box drafts (Qwen) + masks (SAM 3); operations table |
| Accuracy | 20 gold / 20 frames: **ACCEPT 0** for both models. 2B: 143 drafts → **DELETE 133** · EDIT 5 (+5 class changes) · ADD 10. 4B: 114 drafts → **DELETE 106** · EDIT 5 (+3 class changes) · ADD 12 |
| Good enough? | Technically **PASS** (C0). Drafts **do not** help yet: fixing drafts ≈ 7 / 6 operations / frame (median) vs ~1 operation / frame labeling from scratch (20 ADD / 20 frames) — mostly **deleting extra drafts** |
| Compared with | 4B has fewer extra drafts than 2B (106 vs 133 DELETE; clean frames 23 vs 35); welded 4B only 2 DELETE + 2 EDIT — descriptive, ~15 defects |
| Improvement | Step 2b (CVAT) measures **real time** — DELETE may be faster than ADD; but at this rate the FID-006 §3.4 matrix likely says "label from scratch" for most classes. Fewer extra drafts: ask yes / no first, filter boxes covering the whole strand (RPT-007 H1) |
![Operations a person must do per class, 2B and 4B](../../../../experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/figs/fig1_ops.png)
![Example DEV frame: drafts for every class (orange) vs expert labels (green)](../../../../experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/figs/fig2_example.png)
![Row 1 absent class; rows 2–4 same defect: Qwen box vs expert box vs answer](../../../../experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/figs/fig4_examples.png)

### LVL-EXP-006 — SAM 3 tier (a) on all 644 TRAIN v3 expert masks (extension of EXP-003, same rules)
LVL-EXP-006 | Version: v1.2 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | Run EXP-003 tier (a) on **every** TRAIN expert mask (644 instead of 379) to have numbers on the whole set |
| Metrics | As EXP-003 C1: mean mask IoU + 95 % CI (cluster bootstrap by physical defect), OBB IoU, paired differences SAM 3 − box fill · tight box − box · 1 point − box |
| Input | 644 masks / 454 TRAIN v3 frames · 3 prompt conditions from expert labels |
| Output | mask → OBB |
| Accuracy | As EXP-003 (max deviation 0.05 — 1 point, deposit): mean IoU with expert box welded 0.70 · broken 0.62 · deposit 0.60 · crushed 0.48 · long scratch 0.36 · bent 0.36 · spaced 0.29 |
| Good enough? | **PASS** (C0: 644 × 3 rows, 0 invalid, exit 0). EXP-003 conclusion **unchanged**, except spaced: SAM 3 − box fill now +0.04 [−0.06; 0.14] (CI contains 0) |
| Compared with | EXP-003 tier (a) (≤ 60 samples / class) |
| Improvement | No more TRAIN samples needed — the number of independent defects is the limit, not frames. Long / thin defects: see CONS-022 / FID-007 |
![Mask IoU per class: EXP-003 (379 masks) vs EXP-006 (644 masks)](../../../../experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/figs/fig1_compare.png)

### LVL-EXP-007 — FID-007 steps 0–1: checkpoint licence check + dry-run training of RF-DETR (box) / RF-DETR-Seg NANO on a few dozen TRAIN v3 frames
LVL-EXP-007 | Version: v1.2 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | (0) decide which checkpoint may be used (licence of the exact version) · (1) check adapter + format + VRAM / time on the RTX 2060 before full training (FID-007 step 2) |
| Metrics | Step 1 is a **technical check**: runs without error, peak VRAM, s / epoch, COCO read correctly, box-only frames **not** in the mask branch, checkpoint save / restore. No quality measured |
| Input | 48 TRAIN v3 frames: train 20 with full masks + 10 box-only + 10 clean · valid 8 with full masks, units different from train (sampled by physical defect, 1 frame / unit, seed 0) — no gold, no TEST |
| Output | 2 trial checkpoints (box NANO, Seg NANO) in `runs/LVL-EXP-007/` + `results/dryrun.json`; no FID-007 §3.3 model record (dry run, not model v1) |
| Accuracy | Not measured at this step |
| Good enough? | **PASS C0–C3** (2026-10-13, exit 0, 1 min 37 s for both branches): box NANO 15.7 s / epoch, VRAM reserved 2,638 MB; Seg NANO 22.3 s / epoch, 3,540 MB (≤ 5.5 GB) |
| Improvement | Step 2: adapter `train_rfdetr.py` + tests, README for full TRAIN v3 training (box + mask branches) — VRAM headroom left |
![Resources](../../../../experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/figs/fig1_resources.png)
![Data](../../../../experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/figs/fig2_data.png)
![Examples](../../../../experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/figs/fig3_examples.png)

### LVL-EXP-008 — Stage 1 step 2a with POINTS: 20 DEV frames, Qwen3-VL 2B + 4B return points for all 7 classes → SAM 3 takes points → drafts; operation count
LVL-EXP-008 | Version: v1.2 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | Compare **points** with **boxes** (EXP-005) as input for Stage 1 drafts: same 20 frames, same 7 classes, same SAM 3, same operation-count rule |
| Metrics | ADD / DELETE / EDIT / ACCEPT (FID-006 §3.4) · number of expert labels with ≥ 1 Qwen point inside the box (EXP-004 rule) · absent-class queries still returning points |
| Input | 20 DEV frames (TRAIN v3) × 7 classes × Qwen3-VL 2B / 4B, `point_2d` question (EXP-004) |
| Output | Qwen points → SAM 3 masks (FID-004 §3.2 selection rule) → box derived from mask; operations table |
| Accuracy | ACCEPT 0 for both. Real defects hit: 2B 11 / 20 · 4B 14 / 20 (box EXP-005: 5 / 20). Total operations: 2B 124 (box 153) · 4B 177 (box 126) |
| Good enough? | **PASS** (C0; the first 2 runs stopped on a field-reading bug by Claude — §6). Point drafts **not** usable yet: Qwen points at the right place but SAM 3 returns whole-strand masks |
| Compared with | EXP-005 (box), same frames; 2B vs 4B — descriptive |
| Improvement | Fix the mask-selection rule for points (FID-004) + new EXP; block absent classes (ask yes / no) |
![Operations](../../../../experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/figs/fig1_ops.png)
![Point vs box](../../../../experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/figs/fig2_point_vs_box.png)
![Same object](../../../../experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/figs/fig3_same_object.png)

### LVL-EXP-009 — Reference baseline: Auto_Label checkpoint (box + point + mask + OBB) on 44 clean gold v1 frames
LVL-EXP-009 | Version: v1.3 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | Know what the best Auto_Label checkpoint does on LVL gold **without leakage**: find (box), point, draw (mask + OBB) — a baseline for EXP-010 (retraining on TRAIN v3) |
| Metrics | **Box** F1 @ IoU 0.3 **class-agnostic** · **Point**: share of gold labels with ≥ 1 point inside the gold box (EXP-004 rule, 1-1 matching) + point inside the gold mask — `point_source` reported separately · **Mask** IoU matched G1 + clDice / Boundary IoU / ≥ 90 % length coverage for long defects · **OBB** rotated IoU 1-1, F1 at the main threshold · how many poor masks the `MASK_DISAGREE` flag catches |
| Input | Gold v1 (289 frames) → **44 strictly clean frames** (38 with defects, 6 without; 7 physical defects / 5 classes) + **8 defect-free frames with conditions** (reported separately). The script recomputes the clean list from source files |
| Output | Drafts per FID-007 v1.2 T6: box, `point` + `point_source`, G1 mask, `obb`, `flags`; metric table; one figure per class |
| Accuracy | 44 clean frames (83 gold boxes / 33 with masks, **7 physical defects**): **box F1 0.64** (P 0.72 · R 0.58, class-agnostic) · **point F1 0.56** (from mask 0.53 · box centre 0.11) · point inside gold mask 14 / 33 · mask F1 0.35 / e2e IoU 0.19 (17 frames with full masks, **4 units → descriptive only**) · OBB F1 0.35 · `MASK_DISAGREE` catches 14 / 16 poor masks · 8 defect-free frames: **0 drafts** (0 false alarms) |
| Good enough? | **C0–C3 PASS** (exit 0; VRAM reserved 1,256 MB). C1: new LVL code **0.4947 (74 / 101)** vs production 0.4962 (75 / 101), 373 MAIN proposals match exactly |
| Compared with | Not for deciding — placed next to Stage 1 drafts (EXP-005 box / EXP-008 point) on the **same 44 frames** if present in stored drafts |
| Improvement | EXP-010 |
![Metrics](../../../../experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/figs/fig1_metrics.png)
![Examples](../../../../experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/figs/fig2_examples.png)

### LVL-EXP-010 — FID-007 §3.7 step 2: retrain with the Auto_Label recipe on TRAIN v3 (box RF-DETR Small 7 classes + mask Mask2Former + RF-DETR-Seg flag), drafts box + point + OBB
LVL-EXP-010 | Version: v1.2 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | LVL Stage 2 model v1 with the best Auto_Label recipe, cleanly scored on the full 289-frame gold v1; compared with the best frozen Stage 1 baseline with boxes and next to the EXP-009 baseline |
| Metrics | **Gate (FID-007 §3.5):** box F1 @ IoU 0.3 **class-aware**, micro-pooled · also: class-agnostic box F1 · **point** (EXP-004 rule) + point inside gold mask · mask IoU G1 + clDice / Boundary IoU / ≥ 90 % coverage · **OBB** rotated IoU, F1 per class · everything **per class + per seed** |
| Input | TRAIN v3 3,296 frames (box branch: every frame; mask branch: 454 frames with full masks + clean frames — T10); train-val split **from TRAIN by unit** (FID-009 §3.2b) to choose epoch / thresholds / flag threshold |
| Output | 3 seeds × (box Small 7 classes + Mask2Former) + 1 seed RF-DETR-Seg flag; FID-007 §3.3 model records; T6 v1.1 drafts (box + point + G1 mask + flags) on gold |
| Accuracy | Gold 289 frames, 3 seeds: **class-aware box F1 0.641–0.655** (P 0.73–0.81 · R 0.54–0.57) · class-agnostic 0.70 · point 0.42–0.60. Per class (median): welded 0.89 · spaced 0.83 · broken 0.75 · deposit 0.62 · crushed 0.55 · long scratch 0.18 · bent 0.00 |
| Good enough? | **PASS C0–C3.** Cell 16 simulated on gold v2: **KEPT for all 3 seeds** vs the best Stage 1 baseline with boxes (pooled 0.097 → 0.641–0.655, Δ CI [0.40; 0.62]); per class only deposit has ≥ 5 groups (OK), 6 classes `INSUFFICIENT_CLASS_EVIDENCE`. **`record_keep` not yet logged** (owner needed) |
| Compared with | Best Stage 1 baseline with boxes (EXP-002 / 003, **frozen before scoring**, noted "chosen on decision gold") · EXP-009 baseline on 44 clean frames (reference) |
| Improvement | Learning curve (step 3), long defects (step 4), correction effort (step 6) |
![Box F1 per class: Stage 1 vs EXP-010](../../../../experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/figs/fig1_per_class.png)

### LVL-EXP-011 — Stage 1 on GOLD with POINTS: Qwen3-VL points (EXP-004) → SAM 3 → mask → box + point + OBB; plus point / OBB derived from masks for the box drafts (EXP-003 tier b)
LVL-EXP-011 | Version: v1.2 | Status: DONE | Date: 2026-10-13
| Question | Answer |
|---|---|
| Purpose | Put **box** and **point** side by side on the **same gold, same SAM 3, same scorer** for Stage 1 (boxes 3 → 4 → 5), all 4 outputs box / point / mask / OBB |
| Metrics | Per class, 2B / 4B: **box** derived from mask (F1 @ IoU 0.3, class-aware) · **point** (EXP-004 rule + point inside gold mask) — original Qwen point and point derived from the mask (`reference_point`) reported separately · **mask** IoU (FID-005 §3.2) · **OBB** rotated IoU (§3.6) · bootstrap CI by unit |
| Input | stored Qwen points of EXP-004 (gold v1 289 frames) · EXP-003 tier b mask drafts (Qwen box → SAM 3) · SAM 3 with the EXP-003 configuration (licence gate) |
| Output | point → mask drafts · table of 4 outputs × 2 prompt sources (box / point) × 2 models · one figure per class |
| Compared with | EXP-003 tier b (box prompts, same gold) — direct; EXP-008 (DEV20) — reference |
| Accuracy | Stage 1 on gold is **weak** with both box and point (F1 ≤ 0.25 on 6 / 7 classes); welded 4B point 0.79 vs box 0.52 (mask 0.54 vs 0.25); box better on deposit / spaced; only **welded 4B point** is usable — §5 |
![F1 by class](../../../../experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/figs/fig1_f1_by_class.png)
![Examples](../../../../experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/figs/fig2_examples.png)

### LVL-EXP-012 — FID-007 §3.7 step 3: Stage 2 learning curve (box RF-DETR Small 7 classes) — how many approved labels make the model usable → proposed N (OPN-02 / OPN-03)
LVL-EXP-012 | Version: v1.3 | Status: DONE | Date: 2026-10-16
| Question | Answer |
|---|---|
| Purpose | Measure class-aware box F1 on **train-val** by the number of images of each class in the training set: 10 → 20 → 50 → 100 → 200 images / class, to propose the "enough labels to train" threshold (box 11) and N "retrain due" (box 15) — **per class**, with the number of **independent units** |
| Metrics | F1 @ IoU 0.3 class-aware, per class and pooled, on 538 train-val frames (as EXP-010) · median + range over ≥ 2 seeds · images **and** units at each level |
| Input | EXP-010 training set (2,162 frames; per class: bent 99 frames / 10 units · broken 271 / 18 · crushed 196 / 17 · deposit 255 / 20 · long scratch 257 / 15 · spaced 624 / 46 · welded 149 / 9; 769 clean frames) |
| Output | Tables + learning-curve figures per class; N proposed per class / class group (not one N for all) |
| Compared with | EXP-010 (all training data) = end of the curve |
| Accuracy | 7 classes pooled reach 0.9 × EXP-010 at **k200** (~1,600 frames); spaced enough at ~100 images / 9–13 defects; broken / welded / deposit ~200 images; long scratch / bent inconclusive — §5 |
![Pooled learning curve](../../../../experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/figs/fig1_curve_aggregate.png)
![Learning curve per class](../../../../experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/figs/fig2_curve_per_class.png)

### LVL-EXP-013 — FID-007 §3.7 step 3 (second axis): Stage 2 learning curve by **number of independent defects** (1 / 2 / 5 / 10 per class)
LVL-EXP-013 | Version: v1.3 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Why this EXP | EXP-012 samples by **images / class**; a CPU sampling check showed that at k10 the 10 images of a class come from only **1–2 physical defects** (consecutive frames of one video) → the image axis hides the number of independent defects. Real labelers meet **new defects**, not more frames of the same one → a **defect** axis is needed |
| Purpose | Class-aware box F1 on **train-val** by the number of **independent units (physical defects) / class**: 1 → 2 → 5 → 10; propose "enough labels" (box 11) and N (box 15) by **number of defects**, per class |
| Metrics | F1 @ IoU 0.3 class-aware, per class and pooled, on 538 train-val frames · median + range over 2 seeds · defects **and** images at each level |
| Input | EXP-010 training set (as EXP-012) |
| Output | Tables + figures (defect axis); compared with EXP-012 at the **same number of images** (defect diversity vs more frames) |
| Compared with | EXP-010 = end of the curve · EXP-012 (image axis) |
| Accuracy | 10 defects / class → F1 0.60–0.63 (below 0.65); defect axis ≈ image axis at the same frame count; long scratch / welded / deposit ≥ 0.7 from ~5 defects; bent = 0 — §5 |
![Image axis vs defect axis](../../../../experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/figs/fig1_axes_compare.png)
![Per class](../../../../experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/figs/fig2_per_class.png)

### LVL-EXP-014 — Qwen3-VL 2B / 4B find defects WITHOUT classes (box + point) on hydro_sim gold v1
LVL-EXP-014 | Version: v1.1 | Status: DONE | Date: 2026-10-16
| Question | Answer |
|---|---|
| Accuracy | No class: **2B point P 0.66 · R 0.38 · F1 0.49**; point > box for both models; asking once gives precision 0.60–0.66 vs 0.13–0.17 when asking 7 times — §5 |
![No class vs per class](../../../../experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/figs/fig1_no_class.png)

### LVL-EXP-015 — Whole pipeline without human correction: zero-shot Qwen → SAM 3 → train RF-DETR + Mask2Former on drafts → score on gold (floor)
LVL-EXP-015 | Version: v0.1 | Status: DRAFT | Date: 2026-10-16
| Question | Answer |
|---|---|
| Asked | Without **any human correction**, running Qwen → SAM 3 → training RF-DETR + Mask2Former on drafts — how good is the final model on the same gold? |
| Why | No table yet has results of the chained pipeline (CA-017). Only pieces exist: Qwen alone, James's chain, a model trained on expert labels = **ceiling** |
| Input | hydro_sim **TRAIN v3**, EXP-010 split: 2,162 train + 538 train-val frames. TRAIN expert labels **not** used; gold 289 frames for scoring only |
| Output | 1 RF-DETR (box) + 1 Mask2Former (mask) trained on drafts; box / point / mask / OBB F1 + end-to-end mask IoU on gold |
| Compared with | **floor**: Qwen alone (EXP-014) · **ceiling**: EXP-010 (expert labels) — same gold, same scoring |
| GPU | ~6–7 hours for the proposed variant (V3) |

### LVL-EXP-017 — Qwen3-VL 2B / 4B zero-shot without classes on real LineVue images, scored at image level against client labels
LVL-EXP-017 | Version: v1.8 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | How well does local Qwen, prompted only with "defect on the cable" (no classes), recognise LineVue defect images? |
| Option / variant | **Option A — variant A1** (ask Qwen in text, generic prompt, label forced "defect") |
| Metrics | Image-level P / R / F1 + false alarms on good images; by frame group + 95 % CI; per run |
| Input | Clean LineVue v1, split v4: **sample of 50 images** (25 defect / 25 good) of `train_dev` → whole `train_dev` (157 defect / 139 good) |
| Output | point / box per image (raw stored); "defect" image = ≥ 1 readable proposal |
| Accuracy | train_dev 296 images: **point 2B** P 0.67 / R 0.61 / F1 0.64, false alarms on good images **33 %** · point 4B 0.69 / 0.55 / 0.61, false alarms 28 % · **box 2B flags 99 % of good images** (no discrimination) · box 4B false alarms 73 % |
| Good enough? | C0 PASS (296 / 296 × 4, broken 2 / 1,184, VRAM ≤ 4.4 GB). **Conclusion: zero-shot Qwen 2B / 4B barely separates LineVue defect / good images** — the "flag everything" baseline gives F1 0.69; point only slightly above chance (TPR 0.61 vs FPR 0.33) |
| Compared with | 2B ≈ 4B; point clearly > box (box almost always flags); Hydro reference: GPT-6 Astra F1 72.1 vs Qwen 2B 30.6 (RPT-002, different data) |
| Improvement | (1) crop around the cable before asking (background / clamp bar may be taken as defects); (2) anomaly detection learned from good images; (3) more specific defect descriptions / ask yes-no before location |
![Figure 1 — TPR (defect images caught) vs FPR (false alarms on good images), train_dev 296 images; diagonal = chance. Points ~0.27 above the diagonal; box 2B on the diagonal](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/figs/fig1_tpr_fpr.png)
![Figure 2 — recall and false alarms per run (point form, 2B blue, 4B orange); hatched bars = runs with < 5 images](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/figs/fig2_by_run_point.png)
![Figure 3 — red circles / boxes = Qwen 2B proposals; each tile: TP / FN / FP / TN · model + form · client label · run + frame · original file name; boxes cover the whole strand](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/figs/fig3_examples_2b.png)

### LVL-EXP-018 — Qwen3-VL 2B / 4B with client-style prompts: find defects + name them on LineVue images
LVL-EXP-018 | Version: v1.2 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | Test the owner's process (#512): the client only gives a **defect description prompt**, Qwen **finds + names** defects — does it recognise defect images better than EXP-017, and what does Qwen call the defects? |
| Option / variant | **Option A — variant A2a** (P1 client, with defect-type hints) **and A2b** (P2 open) |
| Metrics | AIMS §13.1 **E10 — image level, yes / no only**: **P / R / F1** main + TPR / FPR / Youden J + TP / FN / FP / TN + 95 % group bootstrap CI; AUROC not computable. Plus a **defect-name frequency table** (defect vs good images) |
| Input | Clean LineVue v1, split v4, `train_dev`: sample 50 (same as EXP-017) → all 296 images (157 defect / 139 good) |
| Output | points + defect names per image (raw stored) |
| Accuracy | `train_dev` 296 images, Qwen 2B: **P1 client** P 0.57 / R 0.31 / F1 0.40, FPR 0.26, **Youden 0.05** (CI −0.08–0.17) · **P2 open** P **0.79** / R 0.17 / F1 0.27, FPR **0.05**, **Youden 0.12** (0.04–0.22) · baseline P0 Youden **0.27** (0.13–0.43). 4B (sample 50): P1 / P2 Youden **0.00** (flags almost every image) |
| Good enough? | **Not effective.** Client prompts are **worse** than P0 at finding defect images; **names** only repeat the hints ("dirt" 87 / "rust" 9 — good images also "dirt" 55) or one word ("crack") → unusable for proposing classes. 4B `train_dev` stopped early (#641) |
| Compared with | P0 = EXP-017 point on the same images, re-scored with the same function; 2B vs 4B |
| Improvement | Change **who finds**: Option B — EXP-021 Qwen "eye" vs good images + Qwen names only the cropped region; keep P2 (few false alarms, FPR 0.05) as a **confirmation** step |
![Figure 1 — TPR vs FPR: 3 prompts × 2 models (4B = sample 50)](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/figs/fig1_tpr_fpr_prompts.png)
![Figure 2 — top defect names given by Qwen: defect vs good images](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/figs/fig2_defect_names.png)
![Figure 3 — examples with points + names and original file names (sample 50): good images also called "dirt" / "crack" / "twisted strands"](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/figs/fig3_examples_names.png)

### LVL-EXP-020 — Option B steps B2 + B3: a model learned from client data finds defects → image score + point + OBB (LineVue)
LVL-EXP-020 | Version: v1.1 | Status: SUPERSEDED | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | Replace **the finder**: instead of Qwen (EXP-017 / 018), a model **learned from the client's own images** — does it recognise defect images better than Qwen, and give **point + OBB** of suspected defects? |
| Metrics | AIMS §13.1 **E10 — image level with score**: **AUROC** (main) + AP + P / R / F1 at a threshold + TP / FN / FP / TN + 95 % group CI; runs with **both labels** reported separately. Location: LineVue **has no gold** → point + OBB for the owner to view only |
| Input | Clean LineVue v1, split v4: learned on `train_fit` (586 good / 697 defect), scored on `train_dev` (139 good / 157 defect) |
| Output | Per image: kNN score, probe score, up to 3 regions — **point** (region peak) + **OBB** + region score |
| Status | Superseded before running (owner #634: Stage 0 with Qwen + SAM 3 only) — replaced by EXP-021 |

### LVL-EXP-021 — Option B with Stage 0 models only (Qwen3-VL + SAM 3): Qwen "eye" + kNN on good images finds defects → Qwen names → SAM 3 → point + OBB
LVL-EXP-021 | Version: v1.7 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | Option B **with Qwen + SAM 3 only**: the vision encoder of Qwen3-VL 2B + comparison with the client's `good` images finds defects; Qwen names the region; SAM 3 draws a mask → **point + OBB** |
| Option / variant | **Option B — variant B1** (comparison on the **whole image**; S1 find · S2 name · S3 SAM 3) |
| Metrics | AIMS E10 — **image level with score**: **AUROC** (main) + AP + P / R / F1 at a threshold + TP / FN / FP / TN + group CI; runs with both labels separately. Location: no LineVue gold → contact sheets for the owner + flag for abnormally large SAM 3 masks (≥ 5 % of the image) |
| Input | memory = `good` `train_fit` images (586); scored on `train_dev` (157 defect / 139 good) |
| Output | Per image: kNN score; ≤ 3 regions: point + OBB (heat map) · Qwen name (strongest region) · box → SAM 3 mask → point + OBB |
| Accuracy | `train_dev` 296 images: **AUROC 0.48** (CI 0.39–0.58), AP 0.51; runs with both labels AUROC 0.51 — **chance**. At the Youden threshold (optimistic): P 0.56 / R 0.95 / F1 0.70, FPR 0.86, J 0.09; cross J 0.07 |
| Good enough? | **FAIL (vs baseline)** — worse than text-asking Qwen (EXP-017 point J 0.27). **Contact sheets show why: hot regions are on the BACKGROUND** (soil, robot parts, cars), not on the cable — no cable crop yet, so "different from good images" = "different background". Qwen names: 24 / 24 regions = **"normal"**; SAM 3: 34 small masks (median 0.12 % of the image), none ≥ 5 % |
| Compared with | EXP-017 / 018 (Qwen asked in text, no score) — same Qwen 2B, used differently |
| Improvement | **Cable separation first (S0) is mandatory**: Qwen box "the cable" or SAM 3 → compare only **cable cells** with cable cells of good images; ~46 px Qwen cells may still be coarse for small marks (tile at higher resolution around the cable) |
![Figure 1 — ROC of S1 Qwen "eye" + kNN (AUROC 0.48) and the text-asking Qwen points](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig1_roc.png)
![Figure 2 — heat map + regions: hot colours on soil / robot / cars, not on the cable; Qwen calls the regions "normal"](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig2_examples_heat_point_obb.png)
![Figure 3 — separate heat maps with colour scale (original | 42 × 23 heat map | overlay + regions): defect image insp_40 f9106 — ring around black tape on the cable; good image insp_29 f534 — bright on a person's hand + green robot; soil adds speckle noise everywhere](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig3_heatmap_panels.png)

### LVL-EXP-022 — Cable-only LineVue set (crop + background replacement) with Qwen + SAM 3, then Option B again
LVL-EXP-022 | Version: v1.5 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | EXP-021 showed that Qwen "eye" + kNN measures **how unusual the scene is** (forest, people, robot), not cable defects (AUROC 0.48). Build a **new cable-only set** (original data untouched) and re-run without the background |
| Option / variant | **Option B — step S0** (cable separation) **+ variant B2a** (cropped cable strip) **and B2b** (grey background) |
| Metrics | Data step: share of images with a valid box / mask, flags mask < 1 % / > 40 %, visual check of 20 images. Step S1: AIMS E10 image level with score — **AUROC** (main) + AP + P / R / F1 at a threshold + group CI; runs with both labels separately |
| Input | 586 good `train_fit` + 296 `train_dev` images (split v4); highest-quality sources (original client JPEG; `old_defect_folder` = original PNG) |
| Output | `data/clean/LineVue_v1_cable/{crop, bgfill, mask}/*.png` + `cable_map_*.csv` + `boxes_qwen.json`; then scores / heat maps / regions as EXP-021 for the 2 sets |
| Accuracy | S0: **882 / 882** images with a cable mask (3 flags iou < 0.9). S1 `train_dev` 296 images: **B2b grey background AUROC 0.71** (CI 0.59–0.83), AP 0.73, runs with 2 labels 0.72; Youden threshold: P 0.72 / R 0.69 / F1 0.70, FPR 0.30, **J 0.39** (cross J 0.36) · **B2a crop AUROC 0.61** (0.52–0.69), J 0.21 (cross 0.15) · baseline B1 (whole image) 0.48 |
| Good enough? | **Cable separation (S0) clearly helps:** B2b AUROC 0.48 → **0.71**, cross J 0.36 **> A1 text-asking Qwen 0.27** — the first Qwen + SAM 3-only method above A1. Not yet usable (30 % false alarms on good images at R 0.69). Heat map: bright band on the cable defect (insp_19 f65227) but **point / OBB regions still fall on the grey background**; **Qwen names "normal" 100 %** (55 / 55) |
| Compared with | EXP-021 (whole image) AUROC 0.48 · EXP-017 point Youden 0.27 |
| Improvement | (1) **regions only inside the cable mask**; (2) B2a crop worse than B2b — check the crop (aspect, number of cells); (3) S2 naming needs a tight crop around the mark + another prompt; (4) S3 SAM 3 defect regions after (1) |
![Check of 20 images — red = Qwen box, blue = SAM 3 mask outline | horizontal crop | grey background](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/qa20_cable_mask.png)
![Figure 1 — ROC: B1 whole image (0.48) · B2a crop (0.61) · B2b grey background (0.71) · A1 text-asking point](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig1_roc_b1_b2a_b2b.png)
![Figure 2 — B2b grey background: image | heat map | overlay + regions — bright band on the cable defect but regions on the grey background](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig2_heat_bgfill.png)

### LVL-EXP-023 — B2c: cable crop + colour outside the mask (grey / contrasting green) + light normalisation
LVL-EXP-023 | Version: v1.1 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | The crop (B2a) locates marks on the cable correctly but scores images worse than grey background (B2b, 0.61 vs 0.71). Remove 2 noise sources of the crop: **real background slivers at the edge** (painted) and **robot shadows** (light normalisation); and a **background colour contrasting** with metal (owner #682) |
| Option / variant | **Option B — variant B2c** (crop + paint outside the mask): **B2c-1** grey · **B2c-2** green · **B2c-3** green + CLAHE |
| Metrics | AIMS E10 image level with score: **AUROC** main + AP + P / R / F1 at threshold (optimistic + cross) + group CI; compared with B2a / B2b by **paired bootstrap** by group. Location: top-1 / top-3 contact sheets (visual) |
| Input | EXP-022 cable set (mask + crop box + rotation); original images; memory = good `train_fit` images (flagged dropped), scored on `train_dev` 296 images |
| Output | 3 new PNG sets + `variants_b2c_map.csv` (sha256); scores / heat maps / regions / names per branch |
| Accuracy | `train_dev` 296 images: **B2c-1 grey AUROC 0.65** (CI 0.55–0.73), cross J 0.23 · **B2c-2 green 0.63** (0.55–0.71), cross J −0.05 · **B2c-3 green + CLAHE 0.61** (0.53–0.67), cross J 0.07 · baseline B2a 0.61 · **B2b 0.71** |
| Good enough? | **No branch beats B2b.** B2c-1 slightly above B2a (+0.04, CI −0.04–0.12 — uncertain); **green not better than grey** (−0.02); **CLAHE does not help the image score** (−0.02) although fewer red cells fall on robot shadows; **hot cells appear at the cable / colour border**. The "high-contrast background helps" hypothesis (#682) **not supported** |
| Compared with | EXP-022 B2a (0.61) · B2b (0.71) · A1 (Youden 0.27) |
| Improvement | Keep **B2b for image scoring**; for location the crop (B2a / B2c-1) circles large marks; drop cells next to the mask edge when forming regions; next: **smaller tiles** or a **location measure** (owner circling) rather than background colour |
![Figure 1 — ROC of 5 branches: B2b still highest](../../../../experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/figs/fig1_roc_5_nhanh.png)
![Figure 2 — B2c-1 crop + grey](../../../../experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/figs/fig2_review_crop_gray.png)
![Figure 3 — B2c-3 crop + green + CLAHE](../../../../experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/figs/fig2_review_crop_green_clahe.png)

### LVL-EXP-024 — Option B: clean the good-image memory (drop rare cells) + group regions (smooth the heat map, drop the mask border)
LVL-EXP-024 | Version: v1.1 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | The owner circled real marks (EXP-022 §4.5): top-1 / top-3 cells often fall **next to** the mark; bright streaks / dark patches are not "unusual". Hypothesis: **the "good" memory contains defect-like cells** (scratches, discoloration, dirt, reflections in `good` images) + choosing **single cells** instead of regions. Try fixing both |
| Option / variant | Option B — B2b (grey background) and B2a (crop) + **memory cleaning** + **region grouping** |
| Metrics | E10 image level with score: **AUROC** + AP + P / R / F1 + group CI for r = 0 / 2 / 5 / 10 % (r = 0 = reproduces EXP-022). Location: region contact sheets (visual; no location gold yet) |
| Input | EXP-022 cable set (`bgfill`, `crop`); memory = good `train_fit` images; scored on `train_dev` 296 images |
| Accuracy | Memory cleaning **does not help**: bgfill r 0 / 2 / 5 / 10 % = **0.715** / 0.702 / 0.694 / 0.705; crop 0.607 / 0.596 / 0.605 / 0.602 (r 0 reproduces EXP-022). **Region grouping clearly improves location** (V3, viewing): on 5 owner-circled images the red region (largest total score) **covers the true mark 3 / 5 + partly 1 / 5** (EXP-022 single cells: top-1 0 / 5) |
| Good enough? | Image level stays B2b 0.71 (r 0). Location: **region grouping + dropping the mask border = the region method to use**; regions still reported on good images (72 / 139 good images — some `good` images carry real marks) |
| Compared with | EXP-022 B2b 0.71 · B2a 0.61 |
| Improvement | Keep r = 0; use grouped regions for point / OBB; a **location measure** is needed (owner circles ~30 images); then S3 SAM 3 on grouped regions; `hold` validation |
![Figure 1 — AUROC by r: dropping rare cells does not help](../../../../experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/figs/fig1_auroc_theo_r.png)
![Figure 2 — B2a crop: grouped regions (red = largest total score)](../../../../experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/figs/fig2_vung_crop.png)
![Figure 3 — B2b grey background: grouped regions](../../../../experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/figs/fig2_vung_bgfill.png)

### LVL-EXP-025 — FID-012 P2a: how well SAM 3 draws masks when pointed to the right place (noisy expert prompts), and the best way to turn one point into a SAM 3 prompt (Hydro)
LVL-EXP-025 | Version: v1.3 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | When the **defect location is known** (expert prompts, jittered like real people / machines), how tight are SAM 3 masks; and **how to turn one point into a SAM 3 prompt** (G0 / G1 / G2) for the best mask → lock that method for the pipeline (FID-012 P2b, Stage 1 drafts) |
| Why not Qwen points directly | Qwen points hit only ~61–69 % of defects (EXP-004) → mask failures from Qwen and from SAM 3 would mix; P2a uses expert prompts to **measure SAM 3 only** ("oracle point"); real Qwen points measured in the Q-hit branch (separately) and P2b |
| Metrics (E10) | **mIoU + Dice** (main) · **clDice** (centre-line coverage — long / thin defects) · box derived from mask (IoU, % ≥ 0.5 / ≥ 0.3) · point derived from mask inside the defect · rotated OBB IoU · `disconnected` warning |
| Input | Hydro (CableInspect-AD, internal only — CC BY-NC-SA): **selection part** = every defect with an expert mask in **TRAIN v3**; **gold part** = hydro_sim gold v1 289 frames (scored **once**) |
| Output | mask → box + point + OBB derived from the mask (FID-004); `results/dev.json`, `results/gold.json` |
| Result | **PASS** — gold: **box B0 mIoU 0.420 > point P0 0.271**; keep method G0; real Qwen points ≈ noisy points → propose FID-012 switch point → box before SAM 3; gold 9 units → wide CI |
| Compared with | G0 (one point straight into SAM 3 = EXP-011); B0 expert box (ceiling = EXP-003 tier a) |
![Dev mIoU by prompt](../../../../experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/figs/fig_dev_miou.png)
![C1 — ways of turning a point into a prompt](../../../../experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/figs/fig_dev_c1.png)
![Gold vs dev](../../../../experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/figs/fig_gold_vs_dev.png)

### LVL-EXP-028 — Option A3: asking Qwen in text on enlarged cable tiles — yes / no confidence, 2-image comparison, point + name
LVL-EXP-028 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | Fix the 4 reasons Option A failed (RPT-015 §5a.3): mark < 1 token → **enlarged cable tiles**; no confidence → **probability of "yes"**; no notion of "normal" → **compare 2 images**; follows the prompt → **open prompt without defect-type hints**. Can text-asking Qwen catch up with / beat B2b (AUROC 0.71)? |
| Metrics | E10 image level with score: **AUROC** (main) + AP; secondary: P / R / F1, FPR at a Youden threshold chosen on dev, cross J (2 group halves); 95 % group bootstrap CI · location: highest-scoring tile hits the owner-circled mark (descriptive) · names: number of distinct names, names on good images |
| Input | `data/clean/LineVue_v1_cable/crop/` (horizontal cable strip at original resolution) · `train_dev` 296 images · reference images = 586 good `train_fit` images (A3c) |
| Output | tile + image scores; point + 1–3-word name (A3b) |
| Status | not run |
| Compared with | A1 Youden 0.27 (EXP-017) · A2b FPR 0.05 (EXP-018) · **B2b AUROC 0.71** (EXP-022) — same `train_dev` |

### LVL-EXP-029 — Exploration: Qwen3-VL generates a corpus describing each defect type (text only, no images)
LVL-EXP-029 | Version: v1.1 | Status: DONE | Date: 2026-10-17
| Question | Answer |
|---|---|
| Purpose | Qwen3-VL 2B / 4B write 20 descriptions / type for 11 types → is the corpus diverse and does it separate types? |
| Metrics | **No E10 standard metric** (not an image measurement) → readable descriptions · share of distinct ones · distinct-2 · mean word Jaccard **within type** vs **between types** (between ≈ within → no separation) |
| Input | type names (7 Hydro + 3 client hints + "normal") — no images |
| Output | `results/corpus_<model>.json`, `results/metrics.json` |
| Accuracy | (no answer key — diversity / separation) **2B:** 218 / 220 readable but **many duplicates** (5 / 11 types only 6–8 distinct / ~20), Jaccard within **0.585** / between 0.242 · **4B:** 220 / 220, almost **no duplicates** (9 / 11 types 20 / 20 distinct), distinct-2 0.28–0.55, Jaccard within **0.260** / between 0.106 |
| Good enough? | 4B writes **clearly more varied** and more plausible text; 2B is formulaic, some self-contradictions. Both: within / between ≈ 2.4–2.5 → **some separation at text level**; **unknown whether it helps naming on images** (not measured) |
| Compared with | 2B vs 4B; later a large LLM / hand-written by Claude |
| Improvement | If N2 is reopened (CONS-025: 3 / 3 sources advise **postponing** until a taxonomy exists): use 4B or a large LLM + human filtering; measure method (ii) on Hydro gold boxes |

### LVL-EXP-030 — P0a audit of AUROC 0.71 (run-only / background-only / mask-only baselines) + P0s cable-separation audit + `hold` exposure check
LVL-EXP-030 | Version: v1.2 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | Check whether AUROC 0.71 (EXP-022 B2b) comes from **run / background / cable-mask shape** rather than defects; audit cable separation; check whether `hold` images were exposed — **before** optimising P1 |
| Metrics | Image level (E10): **AUROC** + 95 % group bootstrap CI; paired Δ AUROC; AUROC within each run; location FP on good images (secondary) |
| Input | `train_dev` 296 images (157 defect · 139 good, 14 runs); memory 526 good `train_fit`; cable set (EXP-022); Qwen3-VL 2B "eye" |
| Output | per-image scores per variant; `results/metrics.json`, `auroc_within.json`, `hold_exposure.json`; P0s images for the owner to score |
| Accuracy | A 0.604 (0.52–0.69) · **run only 0.843** (0.74–0.93) · background only 0.411 · mask only 0.383 · A_legacy 0.708 · **A within run 0.612** (0.51–0.74) |
| Good enough? | **PASS** validity C0 (296 / 296 scored, VRAM ≤ 6 GB). Main finding: **pooled AUROC measures "which run the image belongs to" more than defects** |
| Compared with | EXP-022 B2b 0.71 — reproduced 0.708 (`A_legacy`) |
| Improvement | Main metric switched to **within-run AUROC** (decision 39) · owner scores P0s · try other encoders (FID-013) |
![Figure 1 — Qwen input images of each variant](../../../../experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/figs/p0a_inputs.png)
![Figure 2 — label composition of each dev run and the run_rate score](../../../../experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/figs/p0a_run_rate.png)
![Figure 3 — pooled AUROC of the variants and AUROC within each run](../../../../experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/figs/p0a_auroc.png)

### LVL-EXP-031 — FID-013 round 1: DINOv2-small patch-feature kNN · standard anomalib PatchCore · zero-shot AnomalyCLIP on LineVue cable tiles (vs the Qwen-kNN baseline)
LVL-EXP-031 | Version: v1.1 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | FID-013 round 1 — RQ1 (encoder), RQ2 (algorithm, indirect), RQ3 (zero-shot vs normal-reference) on **the same images + same cable tiles**, detector only |
| Metrics | **Within-run AUROC** (decision 39) + CI + **paired Δ vs Qwen-kNN** · macro (secondary) · per-run table · pooled AUROC (reference) · location FP on good · VRAM / time |
| Input | `train_dev` 296 images; memory 526 good `train_fit`; 58 good held aside (region threshold); cable set |
| Output | `results/metrics.json`, `results/drafts_<branch>_train_dev.jsonl`; grid maps in `runs/` |
| Accuracy | Within-run AUROC: **DINOv2 full frame 0.845** (0.784–0.959) · **PatchCore 0.778** (0.700–0.887) · AnomalyCLIP 0.757 (0.662–0.867) · DINOv2 cable tile 0.746 (0.663–0.909) — Qwen-kNN baseline 0.612; **all 4 above the baseline, Δ CIs exclude 0** |
| Good enough? | **PASS** on numbers (296 / 296 scored, baseline sha256 matches) · **PatchCore peak VRAM 8,008 MB > 6 GB** (spills to shared memory — runs but exceeds the C0 resource criterion; CA-024) |
| Compared with | Qwen-kNN baseline EXP-030 A: within-run AUROC **0.612** (0.514–0.736) |
![Figure 1 — inputs of each branch](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/figs/e31_inputs.png)
![Figure 2 — score maps of each branch](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/figs/e31_maps.png)
![Figure 3 — within-run AUROC, Δ vs baseline, FP](../../../../experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/figs/e31_results.png)

### LVL-EXP-032 — FID-012 P1: Qwen-kNN geometry / scale ablation (A / B1 / B1-tight / C1 / C2) on `train_dev`
LVL-EXP-032 | Version: v1.1 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | FID-012 P1: do crop / margin / tiling / zoom make Qwen-kNN better than A (full-frame grey background)? |
| Metrics | **Within-run AUROC** + CI + paired Δ vs A · macro · per-run table · pooled AUROC (reference) · **location FP on good** · selection rules (1) FP ≤ FP(A) + 0.05 · (2) within-run AUROC ≥ A − 0.03 · (3) pointing — **waiting for P0b** |
| Input | `train_dev` 296 images; memory 526 good `train_fit`; 58 good held aside; cable set |
| Output | `results/metrics.json`, `results/drafts_<variant>_train_dev.jsonl` |
| Accuracy | Within-run AUROC: A 0.612 · B1 0.586 · B1-tight 0.680 · C1 0.644 · **C2 0.721** (0.636–0.808); Δ C2 − A **+0.109** (CI −0.026 → +0.205) · location FP on good: A 24.5 % → B1 10.8 % · B1-tight 5.0 % · C1 2.9 % · C2 7.9 % |
| Good enough? | **PASS** C0 (296 / 296 scored, peak VRAM 5,426 MB). Rules (1) FP and (2) within-run AUROC: **all 4 variants pass**; (3) pointing **waits for P0b** → **no variant chosen yet** |
| Compared with | A = EXP-030: within-run AUROC 0.612; FID-013 E1-B DINOv2 cable tile 0.746 (EXP-031, same set) |
| Improvement | Owner circles P0b → score pointing, choose the variant; C2 is the best direction (zoom helps Qwen) but the Δ CI still contains 0 |
![Figure 1 — Qwen input images of each variant](../../../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/figs/p1_inputs.png)
![Figure 2 — score maps of each variant](../../../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/figs/p1_maps.png)
![Figure 3 — within-run AUROC, Δ vs A, location FP](../../../../experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/figs/p1_results.png)

### LVL-EXP-033 — FID-014 steps 0–3: lock group roles + gold reserve, rubric, missing cable masks, ranking scores (sealed), random blind batch 0 (with a show / hide original-label test)
LVL-EXP-033 | Version: v0.4 | Status: APPROVED (plan — decision 52; v0.3 decision 50) | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | Prepare to **audit LineVue Good / Anomaly labels** and **create gold** per FID-014: lock who may use which image groups, draw the gold groups before anyone looks, have a rubric, pre-compute ranking scores (sealed), measure the first 50 images in practice (batch 0) |
| Image scope (V0 manifest v4) | **1,579 images / 613 groups** (`train_fit` 1,283 = 586 good / 697 anomaly · `train_dev` 296 = 139 / 157). **No** `hold` 424 / `test` 226 (rejected in code) |
| Metrics (batch 0 — E10, image level) | time / image · Move / Uncertain rates by code U1–U5 / `visually-hard` (Wilson CI) · background mislabel rate (descriptive) · **original-label test:** difference in time / image and Move rate between shown / hidden halves (CI, **exploratory**) · number of rubric clauses touched |
| Input | split v4: `train_fit` + `train_dev` · S0 cable masks (EXP-022, 882 images) + 697 additional images |
| Output | `group_role.csv` + sha256 · `exposed.csv` · `gold_reserve.csv` · `cable_mask_extra/` · `scores_sealed/` + `SEAL_MANIFEST.json` · `batch_00.csv` + `cvat_map.csv` (neutral codes) + CVAT task · `decisions_v5r1.jsonl` (append only) · `audit_log.jsonl` |
| Result | (V0) steps 1–3 **done**: roles locked (gold 80 images), S0 572 / 572, DINOv2 LOGO + AnomalyCLIP scores **sealed** `d1c322ab9ab1b554`; step 2 batch 0: `batch_00_v2` 25 / 25, `upload0 --mode dry` 0 label leaks, CVAT trial tasks 26 (schema v1) / 27 (v2) — **batch 0 not yet reviewed** |

### LVL-EXP-034 — FID-015 round A1: class suggestion from example images on Hydro TRAIN — DINOv2-small, 5-fold by physical defect, grid of 15 settings × K {1, 3, 5, all}, oracle regions, coverage–accuracy curve
LVL-EXP-034 | Version: v0.3 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | When the defect region is **already correct** (expert mask / box), how often does comparing with per-class example images **guess the right defect type** (7 Hydro classes) at top-1 / top-3; how many examples / class are needed; which setting is best; coverage–accuracy curve for choosing a threshold |
| Error source measured | only **(3) classification** (FID-015 §0) — regions are oracle |
| Protocol | **5-fold grouped by physical defect** per class (locked seed): each fold 80 % anchors / 20 % dev; each physical defect in dev **exactly once** → pooled out-of-fold predictions = whole TRAIN |
| Metrics (E10, region classification) | **Main: top-1 macro over 7 classes at physical-defect level** + top-3; secondary: frame level, 5-class macro; 95 % paired bootstrap CI by physical defect; confusion matrix, per-class recall, balanced accuracy; coverage–accuracy; per run / video; K curve (mean + std over 5 draws); `low_patch_count` group separately; oracle-mask / oracle-box **in separate tables** |
| Selection score | mean top-1 macro (physical-defect level, 7 classes) over **K ∈ {3, 5, all}** × **{oracle mask, oracle box}** |
| Input | Hydro **TRAIN v3**: 2,452 defects (644 with masks) / 3,296 frames / 164 physical defects, 7 classes |
| Output | `results/patches.json`, `results/a1.json`, `results/coverage_accuracy.json`, `results/folds.json`, figures + Word |
| Baselines | most frequent class (spaced strand) · random by class share |
| Result | **PASS** — chosen **E-crop0 \| S-knn** (score 0.567); K = 5 top-1 ~0.53 / top-3 ~0.82, K = all 0.70 / 0.90 (mask 0.708 · box 0.695); guess baseline 0.14; weak classes deposit / bent / crushed (recall 0.52–0.57) |
![Setting selection](../../../../experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/figs/fig_a1_select.png)
![K curve](../../../../experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/figs/fig_a1_k_curve.png)
![Confusion matrix](../../../../experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/figs/fig_a1_confusion.png)

### LVL-EXP-035 — CPU analysis on EXP-034 data (Hydro TRAIN, internal): P1 class-code consistency per physical defect + frame voting · P2 anchors by class × `gradation` + frame balancing · P3 clustering of defect regions (class discovery)
LVL-EXP-035 | Version: v1.1 | Status: DONE | Date: 2026-10-18
| Question | Answer |
|---|---|
| Purpose | Answer 3 questions from CONS-034 with numbers on existing data: (P1) does one physical defect seen in many frames get **the same class code**, does frame voting help · (P2) are **sub-prototypes by `gradation`** / frame balancing better than the chosen method · (P3) does **clustering** defect regions with DINOv2 give groups close to the expert classes (candidate-generation step H2) |
| Metrics | E10 region classification: **top-1 macro 7 classes at physical-defect level** (as EXP-034) · P1: share of consistent defects, codes / defect, entropy, accuracy + coverage after voting · P3: purity, ARI, NMI, noise share, mixed clusters |
| Input | EXP-034 runs (DINOv2-small E-crop0 embeddings, out-of-fold predictions, 2,452 regions / 164 physical defects TRAIN) + `gradation` from the original Hydro labels |
| Output | `results/p1_consistency.json`, `results/p2_gradation.json`, `results/p3_cluster.json`, figures |
| Accuracy | (V0, K = all) **P1:** only **38 %** of physical defects (≥ 2 frames) get one code (CI 32–44 %), mean **2.27 codes / defect**; voting threshold 0.6 → **0.888** correct on **83.5 %** of defects assigned (frame level 0.684; difference +0.20, CI +0.16…+0.26) · **P2:** class × `gradation` prototype **0.660** > class prototype 0.622 (CI +0.006…+0.069) but **< the method in use** S-knn all frames **0.701**; frame / defect balancing **hurts** (≤ 1 frame 0.604, ≤ 3 frames 0.647) · **P3:** HDBSCAN on 1 point / defect: 10 clusters, **purity 0.94, 0 mixed clusters**, but **38 % of defects are noise**; hierarchical 7 clusters: full coverage, purity 0.62, 29 % mixed clusters |
| Good enough? | **PASS** (C0 100 %: `gradation` join 0 mismatches, B0 reproduces EXP-034 top-1 100 %, 0 gold regions; all P1–P3 tables). Pre-registered question for P1: **yes** — voting at 0.6 is more accurate than frame level on the assigned part, at the cost of 16.5 % coverage |
| Compared with | EXP-034 chosen setting E-crop0 \| S-knn (B0 = 0.701 ≈ EXP-034 K = all mask 0.708 / box 0.695) |
| Improvement | (1) FID-016 / FID-015: **voting per physical defect at 0.6 + `uncertain`** as the code-consistency mechanism · (2) **keep S-knn all frames**; no `gradation` sub-prototypes or frame balancing · (3) candidate generation: **HDBSCAN on 1 point / physical defect** + a separate queue for noise — LineVue needs frame linking + real regions |
![P1 codes per defect](../../../../experiments/LVL-EXP-035_20261018_NHAT_QUAN_GRADATION_GOM_CUM_HYDRO/figs/p1_codes_per_defect.png)
![P1 voting coverage–accuracy](../../../../experiments/LVL-EXP-035_20261018_NHAT_QUAN_GRADATION_GOM_CUM_HYDRO/figs/p1_vote_coverage_accuracy.png)
![P2 settings](../../../../experiments/LVL-EXP-035_20261018_NHAT_QUAN_GRADATION_GOM_CUM_HYDRO/figs/p2_configs.png)

### LVL-EXP-036 — Owner-style prompt: Qwen3-VL-4B finds defects (box) + names them, no per-class questions → SAM 3 box → mask → CVAT for the owner (20 LineVue train_dev images)
LVL-EXP-036 | Version: v1.1 | Status: DONE | Date: 2026-10-19
| Question | Answer |
|---|---|
| Purpose | Let the owner **see** what the machine does with only a client-style prompt (no classes): find defects → mask → name |
| Metrics | Main: **owner's visual review** in CVAT. Secondary: **image-level** P / R against client labels ("defect" image = ≥ 1 box), name frequencies |
| Input | 20 LineVue `train_dev` images (10 anomaly + 10 good, in EXP-017 sample order) |
| Output | Qwen boxes + names · SAM 3 masks · CVAT task |
| Accuracy | (V0) Qwen flags **20 / 20 images** → image level P **0.50** · R **1.00** (TP 10 · FP 10 · FN 0 · TN 0) = **no discrimination**. (V3 visual) location: **11 / 20** boxes = **the whole cable section** (SAM 3 masks the whole cable) · **6 / 20** on the support bar / bolts (outside the D-09 inspection region) · **1 / 10** defect image (no. 6) circles a discoloured cable section — possibly correct |
| Good enough? | **FAIL** for the visual-review goal (C1): Qwen 4B with an open prompt does not find specific defects on LineVue cables; generic names (broken strand 7, missing bolt 6, crack 4) |
| Compared with | EXP-018 (same sample, point prompts) |
| Improvement | (1) step 1 "locate" with a text-free detector — DINOv2 inside the cable mask (FID-012 / 013, AUROC 0.845) instead of Qwen · (2) restrict the region to the cable (S0) before asking · (3) naming via example images + class card (FID-015 / 016), not Qwen's own names |
![20 images: Qwen box (yellow) + SAM 3 mask (purple) + Qwen name; caption = client label | Qwen name](../../../../experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/figs/exp036_20_anh.png)

<!-- PART3_END -->
