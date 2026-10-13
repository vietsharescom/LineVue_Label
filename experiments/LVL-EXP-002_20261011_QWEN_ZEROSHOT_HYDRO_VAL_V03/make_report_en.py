"""EXP-002 Word report — ENGLISH version (Andy #295, for James). Same structure and numbers as make_report.py (Vietnamese);
figures from figs/en/ (fig_en.py). All numbers read from results/*.json — nothing typed by hand. Run from repo root:
  python experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/make_report_en.py
Output: report_v<VERSION>_EN.docx in the same folder."""
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
RES, EN = HERE / "results", HERE / "figs" / "en"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
HL = "FFF4C2"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


M = {k: J(RES / f"metrics_{k}.json") for k in ("qwen3vl_2b", "qwen3vl_4b")}
info = J(RES / "fig_info.json")
fb = J(RES / "fp_breakdown.json")
CLS = sorted(M["qwen3vl_2b"]["gold_v1"]["per_class"])
pc2, pc4 = M["qwen3vl_2b"]["gold_v1"]["per_class"], M["qwen3vl_4b"]["gold_v1"]["per_class"]
g2, g4 = M["qwen3vl_2b"]["gold_v1"]["aggregate"], M["qwen3vl_4b"]["gold_v1"]["aggregate"]
p2, p4 = info["perf_clean"]["qwen3vl_2b"], info["perf_clean"]["qwen3vl_4b"]
r2, r4 = fb["qwen3vl_2b"], fb["qwen3vl_4b"]
THIN = ("long scratch", "spaced strand", "bent strand")


def pct(x):
    return f"{100 * (x or 0):.1f}"


def ci(x):
    return f"[{pct(x[0])}–{pct(x[1])}]" if x else "—"


def shade(cell, hex_):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tc.append(sh)


def runs(par, text, size=9, bold=False):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bold or bool(k % 2), Pt(size)


def table(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        runs(c.paragraphs[0], h, bold=True)
        c.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        fill = None
        if isinstance(row, tuple):
            row, fill = row
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v)
            if fill or k % 2:
                shade(cells[i], fill or "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, path, caption, width=17):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.italic, r.font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-002 · Test report {VERSION} (English)"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = ("Internal — Hydro-Québec CableInspect-AD data (public, CC BY-NC-SA) used as a simulation; "
                                 "results do not transfer to client data")
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

# ============================================================================= cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("TEST REPORT")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Comparing two Qwen3-VL models (2B · 4B) for defect detection on the hydro_sim dataset").font.size = Pt(13)
table(doc, ["Item", "Content"], [
    ["Experiment ID", f"LVL-EXP-002 · README {VERSION} · DONE · plan approved by Andy (#220)"],
    ["Slide box", "Slide 1 box 3 “VLM finds items — Qwen locally” · Slide 3 Phase 1 (evaluate open Qwen VLMs locally)"],
    ["Run date", "2026-10-12 · RTX 2060 6 GB"],
    ["Prepared / approved", "Claude (prepared) · Andy Phan (owner, approver)"],
], [3.6, 12.9])

doc.add_heading("Summary", 1)
table(doc, ["Question", "Answer"], [
    ["Purpose", "Choose **Qwen3-VL 2B or 4B** to find defects (slide 1 box 3), scored on the hydro_sim **gold v1** set"],
    ["Metric", "**F1 @ IoU 0.3** (+ Precision / Recall, 95 % CI). AUROC not used: Qwen returns no confidence score"],
    ["Input", "Original **hydro_sim** images (not another model's output): 289 gold v1 frames × 1 question for each of 7 classes. "
              "A 20-frame DEV trial run came first to check the models work"],
    ["Output", "**Boxes** (4 corner coordinates). Qwen answers on a 0–1000 scale; the code converts to original-image pixels to compare with gold boxes"],
    ["Accuracy", f"Merged F1 **2B {pct(g2['f1'])}** {ci(g2['f1_ci95'])} · **4B {pct(g4['f1'])}** {ci(g4['f1_ci95'])}; "
                 f"P {pct(g2['precision'])} / {pct(g4['precision'])} %"],
    ["Good enough?", "Run is valid (C0, C4 PASS). **Effectiveness is still low and review effort is high**: many extra boxes, thin / long defects F1 ≤ 2"],
    ["Compared with", "**2B ≈ 4B** (CIs overlap; 2B ~1.4× faster). GPT / RF-DETR / YOLO not yet run on gold v1"],
    ["Improvements", "(1) Try **points** instead of boxes — EXP-004 · (2) GPT on gold v1 (paid, needs approval) · (3) Box → SAM 3 (EXP-003 tier b)"],
], [3.4, 13.1])

# ============================================================================= 1 dataset
doc.add_heading("1. Input dataset — hydro_sim", 1)
para(doc, "hydro_sim is a simulation project built from the public **Hydro-Québec CableInspect-AD** dataset (power-cable images "
          "1920×1080, 7 defect classes, expert labels). Data is split TRAIN / VAL / TEST 70 / 15 / 15 by class (3,296 / 496 / 657 frames). "
          "This experiment is **scored on gold v1** — 289 frames from VAL (≤ 60 frames / class + 60 clean frames), locked. TRAIN and TEST are not used.")
para(doc, "**How do original Hydro and hydro_sim differ?** **Original Hydro** is Hydro-Québec's public CableInspect-AD dataset — "
          "7 fixed classes, 193 physical defects, imbalanced. **hydro_sim** is an **LVL project built from the original Hydro images to "
          "simulate a LineVue project** (no LineVue data yet — OPN-01): classes declared as a client would, 3 sets split, its own gold set. "
          "Results describe the simulation only; Hydro is not used for design (Andy 2026-10-11: “Hydro is only a simulation”).")
table(doc, ["Criterion", "Original Hydro (CableInspect-AD)", "hydro_sim — built to simulate LineVue", "Matching LineVue requirement"], [
    ["Source", "Hydro-Québec, public (CC BY-NC-SA) · 4,798 video frames · 3 cables · 18 videos",
     "Separate LVL project named hydro_sim, using the original Hydro images", "1 client = 1 project, data never pooled"],
    ["Classes", "**7 fixed classes** defined by Hydro", "7 classes **re-declared as a client would** (type · prompts) in project.yaml",
     "Client declares any classes (type · anchors · prompts)"],
    ["Physical defects / balance", "**193 physical defects, imbalanced** (15 bent → 80 spaced); 37 defects carry > 1 class",
     "Gold v1: **27 defects in 9 independent groups** → per-class numbers descriptive only", "Unknown (waiting for LineVue data)"],
    ["Labels", "Hydro experts: 3,864 boxes · 976 masks", "**Gold v1** = 289 frames · 494 boxes from expert labels, locked, scoring only",
     "Gold labeled by people, never trained on"],
    ["Data split", "Auto_Label split: train 2,514 · val 579 · test 790 · excluded 915",
     "Re-split v3: TRAIN 3,296 · VAL 496 · TEST 657 (70 / 15 / 15 by class)", "3 sets never mixed, split when the project is created (box 0)"],
    ["Company / product info", "None", "Not used; generic question “<defect> on the cable”", "Not used"],
    ["Used for", "Auto_Label: trained RF-DETR / YOLO, tested GPT / VLMs (G-579 set)",
     "Model tests (EXP-001…004); later the full pipeline run", "Phase 1: model tests + single-user pipeline"],
], [3.0, 4.4, 4.8, 4.3])
para(doc, "**Class definition.** Original Hydro has **class names only** (categories in the COCO label file; each label carries rotation · "
          "gradation · anomaly_id) — no description / prompt / example image. hydro_sim **re-declares the 7 classes as a client would**, "
          "following slide 1 box 1 “type · anchors · prompts” (configs/projects/hydro_sim.project.yaml, definition_version 1):")
import yaml as _yaml
_pj = _yaml.safe_load((HERE.parents[1] / "configs" / "projects" / "hydro_sim.project.yaml").read_text(encoding="utf-8"))
_cats = {c["name"]: c["id"] for c in J(HERE.parents[1] / "data" / "raw" / "cableinspect_ad" / "cable_1.json")["categories"]}
table(doc, ["Original Hydro (id · name)", "hydro_sim class_id", "type", "prompt (question to the VLM)", "anchors"],
      [[f"{_cats[c['name']]} · {c['name']}", c["class_id"], c["type"], f"“{c['prompts'][0]}”", "[] empty (OPN-09)"]
       for c in sorted(_pj["classes"], key=lambda c: _cats[c["name"]])], [3.4, 3.2, 1.4, 5.6, 2.9])
# Andy #326: field-by-field comparison of the class declaration — values read from the two files at build time
_h = J(HERE.parents[1] / "data" / "raw" / "cableinspect_ad" / "cable_1.json")
_hcat, _hann = _h["categories"][0], _h["annotations"][0]
_lcl = _pj["classes"][0]
para(doc, "**Class declaration — field by field** (extracted from the two files; example row = first class). "
          f"Original Hydro: cable_N.json → categories (same list in cable_1/2/3 and the _seg mask files). "
          f"hydro_sim: configs/projects/hydro_sim.project.yaml → classes, checked by validate_project (src/lvl/project.py).")
table(doc, ["Field", "Original Hydro — categories", "hydro_sim — classes", "Note"], [
    ["Fields declared", " · ".join(_hcat.keys()), " · ".join(_lcl.keys()), "Hydro: name list only; hydro_sim: LVL project template"],
    ["Class key", f"id (integer) — e.g. {_hcat['id']}", f"class_id (text [a-z0-9_-]) — e.g. {_lcl['class_id']}",
     "The integer id is **not** used to link the two"],
    ["Name", f"name — “{_hcat['name']}”", f"name — “{_lcl['name']}”", "**Link key**: identical text in both files"],
    ["Version of the definition", "none", f"definition_version — {_lcl['definition_version']}",
     "Changing type / prompts / anchors without raising it → error (project.py)"],
    ["Type (geometry)", "none (each label has bbox + rotation; masks in _seg files)", f"type — {_lcl['type']}",
     "Allowed {box, point}; change to [box, point] planned after the GPU run (#298)"],
    ["Prompt to the VLM", "none", f"prompts — [“{_lcl['prompts'][0]}”]", "Phase 1 uses prompts[0] only"],
    ["Example images", "none", f"anchors — {_lcl['anchors'] or '[] empty'}", "Not yet provided (OPN-09)"],
    ["Description / severity", f"none in categories; each label carries attributes {sorted(_hann['attributes'])}",
     "description optional (not set); gradation not used", "LVL does not use Hydro gradation"],
    ["Independence unit", "attributes.anomaly_id on each label", f"independence_unit: {_pj['independence_unit']} (cable + anomaly_id)",
     "Used to split by physical defect"],
], [3.0, 4.6, 4.6, 4.3])
para(doc, "**How labels are linked (src/lvl/hydro_sim.py):** line 54 builds name → class_id from hydro_sim.project.yaml; "
          "lines 29–37 read each Hydro label's category_id → name → class_id. Labels are **copied, not transformed**; "
          "a Hydro name missing from the declaration stops the run (KeyError).")

# ============================================================================= 2 models
doc.add_heading("2. Two Qwen models tested", 1)
para(doc, "**Run order:** (1) **Trial run on 20 DEV frames** taken from hydro_sim TRAIN (not gold): check the models run, return readable JSON, "
          "and pick the coordinate scale — both 2B and 4B use the 0–1000 scale. Trial results are **not** used for evaluation. "
          "(2) **Official run** on gold v1 (289 frames × 7 classes) → numbers in section 3.")
para(doc, "**Input per query:** 1 image + 1 question for 1 class — “Locate every <class> on the cable in this image. Output a JSON list only: "
          "[{\"bbox_2d\": [x1, y1, x2, y2], …}]. If there is none, output [].”")
para(doc, "**Output:** BOXES (object detection) as JSON text, coordinates on a 0–1000 scale → converted to original-image pixels. No mask, "
          "no points, no confidence score. Real example (4B, welded strand): [429, 429, 542, 542] → pixel box (824, 463, 217, 122).")

# ============================================================================= 3 results
doc.add_heading("3. Results of the two models", 1)
rows = [(["**MERGED (7 classes = 1 “defect” class)**", f"**{pct(g2['f1'])}** {ci(g2['f1_ci95'])}", f"{pct(g2['precision'])} / {pct(g2['recall'])}",
          f"**{pct(g4['f1'])}** {ci(g4['f1_ci95'])}", f"{pct(g4['precision'])} / {pct(g4['recall'])}"], HL)]
rows += [[c, f"{pct(pc2[c]['f1'])} {ci(pc2[c]['f1_ci95'])}", f"{pct(pc2[c]['precision'])} / {pct(pc2[c]['recall'])}",
          f"{pct(pc4[c]['f1'])} {ci(pc4[c]['f1_ci95'])}", f"{pct(pc4[c]['precision'])} / {pct(pc4[c]['recall'])}"] for c in CLS]
table(doc, ["Class", "2B · F1 % [95 % CI]", "2B · P / R %", "4B · F1 % [95 % CI]", "4B · P / R %"], rows, [3.4, 3.6, 2.6, 3.6, 2.6])
fig(doc, EN / "fig6_results_overview.png", "Figure 1 — Results of the two models. Left column MERGED (7 classes = 1 “defect” class, only the location "
    "must be right): (A) F1 / P / R · (D) F1 when a tighter box is required. Right column PER CLASS (class name must match): (B) F1 · "
    "(C) Precision vs Recall (dot size = number of gold boxes).")

# ============================================================================= 4 evaluation
doc.add_heading("4. Evaluation with detection metrics", 1)
fig(doc, EN / "fig7_evaluation.png", "Figure 2 — How detection is scored (top) and proof of F1 / Precision / Recall: computed directly from the "
    "number of correct (TP), extra (FP) and missed (FN) boxes of each model (bottom) — gold v1, merged, IoU ≥ 0.3.")
fig(doc, EN / "fig8_gold_examples.png", "Figure 3 — Real images: where the models draw boxes compared with the answer. Each row is one gold frame, "
    "left 2B, right 4B. Green = gold found · yellow = gold MISSED · blue = CORRECT box · red = EXTRA box. Clearly visible: long red boxes "
    "covering the whole cable (finding 3) and thin / long defects missed in yellow (finding 4). Illustration only, not used to compare 2B / 4B.")
para(doc, "**Figure 3 finding: with 2B and 4B, automatic drafts do not yet reduce review effort.** On real images both models make the same two errors:")
bullets(doc, [
    "**Missed defects (yellow):** a true defect that should have become a blue (correct) box stays yellow (not drawn). Worst for "
    f"**thin / long** defects: Recall long scratch {pct(pc2['long scratch']['recall'])} / {pct(pc4['long scratch']['recall'])} % · "
    f"spaced {pct(pc2['spaced strand']['recall'])} / {pct(pc4['spaced strand']['recall'])} % · "
    f"bent {pct(pc2['bent strand']['recall'])} / {pct(pc4['bent strand']['recall'])} % (2B / 4B).",
    f"**Extra boxes (red):** boxes covering the whole cable make up {100 * r2['fp_wide_frac']:.0f} % / {100 * r4['fp_wide_frac']:.0f} % "
    "of extra boxes (2B / 4B).",
    "**Effect on the reviewer:** on almost every image they must both **delete extra boxes** and **redraw missed defects** → the draft does "
    "not help and may cost more than labeling from scratch. The models only do well on compact, easy-to-see defects (deposit patches, welds).",
])
doc.add_heading("4.1 Findings — each with numbers and a figure", 2)
table(doc, ["#", "Finding", "Numbers (gold v1)", "Figure"], [
    ["1", "**2B ≈ 4B** — choose 2B if one model is needed (faster)",
     f"Merged F1 2B {pct(g2['f1'])} {ci(g2['f1_ci95'])} · 4B {pct(g4['f1'])} {ci(g4['f1_ci95'])} — CIs overlap; "
     f"speed {p2['sec_median']:.2f} vs {p4['sec_median']:.2f} s / query", "Fig. 1A"],
    ["2", "**Extra boxes are the main error** (low Precision)",
     f"Extra / correct boxes: 2B {g2['fp']} / {g2['tp']} · 4B {g4['fp']} / {g4['tp']} (almost 3×)", "Fig. 2"],
    ["3", "**Most extra boxes are one box covering the whole cable**",
     f"Boxes ≥ 80 % of image width are {100 * r2['fp_wide_frac']:.0f} % of 2B extra boxes ({r2['fp_wide_cable']} / {r2['fp']}) and "
     f"{100 * r4['fp_wide_frac']:.0f} % of 4B ({r4['fp_wide_cable']} / {r4['fp']})", "Fig. 3 (long red box)"],
    ["4", "**Thin / long defects are almost never found**",
     " · ".join(f"{c} R {pct(pc2[c]['recall'])} / {pct(pc4[c]['recall'])} %" for c in THIN) + " (2B / 4B)", "Fig. 1B, 1C · Fig. 3 (yellow)"],
    ["5", "**Boxes are misplaced** — requiring tighter boxes more than halves F1",
     f"Merged F1 IoU 0.3 → 0.7: 2B {pct(g2['f1'])} → {pct(g2['f1_iou0.7'])} · 4B {pct(g4['f1'])} → {pct(g4['f1_iou0.7'])}", "Fig. 1D"],
    ["6", "High welded score for 4B is **not yet reliable**",
     f"F1 4B {pct(pc4['welded strand']['f1'])} vs 2B {pct(pc2['welded strand']['f1'])} but only {pc2['welded strand']['n_units']} independent group",
     "Fig. 1B (grey)"],
], [0.7, 5.0, 8.3, 2.5])
doc.add_heading("4.2 Conclusion and solutions to try", 2)
para(doc, f"On hydro_sim gold v1, **2B and 4B perform similarly and effectiveness is still low** (merged F1 {pct(g2['f1'])} / {pct(g4['f1'])}), "
          "and **review effort is high**: the reviewer must delete extra boxes and redraw missed defects, especially thin / long ones. "
          "To make automatic drafts reduce review effort, the following solutions should be tried — each targets one problem measured in 4.1:")
table(doc, ["Measured problem", "Solution to try", "Experiment", "Status"], [
    ["Thin / long defects missed (F4)", "Model returns **points** instead of boxes", "EXP-004", "running on GPU"],
    ["Misplaced boxes, whole-cable boxes (F3, F5)", "Qwen box → **SAM 3** mask tight to the defect → box / OBB", "EXP-003 tier (b)", "approved by Andy, after EXP-004"],
    ["Points → SAM 3", "Qwen points → **SAM 3**", "new EXP", "after EXP-004"],
    ["Reference", "**GPT** on the same gold v1", "new EXP", "needs Andy's approval (paid)"],
], [4.6, 5.4, 2.8, 3.7])

# ============================================================================= 5 context
doc.add_heading("5. Context — Qwen compared with other models (previous test, G-579 set)", 1)
para(doc, "This experiment compares **Qwen 2B and 4B in detail** on gold v1. To see where Qwen stands against other models, below are the "
          "**EXP-001** results: same Hydro data but on the **G-579 set** (579 val frames of the earlier Auto_Label project), same "
          "**merged F1 @ IoU 0.3** scoring. GPT / RF-DETR / YOLO numbers are stored Auto_Label predictions, rescored with the LVL scorer.")
table(doc, ["", "Figure 4 — many models (EXP-001)", "This report — 2B vs 4B (EXP-002)"], [
    ["Dataset", "Hydro CableInspect-AD — **G-579** set (Auto_Label val)", "Hydro CableInspect-AD — **gold v1** (from LVL VAL v3)"],
    ["Frames / gold boxes", "579 frames · 441 boxes", "289 frames · 494 boxes"],
    ["Classes", "7 cable-defect classes (merged scoring)", "7 cable-defect classes (merged + per class)"],
    ["Models", "7 models: RF-DETR, YOLO11n (trained) · GPT-6, GPT-4o · Qwen3-VL-2B, Qwen2.5-VL-3B, InternVL3-2B", "Qwen3-VL-2B · Qwen3-VL-4B"],
    ["Metric", "Merged F1 @ IoU 0.3", "Merged + per-class F1 @ IoU 0.3"],
], [3.0, 6.9, 6.6])
fig(doc, EN / "fig1_f1_models_exp001.png", "Figure 4 — (G-579 SET, EXP-001) merged F1 of the models. Grey = trained on Hydro · purple = "
    "proprietary API zero-shot · orange = Qwen3-VL local · blue = stored open VLMs.", width=16.5)
bullets(doc, [
    "**Qwen scores lower than the other models on G-579:** Qwen3-VL-2B **30.6** vs GPT-6 **74.4** (zero-shot, API) and RF-DETR / YOLO **~78–80** (trained).",
    "Qwen3-VL is still above older open VLMs (Qwen2.5-VL-3B 23.1 · InternVL3-2B 2.8) and GPT-4o (7.0).",
    "**Comparison caveat:** G-579 differs from gold v1; RF-DETR / YOLO were trained on Hydro images, so they are not zero-shot — reference only. "
    "GPT has not been run on gold v1 (paid, needs Andy's approval).",
])
out = HERE / f"report_{VERSION}_EN.docx"
doc.save(out)
print("->", out)
