# LVL-RPT-015 (EN) — LineVue Stage 0 with Qwen + SAM 3 only: Option A (asking in text) and Option B (comparing with good images)
ID: LVL-RPT-015 | Version: v0.14 | Status: DRAFT | Date: 2026-10-17 | English translation of `README.md` (2026-10-19, owner #1034)
Traceability: owner #696–#699 (whole-pipeline review + plan, §8–§9) · James's three slides · SRS-P1-002 / 003 · SRS-CS-005 / 007 · SRS §5b D-06 / D-08 / D-09 · LVL-EXP-017 v1.7 · LVL-EXP-018 v1.1 · LVL-EXP-021 v1.4 · owner #634 (Stage 0 = Qwen + SAM 3) · LVL-RPT-014 §5.1 (Options A / B) · owner #512 · #646 · AIMS §13.1 E9 / E10
Reader: owner (internal). All V0 numbers read from each EXP's `results/`; per-run details, example images and history in each EXP README.

## Code map (v0.5 — owner #665 / #666)
**Question:** LineVue Stage 0 (new client — only `anomaly` / `good` labeled images + one prompt), **Qwen + SAM 3 only** (owner #634): can it find defect images + location (point + OBB) + defect names?
- **Code types:** **RPT** = summary report (this one; **not** an option) · **EXP** = one experiment · **Option** = approach (A, B) · **Variant** = A1, A2a… · **Step** = S0–S4.

| Option | Variant | Description | Experiment | E10 main metric (`train_dev` 296 images) |
|---|---|---|---|---|
| **A — Ask Qwen in text** (Qwen finds) | **A1** | generic prompt *"defect on the cable"*, label forced "defect" | EXP-017 | point 2B Youden **0.27** |
| | **A2a** | client-style prompt with defect-type hints (#512), Qwen names | EXP-018 (P1) | 2B Youden **0.05** |
| | **A2b** | open prompt, Qwen names | EXP-018 (P2) | 2B Youden **0.12** |
| **B — Compare with good images** (Qwen "eye" + kNN finds; Qwen names; SAM 3) | **B1** | on the **whole image** | EXP-021 | AUROC **0.48** |
| | **B2a** | on the **cropped cable strip** (rotated horizontal) | EXP-022 | AUROC **0.61** |
| | **B2b** | on the image with **grey background** (frame kept) | EXP-022 | AUROC **0.71** · cross J **0.36** |
| | **B2c-1** | crop + **grey** outside the mask | EXP-023 | AUROC 0.65 |
| | **B2c-2** | crop + contrasting **green** (owner #682) | EXP-023 | AUROC 0.63 |
| | **B2c-3** | crop + green + **light normalisation** (CLAHE) | EXP-023 | AUROC 0.61 |
| | (B2 + memory cleaning + region grouping) | drop rare cells from the good-image memory r 0–10 %; smoothed regions, drop mask border | EXP-024 | cleaning **does not help** (r 0: 0.715 / 0.607); **grouped regions cover the true mark 3 / 5 + 1 partial** on owner-circled images (single cells: 0 / 5) |
| — | (B1-DINOv2) | as B1 but DINOv2 features | EXP-020 | SUPERSEDED — not run (#634) |

**Steps of Option B:** **S0** cable separation (Qwen box + SAM 3 mask; B2 only) → **S1** find (kNN → image score + heat map → point + OBB) → **S2** Qwen names the region → **S3** SAM 3 masks the defect region → **S4** person reviews.
**Data (split v4, clean set 2,230 images):** "normal" memory = **586 `good` `train_fit` images**; scoring = **296 `train_dev` images** (157 defect / 139 good) — same set for every variant; the 697 `train_fit` defect images (B does not need them), `hold` 424 and the exam 226 are not used.

> **v0.9 — read §8 first:** status of the **whole pipeline** (James's slides) on LineVue + comments; **§9** what to keep from the individual EXPs + next plan (EXP-025 point → box → SAM 3 · EXP-026 gold · EXP-027 find + name defects).

## 0. Overall summary (4 experiments done, Qwen + SAM 3 only — v0.6)
**Main result (v0.6):** **cable separation (S0) then comparison with good images on the grey-background image (B2b, EXP-022): AUROC 0.71** (CI 0.59–0.83), cross Youden **0.36** — **first time above Qwen asked in text (A1, 0.27)**; up from 0.48 on the whole image (B1). ⚠ These are **dev** numbers (`train_dev`, 6 settings tried on the same set → optimistic); **`hold` validation not yet scored**. Location (point / OBB) and defect names **not usable yet**: regions fall on the grey background, Qwen says "normal" 55 / 55.

| Variant | EXP | E10 main metric | Note |
|---|---|---|---|
| A1 | 017 | Youden 0.27 | baseline Qwen asked in text |
| A2a / A2b | 018 | Youden 0.05 / 0.12 | client prompt does not help |
| B1 | 021 | AUROC 0.48 | whole image — measures the scene, not the defect |
| B2a | 022 | AUROC 0.61 (cross J 0.15) | cropped cable strip |
| **B2b** | 022 | **AUROC 0.71 (cross J 0.36)** | **grey background — best** |

### 0.0 Details of the first 3 experiments (v0.2–v0.5)
| Variant | EXP | What Qwen does | E10 main metric | Conclusion |
|---|---|---|---|---|
| **A1** ask in text, generic prompt | 017 | find (point / box) | point 2B: P 0.67 / R 0.61 / F1 0.64, FPR 0.33, **Youden 0.27** | best so far — only slightly better than guessing |
| **A2a / A2b** ask in text, client-style prompt | 018 | find + name | 2B A2a **Youden 0.05** · A2b **0.12** (FPR 0.05); 4B 0.00 | worse than A1; names repeat the hint ("dirt") or one word ("crack") |
| **B1** Qwen "eye" vs good images (whole image) → Qwen names → SAM 3 | 021 | find (vision encoder + kNN) · name · SAM 3 point + OBB | **AUROC 0.48** (CI 0.39–0.58) | guessing — hot regions **on the background**, no cable separation (S0) yet |
**Overall conclusion:** with Qwen 2B / 4B + SAM 3, **no method yet finds LineVue defects well enough**. What works: Qwen **confirms** fairly well (A2 P2 false alarms 5 %; B: Qwen correctly calls 24 / 24 background regions "normal"); SAM 3 → point + OBB works technically. **Next: crop the cable** (cable region before any comparison), then repeat B on cable tiles.

### 0.1 Summary of Option A (EXP-017 + 018)
| Question | Answer |
|---|---|
| Asked | Can local Qwen3-VL 2B / 4B, **asked only in text** (zero-shot, no learning from client data), recognise LineVue defect images and **name defects**? |
| Tried | **EXP-017:** generic prompt *"defect on the cable"*, label forced "defect", point + box · **EXP-018:** **client-style** prompts — P1 the owner's example #512 (with defect-type hints) and P2 open (no hints), Qwen **names itself** |
| Metrics (E10) | Image level, yes / no only (no confidence → **no AUROC**): **P / R / F1** main + TPR / FPR / **Youden J** + TP / FN / FP / TN + 95 % CI group bootstrap |
| Data | Clean LineVue v1, split v4, **`train_dev` 296 images** (157 defect / 139 good); client labels |
| Main result | Best is **EXP-017 point**: 2B P 0.67 / R 0.61 / F1 0.64, false alarms 33 %, **Youden 0.27** — slightly better than guessing. Client prompts **worse**: 2B P1 Youden **0.05**, P2 **0.12**; 4B P1 / P2 **0.00** (sample 50). Box flags almost every image |
| Defect names | Not usable: P1 repeats the hint words (**dirt** 87, rust 9 — good images also "dirt" 55); P2 one word (**crack** 41); 4B P2 "twisted strands" even on good images |
| Conclusion | **Option A (Qwen both finds and names on the whole image) is not enough for LineVue Stage 0.** Kept: **P2 open has very few false alarms** (FPR 0.05, P 0.79) → suitable as a **confirmation** step |
| Next | **Option B** — EXP-021: Qwen "eye" compared with the client's good images → score + location; Qwen only names the cropped region; SAM 3 → point + OBB |

## 1. Question and why
The owner's Stage 0 process (#512): a new client gives only images + one prompt describing defects; Qwen recognises and **names**; name statistics → proposed classes for a person to review. These two EXPs measure the **text-asking** part of that process on real client data — **Option A** (RPT-014 §5.1: Qwen is the finder).

## 2. Method (common to both EXPs)
| Item | EXP-017 | EXP-018 |
|---|---|---|
| Model | Qwen3-VL 2B fp16 · 4B nf4 (Apache-2.0); `max_pixels` 1,016,064 (1920 × 1080 → 1344 × 736); `do_sample = false` | as EXP-017 |
| Output form | point + box | point |
| "Defect" image | ≥ 1 readable proposal | ≥ 1 readable point |
| Data | sample 50 → `train_dev` 296 | sample 50 (same images) → `train_dev`; **4B `train_dev` stopped early** (#641) — 4B only sample 50 |

**Prompts verbatim**
| Code | Prompt | Note |
|---|---|---|
| **P0 point** (EXP-017) | *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."* | by Claude; label forced "defect" |
| **P0 box** (EXP-017) | *"Locate every defect on the cable in this image. Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "defect"}]. If there is none, output []."* | as above |
| **P1 client** (EXP-018) | *"This is an inspection image of a cable. The defects can be dirt on the cable, plastic stuck on the cable, or paint or rust. Point to every defect on the cable and name each one in 1-3 words. Output a JSON list only: [{"point_2d": [x, y], "label": "<defect name>"}]. If there is no defect, output []."* | translation of the owner's #512 sentence |
| **P2 open** (EXP-018) | *"Look carefully at the cable in this inspection image. If any part of the cable looks damaged or abnormal, point to each problem and describe it in 1-3 words of your own. Output a JSON list only: [{"point_2d": [x, y], "label": "<short name>"}]. If the cable looks normal, output []."* | no defect-type hints |

## 3. Image-level results — summary table (E10)
**`train_dev` 296 images (157 defect / 139 good)** — positive class = `anomaly`
| EXP · prompt · model | TP / FN / FP / TN | **P / R / F1** | FPR | **Youden J** | 95 % CI (group) | Broken answers |
|---|---|---|---|---|---|---|
| 017 · P0 point · 2B | 95 / 62 / 46 / 93 | **0.67 / 0.61 / 0.64** | 0.33 | **0.27** | F1 0.51–0.72 · J 0.13–0.43 | 0 |
| 017 · P0 point · 4B | 86 / 71 / 39 / 100 | 0.69 / 0.55 / 0.61 | 0.28 | **0.27** | F1 0.49–0.70 | 0 |
| 017 · P0 box · 2B | 155 / 2 / 137 / 2 | 0.53 / 0.99 / 0.69 | 0.99 | 0.00 | F1 0.50–0.80 | 2 |
| 017 · P0 box · 4B | 142 / 15 / 102 / 37 | 0.58 / 0.90 / 0.71 | 0.73 | 0.17 | F1 0.54–0.80 | 0 |
| 018 · P1 client · 2B | 48 / 109 / 36 / 103 | 0.57 / 0.31 / 0.40 | 0.26 | **0.05** | J −0.08–0.17 | **131** |
| 018 · P2 open · 2B | 26 / 131 / 7 / 132 | **0.79** / 0.17 / 0.27 | **0.05** | **0.12** | J 0.04–0.22 | 2 |
| Baseline "every image is a defect" | 157 / 0 / 139 / 0 | 0.53 / 1.00 / 0.69 | 1.00 | 0.00 | — | — |

**Sample 50 (25 defect / 25 good) — 4B of EXP-018:** P1 client P 0.50 / R 0.96, FPR 0.96, **J 0.00** · P2 open P 0.50 / R 1.00, FPR 1.00, **J 0.00**.

**Reading:**
- Balanced set → **F1 alone misleads**: box and the "every image" baseline have F1 0.69–0.71 but J ≈ 0 → read **P / R with FPR / Youden**.
- **P1: 131 / 296 answers truncated** (Qwen repeats `"dirt"` until 512 tokens) → counted as "not found" by the fixed rule → P1's R / FPR biased down; readable parts are all "dirt" → if recovered, P1 would be close to "flag every image" like 4B. Conclusion unchanged.

![Figure 1 — every text-asking Qwen setting (EXP-017 + 018) on the same TPR / FPR plane; further from the diagonal is better](figs/fig1_all_configs_tpr_fpr.png)

## 4. Defect names given by Qwen (EXP-018)
| Model · prompt (set) | Distinct names (defect / good images) | On defect images | On good images |
|---|---|---|---|
| 2B · P1 client (`train_dev`) | 3 / 2 | dirt 87 · rust 9 · paint 1 | dirt 55 · rust 4 |
| 2B · P2 open (`train_dev`) | 1 / 2 | crack 41 | crack 6 · rust 1 |
| 4B · P1 client (sample 50) | — | dirt on cable 23 · black tape 1 | dirt on cable 24 |
| 4B · P2 open (sample 50) | — | twisted strands 20 · surface scratch 2 | twisted strands 16 · **no damage 7** · normal cable 1 |
- Names **do not reflect the image**: P1 repeats the words in the prompt; P2 / 4B use one name for almost every image → the "name statistics → proposed classes" step has nothing to group.
- 4B P2 returns points labeled "no damage" / "normal cable" → the "≥ 1 point = defect" rule counts them as alarms (biases FPR). Lesson for future scoring rules.

![Figure 2 — EXP-018: example points + defect names with original file names — good images also called "dirt" / "crack" / "twisted strands"](../../../../experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/figs/fig3_examples_names.png)

![Figure 3 — EXP-017: TP / FN / FP / TN examples of Qwen 2B (P0)](../../../../experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/figs/fig3_examples_2b.png)

## 5. Conclusion
1. **Qwen 2B / 4B asked in text on the whole image cannot separate LineVue defect / good images well enough** — best Youden 0.27 (EXP-017 point); 4B not better than 2B.
2. **The client-style prompt (#512) does not help and is worse**: defect-type hints make the small Qwen **follow the question** (same as Hydro: per-type prompts precision 0.04–0.08, EXP-002 / 004).
3. **Self-naming is not usable** in this form — names repeat the hint or are a single word.
4. **Kept:** P2 open (2B) has very few false alarms — FPR 0.05, P 0.79 — but catches little (R 0.17) → suitable as a **confirmation** step after another finding step, not as the finder.

## 5a. Why asking Qwen in text (Option A) fails — Qwen3-VL mechanism, comparison with GPT (v0.10 — owner #704–#707)
**Confidence:** configuration numbers from the Qwen3-VL-2B `config.json` (**V0**); Qwen3-VL mechanism from public documentation (**V2**); GPT architecture **not published** → **V3** only.

### 5a.1 The "algorithm" of Option A
No separate algorithm — **ask Qwen once per image** and read the text: 1920 × 1080 image → downscaled to **1344 × 736** → Qwen3-VL 2B fp16 / 4B nf4 greedy generation → read JSON `point_2d` / `bbox_2d` (0–1000 scale) → ≥ 1 readable point = "defect" image → scored against client labels.

### 5a.2 How Qwen3-VL processes the image and prompt (2B)
```
IMAGE 1344×736 → 16×16 px patches → 84×46 = 3,864 patches
  → VISION ENCODER (ViT 24 layers, 1024 dims) — does NOT see the prompt
  → merge 2×2 patches (MLP) → 42×23 = 966 image tokens, 2048 dims (+ DeepStack layers 5 / 11 / 17)
PROMPT → BPE tokenizer (151,936 vocab) → ids → embedding table → 2048-dim text tokens
  → [system tokens][<vision_start> 966 image tokens <vision_end>][prompt tokens]
  → LLM DECODER (28 layers, 2048 dims, MRoPE) — text tokens "look at" image tokens via self-attention
  → generates text tokens: '[{"point_2d": [512, 340], "label": "defect"}]'
```
| Point | Usual ViT (CLIP / DINO) | Qwen3-VL |
|---|---|---|
| Image size | fixed (224 / 518) | keeps aspect, dynamic resolution, limited total pixels |
| Token merging | no | 2 × 2 patches → 1 token: each token ≈ 32 px input ≈ **46 px of the original** |
| Position | learned 1D | 2D RoPE in the ViT; MRoPE (time / row / column) in the LLM |
| Multi-layer | last layer | DeepStack: layers 5 / 11 / 17 injected into early LLM layers |
| Video | no | `temporal_patch_size` 2 — a still image is duplicated into 2 "frames" |

**Prompt:** the tokenizer (BPE, not a network) cuts text → LLM embedding table → **the same LLM** reads text and image tokens together; the output is **text** (coordinates are digits too), no separate geometric head. **Unlike the image:** the image goes through the ViT, text only looks up the table and goes straight into the LLM.

### 5a.3 Why it fails (V3, consistent with V0 numbers in §3–§4)
1. **Marks smaller than one token** (~46 px original; the cable ~1/6 of the frame width → a few tokens) are blended at encoding time; **the vision encoder runs before and does not see the prompt** → changing the prompt ("dirt" / "crack") **cannot recover** lost detail → A1 / A2a / A2b all weak.
2. **No confidence score** — yes / no only → no threshold tuning, no AUROC; sensitivity and false alarms decided by wording.
3. **A small LLM follows the prompt words** more than image evidence (P1: "dirt" on good images; 131 / 296 answers repeated until truncation).
4. **Zero-shot never sees the client's good images** → does not know what "normal" looks like, while `good` images also have discoloration / reflections / light scratches.

### 5a.4 GPT-6 Astra: same principle as Qwen? why did it work on Hydro?
| Point | Qwen3-VL (LVL) | GPT-6 Astra (earlier project) |
|---|---|---|
| Principle | image → tokens + LLM generates text (V0 / V2) | same VLM family (V2) — details not published |
| Use | local, zero-shot, once / image (LineVue) or 7 times per class (Hydro) | API, zero-shot, once, no class (RPT-002 / RPT-004) |
| Image input | **966 image tokens** (V0) | **~2,600 input tokens / frame** incl. prompt (RPT-002) → possibly more image tokens (V3) |
| Size | 2B / 4B (6 GB GPU) | not published, much larger (V3) |
| Hydro | 2B F1 30.6 | F1 **72.1** (P 84.2 / R 63.0) — V2, different set / threshold, reference only |
- Better through **scale + how it sees the image**, not a fundamentally different algorithm (V3): large model, more data → follows prompts less; more image tokens → fewer small marks lost; maybe reasoning / tiling (unknown).
- **GPT not run on LineVue** (dropped per owner #586) → unknown whether GPT works here; Hydro is easier (green screen, thick cable).

### 5a.5 New directions targeting the gaps
| Gap in A | Remedy | Where |
|---|---|---|
| Does not know "normal" + no confidence score | use the 966 image tokens directly, **drop the LLM**, kNN against client good images → continuous score | Option B (B2b 0.71) |
| Background swamps the mark | cable separation + background replacement | S0, EXP-022 |
| Mark < 1 token | **more tokens on the cable**: enlarged cable tiles at original resolution / tile the cable strip | EXP-027 N1, §7.3 item 5 |
| Qwen follows the prompt / repeated names | open prompt + **2 images** (A normal, B where is it different); Qwen only confirms / names | EXP-027 N1, EXP-018 P2 |
| No score + mark < 1 token + no "normal" | **A3**: cable tile ×2, probability of the "yes" token (A3a), point + name on the tile (A3b), compare 2 images with the nearest good tile (A3c) | EXP-028 v0.1 draft (#708) |

### 5a.6 More tokens on the cable (v0.11 — owner #709–#713; plan in EXP-028 v0.3)
**Why cable tokens and not others** (V3 numbers from image size × 16 px patch × 2 × 2 merge, unless V0):
| Token type | Adding more | Evidence |
|---|---|---|
| **Image tokens on the cable** | each token covers a smaller area → a small mark fills most of a token → stands out | inspection scope is the cable only (D-09, #536) |
| Image tokens on the background | **harmful** — adds "unusual" that is not a defect | B1 0.48 → no background 0.71 (V0) |
| Text tokens (long prompts, hints) | add no pixels — the ViT does not see the prompt | A2a with hints J 0.05 (V0) |
| Generated tokens (long "thinking") | add no pixels — the LLM re-reasons on blended tokens | not tried |
- **Limited budget** (`max_pixels`, 6 GB GPU): whole frame 966 tokens, only **~180 on the cable (~19 %)**; enlarging the whole frame enlarges the background too. Crops / cable tiles put almost the whole budget on the cable: B2a crop ~370 · **tile ×2 ~1,900** (~10× B2b).
- Example 20 × 20 px mark: whole image 1 token ≈ 46 px → mark **~19 %** of a token (diluted); tile ×2 1 token ≈ 16 px → mark **fills 1–2 tokens**. Thin marks are diluted even more.
- **Limitation:** enlarging creates no new detail, it only prevents blending; an already faint mark (f670 "very light") cannot be saved. **Counter-evidence:** B2a already has ~2× the tokens of B2b with lower AUROC (0.61 vs 0.71) → more tokens may not suffice → EXP-028 **B2d** (kNN on tiles ×2) measures the token effect separately.

**Cable tokens of the image itself vs from other images** (both useful, different roles):
| | From the image itself | From other images |
|---|---|---|
| Role | **where the mark is** | **"normal" examples** for comparison |
| "More" means | higher resolution (enlarged tiles) | more / more diverse comparison samples |
| In use | B2b, EXP-028 | memory B (586 good `train_fit` images), A3c (nearest good tile) |
- The ViT encodes **each image separately** → other images enter via **kNN** (against a store) or **several images in one query** (A3c).
- Sources of other tokens: client `good` images ✅ in use (contain light discoloration / scratches) · **neighbouring frames of the same run** 💡 not tried (same cable / light / background; > 30 frames apart to avoid the same mark; could become variant B2e) · `train_fit` defect images ⚠️ unknown which tokens are defects · Hydro cable ❌ different domain.

**Tight cropping (owner #712):** the current crop keeps 2 margins of **real background** = mask dilated 12 px + 16 px margin + slant (V0 `scripts/linevue_cable_mask.py`); e.g. crop 357 px / cable ~289 px → margin **~34 px per side (~19 %)**. EXP-028 v0.3 uses **S1 tight** (original SAM 3 mask not dilated, 0 margin, background wedges grey) as the main source, **S0 with margins** as control — risk of cutting edge defects (loose strands) and a few px of mask error; EXP-022: cable-only cells 0.67 < 0.71 → the near-edge band carries information.

## 5b. Option B — EXP-021: Qwen "eye" vs good images → Qwen names → SAM 3 point + OBB (owner #631 / #634)
**Method:** S1 — Qwen3-VL 2B vision encoder (1344 × 736 → 42 × 23 grid, each cell ~46 px original); memory = 10 % of cells of **586 good `train_fit` images** (56,842 cells); cell score = 1 − cos to the nearest cell; image score = mean of the top 1 % cells → heat map → ≤ 3 regions / image (point + OBB). S2 — Qwen 2B names the strongest region on the crop (*"…name it in 1-3 words of your own. If the cable looks normal, answer "normal"…"*). S3 — SAM 3 takes the region box → mask → point + OBB. **Cable not yet cropped.** Scored on `train_dev`.

| Metric (E10 — image level with score) | Value |
|---|---|
| **AUROC** (main) | **0.48** (CI 0.39–0.58) · runs with both labels 0.51 |
| AP | 0.51 (≈ defect share 0.53) |
| At the Youden threshold (optimistic) | TP / FN / FP / TN 149 / 8 / 119 / 20 → P 0.56 / R 0.95 / F1 0.70, FPR 0.86, J 0.09 · cross J 0.07 |
| Regions | 24 / 296 images have regions (10 defect · **14 good**) — **all on the background** (soil, robot parts, cars) |
| Qwen names | **"normal"** 24 / 24 — correct, since the regions contain no defect |
| SAM 3 | 34 masks, median 0.12 % of the image, 0 masks ≥ 5 % |

![Figure 4 — EXP-021: ROC of Qwen "eye" + kNN (AUROC 0.48) next to the text-asking Qwen points](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig1_roc.png)

![Figure 5 — EXP-021: heat map + point + OBB — hot regions on soil / robot / cars, not on the cable; Qwen says "normal"](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig2_examples_heat_point_obb.png)

![Figure 6 — EXP-021: separate heat maps with colour scale — defect image insp_40 f9106: bright ring around black tape on the cable; good image insp_29 f534: bright on a person's hand + robot](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig3_heatmap_panels.png)

**Reading:** the Qwen "eye" **does react** to large clear defects on the cable (black tape, Figure 6 row 1) but the background (people, robot, soil) is as bright or brighter. Comparing the **whole image** with good images, the biggest "difference" is **the background** (each frame / run differs), not the small mark on the cable → chance-level AUROC. The naming + SAM 3 chain works but receives the wrong regions. Heat maps match real objects → the Qwen cell ordering is right, locations are trustworthy.

## 5c. Option B2 — EXP-022: cable separation (S0) then comparison with good images (v0.6)
**S0 (cable-only set, original data untouched — owner #658):** Qwen 2B box "the cable" → SAM 3 mask dilated 12 px → crop rotated horizontal (B2a) / grey background (B2b); lossless PNG; **882 / 882** images with a mask (586 good `train_fit` + 296 `train_dev`); 3 flags; visual check 19 / 20 correct (wrong: steel pipe f81744 — exam set, CA-021). Card LVL-DS-002 v0.4.

| Variant | **AUROC** (group CI) | AP | Runs with 2 labels | At Youden threshold (optimistic) P / R / F1, FPR | Cross J | Images with region defect / good | Qwen names |
|---|---|---|---|---|---|---|---|
| B1 whole image (EXP-021) | 0.48 (0.39–0.58) | 0.51 | 0.51 | 0.56 / 0.95 / 0.70, 0.86 | 0.07 | 10 / 14 | normal 24 / 24 |
| B2a crop | 0.61 (0.52–0.69) | 0.62 | 0.61 | 0.68 / 0.45 / 0.54, 0.24 | 0.15 | 7 / 4 | normal 11 / 11 |
| **B2b grey background** | **0.71 (0.59–0.83)** | **0.73** | **0.72** | **0.72 / 0.69 / 0.70, 0.30** | **0.36** | 41 / 14 | normal 55 / 55 |

![Figure 8 — EXP-022: ROC B1 / B2a / B2b + point A1](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig1_roc_b1_b2a_b2b.png)

![Figure 9 — EXP-022 B2b: bright band on the cable defect (insp_19 f65227) but the point / OBB region falls on the grey background](../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/fig2_heat_bgfill.png)

**Reading:** removing the background is the biggest change (+0.23 AUROC). Grey background (keeping the 1920 × 1080 frame, 42 × 23 grid) beats the crop (~34 × 11 grid) — hypothesis: the crop loses context on both sides and has fewer cells. Exploratory (not pre-registered): cable cells only → AUROC 0.67 (lower) — grey cells next to the cable also carry cable information because the Qwen "eye" attends to the whole image.

## 5d. EXP-023 (B2c) — background colour + light normalisation on the crop, and location vs owner-circled marks (v0.7)
| Branch | AUROC (CI) | Difference vs B2b (paired bootstrap) |
|---|---|---|
| B2c-1 crop + grey | 0.65 (0.55–0.73) | −0.07 (−0.20 – 0.06) |
| B2c-2 crop + green | 0.63 (0.55–0.71) | −0.09 (−0.19 – 0.01) |
| B2c-3 crop + green + CLAHE | 0.61 (0.53–0.67) | −0.11 (−0.23 – 0.01) |
- **A contrasting background is not better than grey; light normalisation does not improve the image score** (fewer cells on robot shadows but more edge noise). B2b remains best.
- **Location** (owner circled real marks on 5 images): top-1 B2a cell **inside the mark on no image**; top-3 inside 1 / 5, at the edge 2 / 5, missed 2 / 5 (V0 viewing). Long bright streaks / dark patches are not "unusual" because the good-image memory has reflections, shadows, discoloration, scratches → EXP-024 (memory cleaning + region grouping).

![Figure 10 — EXP-023: ROC of the 5 branches B2a / B2b / B2c-1..3](../../../../experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/figs/fig1_roc_5_nhanh.png)

![Figure 11 — owner circled real marks (green) on B2a top-1 / top-3 sheets](<../../../../experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs/Screenshot 2026-10-17 192329.png>)

## 6. Limitations
- Scored against **client labels**, not business meaning: `anomaly` may be labeled per frame segment; `good` images show metal discoloration (RPT-014 §1.4) → some "false alarms" may be Qwen seeing real light marks.
- 4B of EXP-018 only on sample 50 (stopped early, #641).
- `train_dev` only; `hold` / exam not opened.
- EXP-021 had no cable crop; only one setting (10 % cells, top 1 %, region threshold percentile 99.5) — no parameter search.

## 7. Why crop the cable + crop method (v0.4 — owner #656–#662)
### 7.1 Why (V0 evidence — EXP-021 §4.3)
![Figure 7 — why crop: the highest-scoring defect image is cable over FOREST — all 3 zoomed regions are tree crowns; the lowest-scoring defect image is cable over SOIL — uniformly purple heat map](../../../../experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/figs/fig4_why_crop_forest_vs_soil.png)

| Evidence | Reading |
|---|---|
| Highest-scoring defect image (idx001134, 0.333): regions R1 / R2 / R3 = **tree crowns**; cable column 0.08–0.09, same as background | Qwen "eye" + kNN measures **how unusual the scene is** (forest absent from good images), not cable defects |
| Lowest-scoring defect image (insp_04 f12331, 0.198 — FN): familiar soil, uniform heat map | a small cable mark cannot reach the "top 1 % unusual cells" |
| Good image with a person's hand + robot (insp_29 f534, 0.296) | unusual scene → false alarm |
| Black tape on the cable (insp_40 f9106) lights up as a ring | the Qwen "eye" **can see** large cable defects — when the background does not dominate |
| 5 runs + `old_defect_folder` have only defect images; background changes per frame / run (soil, grass, forest, vehicles, robot); Hydro was shot on a plain green screen with a thick cable — LineVue in the field, vertical cable ~1/6 of the width | the background is the biggest source of "difference"; inspection scope = cable only (D-09, #536) |

### 7.2 Crop method — a NEW dataset, original data untouched (owner #658)
| Step | What | Why |
|---|---|---|
| C0 Source | read the **highest-quality version available**: `new_inspection` / `old_video` = original client JPEG (clean set is a hard link, byte-identical); 36 `old_defect_folder` images = **original PNG in `data/raw`** (the clean set converted them to JPEG q95 — not used) | no extra compression loss |
| C1 Find the cable | Qwen 2B box *"the cable"* (large object — Qwen boxes large objects better than defects) | Qwen + SAM 3 only (#634) |
| C2 Cable mask | SAM 3 takes the box → cable mask; dilate **12 px** (keep cable edges) | edge defects are not cut |
| C3a **Crop** | bounding rectangle of the mask + 16 px margin; **exact 90° rotation** (vertical → horizontal like Hydro) by array rotation — **no interpolation**; **original resolution kept** | the cable fills most of the image → more Qwen cells on the cable |
| C3b **Background replacement** | keep the image, paint every pixel outside the dilated mask **one fixed grey (128, 128, 128)** | same framing as EXP-021, background removed |
| C4 **Save** | **lossless PNG** (crop, grey background, 1-bit mask); file names keep the original path (`anomaly/…`, `good/…`) with `.png`; downscaling only **when fed to a model** | best quality, reruns lose nothing |
| C5 Mapping log | `cable_map.csv`: original image + sha256 · new file sha256 · Qwen box · SAM 3 score · mask area · crop box · flags (`no_box` / mask < 1 % / mask > 40 % / `no_cable` like steel pipe f81744) | traceability + filter bad crops |
| C6 Check | contact sheet of **20 images** (mask + crop + grey background) for the owner before the full run | catches boxing the clamp bar / steel pipe |
| Location | `data/clean/LineVue_v1_cable/{crop, bgfill, mask}/` + `cable_map.csv` (outside git) — entry added to card LVL-DS-002; `data/raw` / `data/clean/LineVue_v1` **untouched** | #658 |
- First scope: 586 good `train_fit` + 296 `train_dev` images (enough for S1); the rest later.
- Size estimate (V3): crop PNG ~0.3–0.8 MB, grey background ~0.5–1 MB / image → < 2 GB for 882 images; drive D had 147 GB free (V0).

### 7.3 Done (EXP-022 — §5c) and next (proposals, waiting for approval)
1. ✅ Repeated Option B on the crop set (B2a 0.61) and grey background (**B2b 0.71**).
2. **Score validation once on `hold` 424 images** with B2b, **same parameters + threshold chosen on `train_dev`** → non-optimistic number (opens `hold`; exam stays closed).
3. **Regions only inside the cable mask** (point / OBB currently fall on the grey background) — fix the region step, image score unchanged; then S2 naming on cable regions.
4. S3 SAM 3 mask of the defect region after step 3.
5. If more sensitivity is needed: cut the cable strip into higher-resolution tiles before the Qwen "eye".

## 8. Whole LineVue pipeline — status and comments (v0.9 — owner #696 / #698 / #699 point 1)
> **OUTDATED (2026-10-18, CA-033):** this table stops on 17 Oct and misses EXP-025 / 030–035 + FID-012–016. **Current map: LVL-RPT-018** (updated at every EXP done). Kept for traceability.
Pipeline per James's three slides (cold start → Stage 1 → Stage 2). V0 numbers from EXP READMEs / `results/`; comments V3 when inferred. **All LineVue numbers are dev (`train_dev`)**.

| Step (James's slides) | LineVue done | Best result | Comment |
|---|---|---|---|
| Data + split | ✅ clean set 2,230 images, split v4 by frame group, `check_leaks` 0 (LVL-DS-002) | dev 157 / 139 images (20 defect groups) · `hold` 265 / 159 (22) · exam `inspection_14` 120 / 106 (**8**) | correct; **thin** (wide CIs); `hold` / dev share runs with train → only measures "seen runs"; only the exam measures a new run. Keep v4 |
| Class definition | ❌ | **0 classes** | Qwen naming not usable (§4); James's question on the meaning of `anomaly` (RPT-013) unanswered |
| Gold set | ❌ | image level = **client labels** (noisy: f670, run-14 discoloration); location = **5 images** circled by the owner | FID-011 v3.1 §6 "no human gold" → gold needs a decision change (§9, EXP-026) |
| S0 cable separation (Qwen box → SAM 3) | ✅ EXP-022 | **882 / 882** masks, visual check 19 / 20 | **what Qwen + SAM 3 do best** (large object). Done for good `train_fit` + `train_dev` only |
| S1 finding — image level | ✅ A1 / A2 / B1 / B2 (EXP-017 → 024) | **B2b AUROC 0.71** (CI 0.59–0.83), cross J 0.36 · A1 Youden 0.27 | first signal; dev numbers, ~10 settings tried → optimistic. **Risk (V3):** the score may partly come from **cable-mask shape / grey border** (cable cells only → 0.67) → "mask only" check needed (EXP-025 step A0) |
| S1 finding — location (point / OBB) | ⚠️ EXP-022 / 024 | grouped regions cover the true mark **3 / 5 + 1 partial** (V3, viewing); **72 / 139 good images** also have regions | no location measure yet (needs ~30 circled images, PA-025). Point / OBB come from the kNN heat map, **not** from Qwen pointing |
| S2 region naming | ⚠️ EXP-021 / 022 | Qwen says **"normal"** 55 / 55 regions | partly right (many regions on background); **no defect name produced yet** |
| S3 SAM 3 defect mask | ⚠️ EXP-021 (wrong regions, on background) | — | not yet run on grouped regions. Hydro (EXP-011): Qwen point → SAM 3 good only for compact classes (welded 4B mask 0.54), long / thin ≤ 0.07 |
| Score "good enough?" | ❌ | — | needs gold |
| Stage 1 (VLM + SAM 3 drafts → person fixes in CVAT) | ❌ on LineVue | Hydro (EXP-005): fixing drafts ~6–8× operations vs labeling from scratch | drafts not good enough to make correction faster than labeling |
| Stage 2 (project pre-label model, retrained) | ❌ on LineVue | Hydro (EXP-010): class-aware box F1 0.64–0.66 vs zero-shot 0.07 / 0.09 | needs approved labels (Stage 1) first |
| Validation `hold` / exam | ❌ | — | not opened; PA-026 |

**Whole-pipeline comments:**
1. **The bottleneck is finding small marks on the cable** (S1 location + S2 name). Qwen 2B / 4B is good with **large objects** (finding the cable) and **confirming** (P2 open FPR 0.05), weak with small marks; 4B not better than 2B.
2. **The best method so far is "compare with good images" on background-removed images** (B2b) — uses the client's good images without declaring classes; matches the zero-shot direction (FID-011).
3. **Stage 0 not complete:** S3 / S4 not run on correct regions; no classes, no gold → slide 1's "good enough?" cannot be answered yet.
4. **All conclusions rest on client image-level labels** — labels include "very light, acceptable" marks (f670) and good images with discoloration → metric ceiling below 1; James must clarify the meaning of `anomaly`.
5. A usable Hydro lesson: **point to find, box to draw** (RPT-011) — applied in EXP-025.

## 9. Best of the individual EXPs + next plan (v0.9 — owner #699 points 2–5; **proposals, waiting for approval**)
### 9.1 Keep / drop
| Keep | Evidence (V0) | Used in |
|---|---|---|
| **S0 cable separation** Qwen 2B box "the power cable…" → SAM 3 mask dilated 12 px | 882 / 882, 19 / 20 (EXP-022) | every later step |
| **B2b grey background + Qwen 2B "eye" + kNN on 586 good images**, unfiltered memory (r = 0) | AUROC 0.71 (EXP-022); r 0 best (EXP-024) | image scoring |
| **Region grouping** (Gaussian σ 1 cell, drop mask border, rank by total score) | 3 / 5 + 1 partial vs single cells 0 / 5 (EXP-024, V3) | location |
| **Qwen point > Qwen box for FINDING** | LineVue 2B Youden 0.27 vs 0.00 (EXP-017); Hydro no class 2B F1 0.49 vs 0.33 (EXP-014); Hydro per class recall 61.5 / 69.4 vs 42.7 / 36.2 (EXP-004) | point source |
| **SAM 3 box > point for DRAWING**; SAM 3 **does not move the point location**, only damages the shape | RPT-011 key finding; EXP-011 | S3 |
| **Qwen open prompt as a confirmation step** | P2 2B FPR 0.05, P 0.79 (EXP-018) | filter false alarms |

**Drop:** client prompt with defect-type hints (A2a, J 0.05) · Qwen box for finding (flags every image) · whole-image comparison (B1 0.48) · memory cleaning (EXP-024) · background colour / CLAHE (EXP-023) · 4B (not better than 2B, slower).

> **Owner #714:** record the debate + ask for consultation first — **LVL-CONS-025** (7 debate points, Q1–Q9). **Do not run K1–K7 until the final option is fixed.**

### 9.2 Plan (proposed order)
| # | Task | Owner question | Needs first | GPU |
|---|---|---|---|---|
| K1 | **EXP-025 step A0** — "mask only" check: score B2b on images with only the cable mask (cable painted uniform grey) → high AUROC means part of 0.71 comes from mask shape | #696 | approval of EXP-025 README | ~15 min |
| K2 | **EXP-025 part H (Hydro gold)** — Qwen point → **box** → SAM 3: reuse **stored** Qwen points (EXP-014 no class), no new Qwen calls; compare 5 ways of prompting SAM 3 (§9.3) | #699 point 4 | as K1 | ~1–2 h (V3) |
| K3 | **PA-025** owner circles ~30 `train_dev` images (mark + clarity + own name) → location measure CT-025 | #696 | owner | — |
| K4 | **EXP-025 part L (LineVue)** — pipeline to SAM 3: S0 → S1 (B2b + grouping; and Qwen point on the **cable crop**) → winning point → box method of K2 → SAM 3 → mask → point + OBB; scored on owner-circled images | #699 point 4 | K2 + K3 | ~1 h |
| K4b | **EXP-028 (A3)** — Qwen asked in text on enlarged cable tiles: scored yes / no (A3a), point + name (A3b), 2-image comparison (A3c); compare with B2b 0.71 | #704–#708 | approved README; add logit + 2-image functions to `vlm_run` | ~1–2 h |
| K5 | **EXP-027** — find + name defects (§9.5); the Hydro part can run now (gold boxes, 7 classes hidden) | #699 point 5 | approved README | ~1–2 h |
| K6 | **EXP-026** — LineVue gold per the original plan (§9.4) | #699 point 3 | **owner changes FID-011 §6** + draft class list (K5) | — (human labeling) |
| K7 | One-time validation on `hold` (PA-026) / EXP-026 gold with the fixed setting | — | K1–K6 | ~1 h |

### 9.3 EXP-025 — Qwen point → box → SAM 3 (answer to #699 point 4)
**Yes — convert the point to a box before SAM 3**, but the box is **not** the Qwen box (worst) — it is **built around the point**. Compared on the same Hydro gold, same SAM 3, same scorer as EXP-011:
| Code | Fed to SAM 3 | Idea |
|---|---|---|
| G0 | 1 point (as EXP-011) | baseline |
| G1 | fixed square box centred on the point, side = {5, 10, 20} % of the short image side | simplest point → box |
| G2 | point + G1 box together | keep the point, box limits the mask |
| G3 | positive point + 2 negative points on the cable, ± d along the cable | block "whole strand" masks (EXP-006) |
| G4 | point → SAM 3 several masks → smallest mask inside the cable mask, then its box → SAM 3 again | box proposed by SAM 3 itself |
Choose the method + size on **Hydro DEV20**, report on gold v1 289 frames: mask IoU / Dice, box-from-mask F1 @ 0.3 / 0.5, point inside gold mask, OBB IoU, per class + CI. Then apply the winner to LineVue (K4), with the box around the grouped-region point **clipped to the cable mask**.

### 9.4 EXP-026 — LineVue gold per the original plan (answer to #699 point 3)
Original plan = James slide 1 box 2 *"People label a small set; it is never trained on"* + RPT-014 P3 (blind human labeling of half of `hold` as val + metric test in CVAT). **Obstacle:** FID-011 v3.1 §6 "no human gold" and owner #579 (owner is not an expert; James: propose yourself, no verification) → **owner must decide to change** before doing it. Proposed design (V3):
- ~**50 defect images** from `hold` (spread over 22 groups, ≥ 1 per group), random with a seed, **no machine drafts** (blind); good `hold` images not labeled (image-level false alarms only).
- Each mark: **box + point** (mandatory, decision 35), optional mask; **own name**; **clarity** clear / light / very light; image without a visible mark → flag "not seen" (measures client-label noise).
- Frozen with sha256 (`GOLD_READY`), read log; clearly marked **"non-expert human gold"**.
- From then on `hold` is for scoring only, no parameter tuning.

### 9.5 EXP-027 — find + name defects (answer to #699 point 5)
Why no names yet: Qwen sees **the whole downscaled image** (1344 × 736) so small marks are lost; regions given to Qwen often fall on the background. Proposed 3 branches:
| Branch | What | Scoring |
|---|---|---|
| N1 name on an **enlarged tile** | crop at original resolution around the region / mask (no downscaling) → open prompt; plus a **2-image** form: "image A is normal (same spot on the nearest good image), where does image B differ, name it in 1–3 words" | Hydro: gold box → name matches the gold class (7 classes hidden) · LineVue: owner reviews |
| N2 **group names → propose classes** (#512) | normalise names (merge synonyms "dirty / deposit…"), frequencies → top-k proposed classes for review | number of distinct names, stability across samples |
| N3 **group by appearance** (no names needed) | Qwen "eye" features of each region → clustering → Qwen names 5 representative tiles per cluster | Hydro: purity / NMI vs the 7 gold classes · LineVue: owner reviews clusters |
Run Hydro first (gold boxes → separates **naming** from **finding**); LineVue after K4 (needs correct regions).

### 9.6 Fallback options (v0.12 — owner #717 / #718)
**Main option unchanged: Stage 0 = Qwen + SAM 3** (#634). Fallbacks are only **written down**, not run; running them needs an owner decision.

Distinction first: **Grounding DINO** = text-prompted detection (Hydro P 9.4 % / R 8.6 %, RPT-002) ≠ **DINOv2** = an "eye" that only looks at images. B2b is effectively **PatchCore with a Qwen "eye"** → fallbacks mainly **change the "eye" of the finding step**, Qwen keeps the naming role.

| Code | Fallback | Replaces | Available (V0) | Reason (V3) |
|---|---|---|---|---|
| **D1** | **DINOv2-small + kNN** (AnomalyDINO-style) on S0 grey-background images | S1 find | EXP-020 code written, dry run `--limit 5` exit 0, SUPERSEDED (#634); DINOv2 Apache-2.0 (V2) | self-supervised training keeps local cell detail — better for surface marks than the Qwen "eye" (semantic bias) |
| **D2** | **PatchCore** (anomalib, ImageNet CNN features + coreset) | S1 find | `.venv-ad` anomalib 2.7.0, licence accepted for internal testing (#571) | industry standard for "good images only"; directly comparable with B2b |
| **D3** | **EfficientAD / PaDiM** (learns "normal" in minutes on good images) | S1 find | as D2 | another family besides kNN, smoother heat maps |
| **D4** | **Text-based CLIP zero-shot** (WinCLIP / AnomalyCLIP) | S1 find + S2 name | not installed; licence not checked | uses the text corpus (#715) directly; CLIP aligns image–text |
- **Role split (if activated):** D1 / D2 / D3 **find** → **SAM 3 draws** (box from region, EXP-025) → **Qwen names**. SAM 3 and Qwen stay in the pipeline.
- **Same requirements as the main branch:** run **after S0** (background removed), same 586-good-image memory, same 296 `train_dev` images, same E10 metrics + paired bootstrap vs B2b.
- **Activation conditions (proposal, owner decides):** (a) after EXP-028 Qwen + kNN still does not beat B2b significantly; or (b) the "mask only" check shows 0.71 is partly artificial; or (c) most of CONS-025 v0.7 Q6 advise changing the "eye".
- **Reversed order (owner #719) — still Qwen + SAM 3 only:**
  | Code | Order | Method | Pros / cons (V3 unless V0) |
  |---|---|---|---|
  | (main) | **find first → draw second** | kNN heat map → region → box → SAM 3 | regions follow "unusual" scores; mask edges depend on the box |
  | **D5** | **mask first → score second** | SAM 3 takes a **point grid** inside the cable mask (S0) → many segments → deduplicate → score **each segment**: mean kNN score / Qwen yes-no on the tile / Qwen naming | ✅ regions follow **true object boundaries**, segment scoring less noisy than single cells; ❌ SAM 3 splits **objects / parts** (strands, clamps), faint surface marks may **form no segment**; Hydro (V0): 1 point → often **the whole strand**, long / thin defects IoU 0.29–0.36 even with expert boxes; many segments → many Qwen calls |
  | **D6** | **combined** | heat map picks **seed points** (region peaks) → SAM 3 several masks / point → keep segments with high mean kNN score inside the cable mask | SAM 3 boundaries + heat-map locations; = extended G4 of EXP-025 |
  - **Cheap measurement first (proposal, not run):** on **Hydro gold** (expert masks), SAM 3 point grid → **share of gold defects covered by at least one segment with IoU ≥ 0.3** ("proposal coverage"). Low → D5 infeasible, keep the main order / D6.
  - SAM 3 also has a **text-prompt "concept"** mode (V2) — same weakness as asking in text for unnamed defects; the current adapter supports box / point only (V0, `src/lvl/sam3_run.py`).
- **D7 — masks with class names (owner #720 / #721):** Mask2Former has classes but **only trained classes** → Stage 2 (Hydro mask F1 0.16–0.45 on expert labels vs Qwen → SAM 3 0.02–0.04 — different conditions; SAM 3 with expert boxes IoU 0.47 → the main error is **finding**, not drawing). Without training: **open-vocabulary segmentation** — SAM 3 text prompt ("concept"; adapter not yet), Grounded-SAM, X-Decoder / SEEM, ODISE, Florence-2, LISA (V2; licences unchecked) — **all need defect names first** → only after draft classes / a description corpus exist, Hydro first.
- **Not used as fallback:** Grounding DINO / OWL-ViT (same "ask in text" weakness as A); supervised detector training (needs boxes — Stage 2).

## 10. History
| Version | Date | Change |
|---|---|---|
| v0.14 | 2026-10-17 | Owner #720 / #721: §9.6 added **D7 masks with class names** |
| v0.13 | 2026-10-17 | Owner #719: §9.6 **reversed order** — D5 mask first, D6 combined; Hydro counter-evidence; proposal coverage on Hydro gold |
| v0.12 | 2026-10-17 | Owner #717 / #718: **§9.6 fallbacks** D1–D4; role split; activation conditions; main stays Qwen + SAM 3 (#634) |
| v0.11 | 2026-10-17 | Owner #709–#713: **§5a.6 more tokens on the cable** |
| v0.10 | 2026-10-17 | Owner #704–#707: **§5a** why Option A fails — Qwen3-VL mechanism, comparison with GPT-6 Astra; **EXP-028 (A3)** plan |
| v0.9 | 2026-10-17 | Owner #696–#699: **§8 whole LineVue pipeline** + **§9** keep / drop, plan K1–K7, EXP-025 / 026 / 027 designs |
| v0.8 | 2026-10-17 | EXP-024 results in the code map |
| v0.7 | 2026-10-17 | EXP-023 added (B2c-1 / 2 / 3 < B2b); location vs owner-circled marks |
| v0.6 | 2026-10-17 | EXP-022 added (S0 882 / 882; B2a 0.61; **B2b 0.71**); dev numbers, no validation |
| v0.5 | 2026-10-17 | Code map; folder renamed |
| v0.4 | 2026-10-17 | §7 why crop the cable + crop method C0–C6 |
| v0.3 | 2026-10-17 | Figure 6 separate heat maps (EXP-021 v1.5) |
| v0.2 | 2026-10-17 | EXP-021 (Option B) added |
| v0.1 | 2026-10-17 | First version — owner #646: E10 table, verbatim prompts, defect names, 3 figures, Option A conclusion |
