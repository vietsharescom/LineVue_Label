# LVL-RPT-014 (EN) — LineVue dataset survey + split + related results + experiment and improvement plan
ID: LVL-RPT-014 | Version: v0.7 | Status: DRAFT | Date: 2026-10-17 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: SRS §5b D-06 / D-07 / D-08 / D-09 / D-10 · SRS-CS-002 / 003 / 004 · owner #575 · #613–#617 · AIMS_MANUAL §13.1 E10 (standard metrics) · LVL-FID-011 v2.1 · LVL-DS-002 v0.3 · LVL-RPT-012 · LVL-RPT-011 · LVL-CONS-024 · James slide 1
Reader: owner (internal). All V0 numbers measured in the 2026-10-17 session with `scripts/linevue_inventory.py`, `linevue_manifest.py`, `linevue_s0a_check.py`, `linevue_image_meta.py`, `linevue_split_similarity.py`; experiment numbers re-read from `experiments/LVL-EXP-*/results/*.json`; older experiment numbers quoted from RPT-012 §3 / RPT-011 v0.9.

## 0. Summary
| Question | Answer |
|---|---|
| What is the dataset? | 2,241 LineVue client images: 1,250 `anomaly` / 991 `good`, **image-level labels only**, **0 boxes / 0 classes**; 13 inspection runs + 4 old videos + 39 loose defect images |
| File problems? | 0 unreadable. **53 problem images** = 39 `old_defect_folder` (PNG RGBA with .jpg extension, 35 sizes, no run / frame; 3 duplicate pairs) + 14 `new_inspection` images in 6 exact-duplicate sets. Extra images to drop: 8 (G1) + 3 (G4) = **11** |
| Cleaning proposal | Drop **11** duplicates; **convert** 36 PNG → JPEG RGB at original size; **2,230** images remain; clean set `data/clean/LineVue_v1/`, `data/raw/` **untouched** |
| Why not a random 70 / 15 / 15 split by image? | Images are video frames (adjacent frames nearly identical → leakage); no gold / classes yet; detection tools must be tested first; runs differ a lot, 5 runs have no good images |
| Split | 5 sets by **proxy group** (frame cluster): train_fit · train_dev · val (gold) · metric test · **exam = whole run `inspection_14`** |
| How is gold obtained? | Stage 0 class discovery on train → owner fixes the classes → **blind human labeling** of val + metric test in CVAT (no machine drafts) |
| Done (v0.5) | Cleaning + split v4 **done**; P1 = EXP-017 **done** (Qwen only, owner #586): point TPR 0.55–0.61 / false alarms 28–33 % (TPR − FPR 0.27); box flags almost every image |
| Metrics (v0.6, AIMS E10) | LineVue image level (Qwen answers yes / no, no confidence score) → **P / R / F1** main: point 2B **0.67 / 0.61 / 0.64** · 4B 0.69 / 0.55 / 0.61; AUROC not computable (§3.0). Location on Hydro: VLM box **F1 @ IoU 0.5** 0.21–0.23 (0.3 secondary); trained RF-DETR **no mAP yet** — re-scoring needed (§6) |
| Basis of "~12 nearly identical frames"? (v0.6) | An **estimate**: 1,209 defect images / ~100 clusters (RPT-012). Re-measured V0: **107 defect groups, median 10 images / group** (mean 11.2, max 47); adjacent frames within a group dHash median **2 bits** → indeed nearly identical. Split v4 **already** splits by group + 30-frame buffer (§2.3); dHash 8 × 8 is too coarse to conclude leakage between groups → propose checking with stronger features |
| Point → SAM 3? (v0.6) | Point is Qwen's best **detection** output (Hydro F1 0.49 vs box 0.23 @ 0.5) but **masks from a point are worse than from a box** (mean mask IoU 0.31 vs 0.47; often the whole strand — L3 / L5) → keep points for finding, do **not** feed a raw point to SAM 3; try point → small box / negative points on Hydro (§3.2) |
| Next | EXP-018 improve Qwen (yes / no · cable crop · descriptive prompt + severity) → hold → exam; waiting for James on 9 questions (label per frame / segment, discoloration, steel pipe…) |

## 1. Dataset status (per-image inventory)
### 1.1 By group — proposal column
| # | Group (by file name) | Label | Images | Runs | Real format | Size | Frame number | Problem | **Proposal** |
|---|---|---|---|---|---|---|---|---|---|
| G1 | `new_inspection_NN` | anomaly | 1,211 | 13 | JPEG RGB | 1920 × 1080 | yes | 14 duplicate images (6 sets, repeated frames within a cluster); 2 named `cable_deform`, the rest `unspecified` | **Keep**; drop 8 extra duplicates (keep 1 / set) |
| G2 | `new_inspection_NN` | good | 791 | 8 | JPEG RGB | 1920 × 1080 | yes | runs 20 / 22 / 46 / 47 / 49 have **no** good images | **Keep**; note limitation; ask the client (q5) |
| G3 | `old_video_1…4` (2024-06-17) | good | 200 | 4 videos | JPEG RGB | 1920 × 1080 | yes | technically no different from new images (owner #546 / #573) | **Keep** as 4 runs |
| G4 | `old_defect_folder` | anomaly | 39 | — | **PNG RGBA** (alpha all 255) with `.jpg` extension | **35 sizes**, ~1653–1797 × 927–945 (cropped) | **no** (name has only an index) | 3 duplicate pairs → 36 distinct; 2 with a black border | **Convert** to JPEG RGB, **keep original size**; drop 3 duplicates; **try to recover run / frame** (image matching) → match: treat like G1; no match: train only |
| | **Total** | 1,250 / 991 | **2,241** | | | | | 53 problem images, 0 unreadable | **2,230** after cleaning |

- Extra checks (V0): 0 label / folder mismatches; 0 unreadable file names; the trailing number = index 0…1249 / 0…990 (no source information); no EXIF in any image → run / frame **only** from the file name.
- Why G4 is **not resized** to 1920 × 1080: upscaling makes the cable ~16 % thicker; black padding creates a "black border = defect" cue → shortcut learning. Size is unified at the **cable crop** step (D-09) for every image.
- Client labels: at least one `anomaly` image (`inspection_05` f670) is, per the owner, only a **very light scratch, no quality impact** (#539); 4 other defect images are **clear** (#540) → `anomaly` ranges from clear to acceptable.

### 1.2 By run (G1 + G2)
| Run | Defect images | Good images | Frames from … to |
|---|---|---|---|
| inspection_04 | 79 | 94 | 652 – 76,917 |
| inspection_05 | 38 | 110 | 144 – 96,534 |
| inspection_09 | 103 | 91 | 12 – 81,672 |
| **inspection_14** (exam) | 120 | 106 | 168 – 84,295 |
| inspection_15 | 9 | 110 | 316 – 9,737 |
| inspection_19 | 198 | 86 | 274 – 91,350 |
| inspection_20 | 252 | 0 | 3,445 – 84,861 |
| inspection_22 | 107 | 0 | 10,290 – 81,648 |
| inspection_29 | 138 | 117 | 84 – 84,890 |
| inspection_40 | 61 | 77 | 12 – 76,398 |
| inspection_46 | 11 | 0 | 9,336 – 9,396 |
| inspection_47 | 73 | 0 | 26,972 – 67,328 |
| inspection_49 | 22 | 0 | 10,948 – 27,229 |
Inference (V3, to confirm with the client — q5): each run is one robot pass along the line recording video; images are extracted frames; run codes skip (04…49) → the client selected 13 runs.

### 1.3 Exact duplicates — keep 1, drop 11
Rule: keep the smallest frame number (G4: smallest index).
| # | Keep | Drop |
|---|---|---|
| 1 | insp_04 f67394 | f67406 |
| 2 | insp_04 f67397 | f67409 |
| 3 | insp_05 f96492 | f96516 |
| 4 | insp_05 f96495 | f96507 · f96519 |
| 5 | insp_05 f96498 | f96510 |
| 6 | insp_29 f12016 | f12028 · f12040 |
| 7 | old idx532 | idx823 |
| 8 | old idx636 | idx849 |
| 9 | old idx651 | idx837 |

### 1.4 Overlapping and empty frames (owner #602 — compared with Hydro) — `scripts/linevue_frame_quality.py`, V0 on the clean 2,230 images
| Phenomenon | Result | Reading |
|---|---|---|
| **Overlap** (same run + same label, adjacent frame numbers) | 2,169 adjacent pairs; most common frame gap **3** (531 pairs), then 6 (337), 12 (127), 9 (126); median **12**; ≤ 30 frames: **62 %**; adjacent dHash ≤ 2 bits: **47 %** (0 bits: 13.5 %) | **YES, like Hydro**: one spot on the cable appears in many nearly identical frames. A 3-frame step suggests the client extracted **1 in 3 frames** (V3) |
| **Empty / dark / overexposed frames** | lowest mean brightness 51.6 (p1 64.0; median 105.7); lowest contrast std 30.3; 0 very dark (< 30), 0 overexposed (> 225), 0 very low contrast (< 15) | **NO empty frames**: all 48 extreme images (below) show the cable + clamp bar clearly |
| **Blurry frames** | lowest sharpness (Laplacian variance) 330.6 (p1 437.2; median 872.9); 23 / 24 blurriest are from **`inspection_22`** (defect images) | run 22 is uniformly slightly blurry — strands still visible; note as a limitation when scoring per run |

![Figure 2 — 24 blurriest images, 23 / 24 from run 22](figs/linevue_blurriest_24.jpg)

![Figure 3 — 24 lowest-std images: actually evenly bright soil, sharp images (owner #604); all 24 from run 14](figs/linevue_lowcontrast_24.jpg)

- **Owner visual review (#603)** of the 24 blurriest — red circles = defects:

![Figure 4 — owner circled defects on the 24 blurriest images (#603)](figs/andy_markup_blurriest_24_defects.png)

| | Count | Images (run · frame) |
|---|---|---|
| `anomaly` image, **owner sees a defect** | 11 | insp_22 f58820 · f58817 · f54858 · f54813 · f54837 · f54876 · f58814 · f54852 · f58781 · f54834 · f54873 |
| `anomaly` image, **owner did not circle** | 12 | insp_22 f58826 · f54798 · f58838 · f58778 · f58766 · f58832 · f54885 · f54882 · f58784 · f58787 · f58793 · f72662 |
| **`good`** image, **owner sees a defect** | 1 | **insp_14 f822** (**exam** run) — red circle at the top of the strand |
- **Hypothesis (V3, needs client confirmation):** within **one frame cluster** some frames show the defect, others do not → the client may label `anomaly` for **the whole frame segment** while the robot passes the defect, although it is clearly visible only in **some frames** (viewing angle / blur). Consequence: image-level labels are **noisy at frame level** → scoring by **group** is more reliable (EXP-017 reports both).
- **`good` image with a defect per the owner** (f822; good f7589 / f8796 also show light marks) → `good` labels are not clean either; f822 is in the **exam** set → note as a limitation, client labels not changed (FID-011).
- **Owner review of the 24 "low-contrast" images (#604)**:

![Figure 5 — owner circled metal discoloration (#604); f81744 shaded = steel pipe, not cable (#605)](figs/andy_markup_lowcontrast_24_discoloration.png)

  **Correction:** these are **not** poor images — they are **sharper and brighter**; low std because of **evenly bright soil**. All 24 are from **`inspection_14` (exam run)**.

| | Count | Images (insp_14 · frame) |
|---|---|---|
| `anomaly`, owner sees a defect | 3 | f84292 · f84295 · f84280 |
| `anomaly`, owner did not circle | 3 | f84268 · f84286 · f84262 |
| **`good`**, **owner sees a defect** | **17** | f1056 · f822 · f936 · f1038 · f1134 · f2652 · f81744 · f81606 · f2592 · f2748 · f2610 · f81462 · f81522 · f2754 · f2796 · f81246 · f2772 |
| `good`, owner did not circle | 1 | f762 |
- **Defect type seen: "metal discoloration"** — not cracks or pitting; **harder to recognise**. Circles mostly at the **top of the strand** (dark band).
- **Major consequence:** the client labeled **17 / 18** good images with visible discoloration as **`good`** → either (a) **the client does not count discoloration as a defect**, or (b) the `good` labels miss defects. If (a): a model that "sees" discoloration is counted as a **false alarm** against client labels. Ask James: **is metal discoloration a defect?**
- **f81744 (`good`): the vertical object is a STEEL PIPE, not the cable** (owner #605) → per D-09 (cable only) the image is **out of scope** → propose a `no_cable` flag (not removed, label not changed); look for similar images before scoring location.
- **Consequence:** overlap is handled by splitting by **frame group** (§2) and scoring by group (EXP-017); no need to drop empty frames. Per-image details: `projects/linevue/frame_quality.csv` (outside git).

## 2. Data split — given the dataset and current pipeline
### 2.1 Why not the usual random split by image (70 / 15 / 15)
| Dataset property | Consequence of a random split by image | Handling |
|---|---|---|
| Images are **video frames**; each defect group median **10 images** (mean 11.2), adjacent frames dHash median 2 bits — nearly identical | frame A in train, frame A+1 in test → falsely high score (Hydro: the old 0.80 was optimistic for exactly this reason — L10) | split by **proxy group** (frames ≤ 30 apart + merge 0-bit dHash duplicates); 30-frame buffer between sets |
| Only **image-level** labels, **no box / class / gold yet** | no location answer key; no class stratification | test tools at **image level** first (P1); discover classes (P2) then **human gold** (P3) |
| Unknown which tool finds defects (Qwen or anomaly detection) | wrong tool → gold / training labels biased toward it | P1 compares tools on `train_dev` with existing labels, gold untouched |
| **13 different runs** (background, lighting); **5 runs without good images** | mixing runs → unknown whether the system works on a new run | keep **one whole run as the exam** (`inspection_14`: 8 defect groups, 0 near-duplicate pairs with other runs) |
| `good` is the **only negative** available | gold with defects only → false alarms on normal cable unmeasurable (main cost: EXP-005 deleting drafts on clean frames 35 / 23) | ~15 % of good groups into the val + metric-test pool (owner #566) |
| ~100 defect groups in total | splitting → a few defects per class | small-class rule (FID-011 §4a); report CIs; ask for more data (q6) |

### 2.2 Five sets — split **v4** on the clean 2,230 images (recorded, `check_leaks` 0; v3 kept as a record)
![Figure 1 — split v4 (clean set 2,230 images): defect (blue) / good (orange) images by role; right label = images (proxy groups)](figs/fig1_split_v4.png)

| Set | Defect images (proxy groups) | Good images (groups) | Used for | Who may touch |
|---|---|---|---|---|
| Train – fit `train_fit` | 697 (84) | 586 (405) | AD learns good images; class discovery; Stage 1 labels; Stage 2 training | every step |
| Train – dev `train_dev` | 157 (20) | 139 (107) | compare tools (EXP-017), choose thresholds / prompts / cluster counts | every step, no training |
| Hold pool → val + metric test | 265 (22) | 159 (101) | re-score the chosen tool (against client labels — FID-011 v3.1) | logged opening |
| Exam = whole `inspection_14` | 120 (8) | 106 (75) | whole-system exam on one run | opened once |
| excluded (frame buffer) | — | 1 | | |
- The 36 `old_defect_folder` images (no run / frame) are train only. Proxy groups are **not** verified physical defects — do not write "N independent defects".
- FID-011 v3.1 (zero-shot, no expert): **image-level scoring against client labels**; human gold (tier 3, §2.4) **postponed**.

### 2.3 Re-checking "~12 nearly identical frames" and leakage between sets (owner #615 — V0, `scripts/linevue_split_similarity.py` on split v4)
**Old basis:** RPT-012 §2 divided 1,209 defect images into ~100 clusters (gap > 30 frames → new cluster) → "~12 frames / defect" — an **average, estimated**, similarity not measured, not confirmed with the client (OPN-08).
| Check | Result (V0) | Reading |
|---|---|---|
| Defect group size | **107 groups**; median **10 images**, mean 11.2, max 47; first-to-last frame median 57 (max 258) | close to "~12"; largest group 47 images |
| Good group size | 743 groups; median **1 image** (mean 1.3, max 7) | good images are sparse — low risk of adjacent-frame leakage |
| Similarity of adjacent frames **within** a group | dHash median **2 bits**; ≤ 2 bits: 66 %; ≤ 10 bits: 98 % | **correct: nearly identical** → splitting by group is mandatory |
| Does split v4 split by group? | **Yes**: whole group into one set (`group_id`); groups with 0-bit duplicates merged (`physical_unit_id`); adjacent frames in different sets within a run: 359 pairs, nearest **16 frames — the excluded buffer image**; otherwise **0 pairs ≤ 30 frames** | **already split this way** since split v1 (FID-011) |
| Near-identical pairs in **different sets** | dHash 0 bits: **0**; ≤ 2 bits: 550 pairs (all same run); ≤ 4 bits: 2,493 same run + 26 different runs | **leakage not concluded**: dHash 8 × 8 is too coarse for cable images — e.g. defect f11120 (train_fit) vs **good** f8796 (train_dev), 2,324 frames apart, differ by 1 bit → dHash captures "same kind of scene", not "same spot on the cable" |
- **Conclusion:** the claim is right in direction; split v4 handles adjacent frames. **Same spot on the cable at distant frame numbers** (robot passing again) **not yet checked** with dHash.
- **Proposal:** check cross-set pairs with stronger features (DINOv2 / CLIP embedding on the cable region, or SSIM on cable crops) for the 550 pairs ≤ 2 bits + a random sample; a person views the 20 closest pairs. Re-split (v5) only if the same cable spot appears in two sets.

### 2.4 How to obtain gold (without an expert)
| Tier | Labels | Measures | When |
|---|---|---|---|
| 1 · Image level | available (`anomaly` / `good`) | whether a tool separates defect / good images (P / R / F1, false alarms) | now (P1) |
| 2 · Location on Hydro | Hydro expert gold (289 frames, 494 defects) | whether a tool points at the right spot | now (P1, test bench — not decisive for LineVue) |
| 3 · LineVue gold | **blind human labeling** of val + metric test: box + point + class + severity; good images marked "clean" | per-class "good enough?", every metric | after P2 (needs a class list) |
Why approved machine drafts are **not** used as gold: circular scoring; Stage 0 misses ~62 % of defects (L2) → gold would miss exactly the hard defects; fixing drafts takes ~6–7 operations / frame vs ~1 new label (EXP-005); slide box 2 "People label". Approved Stage 0 drafts → **training labels** (Stage 1).

## 3. Results by standard metric (AIMS §13.1 E10) + related earlier experiments
### 3.0 E10 comparison (v0.6 — owner #614 / #616; numbers re-read from `results/*.json`, V0 unless noted)
**LineVue image level** (`train_dev` 296 images: 157 defect / 138 good; positive class = `anomaly`; client labels; EXP-017). E10 output type: **image level, yes / no only** → main P / R / F1; AUROC **not computable** (Qwen gives no confidence).
| Model · form | TP / FN / FP / TN | **P / R / F1** (main) | TPR / FPR · Youden J | 95 % CI F1 (group bootstrap) |
|---|---|---|---|---|
| Qwen 2B · point | 95 / 62 / 46 / 93 | **0.67 / 0.61 / 0.64** | 0.61 / 0.33 · **0.27** | 0.51–0.72 |
| Qwen 4B · point | 86 / 71 / 39 / 100 | **0.69 / 0.55 / 0.61** | 0.55 / 0.28 · **0.27** | 0.49–0.70 |
| Qwen 2B · box | 155 / 2 / 137 / 2 | 0.53 / 0.99 / 0.69 | 0.99 / 0.99 · 0.00 | 0.50–0.80 |
| Qwen 4B · box | 142 / 15 / 102 / 37 | 0.58 / 0.90 / 0.71 | 0.90 / 0.73 · 0.17 | 0.54–0.80 |
| Baseline "every image is a defect" | 157 / 0 / 139 / 0 | 0.53 / 1.00 / 0.69 | 1.00 / 1.00 · 0.00 | — |
**Prompts used (verbatim, `config.yaml` EXP-017 = EXP-014; written by Claude — the LineVue client gave no defect description):**
- point: *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."*
- box: *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."*
- **Limitation:** generic prompt, no defect description; the output format **forces label = "defect"** → Qwen **cannot name defects** → the step "Qwen recognises + proposes names, name statistics → person reviews" (owner #512) **not tested** in EXP-014 / 017.

Reading: box F1 ≥ the "guess" baseline only because nearly every image is flagged (Youden ≈ 0) → on a balanced set read **P / R together with TPR / FPR**, not F1 alone.

**Hydro location** (hydro_sim gold v1, 289 frames, 494 defects; different data from LineVue — test bench only, FID-011 v3.1). Qwen prompt EXP-014: **the same two sentences**; RF-DETR / Mask2Former use no prompt (trained on human labels).
| Model (EXP) | E10 output type | **E10 main metric** | Secondary (old scale IoU 0.3) | Note |
|---|---|---|---|---|
| Qwen 2B zero-shot no class · box (EXP-014) | box without score | **F1 @ IoU 0.5 = 0.23** | F1 0.33 (P 0.41 / R 0.27) | @0.7: 0.16 |
| Qwen 4B zero-shot no class · box (EXP-014) | box without score | **F1 @ IoU 0.5 = 0.21** | F1 0.28 (P 0.36 / R 0.22) | @0.7: 0.17 |
| Qwen 2B zero-shot no class · point (EXP-014) | point | **P / R / F1 point-in-box = 0.66 / 0.38 / 0.49** (CI 0.38–0.58) | — | LVL internal standard |
| Qwen 4B zero-shot no class · point (EXP-014) | point | **0.60 / 0.38 / 0.46** (CI 0.35–0.56) | — | |
| RF-DETR Small 7 classes trained on human labels TRAIN v3 (EXP-010, 3 seeds) | box **with score** | **mAP@[.5:.95] / AP50: NOT MEASURED** | class-aware F1 0.64–0.65 · no class 0.70 (P 0.80–0.88 / R 0.59–0.62) · point 0.59–0.60 | stored drafts already thresholded → re-infer at a low threshold to compute mAP (§6) |
| RF-DETR Auto_Label `exp081_m2` on 44 clean frames (EXP-009) | box with score | **NOT MEASURED** | box F1 0.64 (P 0.72 / R 0.58) · point 0.56 | 7 physical defects → describe only |
| YOLO 7 classes (Auto_Label) | box with score | **no LVL number** | 75.1 (V1, Auto_Label scale) | old scale with frame leakage (L10) → **not comparable** |
| Grounding DINO tiny + SAM 2 (CAL project) | box with score | **no LVL number** | P 9.4 % / R 8.6 % on 26 images (V2, RPT-002) | different data and scale → reference only |
| SAM 3 mask from prompt (RPT-011 L3, EXP-011 / 003) | mask from prompt | **mIoU: box → 0.47 · point → 0.31** | — | Dice not computed |
| Mask2Former trained (EXP-010) | mask with score | **mask AP: NOT MEASURED** | mask F1 0.16–0.45 | |
**Level reached (V0, same Hydro gold, available metrics):** zero-shot Qwen **point** F1 0.49 ≈ **70 %** of trained RF-DETR (no class 0.70) and ≈ 80 % of RF-DETR points (0.60); Qwen **box** at IoU 0.5 only 0.21–0.23 — box drawing far behind the trained model. Precision is the biggest gap: RF-DETR 0.80–0.88 vs Qwen point 0.60–0.66. YOLO / Grounding DINO **not measured on LVL gold** → cannot be ranked. LineVue has no location gold yet → image-level comparison only.

### 3.1 Lessons from hydro_sim (from RPT-012 §3 — details RPT-011 v0.9)
| # | Lesson | Numbers (V0) | Relevance here |
|---|---|---|---|
| L1 | Asking Qwen **per class** is almost useless | F1 0.07–0.13; precision 0.04–0.08 | LineVue has no classes → ask **without classes** (P1) |
| L2 | Qwen **no class, point** is best | 2B: P 0.66 / R 0.38 / F1 0.49; box 0.41 / 0.27 / 0.33 | misses ~62 % → try anomaly detection (P1); do not build gold from drafts |
| L3 | SAM 3 works better with a **box** than a point | mean mask IoU 0.47 vs 0.31 | mask-selection rule (H2) |
| L4 | SAM 3 cannot fix Qwen's detection errors | mask F1 0.02–0.04 | ablation Qwen → box → SAM 3 (FID-011 P4) |
| L5 | Point → SAM 3 often masks the whole strand | "highest score" rule picks 548,007 px | cable crop / mask must be checked visually |
| L6 | A model **trained on human labels** far exceeds zero-shot | RF-DETR box F1 0.64–0.65 (7 classes), 0.70 (1 class) — upper bound | Stage 2 worth doing once human labels exist |
| L7 | Masks are weak even after training | Mask2Former mask F1 0.16–0.45 | do not promise masks for every class |
| L8 | Thin / strand defects fail | long scratch mask 0; bent box 0–0.07 | record severity + thin class → box + point + OBB |
| L9 | How many labels are enough | 5 defects / class 0.54–0.64; 10 / class 0.60–0.63 (train-val, EXP-013 raw) | ~20 groups / set on LineVue → only a few classes reach the bar |
| L10 | Adjacent-frame leakage inflates scores | Auto_Label old 0.80 vs reproduced 0.58–0.67 | reason for group split + run-level exam (§2.1) |
| L11 | Bad mask → bad box / point / OBB | box from mask 0.05–0.06 < Qwen box 0.07–0.09 | store geometry provenance + fallback |
| — | EXP-005: Stage 1 drafts on 20 frames | ACCEPT 0; DELETE 133 / 106; clean frames 35 / 23 | false alarms are the main cost → good images needed in gold |

### 3.2 Point → SAM 3 for the next experiment? (owner #617)
| Evidence | Numbers | Level |
|---|---|---|
| Point is Qwen's best zero-shot **detection** output | Hydro: point F1 0.46–0.49 vs box F1 @ 0.5 0.21–0.23; LineVue: point Youden 0.27 vs box 0.00–0.17 | V0 |
| SAM 3 with a **point** gives worse masks than with a **box** | mIoU 0.31 vs 0.47 (L3) | V1 (RPT-011) |
| Point → SAM 3 often gives the **whole strand** | "highest score" rule picks a 548,007 px mask (L5) | V1 |
| SAM 3 **keeps** the point's location, only damages the **shape** | Qwen's original point inside the gold box ≈ point derived from the mask (EXP-011 §4) | V1 |
| LineVue has **no location / mask gold** | — | V0 |
**Proposal:** **keep points for finding defects** (Stage 0), **do not** feed a raw point to SAM 3 as a mask draft. Next test on **Hydro** (has mask gold; E10 metric "mask from prompt": **mIoU + Dice**, share of objects with IoU ≥ 0.5), 3 branches on the stored Qwen points (EXP-014, no new Qwen calls): (a) raw point (baseline) · (b) **point → small box around the point** (fixed size / by cable width) → SAM 3 takes the box · (c) positive point + **negative points** along the cable axis, with the rule "smallest mask containing the point" (H2). The winning branch moves to LineVue once gold exists.

## 4. Experiment proposals (per FID-011 v2.1)
| Phase | Task | Runs on | Status |
|---|---|---|---|
| **P0'** | **Cleaning:** `data/clean/LineVue_v1/` (drop 11 duplicates, convert 36 PNG → JPEG, original ↔ clean map + sha256) · recover run / frame for the 36 G4 images · dataset card · **split v4** | CPU | **DONE** (2,230 images; G4 train only) |
| P1 · EXP-017 | Class-free defect finding: **Qwen 2B / 4B only** point + box (owner #586 — GPT dropped, AD paused); image-level scoring (`train_dev`) | GPU | **DONE** — EXP-017 v1.7 |
| EXP-018 (proposed) | Improve Qwen: A yes / no · B crop around the cable · C1 / C2 prompts describing defect types (+ severity) | GPU ~40–60 min | waiting for approval |
| P1h · EXP-019 | Hydro with classes hidden: Stage 0 as for a new client → compare with the 7 expert classes; measure how much "gold from Stage 0" misses | CPU (reuse EXP-014) | needs approved README |
| P2 · EXP-018 | Class discovery on `train_fit`: clustering → Qwen suggests names → owner fixes classes / prompts / example images / severity | light GPU + person | after P1 |
| P3 | Gold: blind human labeling of val + metric test | person ~2–4 h / set | after P2 |
| P4 | "Good enough?" per class on val | GPU | after P3 |
| P5 | Metric test of each stage (frozen stages) | — | after P4 |
| P6 | Whole-system exam on `inspection_14` | GPU | end of phase |

## 5. Stage 0 options + improvement research
### 5.1 Option A and Option B — they differ in **who finds the defect** (v0.7, owner #619 / #625 / #629)
**Problem:** a new client provides only `anomaly` / `good` labeled images (2,230 images, 107 defect groups / 743 good groups) + one prompt describing defects; no classes, no locations, no expert. Drafts of box / mask / **defect name** are needed for a person to review (James's slides: cold start → Stage 1).
**Assessment:** the `anomaly` / `good` labels are the strongest signal available — stronger than the prompt. Qwen using only the prompt is close to guessing (EXP-017: Youden 0.27, V0); not learning from 991 good images wastes data.

| | EXP-017 (numbers in §3.0) | **Option A** — EXP-018 (running) | **Option B** — proposed |
|---|---|---|---|
| **Who finds defects** | Qwen, on the whole image | **Qwen**, on the whole image | **Anomaly model** (PatchCore / EfficientAD learned from `good`) or a **DINOv2 probe** learning `anomaly` / `good` |
| **What Qwen does** | find + score (label forced "defect") | find + score **+ name itself** | **only names** (+ maybe confirms) the circled region |
| **What Qwen sees** | 1920 × 1080 image downscaled to ~1344 × 736 | as EXP-017 | a **small crop** around the suspicious spot, at original resolution |
| **Prompt** | generic (by Claude) | client-style (#512) + open | client-style, only asks "what defect is this" |
| **Use of `good` / `anomaly` labels** | scoring only | scoring only | **for learning** (991 good + 1,250 defect) |
| **Location for SAM 3** | Qwen point | Qwen point | **box from the heat-map hot spot** (SAM 3 works better with a box: mIoU 0.47 vs 0.31, V1) |
| **Image-level metric (E10)** | P / R / F1 (no score) | P / R / F1 (no score) | **AUROC** + AP + P / R / F1 at a threshold (continuous score) |
| **Weakness** | close to guessing | names attached to wrong points if finding does not improve (EXP-017 false alarms 33 % of good images) | may learn "run / scene" instead of "defect"; very light defects may not show on the heat map |

**Why B may be better (V3, needs measuring):** Qwen 2B / 4B is weak at **finding** small defects in a large downscaled image, better at **describing** a small cropped region; an anomaly model learns the "normal cable" of **this very client**, giving a continuous score + location heat map without a prompt or gold box. **Why run A first:** cheapest, tests exactly the owner's process (#512); if a client-style prompt clearly improves Qwen's finding, B may be unnecessary.

**Option B — steps**
| Step | What | Why | Measure (E10) |
|---|---|---|---|
| **S0** Cable separation (crop / background replacement) | cut the cable region before every step (SAM 3 text "cable" or Qwen box "the cable"); visually check 20 images | removes background (soil / grass / vehicles); client only cares about the cable (D-09); unifies G4 sizes | share of correct cable crops (visual) |
| **S1-kNN** Learn "normal" (find defects) | PatchCore / EfficientAD (anomalib, `.venv-ad` installed) learn the `good` images of `train_fit` | industry standard when only good images exist (MVTec AD) | **image-level AUROC** + AP + P / R / F1 at a threshold chosen on `train_dev` |
| **S1-probe** Use defect labels too | linear probe on DINOv2 patch features, learning `anomaly` / `good` (`train_fit`) | uses 1,250 defect images; light, fits a 6 GB GPU | image-level AUROC — compare with S1-kNN |
| **S3** Heat map → box → SAM 3 (mask) | hottest region → box → SAM 3 with the box → mask | box > point for SAM 3 | contact sheets for the owner; flags "whole-strand mask" / empty mask; Hydro: mIoU + Dice if numbers needed |
| **S2** Qwen names | give Qwen the crop + client prompt: "What defect is this? Name it in 1–3 words" → group similar names → frequency → **proposed class list** + example images | the owner's Stage 0 idea (#512); Qwen describes better than it finds | name table (defect vs good images); owner approves |
| **S4** Person reviews | rank drafts by score → CVAT | becomes Stage 1 labels → Stage 2 | minutes of correction / image |

**Risks to check first:** (1) **learning "run" instead of "defect"** — 5 runs (20 / 22 / 46 / 47 / 49) have only defect images → a model could learn "scene of run 20 = defect"; check: score separately on runs with both labels + cable separation (S0); (2) **noisy client labels** (discoloration on `good`, labels per frame segment — §1.4) → also score by frame group; (3) **very light defects** not on the heat map → recall by severity when available.
**Order (cheapest first, V3 timing):** S0 + S1-kNN on `train_dev` (~1 h GPU) → S1-probe vs S1-kNN (DINOv2 licence + weights **not checked**) → winner → S3 → S2 → S4. Baselines: Option A (EXP-018) and EXP-017. Separate EXP README and owner approval before running.

### 5.2 Performance improvement research (proposed — V3, to be measured)
| # | Direction | Expected | Measured by | When |
|---|---|---|---|---|
| C1 | **Crop around the cable** before every model (D-09) | fewer false alarms from background; unify G4 images | P1 crop vs original | P1 |
| C2 | **Tile at original resolution** instead of downscaling 1920 × 1080 | small defects / light scratches not lost (6 GB VRAM) | recall by severity | P1 / P2 |
| C3 | **Combine** anomaly detection + Qwen (AD circles → Qwen confirms / names) | recall above Qwen's 0.38 | recall by group | after P1 |
| C4 | **Vote across frames** of the same group (video) | one defect appears in ~12 frames → more stable than one frame | P / R by group | P1 / P4 |
| C5 | Threshold **per run** / lighting normalisation | runs differ in background and lighting | false alarms per run | P1 |
| C6 | **SAM 3 mask-selection rule** (highest score / smallest containing the point / multi-signal ranking) + bad-mask flags | avoid whole-strand masks (L5) | mask IoU on Hydro | H2 (CPU) |
| C7 | **Qwen 4B / GPT** on a LineVue sample (decision 36 allows sending images; SRS-P1-001 GPT ~50 images) | zero-shot ceiling | image-level P / R + location | after P1 |
| C8 | **Early Stage 2** once ~5–10 groups / class (L9) | project model beats zero-shot (L6) | box F1 on val | after P3 |
| C9 | **More data**: the train part beyond the `val_` files (q6), neighbouring frames of the same defect | more independent defects → narrower CIs, more classes ≥ 5 groups | groups / class | when the client answers |
| C10 | Measure **correction minutes** in CVAT (pilot 20–40 images) | decide "good enough" by real effort | minutes / defect | after P3 |
| — | Background separation / synthetic background (FID-011 §10 T1 / T2) | only if C1 is not enough | ablation | after P1 |

## 6. Owner decisions needed (at the time)
1. ~~Approve P0' + split v4~~ — done. ~~G4 images~~ — train only. ~~EXP-017 README~~ — done.
2. Approve **EXP-018** (improve Qwen).
3. Send the email to James (LVL-RPT-013 v0.2: split v4 + **9 questions**, 6 attached figures).
4. (v0.6) Approve **re-scoring per E10** (new EXP, reading stored predictions — no retraining): RF-DETR EXP-009 / 010 **mAP@[.5:.95] + AP50 + AP75** + Mask2Former **mask AP** + SAM 3 **Dice**; Qwen box P / R @ IoU 0.5.
5. (v0.6) Approve a leakage check with features stronger than dHash (§2.3).
6. (v0.6) Approve the **point → SAM 3** 3-branch test on Hydro (§3.2).
7. (v0.7) Approve writing an EXP README for **Option B** steps S0 + S1 (§5.1) — after Option A numbers (EXP-018).

## 7. History
| Version | Date | Change |
|---|---|---|
| v0.7 | 2026-10-17 | Owner #629: **§5.1 Option A (Qwen finds + names, EXP-018) vs Option B (anomaly model / probe finds → Qwen names)** — 3-column comparison, steps, risks, order; old §5 → §5.2 |
| v0.6 | 2026-10-17 | Owner #613–#617: **§3.0 E10 comparison table**; **§2.3 re-check of "~12 frames"**; **§3.2 point → SAM 3**; verbatim prompts + limitation (#620) |
| v0.5 | 2026-10-17 | Owner #606: **6 embedded figures**; §2.2 split **v4** numbers |
| v0.4 | 2026-10-17 | §1.4 owner review of 24 "low-contrast" images (#604): bright background, sharp images; 17 / 18 run-14 good images show **metal discoloration** → question to James |
| v0.3 | 2026-10-17 | §1.4 owner review of the 24 blurriest images (#603); 1 `good` image (exam run) with a defect → hypothesis of segment-level labels |
| v0.2 | 2026-10-17 | §1.4 overlapping / empty / blurry frames (owner #602) |
| v0.1 | 2026-10-17 | First version (owner #575) |
