# LVL-RPT-004 (EN) — Project flowchart v2: James's brief + LVL design + incoming data
ID: LVL-RPT-004 | Version: v0.6 | Status: DRAFT | Date: 2026-10-13 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: SRS-CS-001…012, SRS-ST1-001…007, SRS-ST2-001…006, SRS-P1-001…007 (SL1, SL2, SL3) · FID-001…005 · LVL-DS-001 · LVL-RPT-001 (flowchart v1)

## Version history
| Version | Date | Change |
|---|---|---|
| v0.1 | 2026-10-11 | First version — owner: draw the latest project flowchart: James's original flow plus the new detailed design, showing where new datasets enter and what happens to them; where hydro_sim enters; analysis report of the flow; how a new dataset declares classes compared with old Hydro (comparison table); where Hydro training frames sit; where the validation gold (scoring only) sits; "Define class — Type, anchors, prompts" comparison table; Hydro mostly in boxes 0 → 5 (#105–#107) |
| v0.2 | 2026-10-11 | Owner #122 / #123: §6 **data-split process for a new client** (only company / industry known, classes unknown: step A by unit + domain at intake, step B class balancing when gold is labeled) + figure; §7 **Hydro — a special case, evidence of imbalance** (unit leakage 100 / 67 / 90 / 0 %, bent strand 5 / 1 / 6 → 8 / 2 / 2) + figure; §4c **data-field table Hydro vs new project** (Type / anchors / prompts per slide + proposed additions, evidence CAL-RPT-022). Flowchart v2 updated with 3 sets, FID-009, mandatory OBB, points, flexible SAM |
| v0.3 | 2026-10-11 | **Rewritten once** (owner #134 "too messy … edited too many times", CA-008): follows boxes 0 → 16 in order; 8-point summary; **compact** flowchart (`luu_do_gon.png`) + project-model figure (`model_song_song.png`); removed a contradictory sentence ("split into 3 sets from the start"); 9 pages. v0.2 kept for comparison |
| v0.4 | 2026-10-11 | Owner #159 "why splitting the dataset this way is best, with reasons and examples": **new §2.3** — 5 constraints from the brief; table comparing 6 split methods (random image / video / unit without class balance / one-shot by class / wait until labeled / LVL two-step) with Hydro evidence; table of 12 design details (reason + example) per FID-009 v0.5 S1–S9; limitations section. Updated per FID-009 v0.5; figure `quy_trinh_chia_khach_moi.png` redrawn (≥ 4 domains, k-fold on TRAIN only, VAL not used to choose thresholds, TEST once per model version). Hydro → §2.4, pretraining → §2.5. 10 pages |
| v0.6 | 2026-10-13 | Owner #375 "draw the new RF / mask models into the diagram — which box": **flowchart v4** (`fig_luu_do_v4.py`) — box 12: RF-DETR Small 7 classes (box) + Mask2Former (mask), public COCO pretraining · box 13: box → mask matched with G1 → point + OBB from mask, RF-DETR-Seg flag · "Auto_Label checkpoint" block = BASELINE for box 13 (EXP-009, not used as initialization) · box 16 scores class-aware box F1 + point + mask + OBB · lane E: box + point for every model (decision 35), status of EXP-002…011 (FID-007 v1.2) |
| v0.5 | 2026-10-12 | Owner #246 "update the latest diagram with real numbers": **flowchart v3** (`fig_luu_do_v3.py`) — real numbers of split **v3** (TRAIN 3,296 · VAL 496 · TEST 657 · buffer 349 frames; units 149 / 30 / 32), gold v1 frozen (289 frames · 494 boxes · GOLD_READY 7 / 7), TRAIN → dev 20 + 454 frames with masks → 379 masks box 4 tier (a), TEST 657 locked; status FID-001…005 / 009 ✓; results EXP-001 (2B 30.6 vs GPT-6 74.4), EXP-002 (2B 33.3 / 4B 30.5), EXP-003 run 1 (SAM 3 1.1 GB · 0.38 s / image · T5 PASS). **Word v0.5** (owner #248–#250): flowchart v3 in section 1; **section 2.4 rewritten** (original dataset, original split per class, re-split v3, gold v1 computation and rationale, why locked, G-579 kept + Auto_Label model results, TRAIN computed on the classes declared in box 1 + **3 separate tests**: VLM alone · SAM 3 alone with expert boxes · full VLM → SAM 3 flow). 15 pages |

## Content
- **Current Word: v0.5** (`LVL-RPT-004_LUU_DO_DU_AN_v0.5.docx`) — as v0.4 + flowchart v3 + new section 2.4.
- **Latest flowchart (v3, real numbers 2026-10-12):** sources `projects/hydro_sim/split/v3/split_assignment.csv`, LVL-RPT-005 E0, EXP-001 / 002 / 003 READMEs.

![Project flowchart v3 — real numbers of split v3, gold v1, EXP-001…003](figs/luu_do_v3.png)

![Project flowchart v3 — English](figs/luu_do_v3_en.png)

## Sources and confidence
Flow of boxes 0–16 + lane E: James's three slides (verified). Design: FID-001 v2.0, 002 v1.0, 003 v1.0, 004 v0.3 (draft), 005 v1.0. Hydro numbers: LVL-DS-001 (counted 2026-10-11); 433 training frames with full masks: Auto_Label CAL-EXP-031. Parts outside the slides (lane D, box 0 as a block, label store, "active model" loop) are **Claude's interpretation**, not new requirements.
