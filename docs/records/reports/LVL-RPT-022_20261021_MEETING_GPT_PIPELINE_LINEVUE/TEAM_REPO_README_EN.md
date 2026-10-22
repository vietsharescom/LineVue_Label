# Andy Phan — GPT as a defect locator for cable labelling (Hydro + LineVue)

**Branch:** `van/progress_update_r6` · **Updated:** 22 Oct 2026 · **Contact:** Andy Phan, Maple Leaf Group

This folder holds my work on GPT as the first step of an auto-labelling pipeline — **finding where a defect is** so
that SAM 3 can turn it into a mask. It complements the box-to-mask work on `tomi/box-to-mask`: there the box is given
by an expert; here the box comes from a model. This README is the only guide for everything in the folder.

## What is in this folder

| File | What it is | How to open |
|---|---|---|
| `GPT_LineVue_progress_report_v0.18.docx` | Weekly progress report (22 Oct) — reads on its own; same numbers and figures as the deck | Word |
| `GPT_LineVue_meeting_deck_v0.18.pptx` | Weekly meeting deck, 14 slides | PowerPoint |
| `GPT_LineVue_notebook_v0.18.ipynb` | Notebook. **Part A** redraws every chart from results embedded in the file (already run — no key, no images needed). **Part B** is an optional demo: run GPT on your own images, open vs closed question, box vs point, with SAM 3 masks | Google Colab — see below |
| `fig_colab_six_question_styles.jpg` | Slide 7 figure: the notebook demo re-run on one LineVue image, all six question styles side by side | image viewer |
| `gpt_zero_shot_test.zip` | First experiment (5 Oct): GPT zero-shot on all 579 Hydro validation frames — script, GPT's saved answers, frame lists | unzip — see "First experiment" below |
| `earlier_note_400_fig_model_comparison.png`, `earlier_note_400_fig_image_level.png` | Figures of the earlier 400-frame note (3 Oct) — **superseded**, do not quote | image viewer |

## Key findings (weekly report, 22 Oct)

1. **GPT finds where a defect is — not what it is.** An open question with boxes is the best locator we measured:
   Hydro F1 0.69 (precision 0.92); LineVue F1 0.44 (precision 0.77). Asked one class at a time, GPT says "yes" too
   often: 61 of 121 calls about a class that was *not* in the image still returned a region, and F1 drops to 0.20.
2. **Box, not point.** SAM 3 turns a GPT box into a mask almost as good as from an expert box (mIoU 0.425 vs 0.483);
   from a single GPT point it paints the whole strand (0.137).
3. **Show GPT the cable, not the scene.** A cable strip zoomed ×2 doubles the defects found (29 → 58) at the same
   precision. Small tiles make it worse.
4. **GPT alone is not enough.** It misses 130 of 188 defects on our LineVue answer key — mostly small, faint marks and
   strand gaps.

`fig_colab_six_question_styles.jpg` (slide 7) shows findings 1 and 2 on one image: only the open question with boxes
gives a clean draft; closed questions stack 2–3 class names on one spot, and points make SAM 3 paint the whole cable.

## How to open and run the notebook in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ProbablyJames24700/cv-auto-labeling-tool-26f/blob/van/progress_update_r6/research/andy/GPT_LineVue_notebook_v0.18.ipynb)

**Open it — two ways**
- **Badge above** (or *File → Open notebook → GitHub* in Colab, paste the repo URL, pick branch
  `van/progress_update_r6`). The repo is private, so Colab asks you to authorise GitHub once and tick
  *Include private repos*.
- **Or upload it:** download `GPT_LineVue_notebook_v0.18.ipynb` from this folder, then in Colab
  *File → Upload notebook*.

**Part A — results (no key, no images, nothing to install)**
- The notebook is saved already run, so every chart and table is visible as soon as it opens.
- To re-compute everything yourself: *Runtime → Run all*. Part A redraws all charts from the results embedded in the
  notebook and stops cleanly before Part B.

**Part B — try GPT on your own cable images (optional)**
1. *Runtime → Change runtime type → **T4 GPU*** — only needed if you tick `USE_SAM3` (SAM 3 on CPU takes tens of
   seconds per mask; the cell warns you if no GPU is attached).
2. Run the small install cell (`openai pillow numpy scipy`).
3. In the Part B form on the right, tick **`RUN_GPT`** (it is off so that *Run all* never stops at Part B) and choose:

   | Field | Values | What it shows |
   |---|---|---|
   | `QUESTION` | open · closed · closed + definition | open finds *where*; closed questions stack several classes on one spot |
   | `MARK` | box · point | a box marks the defect; a point does not (with SAM 3 the point floods the cable) |
   | `INPUT` | full frame · cable strip x2 · small tiles | the zoomed cable strip finds more; small tiles add wrong boxes |
   | `COMPARE_BY` | none · question · mark · question + mark · input · 6 key set-ups | runs that field with all its values side by side (column 1 = original image) |
   | `MY_QUESTION` | your own words | replaces the open question, e.g. *Find paint, stains and broken strands on the cable.* |
   | `STRIP_X` | `x1,x2` | left / right edge of a vertical cable, needed for *cable strip x2* / *small tiles* |
   | `USE_SAM3` | tick | draws SAM 3 masks from GPT boxes / points |
   | `SAVE_TO_DRIVE` (+ `DRIVE_DIR`) | tick | keeps figures and GPT answers in Google Drive `MyDrive/<DRIVE_DIR>/<date_time>` |

4. Run the cell. Type your **OpenAI API key** when asked (it is never written to the notebook; you will see
   *✓ API key set*). If `USE_SAM3` is ticked, also paste a **Hugging Face token** from an account that has been
   granted access to `facebook/sam3`.
5. **Images:** put `.jpg` / `.png` files in `/content/images` (Colab file panel), or leave the folder empty and an
   upload button appears.
6. Optional files in `/content`: `crops.csv` (`image,x1,y1,x2,y2` — cable strip per image, instead of `STRIP_X`) and
   `gold.json` (`{"<image>": [[x, y, w, h], ...]}` — your answer-key boxes; the cell then also reports hits and
   precision / recall / F1 at box IoU ≥ 0.3).

**Cost:** every GPT call is billed to your key — 1 call per image for an open question, 7 for a closed question (one
per class), ×3 for small tiles; with `COMPARE_BY = question + mark` about 30 calls per image. GPT answers vary a little
between runs. If SAM 3 fails to import, run `!pip install -U transformers`, then *Runtime → Restart session*.

## First experiment (Oct 2026): GPT zero-shot vs trained detectors on Hydro

The project's first test: can GPT, with one fixed prompt and no training, find cable defects as well as a detector
trained on expert boxes? One class ("defect"), the same scoring for every model: duplicates removed (NMS 0.5),
one-to-one matching at box IoU ≥ 0.3, each model at its own best-F1 cut-off, 95% interval by bootstrap over
physical defects.

All **579 validation frames** (336 with defects, 243 clean, 441 expert boxes):

| Model | Expert boxes used for training | Box F1 | AP | Image AUROC |
|---|---|---|---|---|
| GPT-6 Astra, zero-shot | 0 | 72.1% (95% CI 65.3–78.3%) | 64.9% | 0.922 |
| RF-DETR, 44 boxes per class | 311 | 72.1% | 71.4% | 0.938 |
| RF-DETR, full training set | 2,418 | 80.6% | 81.3% | 0.964 |

- GPT answered in valid JSON on 579 / 579 frames and is good at telling which frames contain a defect, but finds
  63% of the defects (precision 84%), and its confidence values are self-reported (0.62–0.99).
- **Earlier note (3 Oct, superseded):** the first note used 400 of these frames (GPT F1 80.2%; 80.4% in
  `earlier_note_400_fig_*.png`, next to RF-DETR Small and YOLO11n). Those frames are easier because most of cable C03
  is missing — quote the 579-frame numbers. The two figures are kept only so the note can be traced.

**What is in `gpt_zero_shot_test.zip`**

| File | What it is |
|---|---|
| `gpt_zero_shot_test.py` | the prompt, the API call, parsing and the scoring rule — one file, no other code needed |
| `gpt_answers_579.json` | GPT-6 Astra's raw answer for each of the 579 validation frames (with token usage where recorded) |
| `frames_579.txt` | the 579 validation frame names (the full validation split) |
| `frames_400.txt` | the 400 frames of the earlier note (a subset of the 579) |
| `README.txt` | the same instructions as below |

**Re-score GPT's saved answers yourself** (no API key, no GPU, about a minute). Needs Python 3.10+ and your own copy
of the public CableInspect-AD dataset (CC BY-NC-SA 4.0), unzipped so that the folder holds `cable_1.json` …
`cable_3.json` and the `Cable_1/2/3` image folders:

```
pip install numpy scipy scikit-learn openai
# unzip gpt_zero_shot_test.zip, then inside gpt_zero_shot_test/:
python gpt_zero_shot_test.py score --data-root /path/to/CableInspect-AD
python gpt_zero_shot_test.py score --data-root /path/to/CableInspect-AD --frames frames_400.txt   # earlier note
```

The first command prints `F1 72.1% (95% interval 65.3%-78.3%), precision 84.2%, recall 63.0%, TP 278 FP 52 FN 163`;
the second `F1 80.2% (95% interval 73.2%-87.1%)`.

**Repeat the API calls with your own key** (about 2,600 input tokens per image; answers are saved after every frame
and a re-run resumes where it stopped; a new run will not give exactly the same boxes):

```
export OPENAI_API_KEY=...        # Windows: set OPENAI_API_KEY=...
python gpt_zero_shot_test.py predict --data-root /path/to/CableInspect-AD --out my_answers.json
python gpt_zero_shot_test.py score   --data-root /path/to/CableInspect-AD --answers my_answers.json
```

## Data

- **Hydro (CableInspect-AD, Hydro-Québec / Mila, CC BY-NC-SA 4.0):** not included — each person keeps their own copy.
  The weekly report uses 20 frames with expert labels; the first experiment uses the 579 validation frames.
- **LineVue:** 50 images with an answer key we built (188 located defects, checked in 2 CVAT review rounds).
  LineVue images are **not** stored as files in this repo; the notebook only embeds the model outputs and answer keys
  needed to redraw the charts, and the report / deck / slide-7 figure show example crops.
- Splits on Hydro follow physical defects (`attributes.anomaly_id`), never frames, because neighbouring video frames
  are near-duplicates.

## Limitations

- Small samples in the weekly report: 20 Hydro images (8 defects with masks), 50 LineVue images; no confidence intervals.
- The LineVue answer key is not independent yet — part of it was proposed by the methods being scored. A blind,
  independently labelled set is the next step.
- Numbers here and on other branches are measured on different test sets, so they show direction, not a ranking.

## Next steps

1. Independent blind check on new LineVue images, scoring the candidate draft sources once.
2. Continue the LineVue pipeline: drafts reviewed in CVAT → train our own detector on the reviewed labels.
3. Open question: do strand gaps (spaced strand) and staining / discoloration count as defects, and how are they defined?

Questions and comments are welcome — open an issue or message me.
