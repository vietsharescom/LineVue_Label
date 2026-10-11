import sys
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FIG, OUT = sys.argv[1], sys.argv[2]

doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Inches(11), Inches(8.5)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Inches(0.6))
sec.top_margin = sec.bottom_margin = Inches(0.6)
USABLE = 9.8

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

footer = sec.footer.paragraphs[0]
footer.text = "LVL-RPT-001 v0.1 DRAFT (EN) · LineVue_Label end-to-end pipeline · 2026-10-11"
footer.runs[0].font.size = Pt(8)
footer.runs[0].font.color.rgb = RGBColor(0x77, 0x77, 0x77)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def para(text, bold=False, italic=False, size=None, color=None, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    add_runs(p, text, bold, italic, size, color)
    return p


def add_runs(p, text, bold=False, italic=False, size=None, color=None):
    # **x** = đậm
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, text)


def table(headers, rows, widths, size=8.5, head_fill="1F3A5F", band=None):
    assert abs(sum(widths) - USABLE) < 0.05, sum(widths)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        add_runs(c.paragraphs[0], h, bold=True, size=size, color="FFFFFF")
        shade(c, head_fill)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for row in rows:
        fill = None
        if isinstance(row, tuple):
            row, fill = row
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            lines = val.split("\n")
            for j, line in enumerate(lines):
                p = cells[i].paragraphs[0] if j == 0 else cells[i].add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                add_runs(p, line, size=size)
            if fill:
                shade(cells[i], fill)
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        trPr.append(cs)
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# slide colours
Y, B, O, G, D, N = "FFF4C2", "DCEBFA", "FCE3D3", "DDF1D9", "FFFFFF", "EFEFEF"

# ---------------- page 1 ----------------
h = doc.add_heading("End-to-end pipeline — LineVue_Label (LVL)", level=0)
h.runs[0].font.size = Pt(20)
para("ID: LVL-RPT-001 (EN) | Version: v0.1 | Status: DRAFT | Date: 2026-10-11", size=9, color="555555", after=0)
para("Trace: all requirements SRS-CS-001…012, SRS-ST1-001…007, SRS-ST2-001…006, SRS-P1-001…007 (docs/iso/SRS.md v0.3)",
     size=9, color="555555", after=0)
para("Prepared by: Andy Phan (with Claude) · Based only on the three slides from the 09 Oct meeting", size=9,
     color="555555", after=8)

doc.add_heading("1. What this document is and how to read it", level=1)
para("This document draws the **whole path of a LineVue project**, from receiving a new client to having verified labels "
     "and the project's own pre-label model, and explains each step: which model, which method, what each dataset is "
     "used for, where people check, and how the loops run. Section 9 lists **the points we need clarified** and "
     "**our concrete proposal for each**.")
para("**It adds no new requirements.** Everything in sections 2–8 is taken from the three slides. Where the slides are "
     "silent we say so and mark our proposal. Each cell carries its source:")
table(["Mark", "Meaning", "Confidence"],
      [["**SL1-… / SL2-… / SL3-…**", "A box on the slides (slide 1 cold start, slide 2 labeling loop, slide 3 action items)",
        "Certain — read directly from the slides"],
       ["**D-01…05**", "Decision by the project owner (Andy) while waiting for answers — not from the slides, can change",
        "Decided"],
       ["**V3**", "Our proposal / inference where the slides are silent", "Not confirmed — proposal only"],
       ["**OPN-…**", "Open question — see section 9 for the question and our proposal", "Unknown"],
       ["**ADD-…**", "Additional proposal not on the slides, pending owner approval", "Not confirmed"]],
      [1.8, 5.2, 2.8])

# ---------------- flowchart ----------------
doc.add_page_break()
doc.add_heading("2. End-to-end flowchart", level=1)
doc.add_picture(FIG, width=Inches(8.7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Figure 1 — LineVue pipeline: A cold start (slide 1) → B Stage 1 (slide 2, top) → C Stage 2 (slide 2, bottom). "
     "Colours follow the slide legend. The grey dashed END box is a V3 proposal — the slides give no stop point.",
     italic=True, size=8.5, color="555555")

doc.add_heading("The flowchart in five sentences", level=2)
bullet("**Each client is a separate project and client data is never pooled**, so every project starts with cold start (SL1-a).")
bullet("**Cold start (A)** runs once per class: define the class → people label a gold set → a VLM finds items → SAM 3 "
       "makes masks → the drafts are scored on the gold set. If good enough, Stage 1 starts with machine drafts; if not, "
       "Stage 1 starts with people labeling from scratch (SL1).")
bullet("**Stage 1 (B)** repeats per batch: machine drafts (VLM + SAM 3), people fix them in CVAT, labels are saved — "
       "until there are **enough labels to train** (number not yet set, OPN-02) (SL2-1).")
bullet("**Stage 2 (C)** trains **the project's own pre-label model** on all verified labels; the model drafts new batches "
       "and people fix them; after N new labels it is retrained — **the new model is kept only if it is better on the "
       "gold set** (SL2-2).")
bullet("**The gold set** is labeled by people, **never used for training**, and is the single yardstick for every "
       "“good enough?” and “keep the model?” decision (SL1-2, SL1-b).")

# ---------------- step table ----------------
doc.add_page_break()
doc.add_heading("3. Every step, from input to end", level=1)
para("One row = one box on the flowchart. Row colour = box colour on the slides.", italic=True, size=8.5, color="555555")
H = ["#", "Step (slide box)", "What it does", "Model", "Method / algorithm", "Data — used for",
     "Where people check", "Loop / decision"]
Wd = [0.35, 1.15, 1.45, 1.15, 1.55, 1.5, 1.3, 1.35]
rows = [
    (["A0", "New project\n(SL1-a)", "Take on a new client as its own project; every project starts with cold start",
      "—", "—", "This client's images only; **never pooled** with other projects (SL1-a). Stored outside git",
      "Owner sets up the project (Phase 1: single user, SL3-3)", "Each new class of the project → run A1–A5 once; classes join at different times"], N),
    (["A1", "Define class\n(SL1-1)", "Declare the class to be labeled", "—",
      "Configuration: **type, anchors, prompts** (exact meaning → OPN-09)",
      "Anchors / prompts: input to the VLM at A3", "Whoever defines the class (owner / client)", "Once per class"], O),
    (["A2", "Build gold set\n(SL1-2, SL1-b)", "People label a small reference set", "—",
      "Manual labeling (tool: CVAT — V3 for gold; the slides name CVAT for Stage 1). Split by independent unit (D-04)",
      "**Gold set: ONLY for scoring; never for training.** Size, who labels → OPN-05",
      "**Labelers = the reference truth**", "Built once; used for every later score"], O),
    (["A3", "VLM finds items\n(SL1-3)", "Find items of the class; return **boxes or points**",
      "**Qwen** (open VLM family) run locally; **GPT only if data is public**. Exact Qwen version chosen after the Phase 1 benchmark (SL3-2)",
      "Prompt the VLM with the class (+ anchors) → box / point coordinates (grounding; call details V3, in design doc)",
      "Cold-start images: **input**, not training", "Not directly; drafts scored at A5", "—"], Y),
    (["A4", "SAM 3 makes masks\n(SL1-4)", "Turn boxes into masks, then OBB", "**SAM 3** (segmentation)",
      "Box prompt → mask (SL1-4). OBB = minimum-area rotated rectangle around the mask (V3, e.g. minAreaRect)",
      "Images + boxes from A3: input", "Not directly; scored at A5", "—"], B),
    (["A5", "Good enough?\n(SL1-5)", "Score the A3 + A4 drafts on the gold set", "— (scoring, no model)",
      "Compare drafts with gold labels. **Needs no technical spec** (no gap / diameter rules): gold labels are the reference. "
      "Metric + threshold not yet set (OPN-04); proposal in section 9",
      "**Gold set = yardstick**", "**Owner decides YES / NO** from the score", "YES → A6 · NO → A7"], D),
    (["A6", "YES · VLM + SAM 3 draft\n(SL1-Y)", "Enter Stage 1 with machine drafts", "Qwen / GPT + SAM 3", "As A3 + A4",
      "—", "People check and adjust drafts (B4)", "→ B1"], O),
    (["A7", "NO · People label\n(SL1-N)", "Enter Stage 1 without drafts", "—", "Label from scratch in **CVAT**",
      "—", "People label from scratch", "→ B1 (skip B2, B3)"], O),
    (["B1", "Next batch\n(SL2-1a)", "Take the next batch of client images", "—", "Batching (batch size not set — V3, in design doc)",
      "Unlabeled client images", "—", "Starts every Stage 1 round"], N),
    (["B2", "VLM finds items\n(SL2-1b)", "Draft boxes / points for the batch", "Qwen local; GPT if public",
      "As A3", "Batch images: input", "—", "Skipped if cold start = NO (SRS-ST1-007)"], Y),
    (["B3", "SAM 3 masks\n(SL2-1c)", "Draft masks + OBB", "SAM 3", "As A4", "Images + boxes from B2", "—",
      "Skipped if cold start = NO"], B),
    (["B4", "People verify\n(SL2-1d)", "Fix drafts, save labels", "—", "Manual correction in **CVAT**",
      "Corrected labels → **verified label store** (training data for C1)", "**MAIN CHECKPOINT**: a person reviews and fixes every image", "—"], O),
    (["B5", "Enough labels to train?\n(SL2-1e)", "Are there enough labels to train?", "—",
      "Count verified images against the threshold “e.g. [ ] images” — **number not set** (OPN-02; proposal in section 9)",
      "Verified label store", "Owner confirms the move to Stage 2 (V3)", "NO → next batch, repeat B1–B4 · YES → C1"], D),
    (["C1", "Train model v1\n(SL2-2a)", "Train the project's own pre-label model",
      "**Pre-label model** — type **not chosen**. Slide: must draft “boxes and masks”. Candidates (V3, licence to be checked): "
      "detection + instance-segmentation models, e.g. Mask R-CNN, YOLO-seg",
      "Supervised training on **all verified labels**", "Verified label store = **training**; **gold set excluded**",
      "—", "Once → C2"], G),
    (["C2", "Model drafts\n(SL2-2b)", "The model drafts the new batch", "Current model (v1, v2…)",
      "Inference → boxes + masks. OBB in Stage 2: not on the slides (OPN-08)",
      "New batch images: input", "—", "Every batch"], B),
    (["C3", "People verify\n(SL2-2c)", "Fix drafts, save labels", "—", "Manual correction in **CVAT**",
      "New labels → verified label store", "**MAIN CHECKPOINT** (as B4)", "—"], O),
    (["C4", "Retrain due?\n(SL2-2d)", "Is a retrain due?", "—",
      "Count new labels since last training ≥ **N** (N not set — OPN-03)", "Verified label store",
      "Automatic count; owner confirms (V3)", "NO → next batch, repeat C2–C3 · YES → C5"], D),
    (["C5", "YES · Retrain\n(SL2-2e)", "Retrain and compare with the current model", "New pre-label model version",
      "Retrain on all verified labels → score old and new model **on the gold set** with the A5 metric → **keep only if better**. "
      "A relative comparison: no absolute threshold needed",
      "Label store = training · **gold set = scoring**", "**Owner approves keep / replace**",
      "Keep new or old → back to C2"], G),
    (["END", "End\n(V3 — not on slides)", "The slides give no stop point", "—",
      "Proposal: client batches exhausted → hand over verified labels (box + mask + OBB, standard format — ADD-07) + the project's model",
      "Data and model **stay within the project** (SL1-a)", "Owner approves handover",
      "A new class in the same project → back to A1"], N),
]
table(H, rows, Wd, size=7.5)

# ---------------- models ----------------
doc.add_heading("4. Models and algorithms", level=1)
table(["Model / tool", "Role", "Steps", "Runs where", "Rule (slides)", "Open"],
      [(["**Qwen** (open VLM)", "Find items: boxes / points", "A3, B2", "Locally — desktop GPU",
         "Default for all client data (SL1-3, SL2-1b)", "Which version / size runs well enough → Phase 1 benchmark (SL3-2)"], Y),
       (["**GPT** (proprietary)", "Find items (instead of Qwen) + reference for comparison", "A3, B2; Phase 1 SL3-1, SL3-2", "API (cloud)",
         "**Public data only** (SL1-3)", "Can LineVue data go to the cloud? (OPN-01); cost (ADD-04, OPN-07)"], Y),
       (["**SAM 3**", "Box → mask → OBB", "A4, B3", "Locally — desktop GPU", "Box prompt (SL1-4)",
         "Weights licence (ADD-03); is OBB required? (OPN-08)"], B),
       (["**Pre-label model** (per project)", "Drafts boxes + masks in Stage 2", "C1, C2, C5", "Locally — desktop GPU",
         "Trained on verified labels; kept only if better on gold (SL2-2)", "**Type not chosen** → section 9, Q10"], G),
       (["**CVAT**", "Labeling / correction tool", "A2 (V3), A7, B4, C3", "Set-up not decided (V3)",
         "People fix drafts in CVAT (SL1-N, SL2-1d, SL2-2c)", "—"], O),
       (["Gold-set scoring", "Measure draft / model quality", "A5, C5", "Script written in LVL (D-02)",
         "Gold scores every model (SL1-b)", "Metric + threshold (OPN-04)"], D)],
      [1.45, 1.5, 1.05, 1.85, 2.0, 1.95], size=8)

# ---------------- data ----------------
doc.add_heading("5. Data — what each set is used for", level=1)
table(["Data", "Used for", "NEVER used for", "Steps", "Source"],
      [["**Gold set**", "Scoring every model, now and later; the “good enough?” and “keep model?” decisions",
        "**Training** — at any step", "A2, A5, C5", "SL1-2, SL1-b · size / who labels: OPN-05 · split in two: ADD-05 (V3)"],
       ["**Client batch images**", "Input to VLM / SAM 3 / model drafts", "Pooling with other projects", "B1, C2", "SL2-1a, SL1-a"],
       ["**Anchors, prompts**", "Describe the class to the VLM", "—", "A1 → A3, B2", "SL1-1 · meaning: OPN-09"],
       ["**Verified label store**", "Training the pre-label model (v1 and every retrain); counting “enough?” / “due?”",
        "Holding gold-set labels", "B4, C3 → B5, C1, C4, C5", "SL2-2a “on all verified labels” · label provenance: ADD-06 (V3)"],
       ["**~50 LineVue images**", "Phase 1: GPT test with visual inspection; Qwen vs GPT box comparison", "—", "Phase 1 (section 8)",
        "SL3-1, SL3-2"],
       ["**Stand-in dataset** (cable data from an earlier trial, or a harder general set)", "Testing **while no LineVue data is available**",
        "Designing the data format; replacing LineVue data in conclusions", "Phase 1", "Owner decisions D-01, D-03"],
       ["**Public data**", "May be sent to GPT", "—", "A3, B2, Phase 1", "SL1-3"]],
      [1.75, 2.6, 2.0, 1.35, 2.1], size=8)

# ---------------- people ----------------
doc.add_heading("6. Where people check", level=1)
table(["Point", "What the person does", "Tool", "Risk if skipped", "Source"],
      [["A1 Define class", "Declare type / anchors / prompts", "Config file", "VLM looks for the wrong thing", "SL1-1"],
       ["A2 Gold set", "Label the reference set correctly", "CVAT (V3)", "No yardstick → every decision is blind", "SL1-2"],
       ["A5 Good enough?", "Read the gold score, decide YES / NO", "Score report", "Poor drafts enter Stage 1 → fixing costs more than drawing", "SL1-5"],
       ["B4 / C3 People verify", "**Review and fix every image** — only labels that pass here are used for training", "CVAT",
        "Wrong labels enter training → the model learns errors", "SL2-1d, SL2-2c"],
       ["B5 Enough? · C4 Due?", "Confirm the move (counting rule automatic — V3)", "Counts", "Training too early / too late", "SL2-1e, SL2-2d"],
       ["C5 Keep model?", "Approve keep / replace from the gold score", "Comparison report", "A worse model overwrites a better one", "SL2-2e"],
       ["Before calling GPT", "Confirm the data is public", "—", "Client data leaves the premises", "SL1-3"]],
      [1.75, 2.85, 1.2, 2.5, 1.5], size=8)

# ---------------- loops ----------------
doc.add_heading("7. How the loops run", level=1)
table(["Loop", "Repeats", "Until", "Exits to", "Threshold", "Source"],
      [["**L0 · Per class**", "Cold start A1–A5", "Once per class, per project; rerun when a new class arrives", "Stage 1 for that class",
        "—", "SL1-a"],
       ["**L1 · Stage 1**", "B1 → B2 → B3 → B4 → B5 (per batch)", "Enough labels to train", "C1 Train v1", "[ ] images — OPN-02", "SL2-1e"],
       ["**L2 · Stage 2 inner**", "C2 → C3 → C4 (per batch)", "N new labels reached", "C5 Retrain", "N — OPN-03", "SL2-2d"],
       ["**L3 · Retrain**", "C5 → score on gold → keep / drop → C2", "No stop on the slides (END is V3)", "C2 with the current model",
        "“better on gold” — metric OPN-04", "SL2-2e"]],
      [1.4, 2.2, 2.2, 1.35, 1.65, 1.0], size=8)

# ---------------- phase 1 ----------------
doc.add_heading("8. Phase 1 — the three action items mapped to the pipeline", level=1)
table(["Item (slide 3)", "Slide content", "Pipeline steps", "Machine", "When"],
      [["**1 · LineVue GPT Test** (SL3-1)", "LineVue data · ~50 images · visual inspection of output quality",
        "A3 / B2 (VLM = GPT)", "Any machine (API), public data only",
        "Plan written in the documentation sprint; run after the documentation baseline is approved"],
       ["**2 · Open Source Models** (SL3-2)", "Qwen family · benchmark local execution · compare box accuracy with proprietary models",
        "A3 / B2 (VLM = Qwen)", "Desktop (GPU)", "As above"],
       ["**3 · Pipeline Build** (SL3-3)", "Single-user pipeline · core auto-labeling loop · base infrastructure for Phase 1 testing",
        "All of A → B → C", "Desktop", "Design documents first; code after the baseline"]],
      [2.0, 2.9, 1.5, 1.9, 1.5], size=8)
para("No LineVue data yet → testing on a stand-in dataset (D-01); every result will name the dataset it was measured on.",
     italic=True, size=8.5, color="555555")

# ---------------- clarifications + proposals ----------------
doc.add_page_break()
doc.add_heading("9. Points to clarify — with our concrete proposals", level=1)
para("The slides define the flow but leave these points open. For each one we propose a concrete answer so work can "
     "continue; **each proposal is V3 (ours, not confirmed)** and will be replaced by your answer. "
     "Please confirm, change or reject each row.")
Q = [
    ["Q1", "**What is LineVue** (product / data, industry)? **May LineVue data be sent to a cloud API** such as GPT? (OPN-01)",
     "Decides whether GPT can ever see client data (A3, B2) and what the SL3-1 GPT test may use",
     "Until answered, treat **all LineVue data as non-public**: Qwen locally only; the GPT test runs only on public or "
     "stand-in images"],
    ["Q2", "**What exactly are “type, anchors, prompts”** in “Define class”? (OPN-09)",
     "A1 is the first step of every class; A3 depends on it",
     "**type** = class name + output geometry (box / mask); **anchors** = a few example images with the item boxed; "
     "**prompts** = short text description sent to the VLM"],
    ["Q3", "**How is “good enough?” scored, and at what threshold?** (OPN-04)",
     "A5 decision; the same metric decides “better on the gold set” at C5",
     "Score without any technical spec: a draft is correct if it overlaps a same-class gold label with **IoU ≥ 0.5** "
     "(common convention); report **recall** (gold items found) and **precision** (drafts correct). "
     "Practical YES rule: **fixing drafts is faster than labeling from scratch**, timed on a few gold images; "
     "set the numeric threshold after the first measurement"],
    ["Q4", "**What does “kept if better on the gold set” mean in practice?** (SL2-2e)",
     "C5 keep / replace decision",
     "Same metric as Q3 on the same gold set; keep the new model only if its main score is higher **by a small "
     "margin** (to avoid swapping on noise) and **no class gets worse**. No absolute threshold needed"],
    ["Q5", "**How large is the gold set, and who labels it?** (OPN-05)",
     "A2; too small a gold set makes every decision noisy",
     "Start with about **50 images per class** (the same scale as the slide-3 sample), labeled by the project owner; "
     "a client expert reviews it if available; enlarge if scores swing between runs"],
    ["Q6", "**What is the independent unit** (capture session, video file, part serial) for splitting gold / batches / training? (OPN-06)",
     "Images from the same video in both gold and training would inflate scores",
     "Ask the client; if no answer, use **the strictest unit the data allows** (whole capture session / video file; "
     "near-duplicate frames kept together) — owner decision D-04"],
    ["Q7", "**Stage 1 “enough labels to train” = how many images?** (slide: “e.g. [ ] images”, OPN-02)",
     "B5; decides when Stage 2 starts",
     "Use the gold set to decide: after each batch, try training; **move to Stage 2 when the trained model scores "
     "higher on the gold set than the VLM + SAM 3 drafts**. A starting number will be proposed from a literature survey"],
    ["Q8", "**N new labels before a retrain = ?** (OPN-03)",
     "C4; too small wastes training time, too large delays improvement",
     "Start with **N = the size of one or two batches** and measure the gain per retrain on the gold set; "
     "lower N while gains are large, raise it when gains flatten"],
    ["Q9", "**Is OBB a required output?** Slide 1 shows “mask → OBB”; slide 2 Stage 2 shows only boxes and masks (OPN-08)",
     "Output format of the whole pipeline",
     "Produce OBB **in both stages**, always derived from the mask the same way, so Stage 1 and Stage 2 outputs are consistent"],
    ["Q10", "**Which pre-label model** should Stage 2 train? (slides: “boxes and masks” only)",
     "C1; also sets GPU and licence needs",
     "Shortlist models that output **boxes + masks**, **train on the available GPU** and have a **licence that allows "
     "delivery to clients** (e.g. Mask R-CNN; YOLO-seg only if its licence fits); choose by gold-set score in a design document"],
    ["Q11", "**When does a project end?** (no stop point on the slides)",
     "Defines the deliverable",
     "End when the client's batches are exhausted: hand over **verified labels (box + mask + OBB) in a standard format** "
     "(e.g. COCO) + the project's model with its last gold-set score"],
    ["Q12", "**Phase 1 deadline and budget** for GPT API / GPU time? (OPN-07)",
     "Scope of the SL3-1 / SL3-2 tests",
     "Keep the GPT test at **~50 images** as on slide 3 and **record the cost of every run**"],
]
table(["#", "Question", "Why it matters / step blocked", "Our concrete proposal (V3 — please confirm)"], Q,
      [0.45, 3.0, 2.25, 4.1], size=8)

doc.save(OUT)
print("saved", OUT)
