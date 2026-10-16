"""Bao cao Word EXP-006 (mau 8 cau) — so doc tu results/tier_a_all.json, EXP-003 results/tier_a.json, RUN_INFO.json.
Chay tu goc repo: python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/make_report.py -> report_v<VERSION>.docx"""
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
ROOT = HERE.parents[1]
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)
A = json.loads((HERE / "results" / "tier_a_all.json").read_text(encoding="utf-8"))
B = json.loads((ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO" / "results" / "tier_a.json")
               .read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
EV = json.loads((HERE / "results" / "per_mask.json").read_text(encoding="utf-8"))   # fig_evidence_exp006.py
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}
COMPACT, THIN = ("welded_strand", "broken_strand", "deposit", "crushed"), ("long_scratch", "bent_strand", "spaced_strand")


def d2(x):
    return f"{x:.2f}".replace(".", ",")


def sg(x):
    return f"{x:+.2f}".replace(".", ",")


def ci(v, f=d2):
    return f"[{f(v[0])}; {f(v[1])}]"


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=9):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


def table(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head))
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(9), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v)
            if k % 2:
                shade(cells[i], "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(HERE / "figs" / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


P = A["per_class"]
mean = {c: P[c]["box"]["mask_iou_mean"] for c in P}
dmax = max(abs(P[c][p]["mask_iou_mean"] - B["per_class"][c][p]["mask_iou_mean"]) for c in P for p in ("box", "tight_box", "point"))
sam_ok = [c for c in P if P[c]["box"]["sam_minus_box_fill"]["ci95"][0] > 0]
pt_bad = [c for c in P if P[c]["point_minus_box"]["ci95"][1] < 0]
n_masks = sum(v["n_masks"] for v in A["selection"].values())
inv = sum(P[c][p]["invalid"] for c in P for p in ("box", "tight_box", "point"))

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-006 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run(f"SAM 3 trên đủ {n_masks} mask chuyên gia TRAIN — kiểm lại kết luận EXP-003").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-006 · README {VERSION} · DONE · duyệt chạy Andy #340"],
    ["Ô slide", "Slide 1 ô 4 — “SAM 3 makes masks: Box prompt → mask → OBB”"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC · mã thoát {RUN['exit_code']} · {RUN['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", f"EXP-003 chỉ lấy ≤ 60 mask / lớp (379). Chạy lại trên **đủ {n_masks} mask** để chắc kết luận không do lấy mẫu"],
    ["Chỉ số", "IoU mask SAM 3 so mask chuyên gia (TB + KTC 95 %, bootstrap theo lỗi vật lý); hiệu ghép cặp với mốc “lấp đầy box” và với gợi ý 1 điểm"],
    ["Đầu vào", f"{n_masks} mask / 454 khung TRAIN v3 · gợi ý lấy từ nhãn chuyên gia (box · box bao sát · 1 điểm)"],
    ["Đầu ra", "Mask → OBB"],
    ["Độ chính xác", f"Lỗi gọn IoU TB {d2(min(mean[c] for c in COMPACT))}–{d2(max(mean[c] for c in COMPACT))}; "
                     f"lỗi dài / mảnh {d2(min(mean[c] for c in THIN))}–{d2(max(mean[c] for c in THIN))}"],
    ["Ổn chưa", f"**ĐẠT** ({inv} mask hỏng, mã thoát 0). Kết luận EXP-003 **giữ nguyên** — mỗi lớp lệch tối đa {d2(dmax)}"],
    ["So với model nào", "So với EXP-003 (cùng luật, mẫu 379 mask)"],
    ["Cải thiện", "Không cần chạy thêm khung TRAIN: số lỗi độc lập không đổi. Lỗi dài / mảnh: hướng CONS-022 / FID-007"],
], [3.2, 13.3])

doc.add_heading("1. Kết quả", 1)
doc.add_picture(str(HERE / "figs" / "fig1_compare.png"), width=Cm(16.5))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Hình 1 — IoU mask theo lớp: EXP-003 (≤ 60 mask / lớp) và EXP-006 (đủ mask) gần như trùng nhau.")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.runs[0].italic, cap.runs[0].font.size = True, Pt(9)
rows = []
for c in sorted(P, key=lambda c: -mean[c]):
    v, o = P[c], B["per_class"][c]
    rows.append([f"{NAME[c]} ({A['selection'][c]['n_masks']} · {A['selection'][c]['n_units']})",
                 f"{d2(v['box']['mask_iou_mean'])} ({d2(o['box']['mask_iou_mean'])})",
                 f"{d2(v['tight_box']['mask_iou_mean'])} ({d2(o['tight_box']['mask_iou_mean'])})",
                 f"{d2(v['point']['mask_iou_mean'])} ({d2(o['point']['mask_iou_mean'])})",
                 f"{sg(v['box']['sam_minus_box_fill']['mean'])} {ci(v['box']['sam_minus_box_fill']['ci95'], sg)}"])
table(doc, ["Lớp (mask · lỗi)", "box chuyên gia (EXP-003)", "box bao sát (EXP-003)", "1 điểm (EXP-003)", "SAM 3 − lấp đầy box [KTC]"],
      rows, [3.6, 3.0, 3.0, 2.9, 4.0])

doc.add_heading("2. Bằng chứng", 1)
para(doc, f"Tính lại IoU **theo từng mask** từ nháp SAM 3 đã lưu + mask chuyên gia TRAIN (không chạy lại SAM 3, không gold) — "
          f"trung bình tính lại khớp `tier_a_all.json` (lệch tối đa {EV['check_vs_tier_a_all_max_abs_diff']:.0e}). Script "
          "`fig_evidence_exp006.py`, số ở `results/per_mask.json`.")
doc.add_heading("2.1 SAM 3 có thật sự hơn “lấp đầy box” không?", 2)
fig(doc, "fig2_paired_diff.png", "Hình 2 — Hiệu ghép cặp trên cùng mask, KTC 95 % bootstrap theo lỗi vật lý. Chấm đặc = KTC không chứa 0.")
bullets(doc, [
    f"SAM 3 hơn mốc “tô kín box” rõ ở **{len(sam_ok)} / 7 lớp**; {', '.join(NAME[c] for c in P if c not in sam_ok)} chưa đủ bằng chứng.",
    f"Gợi ý 1 điểm (oracle) kém box rõ ở **{len(pt_bad)} / 7 lớp** → với SAM 3 hiện hành, box là gợi ý tốt hơn điểm.",
])
doc.add_heading("2.2 Phân bố từng mask", 2)
fig(doc, "fig3_distribution.png", "Hình 3 — Mỗi chấm một mask (gợi ý box chuyên gia). Vạch đen = trung vị SAM 3, vạch cam = trung vị mốc tô kín box; "
    "bên phải = tỉ lệ mask đạt IoU ≥ 0,5.")
PM = EV["per_mask"].values()
hi = {c: sum(r["iou_box"] >= 0.85 for r in PM if r["class"] == c) for c in P}
lo = {c: sum(r["iou_box"] < 0.1 for r in PM if r["class"] == c) for c in P}
para(doc, f"Trung bình che mất độ phân tán: **mọi lớp** đều có mask rất tốt (IoU ≥ 0,85) và **{sum(v > 0 for v in lo.values())} / 7 lớp** có mask hỏng "
          f"(< 0,1; nhiều nhất spaced {lo['spaced_strand']}, long scratch {lo['long_scratch']}). Lớp gọn (welded, broken, deposit) phần lớn ≥ 0,5.")
doc.add_heading("2.3 Vì sao lỗi dài / mảnh kém: độ phủ của lỗi trong box", 2)
fig(doc, "fig4_shape.png", "Hình 4 — Trục ngang: diện tích mask chuyên gia / diện tích box của nó (vết chéo, mảnh, đứt đoạn → thấp). "
    "Cột xám: mask tràn ra ngoài box chuyên gia (> 1).")
SH = EV["shape"]
table(doc, ["Độ phủ mask / box", "Số mask", "IoU SAM 3 trung vị", "Tỉ lệ ≥ 0,5"],
      [[s["bin"].replace("\n", " "), str(s["n"]), d2(s["median_iou"]), f"{s['share_ge_0_5'] * 100:.0f} %"] for s in SH["by_fill_bin"]],
      [5.2, 2.6, 4.2, 3.0])
bullets(doc, [
    "**Độ phủ giải thích rõ hơn “độ dài”:** trong box, IoU tăng đều theo độ phủ "
    f"({' → '.join(d2(s['median_iou']) for s in SH['by_fill_bin'][:4])}). Tỉ lệ cạnh OBB (dài / ngắn) thì **không** giải thích được "
    f"(Spearman {d2(SH['spearman_obb_aspect_vs_iou_box'])}; broken rất dài nhưng tốt). Chính xác hơn: SAM 3 kém khi **lỗi chiếm ít diện tích "
    "trong box** — vết chéo mảnh, đứt đoạn (long scratch độ phủ trung vị "
    f"{d2(SH['per_class']['long_scratch']['median_fill'])}, welded {d2(SH['per_class']['welded_strand']['median_fill'])}).",
    f"Tương quan chung chỉ vừa phải (Spearman {d2(SH['spearman_fill_vs_iou_box'])}): phần lớn khác biệt là **giữa các lớp**; trong cùng một lớp "
    "chiều tương quan không nhất quán → đây là mô tả, không phải quy luật.",
])
doc.add_heading("2.4 Một phần “SAM 3 kém” là do box gợi ý không khớp mask", 2)
LM = EV["label_mismatch"]
bullets(doc, [
    f"**{LM['n']} / {EV['n_masks']} mask** ({LM['n'] / EV['n_masks'] * 100:.0f} %) có box chuyên gia **không khớp** box bao sát mask chuyên gia "
    f"(IoU < 0,5) — nhiều nhất ở spaced ({LM['by_class']['spaced_strand']}) và broken ({LM['by_class']['broken_strand']}). "
    "Nguyên nhân có thể là box xoay quy về box thẳng (to hơn vật chéo) hoặc box vẽ lệch chỗ — chưa tách được hai loại.",
    f"Ở nhóm này SAM 3 đạt IoU trung vị **{d2(LM['median_iou_box_mismatch'])}** (nhóm khớp: {d2(LM['median_iou_box_ok'])}); đổi sang box bao sát "
    f"mask thì lên **{d2(LM['median_iou_tight_mismatch'])}** → một phần điểm thấp đến từ **gợi ý**, không phải SAM 3.",
    "Hệ quả: khi người vẽ box cho SAM 3 (Stage 1) cần box **bao sát vật**; box xoay quy về box thẳng làm SAM 3 tô thừa.",
])
doc.add_heading("2.5 Ví dụ trên ảnh", 2)
fig(doc, "fig5_examples.png", "Hình 5 — Tốt nhất / trung vị / tệ nhất (gợi ý box chuyên gia) ở 2 lớp gọn (welded, broken) và 2 lớp mảnh "
    "(long scratch, spaced). Viền xanh lá = mask chuyên gia, tô xanh dương = SAM 3, nét đứt cam = box gợi ý.", width=17)
bullets(doc, [
    *[f"{NAME[c]} tệ nhất: box gợi ý khớp box bao sát mask chỉ {d2(EV['per_mask'][EV['fig5_examples'][c]['tệ nhất']]['box_vs_maskbox_iou'])} "
      f"(lệch chỗ / phủ một phần); gợi ý bằng box bao sát → IoU {d2(EV['per_mask'][EV['fig5_examples'][c]['tệ nhất']]['iou_tight_box'])}"
      for c in ("welded_strand", "broken_strand", "long_scratch")],
    "→ welded / broken: lỗi ở **gợi ý**, SAM 3 làm tốt khi box đúng. Long scratch: kể cả box bao sát vẫn hỏng (vết đứt đoạn nhiều mảnh) — giới hạn thật.",
    "Spaced tệ nhất: box đúng nhưng lỗi là **một đường mảnh**, SAM 3 tô cả mảng sợi trong box — giới hạn thật của SAM 3 với vật mảnh.",
])

doc.add_heading("3. Kết luận", 1)
bullets(doc, [
    f"**Chạy đủ mask không đổi kết quả.** Số lỗi vật lý độc lập giữ nguyên ({' · '.join(str(A['selection'][c]['n_units']) for c in sorted(P))}) "
    "— phần thêm chỉ là nhiều khung của cùng lỗi, nên khoảng tin cậy không hẹp lại.",
    "**SAM 3 làm tốt lỗi gọn, kém lỗi dài / mảnh** — kể cả khi gợi ý lấy từ nhãn chuyên gia. Chính xác hơn (mục 2.3): kém khi lỗi "
    "**chiếm ít diện tích trong box**; và ~1 / 3 mask có box gợi ý không khớp mask, kéo điểm xuống (mục 2.4).",
    f"**Sửa một chi tiết so với EXP-003:** SAM 3 hơn mốc “lấp đầy box” rõ ở **{len(sam_ok)} / 7 lớp** "
    f"({', '.join(NAME[c] for c in P if c not in sam_ok)} có KTC chứa 0); 1 điểm kém box rõ ở **{len(pt_bad)} / 7 lớp**.",
    "**Giới hạn:** vẫn là TRAIN và gợi ý oracle — mức trần của SAM 3, không phải chất lượng nháp thật (nháp thật: EXP-003 tầng b, EXP-005).",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
