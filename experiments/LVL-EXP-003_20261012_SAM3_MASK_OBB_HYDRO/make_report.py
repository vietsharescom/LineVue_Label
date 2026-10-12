"""Bao cao Word EXP-003 (luot 1 — kiem ky thuat SAM 3) cho Andy. So doc tu results/*.json (gom fig_info.json) va EXP-002 —
khong go tay. Chay tu goc repo: python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/make_report.py
Ra: report_v<VERSION>.docx cung thu muc (AIMS_MANUAL §13 / E1)."""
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
RES, FIG = HERE / "results", HERE / "figs"
E2 = ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "results"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


s0, t4, t5, ang, man = (J(RES / f) for f in ("s0.json", "t4.json", "t5.json", "angle_check.json", "run1_manifest.json"))
info = J(RES / "fig_info.json")
m2 = {k: J(E2 / f"metrics_{k}.json") for k in ("qwen3vl_2b", "qwen3vl_4b")}
vlm, sam = t4["phases"][0], t4["phases"][1]


def shade(cell, hex_):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tc.append(sh)


def table(doc, head, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9)
            if k % 2:
                shade(cells[i], "EEF3F8")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(FIG / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True
    p.runs[0].font.size = Pt(9)


def bullets(doc, items):
    """Gach dau dong; doan **...** in dam (khong de lai dau sao trong Word)."""
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        for k, part in enumerate(re.split(r"\*\*", it)):
            if part:
                p.add_run(part).bold = bool(k % 2)


def ok(b):
    return "ĐẠT" if b else "KHÔNG ĐẠT"


doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
hdr = sec.header.paragraphs[0]
hdr.text = f"LineVue_Label · LVL-EXP-003 · Báo cáo thử nghiệm {VERSION}"
hdr.runs[0].font.size = Pt(8)
ftr = sec.footer.paragraphs[0]
ftr.text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
ftr.runs[0].font.size = Pt(8)

# ----------------------------------------------------------------------------- bia
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("SAM 3 — Box / điểm → Mask → OBB trên dữ liệu mô phỏng hydro_sim\nLượt 1: kiểm kỹ thuật (S0 · T4 · T5 · kiểm góc)")
r.font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-003 · README {VERSION} · APPROVED (Andy #236)"],
    ["Ô slide", "Slide 1 ô 4 — “SAM 3 makes masks: Box prompt → mask → OBB”"],
    ["Thiết kế", "LVL-FID-004 v1.0 (SAM 3) · LVL-FID-005 v2.0 (chấm) · phản biện LVL-CONS-020 (GPT · Grok · Pilot)"],
    ["Ngày chạy", "12/10/2026 — lượt 1 (chạy lại sau khi bổ sung S0)"],
    ["Máy", f"{s0['env']['gpu']} 6 GB · torch {s0['env']['torch']} · transformers {s0['env']['transformers']} · CUDA {s0['env']['cuda']}"],
    ["Model", f"facebook/sam3 (Sam3TrackerModel) · revision {man['model_revision'][:12]}… · fp16 · trọng số có sẵn, không tải"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], widths=[4, 12.5])

# ----------------------------------------------------------------------------- tom tat (mau 8 cau — EXP_TEMPLATE §0, Andy #275)
pt_px = info["s0"]["point_chosen_px"]
doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Tầng (a) — SAM 3 một mình", "Tầng (b) — Qwen → SAM 3"], [
    ["Mục đích", "SAM 3 tạo mask tốt đến đâu khi được đưa box / điểm ĐÚNG (mức trần của SAM 3)",
     "Chuỗi VLM + SAM 3 tự tạo nhãn tốt đến đâu, chấm trên gold v1"],
    ["Chỉ số", "IoU mask so mask chuyên gia (trung vị + KTC 95 %), IoU OBB, theo lớp",
     "F1 box-từ-mask − F1 box Qwen (SAM 3 giúp hay hại) @ IoU 0,3 / 0,5 / 0,7"],
    ["Đầu vào", "Ảnh TRAIN hydro_sim + box / box bao sát / điểm lấy từ NHÃN CHUYÊN GIA (379 mask)",
     "Box OUTPUT của Qwen 2B / 4B (EXP-002) trên 289 khung gold v1"],
    ["Đầu ra", "Mask → OBB", "Mask → OBB → box"],
    ["Độ chính xác", "CHƯA ĐO — lượt 2 chưa chạy", "CHƯA ĐO — lượt 2 chưa chạy"],
    ["Ổn chưa", "Chưa kết luận (chưa đo). Lượt 1 chỉ xác nhận SAM 3 chạy được trên máy 6 GB và cho kết quả lặp lại", "—"],
    ["So với model nào", "Chạy một mình; so với mask chuyên gia. SAM 2.1 = thí nghiệm riêng sau", "Đầu vào 2B vs 4B"],
    ["Cải thiện", f"Điểm → luật chọn mask lấy cả sợi cáp (~{min(pt_px):,}–{max(pt_px):,} px, ~26 % ảnh): lượt 2 đo, xấu → sửa FID-004",
     "Thêm ĐIỂM Qwen (EXP-004) → SAM 3 — EXP mới"],
], widths=[2.8, 6.85, 6.85])

# ----------------------------------------------------------------------------- 1 dataset
doc.add_heading("1. Dataset — hydro_sim", 1)
doc.add_paragraph("hydro_sim = dự án mô phỏng từ Hydro-Québec CableInspect-AD (công khai), chia TRAIN / VAL / TEST 70 / 15 / 15 "
                  "theo lớp. Dataset có 2 mục đích: (1) thử từng model — thí nghiệm này; (2) sau này chạy TOÀN dây chuyền "
                  "(chưa có kế hoạch). Tầng (a) KHÔNG phải toàn dây chuyền: chỉ thử SAM 3 trên một mẫu nhỏ của TRAIN.")
table(doc, ["Phần dùng", "Ảnh", "Trạng thái"], [
    ["Lượt 1 — kiểm chạy được (không phải kết quả)", "20 khung DEV (thuộc TRAIN)", "XONG — ĐẠT"],
    ["Tầng (a)", "379 mask chuyên gia trên TRAIN (≤ 60 / lớp)", "Andy cho chạy (#277) — sau EXP-004"],
    ["Tầng (b)", "289 khung gold v1 (VAL)", "Andy cho chạy (#277) — sau EXP-004"],
    ["TEST (657 khung)", "không mở", "chỉ dùng khi chạy toàn dây chuyền chính thức"],
], widths=[4.2, 7.3, 5])

# ----------------------------------------------------------------------------- 2 phat hien lien quan muc dich
doc.add_heading("2. Phát hiện ảnh hưởng độ chính xác", 1)
fig(doc, "fig2_s0_point.png", "Hình 1 — Đầu vào ĐIỂM: 1 điểm → 3 mask; luật “điểm số cao nhất” chọn mask cả sợi cáp (giữa), "
    "không phải vùng lỗi (trái). Lượt 2 đo ảnh hưởng lên độ chính xác.")

# ----------------------------------------------------------------------------- 3 tiep theo
doc.add_heading("3. Bước tiếp", 1)
bullets(doc, [
    "**Lượt 2** (tầng a + b, ~1 giờ GPU) — Andy đã cho chạy (#277), tự chạy sau EXP-004.",
    "**Điểm Qwen → SAM 3**: EXP mới sau khi EXP-004 xong, so box→mask với điểm→mask.",
    "Sau lượt 2: số theo lớp → Andy quyết “good enough?” (E6). Kết quả chỉ cho dữ liệu mô phỏng, không suy cho LineVue.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
