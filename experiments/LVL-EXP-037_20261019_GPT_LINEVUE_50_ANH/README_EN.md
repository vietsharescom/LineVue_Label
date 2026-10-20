# LVL-EXP-037 (EN) — LineVue GPT Test: zero-shot GPT points to defects (box or point, asked separately) and names them → SAM 3 draws the mask → OBB → CVAT; open prompt vs one-class-per-call prompt (with / without class definitions); compared with the SAM 3 ceiling and Qwen
ID: LVL-EXP-037 | Version: v1.3 | Status: DONE | Date: 2026-10-19 | English translation of `README.md`
Traceability: slide 3 cell 1 "LineVue GPT Test — Testing visual recognition capabilities on specialized dataset · Small initial sample set (~50 images) · Visual inspection of output quality & results" · slide 3 cell 2 "Compare bounding box accuracy against proprietary models" · slide 1 cells 1, 3, 4 ("Define class — Type, anchors, prompts" · "VLM finds items — Boxes or points" · "SAM 3 makes masks — Box prompt → mask → OBB") · slide 1 note "Runs once per class, per project"
Owner: Andy Phan | Author: Claude | Model: OpenAI `gpt-6.1-sol` (API) · SAM 3 (`facebook/sam3`, tracker mode, local RTX 2060 6 GB)

## 0. Summary
| Question | Answer |
|---|---|
| Purpose | (Q1) Can GPT **see defects on LineVue cable images** (slide 3 cell 1)? · (Q2) Is a GPT **box or point** the better prompt for SAM 3 to draw the mask, compared with the **SAM 3 ceiling** (expert box) and **Qwen**? · (Q3) Does a **different prompt give different annotations**, and do **class definitions** help GPT name the right class (deposit / welded…)? |
| Metrics | LineVue: visual review + image-level P / R against the client's good / anomaly labels + stability on repeat · Hydro: box P / R / F1 @ IoU 0.3, point inside expert box, **mask mIoU after SAM 3**, wrong-class rate |
| Data | **L50** = 50 LineVue images from the `train_dev` split (25 anomaly + 25 good; same sample as earlier Qwen tests; not the locked hand-over set) · **H20** = 20 Hydro CableInspect-AD frames (public; expert boxes, masks and classes) |
| Result | 750 / 750 calls, 0 errors, 1.93 M input + 0.13 M output tokens ≈ **USD 5** (third-party price list, not confirmed). **Q1 LineVue:** GPT open-prompt box flags **16 / 25** anomaly images (R 0.64) and **7 / 25** good images (FPR 0.28); every box lies **on the cable**. On the 20 images shared with the Qwen3-VL-4B test, Qwen flagged 20 / 20 (FPR 1.00) vs GPT 0.40. GPT's names ("surface abrasion / gouge") are **the same on anomaly and good images**. **Q2 Hydro:** GPT **box** F1 **0.69** (P 0.92); SAM 3 mask mIoU **0.425** ≈ expert-box ceiling 0.483. GPT **point** F1 0.32, mask 0.137 (SAM 3 fills the whole strand, as with Qwen points) → **box clearly beats point** for GPT. Qwen (7 classes per frame) F1 0.05–0.08. **Q3:** asking **one class per call** makes GPT **report the asked class in 50 % of calls where that class is absent** (61 / 121); one region receives 2–7 class labels (19 / 52 regions) → F1 0.20. **Definitions do not fix this** (F1 0.20; wrong-class 0.31 vs 0.36; absent-class hits 69 / 121) |
| Conclusion | **Partly achieved** (§5): GPT **finds defect regions** when asked openly with a box (near the SAM 3 ceiling on Hydro; on LineVue clearly better than Qwen but still flags 28 % of good images) · it **cannot name / classify** zero-shot, even with definitions → keep the order "find the region first, classify afterwards with example images + training" |

## 1. Analysis before the test design (owner discussion, decided)
| # | Question raised | Conclusion (evidence from earlier experiments) |
|---|---|---|
| 1 | Test GPT as James asked, 50 images first | 50 LineVue `train_dev` images; the locked 50-image hand-over set is not touched |
| 2 | What should the prompt say: (1) dataset context + find defects + name them, or (2) "find spaced strand"? | Both: **arm A** = (1), the owner's view (client does not know the classes) · **arm J** = (2), slide 1 "runs once per class" |
| 3 | Does a Qwen point help SAM 3 more than a Qwen box? | **True for Qwen:** point > box (LineVue: Qwen 2B box flagged 99 % of good images, point 33 %; Hydro recall 61–69 % vs 36–43 %; welded 4B mask 0.54 vs 0.25). **But when the location is right, box > point** (expert prompts: 5 / 7 classes; mIoU 0.420 vs 0.271); a point on the cable makes SAM 3 fill the whole strand. GPT may differ → test both |
| 4 | A VLM returns a box **or** a point, not both | Ask in **two separate calls** (asked together, the point tends to be the box centre — not independent) |
| 5 | Can GPT output boxes, points and the annotation itself, while Qwen needs SAM 3? | **No.** Qwen and GPT are the same kind of model: image + text → **text** (coordinates). Neither produces pixel masks → **both need SAM 3** for masks / OBBs |
| 6 | Is a bigger GPT a better annotator? | GPT boxes were far more accurate on Hydro earlier (GPT-6 Astra F1 72.1 · GPT-6.1 Sol 77.7 vs Qwen 2B 30.6) but **GPT-4o only 7.0** → size alone is not the answer. Masks still come from SAM 3 |
| 7 | How do we know a box is wrong and should switch to a point? | Level 1: choose box / point **per class on the gold set** (slide 1 cell 5). Level 2: per-image warning signals (box too large, mask covers the whole strand, box / point disagree, low SAM 3 score) — not measured yet |
| 8 | What happens to the annotation when the prompt changes? | Seen with Qwen: prompt v1 → **0 boxes**, v2 → F1 22.4; names copy the examples in the prompt ("dirt" 87 times incl. good images). For GPT → a **repeat run R** separates "prompt effect" from "GPT's own variation" |
| 9 | Is the prompt James's design or the owner's? | Open prompt = owner; James's design taken literally = **one class per call**; definitions come from the class-card idea — the slides do not mention them |
| 10 | Should SAM 3 itself be tested? | Yes: the same Hydro frames go into the same SAM 3 with three prompt sources — expert box (ceiling), GPT, stored Qwen — to separate "VLM pointed wrong" from "SAM 3 drew badly" |
| 11 | SAM 3 can take text? | Yes (its config has a CLIP text encoder) but it only matches a phrase vector to learned regions, it does not reason or produce names. GPT name → SAM 3 text adds nothing (the label is still GPT's) → **not tested** |
| 12 | With several marks in an image, how would a model know which one is "deposit"? | It cannot zero-shot (earlier: only 38 % of physical defects got a single name). Knowledge comes from definitions (arm Jd), example images (top-1 0.70 earlier) and **training on verified labels** (trained detector F1 0.64–0.66 vs zero-shot 0.07 / 0.09) = James's Stage 1 → Stage 2 loop |
| 13 | Which GPT? "slightly lower but ~5× cheaper — tested in the earlier auto-label round" | Earlier Hydro test: **GPT-6.1 Sol** F1 77.7 vs **GPT-6 Astra** 81.7 (−4), mask 0.346 vs 0.366. Third-party prices: 6.1 Sol $2 / $10 vs Astra $10 / $50 per 1 M tokens in / out (≈ 5×; one source lists Astra at $5 / $25). That run ran out of credit → **gpt-6.1-sol**, LineVue first |

### 1b. Why each prompt arm — purpose and hypothesis (written before running)
| Arm | Why | Question | Measured by | Hypothesis |
|---|---|---|---|---|
| **A-box** | Slide 3 cell 1 "visual recognition" with a client-style prompt (classes unknown); context "only the cable" because Qwen without it boxed bolts; **no example names** (models copy them) | Does GPT see defects on LineVue cable, in the right place? | LineVue visual + image-level P / R; Hydro box F1 | GPT boxes the cable, fewer false alarms than Qwen |
| **A-point** | Box + point in every experiment; Qwen point > box, but right-place box > point for SAM 3; asked separately | Point or box from GPT for SAM 3? | Hydro point-in-box + mask mIoU | GPT boxes are good enough → box ≥ point |
| **R** (repeat A-box) | Without a repeat, prompt effects cannot be separated from GPT's variation | How stable is GPT on the identical question? | LineVue same flag, same names, box IoU | some variation (temperature cannot be set) |
| **J-box / J-point** | James's slide 1 literally: **one class per call**; Hydro only (LineVue has no class list) | Does per-class asking give the right class? | Hydro per-class F1, confusion, boxes on frames without that class; vs Qwen with the same design | GPT returns boxes for absent classes |
| **Jd-box / Jd-point** | Zero-shot may need **class definitions** to tell classes apart; expert definitions verbatim (§2b) | Do definitions reduce wrong-class labels? | Hydro J vs Jd wrong-class rate, F1 | Jd reduces wrong-class labels |
| Hydro controls | Separate "VLM pointed wrong" from "SAM 3 drew badly" | How good is SAM 3 with the right location; how far are GPT / Qwen from it? | mask mIoU: expert box · GPT · Qwen | spaced / bent low even at the ceiling |
**Not done (and why):** box + point in one answer (point = box centre) · SAM 3 text mode / GPT name → SAM 3 text (label is still GPT's) · all 7 names in one call (neither the owner's nor James's design) · hand-over set (locked) · example images (next round).

**Roles (as slide 1):** VLM (Qwen / GPT) = **name + point to the place** (box or point) · SAM 3 = **draw the mask** where it is told → OBB · people = correct in CVAT · project model (Stage 2) = learns from corrected labels.

## 2. Plan (fixed before running)
### 2a. Prompts (box and point always in separate calls; coordinates 0–1000; JSON; "none → `[]`")
Common context: *"This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware."*
| Arm | Prompt (after the context) | Images |
|---|---|---|
| A-box | *Find every defect on the cable that may need repair. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. … Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].* | L50 + H20 |
| A-point | same, with *one point on the defect* and `point_2d` | L50 + H20 |
| R | identical to A-box, second run | L50 |
| J-box / J-point | *Find every instance of the defect type "<class>" on the cable. For each instance give one tight bounding box* (or *one point*) … — 7 calls per frame | H20 |
| Jd-box / Jd-point | J + *Definition of "<class>": <expert definition>* | H20 |

**Prompts exactly as sent** (V0, field `prompt` in `runs/LVL-EXP-037/gpt.jsonl`). Each call = **1 image + 1 text** (context sentence placed before the instruction); every image in the same arm / class receives **the identical text** (33 groups, one text each); no per-image description; client / expert labels are **not** sent to GPT (scoring only). R = the A-box text. J / Jd shown for class `deposit`; the other 6 classes swap the class name (and the §2b definition).
Note (V3): "stranded conductor" is the **cable type**, not a defect name, but it may prime names — 48 / 152 GPT names in A-box / A-point / R contain "strand"; a run without this phrase has not been done.

**A-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable that may need repair. For each defect give one tight bounding box and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "<name>"}]. If there is no defect, output [].

**A-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every defect on the cable that may need repair. For each defect give one point on the defect and a short name (1-3 words) describing the defect. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "<name>"}]. If there is no defect, output [].

**J-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one tight bounding box. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "deposit"}]. If there is no "deposit", output [].

**J-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one point on it. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "deposit"}]. If there is no "deposit", output [].

**Jd-box**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one tight bounding box. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"bbox_2d": [x1, y1, x2, y2], "label": "deposit"}]. If there is no "deposit", output []. Definition of "deposit": Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width.

**Jd-point**

> This is an inspection image of an overhead power-line cable (stranded conductor). Only consider the cable itself; ignore the background, clamps, bolts and support hardware. Find every instance of the defect type "deposit" on the cable. For each instance give one point on it. Coordinates are integers on a 0-1000 scale relative to the image width and height. Output only a JSON list: [{"point_2d": [x, y], "label": "deposit"}]. If there is no "deposit", output []. Definition of "deposit": Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width.

### 2b. Class definitions used in Jd (expert definitions of the Hydro dataset, CableInspect-AD annotation guideline Table S1, as summarised in the owner's dataset specification CAL-RPT-022 v1.1 §3 — verbatim)
| Class | Definition |
|---|---|
| spaced strand | Strands separated. Light: gap opens but the inner layer is not visible. Important: the next inner layer of strands is visible. |
| deposit | Foreign material on the surface. Light: smaller than the width of one strand. Important: larger than one strand width. |
| broken strand | Partial: strand deformed but still continuous. Complete: fully broken but still in place. Extracted: broken and sticking out of the cable. |
| long scratch | Elongated abrasion along the strands. Light: scratch narrower than 1/3 of a strand width. Important: wider than 1/3. |
| crushed | Strands flattened / dented. Light: dented area smaller than one strand width. Important: larger. |
| welded strand | Strands fused (arc / heat). Superficial: strands still individually recognisable. Partial: strands stuck together. Deep: a strand is fully cut by the weld. |
| bent strand | Strand bent out of its lay. Light: deformation smaller than one strand width. Important: larger. |
Note: for spaced strand the expert box marks only the worst section while the mask marks the whole gap, so a GPT box around the whole gap can score low.

### 2c. Flow
GPT box call → SAM 3 **box → mask**; point call → SAM 3 **point → mask** → box, point and OBB derived from the mask. Hydro controls on the same frames and the same SAM 3: expert box → SAM 3 (ceiling); stored Qwen 2B / 4B boxes and points (earlier experiments, 7 classes per frame) → SAM 3. CVAT task with the 50 LineVue images (box, point, both masks) for visual review.

### 2d. Criteria
C0 every call answered · C1 visual review (owner, CVAT) · C2 LineVue image level P / R vs client labels, vs Qwen on the same images · C3 stability A-box vs R · C4 box vs point → SAM 3 (Hydro) · C5 definitions (J vs Jd, Hydro) · C6 warning signals (secondary). "Definitions are needed" is accepted only if Jd clearly reduces wrong-class labels **and** the prompt effect exceeds the repeat variation.

### 2e. Calls and cost
LineVue 150 (A-box, A-point, R) + Hydro 600 (A 40, J 280, Jd 280) = **750 calls**. Step 0: 1 image → 2,580 input / 207 output tokens, 9 s. The API key is read by the script and never printed or logged.

## 3. How it was run
`exp037.py --step models / check / gpt` (750 calls, 4 threads, resumable) → `analyze037.py --step sam / summary / figs / cvat` → `make_report.py`.

## 4. Results
**Run (V0):** 750 / 750 calls, 0 errors, 0 unreadable answers · `gpt-6.1-sol` · 1,927,050 input + 125,170 output tokens (≈ USD 3.9 + 1.3 ≈ **5**) · median **6.8 s per call** (~25 min with 4 threads) · SAM 3: 700 records + 20 ceiling · CVAT task 31 (50 images, 164 shapes).

### 4.1 LineVue, 50 images (Q1) — image level against client labels
| Arm | TP | FP | FN | TN | P | R (95 % CI) | FPR (95 % CI) | boxes / flagged image |
|---|---|---|---|---|---|---|---|---|
| GPT A-box | 16 | 7 | 9 | 18 | 0.70 | 0.64 (0.45–0.80) | 0.28 (0.14–0.48) | 1.7 |
| GPT A-point | 17 | 8 | 8 | 17 | 0.68 | 0.68 (0.48–0.83) | 0.32 (0.17–0.52) | 1.7 |
| GPT R (repeat A-box) | 17 | 8 | 8 | 17 | 0.68 | 0.68 (0.48–0.83) | 0.32 (0.17–0.52) | 1.6 |
| **Same 20 images:** Qwen3-VL-4B box (open prompt) | 10 | 10 | 0 | 0 | 0.50 | 1.00 | **1.00** | — |
| same 20 images: GPT A-box | 7 | 4 | 3 | 6 | 0.64 | 0.70 | **0.40** | — |
| Reference, earlier test on 296 images (different sample): Qwen 2B point / 2B box / 4B box | — | — | — | — | 0.67 / — / — | 0.61 / — / — | 0.33 / **0.99** / 0.73 | — |
- **Stability (A-box vs R):** same defect / no-defect decision on **46 / 50** images · mean best box IoU **0.80** (22 images with boxes in both runs) · name overlap (Jaccard) only **0.46** → locations are fairly stable, names change between identical calls.
- **GPT names (A-box):** anomaly images — surface abrasion 12 · surface scratch 4 · longitudinal scratches 2 · strand abrasion 2 · surface gouge 2 · foreign material 1; good images — surface gouge 4 · strand damage 3 · surface gouges 3 · strand gouging 3 · corrosion 1 → **the same vocabulary on both labels**, not usable to separate them.
- **SAM 3 masks from GPT boxes:** median area **0.15 % of the frame** (Qwen 4B open prompt: 5.6 %) → small regions on the cable, not the whole strand (except a few GPT boxes covering most of the visible cable — images 10, 14, 20 in Figure 1).
- **Visual review (V3, Claude — LineVue has no location ground truth):** every GPT box lies **on the cable**; no more boxes on bolts / support bar as with Qwen; most are thin scratch / abrasion marks along the strands. **GPT points → SAM 3 fills the whole cable** (Figure 3, right column) — the same effect as Qwen points → the problem is **a point on a stranded cable**, not the model that places it.

![Figure 1 — GPT A-box on 25 LineVue images labelled anomaly (yellow = GPT box, purple = SAM 3 mask)](figs/l50_box_anomaly.jpg)
![Figure 2 — GPT A-box on 25 LineVue images labelled good](figs/l50_box_good.jpg)
![Figure 2b — GPT A-point on 25 anomaly images (yellow circle = GPT point, purple = SAM 3 mask — often the whole cable)](figs/l50_point_anomaly.jpg)
![Figure 2c — GPT A-point on 25 good images](figs/l50_point_good.jpg)
![Figure 3 — same images: Qwen 4B · GPT box · GPT point, each through SAM 3](figs/l50_gpt_vs_qwen.jpg)
![Figure 4 — LineVue image level: R / FPR / P per arm, vs Qwen 4B on the 20 shared images](figs/l50_image_level.png)

### 4.2 Hydro, 20 frames (Q2, Q3) — 20 expert defects (8 with masks), 5 clean frames
| Source → SAM 3 | Asked | Box P | Box R | **Box F1 @ IoU 0.3** | Mask mIoU (8 defects with mask) | Point inside expert box | Wrong class |
|---|---|---|---|---|---|---|---|
| **Ceiling: expert box** | — | — | — | — | **0.483** | — | — |
| **GPT A-box** | open, no class | **0.92** | 0.55 | **0.69** | **0.425** | — | — |
| GPT A-point | open, no class | 0.35 | 0.30 | 0.32 | 0.137 | 13 / 17 | — |
| GPT J-box | one class per call | 0.13 | 0.55 | 0.20 | 0.431 | — | 32 / 88 (0.36) |
| GPT J-point | one class per call | 0.05 | 0.30 | 0.09 | 0.163 | 18 / 112 | 21 / 112 (0.19) |
| GPT Jd-box | + definition | 0.12 | 0.65 | 0.20 | 0.433 | — | 34 / 111 (0.31) |
| GPT Jd-point | + definition | 0.05 | 0.35 | 0.09 | 0.153 | 16 / 137 | 20 / 137 (0.15) |
| Qwen 2B box (7 classes / frame) | one class per call | 0.04 | 0.25 | 0.06 | 0.311 | — | 23 / 143 |
| Qwen 4B box | one class per call | 0.04 | 0.25 | 0.08 | 0.220 | — | 23 / 114 |
| Qwen 2B point | one class per call | 0.03 | 0.15 | 0.05 | 0.087 | 12 / 110 | 29 / 110 |
| Qwen 4B point | one class per call | 0.04 | 0.30 | 0.07 | 0.100 | 14 / 164 | 25 / 164 |
- A-box: **0 / 5** clean frames flagged; free names (strand damage, surface corrosion, broken strand…) do not match the expert class names.
- **Absent classes (J / Jd):** GPT still returns regions for the asked class in **61 / 121** J-box calls, **69 / 121** Jd-box, 68 / 121 J-point, 70 / 121 Jd-point (calls asking for a class not present in the frame).
- **One region, several classes:** J-box 52 regions (boxes grouped at IoU ≥ 0.5) — **19** carry ≥ 2 classes, mean 1.7, max 6; Jd-box 68 regions — 21, max 7 (Figure 5: a deposit called bent / broken / crushed / deposit / welded).
- Per class (J-box TP / FP / FN): deposit 4 / 9 / 3 · long scratch 4 / 12 / 1 · welded 2 / 17 / 0 · crushed 1 / 9 / 1 · spaced 0 / 11 / 4 · bent 0 / 10 / 0 · broken 0 / 9 / 0. Jd moves spaced from 0 to 2 TP; the rest is almost unchanged.
- Per-defect mask (8): ceiling 0.77 · 0.08 · 0.34 · 0.68 · 0.73 · 0.85 · 0.21 · 0.20 — GPT A-box 0.74 · 0.08 · 0 · 0.67 · 0.74 · 0.85 · 0 · 0.33 → when GPT hits, the mask **equals the ceiling**; the 2 defects GPT missed score 0.

![Figure 5 — Hydro: green = expert box · red = GPT · purple = SAM 3 mask; columns: A open · J one class per call · Jd + definition](figs/h20_examples.jpg)
![Figure 6 — Hydro: box F1 and mask mIoU per source (orange = SAM 3 ceiling)](figs/h20_metrics.png)

### 4.3 Hypotheses — confirmed or not
| Arm | Hypothesis | Result |
|---|---|---|
| A-box | GPT boxes the cable, fewer false alarms than Qwen | **Confirmed** — all boxes on the cable; FPR 0.40 vs Qwen 4B 1.00 (20 shared images). At image level it is on par with the earlier Qwen 2B **point** result (FPR 0.28 vs 0.33, different sample) |
| A-point | box ≥ point | **Confirmed, clearly:** box F1 0.69 vs 0.32; mask 0.425 vs 0.137 |
| R | some variation | **Partly:** decision stable (46 / 50), location stable (IoU 0.80), **names vary** (Jaccard 0.46) |
| J | boxes for absent classes | **Confirmed:** 50 % of absent-class calls return a region; one region gets several classes |
| Jd | definitions reduce wrong classes | **Not shown:** 0.31 vs 0.36 (small n, no CI), absent-class hits do not drop (69 vs 61 / 121) |
| Ceiling | spaced / bent low even at the ceiling | **Confirmed** for 2 defects at 0.08 / 0.20–0.21 (also low for GPT) |

### 4.4 Deviations from the plan
- **C6 warning signals not done** — Hydro has no cable mask and only 8 defects with masks → an AUROC would be meaningless; postponed until LineVue location ground truth exists.
- **No bootstrap CIs on Hydro** — 20 frames / 20 defects / 8 masks; all Hydro numbers are **descriptive**; small differences (e.g. Jd vs J) are not conclusions.
- The model **does not accept `temperature`** → default sampling (hence the repeat arm R).

## 5. Conclusion
**Partly achieved** (no hard pass / fail threshold; visual review C1 pending on CVAT task 31).
1. **Q1 (slide 3 cell 1 — visual recognition on LineVue):** GPT-6.1 Sol **sees marks on LineVue cables** — it boxes the cable and no longer boxes bolts as Qwen 4B did; at image level it still catches only 64 % of anomaly images and flags 28 % of good images (against client labels, which may themselves be mixed). GPT names do not separate anomaly from good.
2. **Q2 (box or point for SAM 3):** for GPT **the box clearly wins** (Hydro F1 0.69 vs 0.32; mask 0.425 vs 0.137). GPT boxes bring SAM 3 **close to its ceiling** (0.425 vs 0.483). A point on the cable makes SAM 3 fill the whole strand — **for GPT and Qwen alike** → use boxes, not points, as SAM 3 prompts on cables. This is the slide 1 cell 4 path "Box prompt → mask → OBB".
3. **Q3 (prompt → annotation; are class definitions needed?):** the prompt **changes the annotation strongly**: open + box F1 0.69, **one class per call** only 0.20 because GPT **says "yes" to whatever class it is asked about** (50 % of absent-class calls, one region with 2–7 classes). **Text definitions do not fix it.** → Zero-shot **cannot classify**; "definitions are needed" is **not demonstrated with text** — what is needed are example images and training (earlier: example-image top-1 0.70; trained detector F1 0.64–0.66).
4. Against **Qwen with the same one-class-per-call design**, GPT has ~3× the F1 (0.20 vs 0.06–0.08) but still far too many wrong drafts for per-class pre-labelling.

## 6. Assessment and lessons
- **Order of work:** **step 1 find the region (no class, box) → SAM 3 mask → step 2 classify** with example images / class cards / reviewer / trained model. Asking per class from the start creates many wrong drafts — GPT agrees with the class it is asked about.
- **Pipeline implication:** Stage 1 draft source = **GPT open box → SAM 3** (regions) + class assigned afterwards (example images / people). Local Qwen does not reach this level (F1 0.69 vs ≤ 0.08 on Hydro — but only GPT was asked openly; a fair comparison needs Qwen open-box on the same 20 frames: not done yet).
- **Cost:** 750 calls ≈ USD 5 (unconfirmed prices); one open-box call ≈ 2,600 input tokens ≈ USD 0.005–0.006 → the 2,230 LineVue images ≈ USD 13 per pass.
- **Limitations:** LineVue has only image-level labels (locations reviewed by eye) · Hydro sample is small (20 defects / 8 masks, no CIs) · one GPT model, one prompt wording · prices unconfirmed · client labels may be mixed.
- **Next (proposed):** (1) owner review of CVAT task 31 · (2) Qwen open-box on the same Hydro frames for a fair comparison · (3) GPT open box → SAM 3 → classify with example images on Hydro · (4) location ground truth for LineVue · (5) send this folder to James after owner approval.

## 7. History
| Version | Date | Change |
|---|---|---|
| v1.3 | 2026-10-19 | §2a full verbatim prompts (1 image + 1 text per call; "stranded" note) |
| v1.2 | 2026-10-19 | English translation of README v1.2 (results, analysis, figures) |
