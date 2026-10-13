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

doc.add_heading("2. Kết luận", 1)
bullets(doc, [
    f"**Chạy đủ mask không đổi kết quả.** Số lỗi vật lý độc lập giữ nguyên ({' · '.join(str(A['selection'][c]['n_units']) for c in sorted(P))}) "
    "— phần thêm chỉ là nhiều khung của cùng lỗi, nên khoảng tin cậy không hẹp lại.",
    "**SAM 3 làm tốt lỗi gọn, kém lỗi dài / mảnh** — kể cả khi gợi ý lấy từ nhãn chuyên gia.",
    f"**Sửa một chi tiết so với EXP-003:** SAM 3 hơn mốc “lấp đầy box” rõ ở **{len(sam_ok)} / 7 lớp** "
    f"({', '.join(NAME[c] for c in P if c not in sam_ok)} có KTC chứa 0); 1 điểm kém box rõ ở **{len(pt_bad)} / 7 lớp**.",
    "**Giới hạn:** vẫn là TRAIN và gợi ý oracle — mức trần của SAM 3, không phải chất lượng nháp thật (nháp thật: EXP-003 tầng b, EXP-005).",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
