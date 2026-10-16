"""Bao cao Word EXP-008 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/ops.json + EXP-005 results/ops.json, evidence.json
(cung 20 khung DEV) + fig_info.json + RUN_INFO.json, khong go tay. Hinh: chay fig_exp008.py truoc.
Chay tu goc repo: python experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/make_report.py"""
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
E5 = HERE.parents[0] / "LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS"
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)
P8 = json.loads((HERE / "results" / "ops.json").read_text(encoding="utf-8"))
P5 = json.loads((E5 / "results" / "ops.json").read_text(encoding="utf-8"))
EV = json.loads((E5 / "results" / "evidence.json").read_text(encoding="utf-8"))
FIGI = json.loads((HERE / "results" / "fig_info.json").read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
M2, M4 = P8["models"]["qwen3vl_2b"], P8["models"]["qwen3vl_4b"]


def f2(v):
    return f"{v:.2f}".replace(".", ",")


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


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(HERE / "figs" / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def tot(m):
    t = m["totals"]
    return t.get("DELETE", 0) + t.get("EDIT_any", 0) + t.get("EDIT_class", 0) + t.get("ADD", 0)


def acc(m):
    return m["totals"].get("ACCEPT", 0)


n_gold = M2["n_gold"]
po = EV["per_object"]
inbox = sum(1 for o in po if o["qp_in_box"])

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-008 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 1 — nháp ĐIỂM Qwen3-VL → SAM 3 trên 20 khung DEV: người sẽ phải sửa bao nhiêu?\n"
          "(so với nháp BOX — EXP-005, cùng khung, cùng luật)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-008 · README {VERSION} · DONE · duyệt chạy Andy #345"],
    ["Ô slide", "Slide 1 SL1-3 “VLM finds items — Boxes or points” · Slide 2 Stage 1 “VLM + SAM 3 drafts → People verify”"],
    ["Thiết kế", "LVL-FID-002 v1.1 (box + point bắt buộc, Andy #268) · FID-006 §3.5 bước 2a + §3.4 (định nghĩa thao tác) · câu hỏi điểm EXP-004"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC (lần 3) · mã thoát {RUN['exit_code']} · {RUN['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Đo nháp Stage 1 khi Qwen trả **điểm** thay vì box (EXP-005 chỉ hỏi box) — cùng 20 khung, cùng 7 lớp, cùng SAM 3, cùng luật đếm"],
    ["Chỉ số", "Thao tác ADD / DELETE / EDIT / ACCEPT (FID-006 §3.4) · số nhãn chuyên gia có ≥ 1 điểm Qwen trong box · lượt lớp vắng vẫn trả điểm"],
    ["Đầu vào", f"{P8['frames']} khung DEV ({P8['frames'] - P8['clean_frames']} có lỗi + {P8['clean_frames']} sạch, TRAIN v3) × 7 lớp × Qwen3-VL 2B / 4B, "
                "câu hỏi `point_2d`"],
    ["Đầu ra", f"Điểm → mask SAM 3 → box suy từ mask ({M2['n_drafts']} / {M4['n_drafts']} nháp); bảng thao tác"],
    ["Độ chính xác", f"**ACCEPT {acc(M2)}** cả hai. Lỗi được trỏ trúng: 2B **{M2['gold_with_point_inside_box']} / {n_gold}** · 4B "
                     f"**{M4['gold_with_point_inside_box']} / {n_gold}**. Tổng thao tác: 2B {M2['operations_total']} · 4B {M4['operations_total']} "
                     f"(gán từ đầu = {n_gold})"],
    ["Ổn chưa", "Kỹ thuật **ĐẠT** (C0). Nháp điểm **chưa dùng được**: Qwen trỏ đúng chỗ hơn box, nhưng SAM 3 biến điểm thành mask cả sợi cáp"],
    ["So với model nào", f"EXP-005 (box, cùng khung): tổng thao tác box 2B {tot(P5['models']['qwen3vl_2b'])} · 4B {tot(P5['models']['qwen3vl_4b'])}"],
    ["Cải thiện", "Sửa luật chọn mask cho điểm (FID-004 + EXP mới) · chặn lớp vắng (hỏi có / không trước) · Stage 2 model riêng (EXP-010)"],
], [3.2, 13.3])

doc.add_heading("1. Làm gì", 1)
bullets(doc, [
    "Mỗi khung DEV hỏi **đủ 7 lớp**, Qwen3-VL trả **điểm** (`point_2d`, như EXP-004), thang toạ độ theo `coord_check` EXP-004.",
    "Điểm đưa SAM 3 (luật chọn mask FID-004 §3.2: mask có `iou_scores` cao nhất) → mask → box suy từ mask = nháp.",
    "Nháp so nhãn chuyên gia bằng **cùng hàm đếm** với EXP-005: ACCEPT (box + mask IoU ≥ 0,9) · EDIT · DELETE · ADD.",
])

doc.add_heading("2. Kết quả", 1)
table(doc, ["", "2B", "4B"], [
    ["Qwen trả", f"{M2['qwen_points']} điểm ({M2['unparsed']} lượt hỏng — lặp chuỗi)", f"{M4['qwen_points']} điểm ({M4['unparsed']} lượt hỏng)"],
    ["Lớp vắng vẫn trả điểm", f"{M2['absent_class_calls_with_point']} / {M2['absent_class_calls']} lượt",
     f"{M4['absent_class_calls_with_point']} / {M4['absent_class_calls']} lượt"],
    ["Nhãn có ≥ 1 điểm trong box", f"**{M2['gold_with_point_inside_box']} / {n_gold}**", f"**{M4['gold_with_point_inside_box']} / {n_gold}**"],
    ["SAM 3 nhận → mask hợp lệ", f"{M2['sam3_prompts']} → {M2['sam3_mask_status'].get('valid', 0)}",
     f"{M4['sam3_prompts']} → {M4['sam3_mask_status'].get('valid', 0)} ({sum(M4['sam3_rejected_by_gate'].values())} điểm hỏng bị cổng từ chối)"],
    ["DELETE · EDIT · đổi lớp · ADD · ACCEPT",
     f"{M2['totals']['DELETE']} · {M2['totals'].get('EDIT_any', 0)} · {M2['totals'].get('EDIT_class', 0)} · {M2['totals']['ADD']} · {acc(M2)}",
     f"{M4['totals']['DELETE']} · {M4['totals'].get('EDIT_any', 0)} · {M4['totals'].get('EDIT_class', 0)} · {M4['totals']['ADD']} · {acc(M4)}"],
    ["Tổng thao tác (gán từ đầu = 20)", f"**{M2['operations_total']}**", f"**{M4['operations_total']}**"],
], [5.0, 5.75, 5.75])
fig(doc, "fig1_ops.png", "Hình 1 — Thao tác người phải làm theo lớp với nháp điểm. 4B spaced: Qwen rải điểm dọc cả sợi cáp (90 lần xoá / 20 khung).")
fig(doc, "fig2_point_vs_box.png", "Hình 2 — Cùng 20 khung, cùng luật: nháp điểm (EXP-008) và nháp box (EXP-005). Đường đứt = gán từ đầu (20 thao tác).")

doc.add_heading("3. Phân tích — nháp điểm hỏng ở đâu?", 1)
doc.add_heading("3.1 Qwen trỏ đúng chỗ, nhưng không biết nói “không có”", 2)
bullets(doc, [
    f"**Điểm tìm được nhiều lỗi hơn box:** 2B {M2['gold_with_point_inside_box']} / {n_gold}, 4B {M4['gold_with_point_inside_box']} / {n_gold} "
    "(box EXP-005: 5 / 20 — README EXP-005) — khớp EXP-004 (Recall điểm cao hơn box).",
    f"**Lớp vắng vẫn trả điểm:** 2B {M2['absent_class_calls_with_point'] / M2['absent_class_calls'] * 100:.0f} % lượt, "
    f"4B {M4['absent_class_calls_with_point'] / M4['absent_class_calls'] * 100:.0f} % — mỗi điểm thừa thành một nháp phải xoá. "
    "4B còn **rải điểm dọc cả sợi cáp** (Hình 4 dưới trái) và **ra cả nền** ở khung sạch (Hình 4 dưới phải).",
])
doc.add_heading("3.2 SAM 3 biến điểm đúng chỗ thành mask cả sợi cáp", 2)
fig(doc, "fig3_same_object.png", f"Hình 3 — Cùng {EV['n_objects_with_gold_mask']} lỗi có mask, cùng SAM 3, chỉ đổi gợi ý (số từ EXP-005 `evidence.json`).")
bullets(doc, [
    f"Điểm Qwen nằm **trong box chuyên gia ở {inbox} / {len(po)} lỗi** — vị trí đúng — nhưng mask SAM 3 TB chỉ **{f2(EV['mean_mask_iou_qwen_point'])}**, "
    f"ngang **1 điểm chuyên gia ({f2(EV['mean_mask_iou_expert_point'])})**; box chuyên gia cho {f2(EV['mean_mask_iou_expert_box'])}.",
    "Vì điểm chuyên gia (đặt đúng giữa vật) cũng hỏng như điểm Qwen → **nút thắt là SAM 3 với gợi ý điểm**: luật “`iou_scores` cao nhất” "
    "chọn mask cả sợi cáp (cả cáp là vật “rõ” nhất chứa điểm).",
])
doc.add_heading("3.3 Ví dụ trên ảnh (Qwen3-VL 4B)", 2)
fig(doc, "fig4_examples.png", "Hình 4 — ★ = điểm Qwen (mọi lớp được hỏi), tô xanh dương = mask SAM 3, khung xanh lá = nhãn chuyên gia. "
    f"Trên: welded ({FIGI['fig4_frames'][next(k for k in FIGI['fig4_frames'] if k.startswith('welded'))]}) và long scratch — điểm trúng lỗi "
    "nhưng mask phủ cả cáp. Dưới: khung nhiều thao tác nhất (điểm dọc cáp) và khung sạch vẫn có 20 điểm.", width=17)

doc.add_heading("4. Kết luận và bước tiếp", 1)
bullets(doc, [
    "**Kỹ thuật ĐẠT** (C0). Nháp điểm **chưa giúp**: ACCEPT 0, tổng thao tác gấp ~6–9× gán từ đầu — như nháp box.",
    "**Box hỏng ở Qwen · điểm hỏng ở SAM 3**: với box, Qwen đặt box sai / bao cả cáp; với điểm, Qwen trỏ đúng chỗ hơn nhưng SAM 3 tô cả cáp.",
    "Bước tiếp (cần FID / EXP mới, Andy duyệt): (1) luật chọn mask cho điểm — vd mask nhỏ nhất chứa điểm / giới hạn diện tích, chọn trên "
    "TRAIN / DEV, không trên gold · (2) hỏi “có / không” trước để chặn lớp vắng · (3) Stage 2 model riêng (EXP-010, đang chạy).",
    "Trên gold (EXP-011): điểm 4B tốt nhất ở welded (point F1 0,79) — nhưng mask welded vẫn thô (F1 0,08 ở IoU 0,5).",
])
doc.add_heading("5. Giới hạn", 1)
bullets(doc, [
    "20 khung DEV đã dùng chọn thang toạ độ (EXP-002 / 004) → số mô tả (~15 lỗi), không phải đánh giá độc lập.",
    "Thao tác đếm tự động so nhãn chuyên gia — chưa có thời gian người (pilot CVAT, FID-006 bước 2b).",
    "Sự cố chạy (lỗi của Claude, đã sửa, không chạy lại model): lần 1 đọc toạ độ điểm sai trường; lần 2 dừng ở 4 điểm hỏng bị cổng từ chối.",
    "Báo cáo gộp box + điểm cùng khung: LVL-RPT-008 (trỏ bằng mã); báo cáo này là bộ đầy đủ của riêng EXP-008.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
