# Hydro CableInspect-AD — shared split + balanced subsets (LVL-DS-001, v1)

Use these lists so that every team result (zero-shot VLMs, trained detectors, few-shot runs) is scored on the **same frames** and can sit in one table.

**No images are included.** Download CableInspect-AD yourself (licence **CC BY-NC-SA 4.0**, non-commercial, attribution, share-alike) and select frames by `image_file`. Labels come from the dataset's own `cable_*.json`.

## Files
| File | What it is |
|---|---|
| `hydro_split_seed0.csv` | **Base split, unchanged.** One row per frame (4,798): train 2,514 · val 579 · test 790 · excluded 915. The split is **by physical defect**: one real damage spot appears in many consecutive video frames, and all of those frames go to the same split. `excluded` frames are buffer frames between splits; never train or score on them. This is the same split behind all earlier RF-DETR / YOLO / GPT / Qwen numbers on this dataset |
| `lvl_train_K10/K25/K40_per_class_s{0,1,2}.csv` | **Balanced few-shot training sets**, taken from `train` only. Each class appears in **at least K frames** (K = 10, 25, 40), spread across different physical defects, plus K clean frames. The sets are **nested** (K10 ⊂ K25 ⊂ K40 for the same seed). 3 seeds. K stops at 40 because `bent strand` has only 44 train frames |
| `lvl_gold_G579_val.csv` | Scoring set A: the 579 val frames (same as all earlier results) |
| `lvl_gold_Gbal_val_test.csv` | Scoring set B (**class-balanced**): val + test frames, up to 60 frames per class spread across physical defects, plus 60 clean val frames. Val alone is very unbalanced (`bent strand`: 10 boxes from 1 defect) |
| `package_stats.json` | Frame counts per class for every file + sha256 of every file |

## Rules so results stay comparable
1. Train only on `train` frames (or a K-shot list). Never train on val, test or excluded frames.
2. Report on **set B** for per-class numbers, and also on **set A** when comparing with earlier results.
3. Main metric: per-class precision / recall / F1, box matched one-to-one at IoU ≥ 0.3 (also report 0.5).
4. Some boxes in the dataset are **rotated** (`attributes.rotation`; 184 boxes with |angle| ≥ 0.5°, mostly long scratch). Rotate the `[x, y, w, h]` rectangle **about its centre, clockwise in image coordinates (y pointing down)**, take the axis-aligned box that encloses it, and **clip it to the image**. The raw `bbox` field alone is wrong for those boxes.
5. In a K-shot frame, other classes may also be present. Keep their labels; do not delete them.
6. Count results **per physical defect** (cable + `anomaly_id`) as well as per box. Each defect appears in about 15 frames, so per-box scores over-weight long-lived defects.
7. Ignore the green band at the bottom of each frame (it hides tape markers). Natural wear, discoloration and very light marks were left unlabelled on purpose; do not count them as misses.

Reference for these rules: CAL-RPT-022 v1.1 "CableInspect-AD: Dataset Technical Specification, Expert Annotation Standard and EDA" (9 Oct 2026), section 6.

**Rare classes stay rare.** Bent strand has 15 physical defects and welded strand 17 (counting every defect that carries the class). Per-class scores for these two rest on a few defects; report them with the number of defects and a confidence interval.

Questions: Andy Phan.
