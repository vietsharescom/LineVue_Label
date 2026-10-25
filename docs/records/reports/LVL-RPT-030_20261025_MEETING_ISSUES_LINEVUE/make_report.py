"""LVL-RPT-030 — team meeting issue brief (EN, Word). All numbers are V0 (read from repo files — sources in the last section).
  python docs/records/reports/LVL-RPT-030_20261025_MEETING_ISSUES_LINEVUE/make_report.py"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
OUT = HERE / "LVL-RPT-030_MEETING_ISSUES_v0.5_EN.docx"
FD = None
FIG = HERE / "figs"


def figure(doc, name, caption, width=6.5):
    doc.add_picture(str(FIG / name), width=Inches(width))
    c = doc.add_paragraph(caption)
    c.runs[0].italic = True; c.runs[0].font.size = Pt(8)


def shade(cell, hex_):
    tc = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hex_)
    tc.append(s)


def table(doc, head, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, head):
        c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
        shade(c, "D9E2F3")
    for row in rows:
        cells = t.add_row().cells
        for c, v in zip(cells, row):
            c.text = ""
            r = c.paragraphs[0].add_run(v); r.font.size = Pt(9)
    if widths:
        for row in t.rows:
            for c, w in zip(row.cells, widths):
                c.width = Pt(w)
    doc.add_paragraph()
    return t


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead); r.bold = True
    p.add_run(text)
    for r in p.runs:
        r.font.size = Pt(10)
    return p


def main():
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    doc.add_heading("LineVue — issues for the team meeting", 0)
    p = doc.add_paragraph("25 Oct 2026 · follows the 21 Oct meeting (LVL-RPT-022 v0.18) · numbers measured in the repo unless marked “estimate”")
    p.runs[0].italic = True

    doc.add_heading("1. Summary", 1)
    for lead, txt in [
        ("Each building block already worked on its own (section 1b). ",
         "GPT with an open question + box on the zoomed cable strip (F1 0.44 on the dev key); SAM 3 masks from a box close to expert quality; "
         "a free local region proposal (anomaly maps) about as good as GPT on the dev key; Qwen useful as a verifier; RF-DETR close to GPT on Hydro. "
         "Because the blocks work, today's plan is to test the WHOLE chain once, on one independent LineVue answer key."),
        ("The blind check is done — and recall is the bottleneck. ",
         "On 24 images labelled blind (GT3), our local draft source finds only 21–28 % of the defects (precision 0.54–0.76). "
         "GPT — last week's best locator — has not yet been scored on this blind set."),
        ("LineVue is not Hydro. ",
         "Reviewing customer images this week changed the class list four times. New: black mold from outdoor weathering is very common "
         "(147 mold boxes in the 60-image batch — the 2nd largest class), welded strands are common, spaced strands were not found in 733 images. LineVue defects are outdoor aging of an installed cable, not factory defects (section 1c)."),
        ("We are short of human labels. ",
         "200 of 2,230 images (9 %) have been reviewed by a person; 112 can be used for training. A detector trained on 41 images finds only 9 % of defects."),
        ("“Good enough” is now defined as labour saved, not an F1 threshold — ",
         "but the timed pilot that measures it has not run yet."),
    ]:
        bullet(doc, txt, lead)

    doc.add_heading("1b. What already worked — and why we now test the whole chain", 1)
    doc.add_paragraph("Before this week each step of slide 1 was tested on its own, mostly on the Hydro set with expert labels or on our LineVue "
                      "dev key (50 images, built from machine proposals — optimistic). The good results:")
    table(doc, ["Step", "What we tried", "Best result (measured)", "Lesson", "Source"], [
        ["Find region — GPT", "Open question + box; cable strip cropped and zoomed x2",
         "Hydro F1 0.69 (P 0.92) · LineVue: 29 → 58 defects found, P 0.74 → 0.77, F1 0.44 (dev)", "Open question, boxes, strip x2 (Fig. 2)", "EXP-037 / 038"],
        ["Mask — SAM 3", "Box vs point as SAM 3 prompt",
         "Mask from GPT box mIoU 0.425 vs 0.483 from expert box; point only 0.137", "Always boxes (Fig. 3)", "EXP-037"],
        ["Find region — local", "Region proposal from anomaly maps (DINOv2 / PatchCore / AnomalyCLIP) on the cable",
         "Image AUROC 0.845 · S4 + S5 dev F1 0.40–0.42 ≈ GPT, no API cost", "Best local source (Fig. 4)", "EXP-031 / 046"],
        ["Verify — Qwen", "Qwen scores proposed regions instead of searching",
         "Gate raises precision 0.59 → 0.76; +0.03–0.05 AUROC, repeated 4 times", "Qwen verifies, it does not find", "EXP-044 / 048"],
        ["Build proposals", "3 vs 10 regions per source", "+0.034 F1 from construction alone", "Details matter as much as the model", "EXP-046 §4l"],
        ["Class name", "Example images (DINOv2 kNN) on correct regions",
         "Hydro top-1 0.53 / top-3 0.82 (5 examples per class); not yet on LineVue", "Names come from examples, not from GPT", "EXP-034"],
        ["Own detector", "RF-DETR on Hydro expert labels", "F1 0.64–0.66 vs GPT 0.69", "Stage 2 can match GPT with enough labels", "EXP-010"],
    ], widths=[70, 110, 140, 90, 50])
    doc.add_paragraph("Why the whole-chain plan now: every block above was measured separately, on different images and different keys. "
                      "Nobody has yet run region → SAM 3 → OBB → name → score in one go on an independent LineVue key, and the first blind "
                      "check (section 2) already shows the dev numbers were optimistic. So FID-018 runs one full Stage 0 round on the frozen "
                      "blind key GT3, then a timed pilot decides box 5.")
    figure(doc, "fig9_journey_to_plan.png", "Fig. 1 — Journey to today's plan: what each step achieved alone (numbers above) and the full-chain test that follows.")
    figure(doc, "fig6_gpt_strip.png", "Fig. 2 — Earlier result: sending GPT only the cable strip zoomed x2 doubled the defects found (29 → 58) at the same precision. "
                                      "Image from EXP-038 figs/l1_vs_l2_input.jpg.", width=5.0)
    figure(doc, "fig7_box_vs_point.png", "Fig. 3 — Earlier result: a GPT box keeps the SAM 3 mask on the marks; a point or a Qwen box paints the whole cable. "
                                         "Image from EXP-037 figs/l50_gpt_vs_qwen.jpg.")
    figure(doc, "fig8_region_proposal.png", "Fig. 4 — Earlier result: local region proposal — top-scoring cable cells of the anomaly maps (red) fall on many "
                                            "human-drawn defects (green). Image from EXP-046 figs/t39_maps.png.", width=5.5)

    doc.add_heading("1c. LineVue defects are outdoor aging — not Hydro's factory defects", 1)
    doc.add_paragraph("LineVue films an overhead cable that was good quality when it was installed on the poles. What we see is what time and "
                      "weather do to it. Re-labelling 84 images on 25 Oct with the new class list (answer key GT3 + 60-image batch) shows two "
                      "groups of causes — and mold, a class Hydro does not have, is now the second largest class:")
    import json as _json
    fd = _json.loads((FIG / "fig_data.json").read_text(encoding="utf-8"))
    sets = list(fd["fig3"])
    gt_k = next(k for k in sets if k.startswith("Answer key"))
    new_k = next(k for k in sets if k.startswith("Rare-class"))
    rows = [[c, fd["fig3_group"][c], str(fd["fig3"][gt_k][c]), str(fd["fig3"][new_k][c])] for c in fd["fig3"][gt_k]]
    table(doc, ["Class", "Cause group", "GT3 v1.3 (24 images)", "60-image batch"], rows, widths=[90, 150, 110, 110])
    for lead, txt in [
        ("Environment: ", "black mold / weathering dirt, discoloration (stain, oxidation, peeling coating); shadows and tree shade look dark but are not defects."),
        ("Service damage: ", "scraping and long scratches, crushed / dented strands, welded strands; strands may also loosen or separate over time (watch item — "
                             "none found so far in 733 screened images, kept under “other”)."),
        ("Foreign material: ", "paint, glue, tape or a black sleeve wrapped on the cable (“deposit”)."),
        ("Consequence: ", "the Hydro class list (factory / lab defects: spaced 35 %, bent / broken / welded 26 %) does not fit; Hydro numbers are only a reference. "
                          "The class card now describes this domain (class list v1.5) — to be confirmed by James / the customer."),
    ]:
        bullet(doc, txt, lead)

    doc.add_heading("2. Since last meeting — the three points we promised", 1)
    table(doc, ["Promised on 21 Oct", "Status", "Result"], [
        ["1. Independent blind check", "Done (GT3)",
         "24 new hold images labelled blind in CVAT (task 38), 2 of them clean. Local source (anomaly maps S4 + S5 + Qwen gate), centre-hit: "
         "precision 0.54–0.76, recall 0.21–0.28. At box IoU 0.3, F1 only 0.06–0.10 because human boxes are very thin (short side ~22 px). "
         "GPT not yet scored on GT3."],
        ["2. Continue the pipeline", "In progress",
         "Pipeline runs end-to-end in code (20 steps). First human batch with Qwen drafts (20 images, 45 min): 76 drafts deleted, 18 kept, 24 added — "
         "felt slower than drawing by hand (not timed against a control). RF-DETR pilot (41 labelled images, 1 class): precision 0.84, recall 0.09 on GT3."],
        ["3. Questions for James", "Open — extended",
         "Spaced strand: none found in 733 reviewed thumbnails → merged into “other”. Discoloration: now a class (8 boxes so far). "
         "New questions below (mold, shadow, box rule)."],
    ], widths=[110, 70, 300])

    figure(doc, "fig1_gt3_precision_recall.png", "Fig. 5 — First blind answer key GT3 v1.0 (24 images, 122 boxes, 23 Oct): precision vs recall of each local draft source, centre-hit scoring. Re-scoring on GT3 v1.3 is part of EXP-053. Source: EXP-044 results/f85_loose.md.")

    doc.add_heading("3. Issues that need the team", 1)
    table(doc, ["#", "Issue", "Evidence (measured)", "Why it matters", "Proposal / decision needed"], [
        ["1", "Draft sources miss most defects (recall)",
         "GT3 blind: local source R 0.21–0.28. GPT S2 F1 0.44 only on the dev set built from machine proposals (optimistic).",
         "A draft that misses 3 of 4 defects may not save annotator time; mask / OBB / class are all limited by it.",
         "Run one controlled Stage 0 round on GT3 (EXP-053): GPT open-question vs GPT + context vs local vs union vs Qwen baseline, same rules. "
         "Cost estimate ~0.6 USD. Approve?"],
        ["2", "Customer “good / anomaly” folders are unreliable",
         "Of 128 person-reviewed images from the “good” folder, 113 have defects and only 15 are clean (Fig. 6). Automatic cleaning of the normal bank failed (EXP-046).",
         "Anomaly maps learn defects as “normal”; image-level labels cannot be used as truth.",
         "Ask the customer how folders were made; keep using only person-verified clean images."],
        ["3", "LineVue defect classes ≠ Hydro classes",
         "Class list now: crushed · long scratch · deposit (paint, glue, tape) · mold (new) · discoloration · welded strand · other; "
         "shadow = not a defect. 60-image batch: mold 147 vs deposit 35 boxes; welded flagged in 21 of 157 images; spaced 0 of 733.",
         "Wrong class definitions waste labels and make scores meaningless.",
         "Confirm with James / customer: are mold and discoloration defects to report? Is shadow out? Is spaced strand needed?"],
        ["4", "Box rule taken from Hydro",
         "Box standard (DEC-001) was derived from Hydro expert labels; LineVue human boxes are thin (~22 px).",
         "Scores at IoU 0.3 look very low for any source; may not match what the customer wants drawn.",
         "Customer to confirm how a LineVue defect should be boxed (one box per mark vs per region)."],
        ["5", "Too few human labels",
         "200 / 2,230 images reviewed (9 %); 112 usable for training; rare-class batch this week: 60 images, 459 boxes.",
         "Stage 2 detector cannot learn (R 0.09 at 41 images); rare classes have a handful of examples.",
         "Plan labelling capacity: how many images per week, by whom? Is a second annotator possible?"],
        ["6", "One non-expert annotator builds the answer key",
         "GT3: 24 images, 1 person; redrawn on 25 Oct for the new classes (v1.3: 262 boxes, every change logged, frozen with sha256).",
         "Results are an early signal only (CI ±0.08 pooled); per-class results not reliable.",
         "Customer / expert to review a sample of disputed boxes; later a second blind set from other videos."],
        ["7", "How to decide “good enough” (slide 1, box 5)",
         "Decision: good enough = drafts save annotator time without lowering label quality — no F1 threshold.",
         "Needs a timed pilot; not run yet.",
         "Agree the pilot: 30 images in 15 matched pairs, 6 CVAT tasks alternating draft / manual, minutes per finished image."],
    ], widths=[15, 80, 140, 110, 140])

    figure(doc, "fig2_customer_folders.png", "Fig. 6 — Person verdict on reviewed images, split by the customer folder. Source: image purpose register (200 images) + split manifest.")
    figure(doc, "fig3_class_mix.png", "Fig. 7 — Boxes per class, grouped by cause (class list v1.5; old labels mapped): answer key GT3 v1.3, earlier train labels, and this week's 60-image batch. "
                                      "Source: gt3_v1_3.json, human_labels_all.jsonl, m0_rare_labels.json.")
    figure(doc, "fig5_class_examples.png", "Fig. 8 — Examples of the new / changed classes from the rare-class batch (automatic pick: largest box that fits the crop; labels by Andy). "
                                           "Deposit now means foreign material (here a black sleeve); black growth is mold.")
    figure(doc, "fig4_label_coverage.png", "Fig. 9 — Person-reviewed images by purpose (each image has exactly one purpose, decision 118). Source: image_purpose.json.")

    doc.add_heading("4. What changed this week (facts)", 1)
    for lead, txt in [
        ("Design approved: ", "FID-018 — one full Stage 0 round per customer: class card (prompt + aliases + example images) → drafts → SAM 3 → OBB → naming → score → box 5 decision. "
                              "Reviewed by GPT, Grok and Copilot (two rounds each); all three: no further design round needed."),
        ("Answer key frozen: ", "GT3 v1.2 (24 Oct, 138 boxes) → v1.3 (25 Oct, 262 boxes: mold / deposit redrawn, welded added); every change logged with its reason, both versions kept."),
        ("Class card versioned: ", "ontology v1.0 → v1.5 over 24–25 Oct (spaced → other, welded split out, mold added, shadow renamed, domain = outdoor aging); old labels are mapped, never rewritten."),
        ("Rare-class batch: ", "Andy screened 487 cable strips (no model used to pick) and flagged 157; 60 images drawn (459 boxes): mold 147 · deposit 35 · shadow 21 · welded 14 · discoloration 13."),
    ]:
        bullet(doc, txt, lead)

    doc.add_heading("5. Plan — where we are, what comes next", 1)
    doc.add_paragraph("The plan follows the approved design FID-018 (one full Stage 0 round, then a timed pilot, then Stage 2). "
                      "This week the data side was finished; the next work is measurement.")
    import json as _json2
    plan = _json2.loads((FIG / "fig_data.json").read_text(encoding="utf-8"))["plan"]
    mark = {"done": "✓ Done", "next": "▶ Next", "later": "… Later", "open": "? Open"}
    table(doc, ["Status", "Step", "Detail", "Who", "Effort / cost"],
          [[mark[p["status"]], p["step"], p["detail"], p["who"], p["effort"]] for p in plan], widths=[50, 120, 170, 70, 80])
    figure(doc, "fig10_plan_status.png", "Fig. 10 — Plan status (FID-018 order). Effort marked “estimate” is not measured.", width=6.0)
    for lead, txt in [
        ("Decisions needed in this meeting: ", "approve EXP-053 incl. ~0.6 USD GPT (estimate); confirm the class list v1.5 (mold, shadow, discoloration, loosened strands); "
                                               "agree the timed-pilot design; ask the customer about the box rule and how the good / anomaly folders were made."),
        ("Not blocking: ", "a second blind set from other videos (only when we must confirm, or before keeping a Stage 2 model); more rare-class labels."),
    ]:
        bullet(doc, txt, lead)

    doc.add_heading("Sources", 1)
    for s in [
        "GT3 results, RF-DETR pilot, dataset counts: LVL-CONS-041 §1 (C, D) · EXP-044 §4d · EXP-051 · EXP-046 §4h–4i.",
        "Class decisions: decisions 119, 122, 124, 125, 126 (docs/records/source/) · configs/projects/linevue.project.yaml.",
        "GT3 freezes: runs/LVL-EXP-053/gt3_v1_2_freeze.json · gt3_v1_3_freeze.json · rare-class batch: projects/linevue/data/labels/m0_rare_labels.json.",
        "Image purpose register (200 images): projects/linevue/data/labels/image_purpose.json.",
        "Domain observation and class decisions 122–127: docs/records/source/ (incl. 20261025_andy_nhan_xet_loi_linevue_ngoai_troi.md).",
        "All figures are generated by make_figs.py from the files above (numbers also in figs/fig_data.json).",
        "Design: LVL-FID-018 v1.1 · consultation LVL-CONS-041 · summary LVL-RPT-029.",
    ]:
        p = doc.add_paragraph(s); p.runs[0].font.size = Pt(8)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
