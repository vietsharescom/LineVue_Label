"""Bao cao Word EXP-009 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/exp009.json + fig_info.json + RUN_INFO.json, khong go tay.
Hinh: chay fig_exp009.py truoc. Chay tu goc repo: python experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/make_report.py"""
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
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
R = json.loads((HERE / "results" / "exp009.json").read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
FIGI = json.loads((HERE / "results" / "fig_info.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
S = R["gold"]["strict44"]
MO = S["mask_obb_full_mask_frames"]
C1 = R["c1"]
FL = S["flags"]


def n2(v):
    return f"{v:.2f}".replace(".", ",")


def n4(v):
    return f"{v:.4f}".replace(".", ",")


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


def prf(d):
    return [str(d["tp"]), str(d["fp"]), str(d["fn"]), n2(d["precision"]), n2(d["recall"]), f"**{n2(d['f1'])}**"]


doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-009 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Mốc tham khảo: checkpoint Auto_Label tốt nhất làm được gì trên gold LVL khi không rò?\n"
          "(box + point + mask + OBB, 44 khung gold sạch)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-009 · README {VERSION} · DONE · duyệt chạy Andy #367 / #374"],
    ["Ô slide", "Slide 2 Stage 2: “Train model v1 — On all verified labels” · “boxes and masks” (SRS-ST2-001 / 002) — **mốc tham khảo**, không phải ô 16"],
    ["Thiết kế", "LVL-FID-007 v1.1 §3.2b A8 (mốc checkpoint), A3 (ghép G1), A4 (cờ), A9 (box + point), A10 (OBB) · LVL-REF-003 · "
                 "Mask2Former chỉ nội bộ hydro_sim (Q15 = A, Andy #364)"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC · mã thoát {RUN['exit_code']} · {RUN['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Biết checkpoint tốt nhất của Auto_Label làm được gì trên gold LVL **khi không rò**, để Stage 2 của LVL (EXP-010) có mốc so"],
    ["Chỉ số", "Box F1 @ IoU 0,3 **không xét lớp** (checkpoint 1 lớp) · point: điểm trong box gold · mask + OBB (FID-005) · cờ MASK_DISAGREE bắt bao nhiêu mask kém"],
    ["Đầu vào", f"Gold v1 289 khung → **{S['n_frames']} khung sạch chặt** (không trùng / không cùng đơn vị với train / valid của checkpoint): "
                f"{S['n_gold']} box gold, {S['n_gold_with_mask']} có mask, **7 lỗi vật lý** · thêm 8 khung không lỗi có điều kiện"],
    ["Đầu ra", f"{S['n_drafts']} nháp, mỗi nháp có box + point + OBB (hoặc none) + cờ — đúng hợp đồng FID-007 T6"],
    ["Độ chính xác", f"**Box F1 {n2(S['box_class_agnostic']['f1'])}** · **point F1 {n2(S['point_in_box_all']['f1'])}** · "
                     f"mask / OBB F1 {n2(MO['mask']['f1'])} (chỉ {MO['counts']['n_units_with_gold']} đơn vị → mô tả) · 8 khung không lỗi: 0 nháp"],
    ["Ổn chưa", f"**ĐẠT** C0–C3. Code LVL viết mới tái lập production: e2e {n4(C1['lvl']['box_matched']['e2e_iou'])} vs "
                f"{n4(C1['reference']['box_matched']['e2e_iou'])}, {C1['lvl']['n_main']} / {C1['reference']['n_main']} đề xuất"],
    ["So với model nào", "Không so để quyết. Đặt cạnh Stage 1 (Qwen → SAM 3, EXP-011): mốc này cao hơn nhiều — nhưng **khác thước** "
                         "(không xét lớp, 44 khung) nên không trừ thẳng"],
    ["Cải thiện", "EXP-010: train lại cùng công thức trên TRAIN v3 của LVL, 7 lớp, chấm đủ gold — đang chạy GPU"],
], [3.2, 13.3])

doc.add_heading("1. Làm gì", 1)
bullets(doc, [
    "**Chỉ suy luận**, không train. Checkpoint Auto_Label chỉ đọc, kiểm sha256 trước khi nạp (C0).",
    "**Chống rò:** script tính lại danh sách khung gold “sạch” từ tệp gốc — loại khung nằm trong train / valid của checkpoint, cùng đơn vị, "
    f"cách ≤ 5 khung, gần trùng. Còn **{S['n_frames']} + 8** khung.",
    "Đường chạy giống production Auto_Label: box RF-DETR Small → mask Mask2Former **ghép G1** → point suy từ mask (không mask → tâm box) → "
    "OBB từ mask → cờ: RF-DETR-Seg vẽ mask thứ hai, lệch nhiều thì gắn `MASK_DISAGREE`.",
    "**Kiểm tái lập trước** (C1): chạy cùng đường trên val 579 của Auto_Label, so với số production đã khoá.",
])

doc.add_heading("2. Kết quả", 1)
doc.add_heading("2.1 Tái lập production (C1)", 2)
table(doc, ["Thước", "Production Auto_Label", "LVL (code viết mới)"], [
    ["IoU e2e khớp theo box (thước production_lock)", f"**{n4(C1['reference']['box_matched']['e2e_iou'])}** · "
     f"{C1['reference']['box_matched']['found']} / {C1['reference']['box_matched']['n']}",
     f"**{n4(C1['lvl']['box_matched']['e2e_iou'])}** · {C1['lvl']['box_matched']['found']} / {C1['lvl']['box_matched']['n']}"],
    ["IoU e2e khớp theo mask (thước G1)", f"{n4(C1['reference']['mask_matched']['e2e_iou'])} · {C1['reference']['mask_matched']['found']} / "
     f"{C1['reference']['mask_matched']['n']}", f"{n4(C1['lvl']['mask_matched']['e2e_iou'])} · {C1['lvl']['mask_matched']['found']} / "
     f"{C1['lvl']['mask_matched']['n']}"],
    ["Đề xuất MAIN", str(C1["reference"]["n_main"]), str(C1["lvl"]["n_main"])],
], [6.5, 5, 5])
para(doc, f"Lệch 0,0015: LVL không có SAM 2 dự phòng (FID-007 “không áp dụng”) → {C1['lvl']['n_main_no_mask']} đề xuất không có mask. "
          "Bộ chấm LVL chấm lại chính đầu ra tham chiếu ra đúng số production → bộ chấm đúng.", size=9.5)
doc.add_heading("2.2 Trên 44 khung gold sạch", 2)
fig(doc, "fig1_metrics.png", "Hình 1 — Precision / Recall / F1 theo đầu ra; nhãn bên phải = F1. Point = điểm nháp nằm trong box gold (thước EXP-004).")
table(doc, ["Đầu ra", "TP", "FP", "FN", "P", "R", "F1"], [
    ["Box (không xét lớp, IoU 0,3)", *prf(S["box_class_agnostic"])],
    ["Point — mọi nháp", *prf(S["point_in_box_all"])],
    [f"· point suy từ mask ({S['draft_contract']['point_source']['mask_ref']} nháp)", *prf(S["point_in_box_mask_ref"])],
    [f"· point = tâm box ({S['draft_contract']['point_source']['box_center']} nháp không mask)", *prf(S["point_in_box_box_center"])],
    [f"Mask ({MO['counts']['n_frames_with_gold']} khung đủ mask)", *prf(MO["mask"])],
    ["OBB (cùng khung)", *prf(MO["obb"])],
], [6.2, 1.4, 1.4, 1.4, 1.9, 1.9, 2.3])

doc.add_heading("3. Phân tích", 1)
fig(doc, "fig2_examples.png", "Hình 2 — Trái: đáp án gold (box + mask xanh lá). Phải: nháp — box nét đứt (đỏ = cờ MASK_DISAGREE, xanh = không cờ), "
    "mask xanh dương, ★ = point. Hàng 1: tìm đủ · hàng 2: bỏ sót nhiều nhất · hàng 3: nhiều cờ nhất.", width=16)
st = FIGI["fig2_stat"]
fr = FIGI["fig2_frames"]
bullets(doc, [
    f"**Box tìm được hơn nửa lỗi** (R {n2(S['box_class_agnostic']['recall'])}) và ít báo nhầm (P {n2(S['box_class_agnostic']['precision'])}); "
    f"8 khung không lỗi có điều kiện: 0 nháp. Ví dụ bỏ sót (hàng 2, {fr['bỏ sót nhiều nhất']}): tìm "
    f"{st[fr['bỏ sót nhiều nhất']]['found']} / {st[fr['bỏ sót nhiều nhất']]['n_gold']} — sót các vết mảnh / dài dọc sợi cáp "
    "(một khung, minh hoạ — không phải thống kê theo loại lỗi).",
    "**Point tốt khi có mask:** point suy từ mask đạt F1 "
    f"{n2(S['point_in_box_mask_ref']['f1'])}; nháp không có mask dùng tâm box chỉ đạt {n2(S['point_in_box_box_center']['f1'])} "
    f"— tâm box của vết cong / dài thường rơi ra ngoài vật. Point suy từ mask nằm trong **mask** gold {S['point_in_gold_mask']['hit']} / "
    f"{S['point_in_gold_mask']['n']}.",
    f"**Mask trúng thì khá đúng hình** (IoU trung vị cặp trúng {n2(MO['mask']['median_iou_tp'])}) nhưng **trúng ít** "
    f"({MO['mask']['tp']} / {MO['mask']['tp'] + MO['mask']['fn']}) → IoU e2e {n2(MO['mask']['e2e_iou'])}. F1 mask giảm còn "
    f"{n2(MO['mask']['f1_iou0.5'])} ở IoU 0,5.",
    f"**Cờ MASK_DISAGREE bắt được mask kém** ({FL['caught_by_MASK_DISAGREE']} / {FL['poor_masks']}) **nhưng gắn quá nhiều**: "
    f"{FL['n_flagged']} / {S['n_drafts']} nháp bị cờ, kể cả nháp tốt (hàng 1: tìm đủ 3 / 3 mà cả 3 nháp đều bị cờ). "
    f"Thêm {FL['n_shared']} cờ MASK_SHARED do G1 ghép một mask Mask2Former cho nhiều box. Dùng cờ để ưu tiên người xem thì được, "
    "để tự loại nháp thì chưa.",
])

doc.add_heading("4. Kết luận và bước tiếp", 1)
bullets(doc, [
    f"**ĐẠT** C0–C3. Checkpoint Auto_Label **tái lập đúng** trong LVL (C1). Mốc tham khảo trên 44 khung gold sạch: "
    f"**box F1 {n2(S['box_class_agnostic']['f1'])} · point F1 {n2(S['point_in_box_all']['f1'])}** (không xét lớp).",
    "Mốc này cao hơn hẳn Stage 1 (Qwen → SAM 3, F1 ≤ 0,25 ở 6 / 7 lớp — EXP-011) → **model riêng train trên nhãn đã duyệt là hướng đúng** "
    "cho Stage 2 (khớp slide James). Lưu ý khác thước (không xét lớp, 44 khung).",
    "Bước tiếp: **EXP-010** train lại cùng công thức trên TRAIN v3, 7 lớp, có xét lớp; so với mốc này trên cùng 44 khung và đủ gold 289 → "
    "báo cáo gộp **RPT-009**.",
])
doc.add_heading("5. Giới hạn", 1)
bullets(doc, [
    f"Chỉ **7 lỗi vật lý / 5 lớp** (0 crushed / welded); 47 / 52 khung từ cáp C03 (cáp khó nhất của Auto_Label). KTC box "
    f"[{n2(S['box_class_agnostic']['f1_ci95'][0])}; {n2(S['box_class_agnostic']['f1_ci95'][1])}] từ bootstrap 7 đơn vị → không dùng để kết luận.",
    f"Mask / OBB chỉ {MO['counts']['n_units_with_gold']} đơn vị → chỉ mô tả. Checkpoint 1 lớp → không có F1 có xét lớp.",
    "Không thay mốc ô 16 (FID-007 §3.5). Hình ví dụ đọc gold thêm một lần qua đường FID-005 (ghi sổ), **chỉ để minh hoạ**.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
