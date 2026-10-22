"""LVL-RPT-022 — English meeting deck (Andy #1332 "cho bản tiếng anh"): same layout, numbers and charts as build_deck.py
(Vietnamese). Reuses the helper section of build_deck.py (everything above the first slide) so both decks stay identical
in style. All numbers V0 from repo result files (sources in footers + speaker notes).
Run: python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/build_deck_en.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
_src = (HERE / "build_deck.py").read_text(encoding="utf-8").split("# 1 — bìa")[0]
_g = {"__file__": str(HERE / "build_deck.py"), "__name__": "deck_helpers"}
exec(compile(_src, "build_deck.py (helpers)", "exec"), _g)  # noqa: S102 — own repo file, helpers only
globals().update({k: v for k, v in _g.items() if not k.startswith("__")})
OUT = HERE / "LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.3_EN.pptx"   # v0.2: + figures + speaker script in notes · v0.3: key points under charts, slides 4 / 6

# 1 — cover
s = new(dark=True)
text(s, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.4), "LineVue: GPT evaluation and pipeline progress",
     size=40, bold=True, font=HEAD, color=LIGHT)
text(s, Inches(0.8), Inches(3.75), Inches(11.5), Inches(0.6),
     "Project meeting · EXP-037 / 038 (GPT) · EXP-039 / 040 / 041 (pipeline)", size=20, color="C9CED3")
text(s, Inches(0.8), Inches(5.6), Inches(11.5), Inches(0.5), "Andy Phan · Maple Leaf Group · 21 Oct 2026", size=16,
     color="C9CED3")
s.notes_slide.notes_text_frame.text = ("Deck v0.1 (drafted by Claude for CT-052; Andy reviews before use). Every number is read from a "
                                        "result file in the repo; the source is in each slide footer and in these notes.")

# 2 — summary
s = new()
title(s, "Three takeaways")
msgs = [(GPT, "1", "GPT localizes defects best among all sources measured",
         "Defect-level F1 0.44 on 50 LineVue images (cable crop, ×2 zoom) — yet it still misses 130 of 188 defects and cannot name classes reliably."),
        (QWEN, "2", "The single-user pipeline now runs end to end for real",
         "Cells 1–10 on customer images, Stage 2 through the pipeline on Hydro, image ↔ CVAT coordinates off by 0 px, 391 automated tests."),
        (HEAT, "3", "Best direction today: GPT + anomaly heat maps → our own model",
         "GPT S2 + heat-map proposals reaches F1 0.58 on the development set (not yet independent). Next: blind check on new images + train RF-DETR.")]
for k, (c, n, h1, h2) in enumerate(msgs):
    y = Inches(1.6) + Inches(1.75) * k
    card(s, Inches(0.6), y, Inches(12.1), Inches(1.5))
    dot(s, Inches(0.9), y + Inches(0.4), Inches(0.7), c, n, size=20)
    text(s, Inches(1.9), y + Inches(0.22), Inches(10.5), Inches(0.5), h1, size=20, bold=True, font=HEAD)
    text(s, Inches(1.9), y + Inches(0.78), Inches(10.5), Inches(0.6), h2, size=15, color=INK2)
s.notes_slide.notes_text_frame.text = ("Sources: EXP-038 results/score_gold_v1.json (GPT S2 P 0.773, R 0.309, F1 0.441); EXP-040 README §5; "
                                        "EXP-041 results/k9.json, results/screen.json; pytest 391 passed (2026-10-21).")

# 3 — section 1
s = new(dark=True)
text(s, Inches(0.8), Inches(2.7), Inches(11.5), Inches(1.0), "Part 1 — GPT experiments", size=40, bold=True, font=HEAD,
     color=LIGHT)
text(s, Inches(0.8), Inches(3.8), Inches(11.5), Inches(0.8),
     "EXP-037: can GPT see LineVue defects, box vs point (19 Oct) · EXP-038: build a 188-defect LineVue gold set and re-score every source (19 Oct)",
     size=18, color="C9CED3")

# 4 — box vs point
s = new()
title(s, "Pointing with a box beats pointing with a dot", "Hydro, 20 images with expert labels · same SAM 3 draws every mask")
bar(s, Inches(0.6), Inches(1.75), Inches(7.3), Inches(3.3),
    ["GPT open · box", "GPT open · point", "GPT per-class · box", "GPT per-class + definitions", "Qwen 4B per-class · box"],
    [("Box F1 @ IoU 0.3", (0.69, 0.32, 0.20, 0.20, 0.08))], "Box F1 @ IoU 0.3 (Hydro, 20 images)", [GPT],
    per_point=[GPT, GPT, GPT, GPT, QWEN], maxv=1.0, horizontal=True)
takeaway(s, Inches(0.6), Inches(5.2), Inches(7.3), Inches(1.65),   # v0.3: key points on the slide (Andy #1351)
         [[("Ask openly: ", {"bold": True}), "F1 0.69 — per class only 0.20 (extra wrong boxes)."],
          [("Use a box: ", {"bold": True}), "SAM 3 mask 0.425 from a GPT box — only 0.137 from a point."],
          [("Note: ", {"bold": True}), "Qwen was asked per class only — open question not yet tested."]])
stat(s, Inches(8.3), Inches(1.75), Inches(4.4), "0.425", "Mask from GPT box (mIoU)", color=GPT)
stat(s, Inches(8.3), Inches(3.45), Inches(4.4), "0.483", "Mask from expert box — reference point")
stat(s, Inches(8.3), Inches(5.15), Inches(4.4), "0.137", "Mask from GPT point — SAM 3 paints the whole strand")
source(s, "Source: EXP-037 v1.3 README §0, §4 · 750 GPT calls, ~5 USD · small sample (20 images, 8 defects with masks) — no CI")
s.notes_slide.notes_text_frame.text = ("Message: give SAM 3 a box. A single point on a repetitive strand pattern does not define the defect "
                                        "boundary. 0.483 is what SAM 3 achieves from an expert box — a reference, not a theoretical ceiling.")

img_slide("GPT box hits the defect; GPT point floods the strand",
          "Same images: Qwen 4B box (left) · GPT box (middle) · GPT point (right) — yellow = model output, purple = SAM 3 mask",
          "r22_gpt_vs_qwen_en.jpg", "Figure: EXP-037 figs/l50_gpt_vs_qwen.jpg (rows 1, 3) · Qwen boxes bolts / the whole cable; GPT boxes marks on the strands")

# 5 — per-class prompting
s = new()
title(s, "Asking GPT class by class produces false agreement", "Find the location first, assign the class later")
tiles = [("61 / 121", "calls for an absent class still returned a region", GPT),
         ("19 / 52", "regions labelled with two or more classes", GPT),
         ("0.20", "per-class F1 — expert definitions don't help", GPT),
         ("46 / 50", "same defect / no-defect call across 2 runs", INK)]
for k, (b, l, c) in enumerate(tiles):
    x = Inches(0.6) + Inches(3.08) * k
    stat(s, x, Inches(1.9), Inches(2.85), b, l, color=c, big_size=34)
takeaway(s, Inches(0.6), Inches(3.9), Inches(12.1), Inches(2.0),
         [[("Measured: ", {"bold": True}), "asked \"is there a deposit?\", GPT tends to find some region and call it a deposit even when the "
           "image has none. Free-text defect names overlap only ~46 % between two runs (Jaccard 0.46)."],
          [("Not proven: ", {"bold": True}), "that GPT cannot classify — only a few zero-shot prompts were tried; no example images, "
           "class hierarchy or separate classification on crops yet."],
          [("Applied: ", {"bold": True}), "drafts carry location only; Andy assigns the class in CVAT, later a trained model does."]])
source(s, "Source: EXP-037 v1.3 README §0 Q3, §4 · GPT review notes (Andy_Note/GPT.md lines 282–299)")

img_slide("One region — GPT gives it 4–5 classes when asked per class",
          "Hydro: green = expert box · red = GPT · purple = SAM 3 mask · columns: open question · one class per call · + definitions",
          "r22_per_class_en.jpg", "Figure: EXP-037 figs/h20_examples.jpg (rows 2, 4) · expert: welded + spaced strand / long scratch; GPT per class: 4–5 classes on each region")

# 6 — EXP-038 F1 by source
s = new()
title(s, "On LineVue, GPT on a ×2 cable crop is the strongest source",
      "LineVue gold v1: 50 images, 188 defects — verified by Andy in 2 CVAT rounds · defect-level F1 @ IoU 0.3")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(3.3),
    ["GPT cable crop ×2 (S2)", "GPT full frame", "Qwen 4B full frame*", "GPT points only"],
    [("F1", (0.44, 0.26, 0.07, 0.04))], "Defect-level F1 (LineVue gold v1)", [GPT], per_point=[GPT, GPT, QWEN, GPT], maxv=0.6)
takeaway(s, Inches(0.6), Inches(5.2), Inches(7.6), Inches(1.65),   # v0.3: key points on the slide (Andy #1351)
         [[("Crop + zoom ×2: ", {"bold": True}), "defects found 29 → 58 at about the same precision."],
          [("Still missed: ", {"bold": True}), "130 / 188 defects (recall 0.31)."],
          [("Customer tags: ", {"bold": True}), "20 / 25 'good' images have defects → can't measure with them."]])
stat(s, Inches(8.6), Inches(1.75), Inches(4.1), "0.77", "GPT S2 precision — few wrong drafts", color=GPT)
stat(s, Inches(8.6), Inches(3.45), Inches(4.1), "58 / 188", "defects found by GPT S2 (recall 0.31)", color=GPT)
stat(s, Inches(8.6), Inches(5.15), Inches(4.1), "20 / 25", "images the customer marked 'good' actually have defects")
source(s, "Source: EXP-038 v1.2 results/score_gold_v1.json · *Qwen scored on 20 images (EXP-036), not the same conditions · S2: 50 calls, ~0.30 USD, 7.6 s / image")
s.notes_slide.notes_text_frame.text = ("Cropping the cable strip and zooming ×2 doubled the defects GPT found (29 → 58) with precision almost unchanged. "
                                        "Customer image-level good / anomaly tags are not enough to measure: 20 of 25 'good' images have defects.")

img_slide("How the image is given to GPT: full frame vs ×2 cable strip",
          "Drop background + clamps, zoom the cable strip → GPT finds twice the defects (29 → 58) at about the same precision",
          "r22_crop_input_en.jpg", "Figure: EXP-038 figs/l1_vs_l2_input.jpg · strip taken from the S0 cable mask (EXP-022)")

# 7 — what GPT can't do
s = new()
title(s, "What GPT cannot do yet: 69 % of defects are still missed", "Origin of the 188 gold defects — each source finds a different group")
bar(s, Inches(0.6), Inches(1.75), Inches(6.6), Inches(4.9),
    ["Heat maps only", "GPT involved", "Andy drew", "Qwen"],
    [("Defects", (126, 60, 2, 0))], "Gold defects by proposal source", [HEAT], per_point=[HEAT, GPT, ANDY, QWEN], maxv=150)
ch = s.shapes[-1].chart
ch.value_axis.tick_labels.number_format = '0'
ch.plots[0].data_labels.number_format = '0'
takeaway(s, Inches(7.6), Inches(1.75), Inches(5.1), Inches(4.9),
         [[("Misses 130 / 188 defects ", {"bold": True, "color": GPT}), "even after cropping and zooming."],
          [("Small, thin, faint defects: ", {"bold": True}), "4 images (G002, G004, G007, G009) missed completely."],
          [("spaced_strand (strand gaps): ", {"bold": True}), "GPT 1–3 / 36 — practically invisible to it."],
          [("Anomaly heat maps ", {"bold": True, "color": HEAT}),
           "(DINOv2 / PatchCore / AnomalyCLIP, run locally, 0.15 s / image) contributed 126 defects GPT did not propose."],
          [("Caveat: ", {"bold": True}), "the gold set was built from machine proposals → contributing sources are favored when scored."]])
source(s, "Source: count of provenance in gold_linevue/v1/annotations.json (2026-10-21) · EXP-038 README §4 · EXP-031 (DINOv2 129 s / 880 images)")
s.notes_slide.notes_text_frame.text = ("Correction (CA-039): an earlier statement that the gold set was mostly GPT-sourced was wrong; "
                                        "only 60 / 188 involve GPT. A GPT review note said 114 heat-map-only defects; the V0 recount is 126.")

img_slide("Defects GPT misses: small, thin, faint",
          "Each image, 3 strips: GOLD (Andy) · GPT full frame (yellow) · GPT cable crop ×2 (cyan) — G002, G004, G007, G009 fully missed",
          "r22_gpt_misses_en.jpg", "Figure: EXP-038 figs/per_image_G001_G010.jpg · red caption = customer tagged 'good' but Andy found defects")

# 8 — section 2
s = new(dark=True)
text(s, Inches(0.8), Inches(2.7), Inches(11.5), Inches(1.0), "Part 2 — Andy's LineVue pipeline", size=40, bold=True,
     font=HEAD, color=LIGHT)
text(s, Inches(0.8), Inches(3.8), Inches(11.5), Inches(0.8),
     "13-cell workflow from James's slides · EXP-039 (Stage 2 on Hydro) · EXP-040 (full LineVue run) · EXP-041 (input fixes, model comparison)",
     size=18, color="C9CED3")

# 9 — pipeline map
s = new()
title(s, "How far the workflow has really run", "Status by group of cells in James's slides")
stages = [("Cold start", "cells 0–5", "Split v4 · 7 classes + other · gold 50 images / 188 defects · VLM + SAM 3 · scoring + GP5 gate",
           "RUN AND MEASURED", HEAT),
          ("Stage 1", "cells 6–11", "Drafts → CVAT → Andy fixes → pull · batch of 20 LineVue images (EXP-040)",
           "RUN TO CELL 10 · Qwen drafts slower than drawing", GPT),
          ("Stage 2", "cells 12–16", "Import model → keep → model drafts · RF-DETR 0.31 s / frame, 986 MB (Hydro)",
           "RUN VIA PIPELINE ON HYDRO · not yet trained on LineVue", QWEN),
          ("Foundation", "ledger + gates", "Event ledger · data roles (gold_dev / gold_final / hold) · CONFIG_LOCKED · leak blocking",
           "DONE · 391 tests", ANDY)]
for k, (n, cells, desc, st, c) in enumerate(stages):
    x = Inches(0.6) + Inches(3.08) * k
    card(s, x, Inches(1.8), Inches(2.85), Inches(4.3))
    dot(s, x + Inches(0.25), Inches(2.05), Inches(0.6), c, str(k + 1), size=18)
    text(s, x + Inches(1.0), Inches(2.05), Inches(1.75), Inches(0.35), n, size=20, bold=True, font=HEAD)
    text(s, x + Inches(1.0), Inches(2.42), Inches(1.75), Inches(0.3), cells, size=13, color=MUTED)
    text(s, x + Inches(0.25), Inches(3.0), Inches(2.4), Inches(1.6), desc, size=14, color=INK2)
    text(s, x + Inches(0.25), Inches(4.8), Inches(2.4), Inches(1.0), st, size=14, bold=True, color=INK)
source(s, "Source: EXP-039 README §A5 + results/infer_s0.json · EXP-040 v1.4 README §5 · EXP-041 README §4b–§4d · FID-008 v1.2")
s.notes_slide.notes_text_frame.text = ("EXP-040: cells 1–10 ran end to end with real model calls; Andy stopped at cell 10 because per-class "
                                        "Qwen drafts took longer to fix than drawing from scratch → Phase 1B NOT MET. EXP-039: the Stage 2 steps "
                                        "(Phase 1A) ran correctly on the real ledger; the fix-time M / D measurement is still open.")

# 10 — foundation stats
s = new()
title(s, "The technical foundation is verified with numbers", "Fix the inputs before judging the model (EXP-041, stage 1)")
tiles = [("0 px", "coordinate drift, image → SAM 3 → CVAT (7 / 7 images)", QWEN),
         ("1.0", "IoU of mask read back from CVAT vs SAM 3 mask (13 masks)", QWEN),
         ("150/150", "Qwen tiles received at the designed zoom (K5)", QWEN),
         ("391", "automated tests green (ledger, gates, scoring, CVAT)", ANDY)]
for k, (b, l, c) in enumerate(tiles):
    x = Inches(0.6) + Inches(3.08) * k
    stat(s, x, Inches(1.9), Inches(2.85), b, l, color=c, big_size=36)
takeaway(s, Inches(0.6), Inches(3.9), Inches(12.1), Inches(1.7),
         [[("Why it matters: ", {"bold": True}), "the poor EXP-040 results were mixed with input errors (SAM 3 squashing images, "
           "real zoom ×1.6 instead of ×2, forced per-class questions). EXP-041 fixed each one and checked it numerically before any GPU run."],
          [("Result: ", {"bold": True}), "every model comparison that follows uses the same images, the same gold set and the same "
           "scoring, with bootstrap confidence intervals by physical unit."]])
source(s, "Source: EXP-041 results/k9.json, README §4b · RPT-021 (why EXP-040 underperformed) · pytest 2026-10-21")

img_slide("Coordinates line up: image → SAM 3 → CVAT",
          "Multi-defect image · 3 panels: raw Qwen · filtered + SAM 3 mask · mask read back from CVAT + Andy's gold",
          "r22_k9_multi_en.jpg", "Figure: EXP-041 figs/k9v2_multi_ied_f00000072_000346.png · K9 7 / 7 images, 0 px drift, IoU 1.0",
          side=[[("Reading it: ", {"bold": True}), "orange box (Qwen) → blue mask (SAM 3) → purple mask (CVAT) overlap exactly."],
                [("Hits: ", {"bold": True}), "3 / 3 drafts sit on gold defects (crushed, long_scratch)."],
                [("Misses: ", {"bold": True}), "6 / 10 small crushed spots — Qwen returns 1 box per tile."]])

# 11 — Qwen ladder
s = new()
title(s, "Local Qwen 4B: best F1 0.19 after 13 configurations", "50 gold_dev images, 188 defects · defect-level F1 @ IoU 0.3 · GPT S2 as reference")
cats = ["A0 full frame", "A1 old crop", "A3 cable mask + 3 tiles", "A9 mask & re-ask", "A10 4 groups", "A8 flips",
        "A11 voting", "GPT S2 (ref.)"]
bar(s, Inches(0.6), Inches(1.75), Inches(8.3), Inches(4.9), cats,
    [("F1", (0.019, 0.086, 0.132, 0.145, 0.146, 0.156, 0.194, 0.441))], "Defect-level F1 by configuration", [QWEN],
    per_point=[QWEN] * 7 + [GPT], maxv=0.5)
takeaway(s, Inches(9.2), Inches(1.75), Inches(3.5), Inches(4.9),
         [[("Bottleneck: ", {"bold": True}), "with an open question Qwen returns ≤ 1 box per call (146 / 150 tiles) and 51 % of boxes cover the whole tile."],
          [("More calls ", {"bold": True}), "raise recall but lower precision."],
          [("GP5 gate ", {"bold": True}), "(P ≥ 0.5 and R ≥ 0.3): no configuration passes."],
          [("Decision: ", {"bold": True}), "stop tuning Qwen 4B."]], color=INK)
source(s, "Source: EXP-041 results/ladder.json, README §4c · A11 voting: ΔF1 +0.06 vs A3, CI not adjusted for 13 configurations (exploratory)")

img_slide("Qwen's bottleneck: boxing the whole tile",
          "Large-defect image · red dashed = box covering ≥ 90 % of the tile → filtered out · green = Andy's gold",
          "r22_qwen_whole_tile_en.jpg", "Figure: EXP-041 figs/k9v2_large_ied_f00030299_000111.png · 3 / 3 tiles boxed whole → 0 drafts",
          side=[[("Reading it: ", {"bold": True}), "on all 3 tiles Qwen returned one box about the size of the tile (red) → the filter drops them → no drafts left."],
                [("Across 50 images: ", {"bold": True}), "51 % of Qwen boxes cover the whole tile; GPT on the same path only 7 %."]])

# 12 — CT-050 G3
s = new()
title(s, "Same path: GPT finds ~4× more defects than Qwen",
      "CT-050: GPT run on exactly Qwen A3's 150 tiles and question · ~0.77 USD")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(4.9), ["Qwen A3", "GPT G3 (A3 path)", "GPT S2 (own path)"],
    [("Precision", (0.243, 0.190, 0.773)), ("Recall", (0.090, 0.330, 0.309))], "Precision and recall @ IoU 0.3",
    [P_COL, R_COL], maxv=1.0)
takeaway(s, Inches(8.6), Inches(1.75), Inches(4.1), Inches(4.9),
         [[("Measured: ", {"bold": True}), "swapping Qwen for GPT on the same tiles and question → 62 vs 17 defects (ΔR +0.24, CI [+0.14; +0.34])."],
          [("Measured: ", {"bold": True}), "switching to the S2 path → precision 0.19 → 0.77 (crop, question and number of calls all differ — cause not isolated)."],
          [("Conclusion: ", {"bold": True}), "the tile + open-question path suits Qwen, not GPT; keep S2 for GPT."]])
source(s, "Source: EXP-041 results/ladder.json (G3), README §4c · 150 / 150 tiles, 166 k input + 44 k output tokens (V2 pricing)")

# 13 — S2 + heat
s = new()
title(s, "Best candidate: GPT S2 + anomaly heat maps",
      "Keep every GPT box, add 1–5 non-overlapping heat-map regions per image · recomputed, no new model calls")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(4.9), ["GPT S2", "S2 + 1 region", "S2 + 3 regions", "S2 + 5 regions"],
    [("Precision", (0.773, 0.672, 0.529, 0.438)), ("Recall", (0.309, 0.447, 0.633, 0.755))],
    "Precision and recall when adding heat-map regions", [P_COL, R_COL], maxv=1.0)
stat(s, Inches(8.6), Inches(1.75), Inches(4.1), "0.44 → 0.58", "F1: S2 → S2 + 3 regions (ΔF1 +0.14, CI [+0.03; +0.26])",
     color=HEAT, big_size=34)
takeaway(s, Inches(8.6), Inches(3.45), Inches(4.1), Inches(3.2),
         [[("Warning (P0): ", {"bold": True, "color": "D03B3B"}), "126 / 188 gold defects came from these same heat maps → recall is inflated."],
          [("Not proven ", {"bold": True}), "on independent images. Needs new images that Andy labels blind, scored once."],
          [("Review effort: ", {"bold": True}), "+1 correct defect costs ~3 extra proposals (top 3 vs top 1)."]])
source(s, "Source: EXP-041 results/screen.json, README §4d · S2 + G3 (every merge rule) scored below S2 — branch closed")

# 14 — where GPT is used
s = new()
title(s, "Where GPT is used in the project", "And where we deliberately do NOT use it")
rows = [("1", GPT, "Proposal source for the gold set", "60 / 188 gold defects had a GPT proposal; Andy decided keep / edit / delete (EXP-038)."),
        ("2", GPT, "Model benchmark", "GPT S2 F1 0.44 is the yardstick for every configuration; CT-050 ran GPT on Qwen's path (~0.77 USD)."),
        ("3", HEAT, "Stage 1 draft candidate", "GPT S2 + heat maps — awaiting an independent check before use on real batches."),
        ("4", ANDY, "Design review", "GPT / Grok / Pilot review plans and results (CONS-036 / 037); overstated wording corrected (CA-039).")]
for k, (n, c, h1, h2) in enumerate(rows):
    y = Inches(1.7) + Inches(1.08) * k
    dot(s, Inches(0.7), y + Inches(0.12), Inches(0.6), c, n, size=18)
    text(s, Inches(1.6), y + Inches(0.05), Inches(4.0), Inches(0.8), h1, size=18, bold=True, font=HEAD)
    text(s, Inches(5.6), y + Inches(0.08), Inches(7.1), Inches(0.8), h2, size=15, color=INK2)
card(s, Inches(0.6), Inches(6.0), Inches(12.1), Inches(0.85), fill="FDEEEA")
text(s, Inches(0.85), Inches(6.17), Inches(11.6), Inches(0.6),
     [("Not used for: ", {"bold": True}), "automatic class assignment · training on unreviewed GPT labels · any data other than LineVue. "
      "Total GPT spend to date ≈ 6 USD."], size=15)
source(s, "Source: EXP-037 (~5 USD) · EXP-038 S2 (~0.30 USD) · CT-050 (~0.77 USD) · V2 pricing")

# 15 — next
s = new(dark=True)
title(s, "Next steps and decisions to agree on", dark=True)
nxt = [("1", "Blind independent check", "50 new hold images, Andy labels without seeing proposals → score S2 · S2 + 1 region · S2 + 3 regions once."),
       ("2", "Stage 2 on LineVue", "D / M batches create reviewed labels → RF-DETR Small, single \"defect\" class → measure recall on small defects, spaced_strand."),
       ("3", "\"Beat GPT\" target", "On independent data: precision ≥ 0.70 · recall ≥ 0.50 · F1 ≥ 0.58 — and Andy fixes faster than GPT-only."),
       ("4", "Questions for James", "Do spaced_strand and staining / discoloration count as defects — and how exactly are they defined?")]
for k, (n, h1, h2) in enumerate(nxt):
    y = Inches(1.55) + Inches(1.3) * k
    dot(s, Inches(0.8), y + Inches(0.1), Inches(0.6), [HEAT, QWEN, GPT, ANDY][k], n, size=18)
    text(s, Inches(1.7), y, Inches(3.6), Inches(0.9), h1, size=20, bold=True, font=HEAD, color=LIGHT)
    text(s, Inches(5.3), y + Inches(0.05), Inches(7.4), Inches(1.1), h2, size=15, color="C9CED3")
s.notes_slide.notes_text_frame.text = ("The 'beat GPT' target is a proposal (GPT review, Andy_Note/GPT.md lines 522–530), not an approved gate; "
                                        "it does not replace the GP5 gate. Detailed plan: PROJECT_STATUS CT-053.")

import sys  # noqa: E402

sys.path.insert(0, str(HERE))
from script_text import EN  # noqa: E402

apply_script(EN, "Sources / notes")
prs.save(OUT)
print("->", OUT)
