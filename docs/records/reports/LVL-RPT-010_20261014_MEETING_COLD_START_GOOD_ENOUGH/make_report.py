"""LVL-RPT-010 — bao cao hop du an 14/10 (tieng Anh): kho khan cold start (A) + nguong "good enough?" (B) theo 3 slide James.
So doc tu results/ cua EXP-005 / 006 / 008 / 009 / 011 (V0), khong go tay; hinh moi fig1_good_enough.png ve tai day; hinh khac
tro thang toi figs/ cua EXP (E1: mot ma mot thu muc, RPT chi tro).
Chay tu goc repo: python docs/records/reports/LVL-RPT-010_20261014_MEETING_COLD_START_GOOD_ENOUGH/make_report.py"""
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EX = ROOT / "experiments"
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)


def J(p):
    return json.loads((EX / p).read_text(encoding="utf-8"))


E5 = J("LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/results/ops.json")
E8 = J("LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/results/ops.json")
EV5 = J("LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/results/evidence.json")
E6 = J("LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/results/per_mask.json")
E6A = J("LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/results/tier_a_all.json")
E9 = J("LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/results/exp009.json")["gold"]["strict44"]
E10D = J("LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/results/data_full.json")["counts"]["train_boxes_per_class"]
E11 = J("LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/results/exp011.json")["models"]["qwen3vl_4b"]["per_class"]
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
C1, C2 = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def f2(v):
    return f"{v:.2f}"


def best11(c, key):
    d = E11[c]
    return max(d["point_prompt"][key]["f1"], d["box_prompt_exp003b"][key]["f1"])


def fig_good_enough():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    cls = sorted(E11, key=lambda c: best11(c, "point_from_mask_in_box"))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [1.4, 1]})
    for i, c in enumerate(cls):
        b, p = best11(c, "box_from_mask"), best11(c, "point_from_mask_in_box")
        ax.plot([b, p], [i, i], color=GRID, linewidth=3, zorder=1)
        ax.plot(b, i, "s", color=C2, markersize=8, markeredgecolor="white", zorder=2, label="box F1" if i == 0 else None)
        ax.plot(p, i, "o", color=C1, markersize=9, markeredgecolor="white", zorder=3, label="point F1" if i == 0 else None)
    ax.axvline(E9["box_class_agnostic"]["f1"], color=INK, linestyle="--", linewidth=1.2)
    ax.text(E9["box_class_agnostic"]["f1"] + 0.015, 3, f"trained model\n(Auto_Label ckpt)\nbox F1 {f2(E9['box_class_agnostic']['f1'])}\n"
            "44 clean frames,\nclass-agnostic", fontsize=8, color=INK, va="center")
    ax.set_yticks(range(len(cls)))
    ax.set_yticklabels([NAME[c] for c in cls], color=INK)
    ax.set_xlim(0, 1)
    ax.set_xlabel("F1 @ IoU 0.3 on gold v1 (289 frames)", color=MUTED)
    ax.set_title("Zero-shot Stage 1 (Qwen3-VL 4B → SAM 3), best of box / point prompt", loc="left", fontsize=10, color=INK)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    thr = ["0.3", "0.5", "0.7"]
    w = E11["welded_strand"]["point_prompt"]["mask_obb_fid005"]["mask"]
    m9 = E9["mask_obb_full_mask_frames"]["mask"]
    cw, c9 = E11["welded_strand"]["point_prompt"]["mask_obb_fid005"]["counts"], E9["mask_obb_full_mask_frames"]["counts"]
    for vals, lab, col, mk in (([w["f1"], w["f1_iou0.5"], w["f1_iou0.7"]],
                                f"welded, zero-shot point → SAM 3\n({cw['n_gold']} gold masks, {cw['n_units_with_gold']} defect)", C1, "o"),
                               ([m9["f1"], m9["f1_iou0.5"], m9["f1_iou0.7"]],
                                f"trained model (Auto_Label ckpt)\n({c9['n_gold']} gold masks, {c9['n_units_with_gold']} defects)", C2, "s")):
        bx.plot(thr, vals, marker=mk, color=col, linewidth=2, markersize=8, markeredgecolor="white", label=lab)
        for x, v in zip(thr, vals):
            bx.text(x, v + 0.03, f2(v), ha="center", fontsize=8.5, color=INK)
    bx.set_ylim(0, 1)
    bx.set_xlabel("IoU threshold used to count a mask as correct", color=MUTED)
    bx.set_ylabel("mask F1", color=MUTED)
    bx.set_title("Same masks, different threshold → different verdict", loc="left", fontsize=10, color=INK)
    bx.legend(loc="upper right", frameon=False, fontsize=8.5)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    bx.grid(axis="y", color=GRID)
    bx.set_axisbelow(True)
    fig.tight_layout()
    (HERE / "figs").mkdir(exist_ok=True)
    fig.savefig(HERE / "figs" / "fig1_good_enough.png", dpi=170)
    plt.close(fig)


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=9):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


def table(doc, head, rows, widths, size=9):
    t = doc.add_table(rows=1, cols=len(head))
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(size), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v, size)
            if k % 2:
                shade(cells[i], "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, path, caption, width=16.5):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def ops(m):
    t = m["totals"]
    return t.get("DELETE", 0) + t.get("EDIT_any", 0) + t.get("EDIT_class", 0) + t.get("ADD", 0)


def main():
    fig_good_enough()
    sh = E6["shape"]
    lm = E6["label_mismatch"]
    fb = sh["by_fill_bin"]
    n_gold5 = E5["models"]["qwen3vl_2b"]["n_gold"]
    allops = [ops(E5["models"][k]) for k in E5["models"]] + [E8["models"][k]["operations_total"] for k in E8["models"]]
    units = {c: E6A["selection"][c]["n_units"] for c in E6A["selection"]}
    low = sum(best11(c, "box_from_mask") <= 0.25 and best11(c, "point_from_mask_in_box") <= 0.25 for c in E11)

    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
    for s in ("Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = NAVY
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.header.paragraphs[0].text = f"LineVue_Label · LVL-RPT-010 · Project meeting 14 Oct 2026 · {VERSION}"
    sec.header.paragraphs[0].runs[0].font.size = Pt(8)
    sec.footer.paragraphs[0].text = ("Internal — Hydro-Québec CableInspect-AD (public, CC BY-NC-SA) used as a stand-in dataset; "
                                     "results do not transfer to client data without re-testing")
    sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("PROJECT MEETING — LineVue_Label")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(20), NAVY
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Cold-start challenges and the “good enough?” threshold\n(topic: James’s three slides, 09 Oct 2026)").font.size = Pt(13)
    table(doc, ["Item", "Content"], [
        ["Date / owner", "14 Oct 2026 · Andy Phan (owner) · prepared by Claude from recorded experiment results"],
        ["Dataset used so far", "Hydro-Québec CableInspect-AD as **hydro_sim** (public stand-in; no LineVue data received yet). "
                                "7 classes, gold v1 = 289 frames / 494 labels; TRAIN v3 = 3,296 frames"],
        ["Evidence", "LVL-EXP-005 · 006 · 007 · 008 · 009 · 011 (DONE, each with its own Word report); EXP-010 (trained Stage 2 model) "
                     "results expected ~11:15–11:45 today"],
    ], [3.6, 13.9])

    doc.add_heading("1. Topic: James’s slides", 1)
    fig(doc, ROOT / "docs" / "records" / "source" / "20261009_james_slides" / "all.jpg",
        "Figure 1 — Slide 1 cold start (define class → gold set → VLM finds items → SAM 3 masks → good enough?), slide 2 two-stage labeling "
        "loop, slide 3 Phase 1 action items.", width=17.5)
    para(doc, "Two places on slide 1 carry most of the risk: **box 1–2 (define the class, build a gold set)** — challenge A — and **box 5 "
              "(“Good enough? Score the drafts on the gold set”)**, which has no threshold yet — challenge B.")

    doc.add_heading("2. Answers to the open questions", 1)
    table(doc, ["Question", "Answer from our records", "Still needs James"], [
        ["What are **type, anchors, prompts** in “Define class”?",
         "Working definitions (LVL-FID-002 v1.1): **type** = annotation form; box **and** point are both required (Andy, 12 Oct); "
         "the mask comes from SAM 3 and the OBB is derived from the mask. **prompts** = a text description of the class sent to the VLM (Phase 1 uses one prompt). "
         "**anchors** = a few example images per class (agreed internally, PA-015: 3–5 positives + 1–3 hard negatives taken from TRAIN) — declared but "
         "not yet used by the pipeline.", "Confirm the meaning of **anchors** and whether a class can be point-only (OPN-09)"],
        ["What is **LineVue** (product, data, industry)?", "Not in any source we have. All tests so far use Hydro power-line cables as a stand-in.",
         "Product, data type, image source, expected classes, volume"],
        ["LineVue data is **non-public**", "Design already assumes it: data never pooled across projects; GPT only on public data; Qwen runs "
         "locally; trained models on Hydro are internal only (CC BY-NC-SA).", "Is the slide-3 GPT test (~50 LineVue images) allowed, "
         "and under which terms?"],
    ], [3.8, 8.9, 4.8])

    doc.add_heading("3. A — Dataset and cold-start challenges", 1)
    para(doc, "Every class starts with no model, often no gold set and sometimes no clear definition. On Hydro (which has expert gold), "
              "these are the concrete problems we measured:")
    table(doc, ["#", "Challenge", "Evidence (measured)", "What it means for LineVue"], [
        ["A1", "**Few independent defects per class**", "Distinct physical defects with expert masks in TRAIN: " +
         ", ".join(f"{NAME[c]} {units[c]}" for c in sorted(units, key=units.get)) + " (EXP-006). Many frames show the same defect.",
         "Count labels as **distinct defects**, not images; < 5 defects → no conclusion for that class (EXP-013 measures this)"],
        ["A2", "**Zero-shot VLM cannot say “none”**", f"Asked for a class that is absent, Qwen still returns a point in "
         f"{E8['models']['qwen3vl_2b']['absent_class_calls_with_point']} / {E8['models']['qwen3vl_2b']['absent_class_calls']} (2B) and "
         f"{E8['models']['qwen3vl_4b']['absent_class_calls_with_point']} / {E8['models']['qwen3vl_4b']['absent_class_calls']} (4B) calls; drafts on 20 DEV frames cost "
         f"{min(allops)}–{max(allops)} operations vs **{n_gold5}** labelling from scratch, ACCEPT 0 (EXP-005 / 008)",
         "Stage 1 drafts are not useful yet; ask “is it present?” before “where?”"],
        ["A3", "**Thin / diagonal / broken-up defects**", f"SAM 3 mask IoU (median) {f2(fb[0]['median_iou'])} when the defect fills "
         f"< 20 % of its box vs {f2(fb[3]['median_iou'])} when it fills 60–100 % (644 masks, EXP-006)",
         f"Box → SAM 3 is usable for some classes (welded, broken, deposit) but fails where defects cover little of their box "
         f"(long scratch median fill {f2(sh['per_class']['long_scratch']['median_fill'])}); those classes need a trained model (Stage 2)"],
        ["A4", "**Point prompts land on the defect but SAM 3 masks the whole cable**", f"Same 8 defects: point → mask IoU "
         f"{f2(EV5['mean_mask_iou_qwen_point'])} (Qwen) / {f2(EV5['mean_mask_iou_expert_point'])} (expert) vs box "
         f"{f2(EV5['mean_mask_iou_expert_box'])} (EXP-005 / 008)", "Point type needs a different mask-selection rule (design change)"],
        ["A5", "**Expert labels are not always consistent**", f"{lm['n']} / {E6['n_masks']} masks ({lm['n'] / E6['n_masks'] * 100:.0f} %): "
         f"expert box does not match the expert mask (IoU < 0.5); SAM 3 {f2(lm['median_iou_box_mismatch'])} → "
         f"{f2(lm['median_iou_tight_mismatch'])} with a tight box (EXP-006)", "Gold set needs a labelling guide + review before it is frozen"],
        ["A6", "**Class imbalance and evolving taxonomy**", f"Training labels per class (EXP-010 train split): {min(E10D.values())} "
         f"({NAME[min(E10D, key=E10D.get)]}) to {max(E10D.values())} ({NAME[max(E10D, key=E10D.get)]}); customers may not know their classes yet", "Class definition is versioned: changing type / prompt / anchors restarts cold start for that class"],
    ], [0.9, 3.4, 6.9, 6.3], size=8.5)
    fig(doc, EX / "LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3" / "figs" / "fig4_examples.png",
        "Figure 2 — A2 / A4: Qwen3-VL 4B points (★) and SAM 3 masks (blue). Points hit the defect, but masks cover the cable; a clean "
        "frame still gets 20 points (EXP-008).", width=16.5)
    fig(doc, EX / "LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS" / "figs" / "fig4_shape.png",
        "Figure 3 — A3 / A5: SAM 3 quality depends on how much of its box the defect fills; grey bar = masks extending outside the "
        "expert box (EXP-006).", width=16.5)

    doc.add_heading("4. B — Clarify “good enough?”: at what threshold?", 1)
    para(doc, f"Zero-shot Stage 1 on gold reaches F1 ≤ 0.25 in **{low} / 7 classes**; only welded strand stands out "
              f"(point F1 {f2(best11('welded_strand', 'point_from_mask_in_box'))}). A model trained on Hydro (Auto_Label checkpoint) reaches box F1 "
              f"{f2(E9['box_class_agnostic']['f1'])} on 44 leak-free gold frames (class-agnostic, EXP-009). So one universal number cannot work — and the verdict also depends on "
              "**how a match is counted**:")
    fig(doc, HERE / "figs" / "fig1_good_enough.png", "Figure 4 — Left: zero-shot Stage 1 F1 per class vs a trained model (EXP-011, EXP-009). "
        "Right: each set of masks scored at IoU 0.3 / 0.5 / 0.7 — the two lines use different gold subsets and are not compared with "
        "each other; each shows how the threshold changes the verdict.", width=17)
    w = E11["welded_strand"]["point_prompt"]["mask_obb_fid005"]["mask"]
    bullets(doc, [
        f"Welded masks from points score F1 {f2(w['f1'])} at IoU 0.3 but **{f2(w['f1_iou0.5'])} at IoU 0.5**: the draft finds the defect but "
        "the outline is rough. At 0.3 the class looks “good enough”; at 0.5 it does not.",
        "Our experiments use IoU **0.3** as the main threshold (FID-005) and also report 0.5 / 0.7; Andy’s draft proposes **0.5**. "
        "This must be decided once, per annotation type, before any class is switched on.",
    ])
    doc.add_heading("Proposal for the decision rule (for discussion)", 2)
    table(doc, ["Type", "Match rule", "Metrics reported", "“Good enough” = (proposal)"], [
        ["Box", "same class, IoU ≥ 0.5 (also report 0.3)", "Precision, Recall, F1 per class", "Recall high enough that correcting is faster than drawing"],
        ["Point", "point inside the gold box (and inside gold mask)", "Precision, Recall, F1", "same, per class"],
        ["Mask / OBB", "mask IoU ≥ 0.5; OBB rotated IoU", "F1, median IoU of matches, Boundary IoU", "only for classes with ≥ 5 gold defects"],
        ["Any", "—", "**human effort**: operations / time to fix drafts vs labelling from scratch", "drafts **faster** than scratch "
         "(Andy’s pilot target: ≥ 30 % faster) — measured in a CVAT pilot"],
    ], [2.2, 4.3, 4.6, 6.4], size=8.5)
    bullets(doc, [
        "Decide **per class**, never one global number; record KEPT / REJECTED / INCONCLUSIVE / INSUFFICIENT_CLASS_EVIDENCE.",
        "Fewer than 5 independent gold defects in a class → INSUFFICIENT_CLASS_EVIDENCE (no switch-on, no rejection).",
        "Detection metrics say whether drafts are **right**; only the CVAT pilot says whether they are **worth it** — both are needed.",
    ])

    doc.add_heading("5. Decisions needed from James", 1)
    bullets(doc, [
        "Meaning of **anchors**; may a class be **point-only**? (OPN-09)",
        "What LineVue data is and when a first sample (even ~50 images) can be shared; is GPT allowed on it?",
        "Match threshold: **IoU 0.5** (Andy’s draft) or 0.3; and the effort target for “good enough” (e.g. ≥ 30 % faster than scratch).",
        "Who reviews and freezes the gold set for a new class (A5 shows expert labels need a guide).",
    ])
    doc.add_heading("6. Next steps (today)", 1)
    bullets(doc, [
        "EXP-010 — first trained Stage 2 model on Hydro TRAIN, scored on the same gold: numbers ~11:15–11:45, report ~12:30.",
        "EXP-012 / 013 — learning curves (by images / by distinct defects) → how many labels a class needs before training.",
        "RPT-009 — one comparison on the same gold: zero-shot Stage 1 vs trained models.",
    ])
    out = HERE / f"LVL-RPT-010_MEETING_COLD_START_GOOD_ENOUGH_{VERSION}.docx"
    doc.save(out)
    print("->", out)


if __name__ == "__main__":
    main()
