"""Bao cao Word EXP-001 (Qwen3-VL-2B zero-shot tren G-579, so GPT-6 va model da luu) cho Andy. So doc tu results/*.json —
khong go tay; cac so do do phan giai / T3 trich README §4.3 (da ghi V0 tai do). Chay tu goc repo:
  python experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/make_report.py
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
RES, FIG = HERE / "results", HERE / "figs"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


S = J(RES / "stored_rescored.json")["models"]
Q = J(RES / "metrics_qwen3vl_2b.json")
cal = J(RES / "calibration.json")
cc = J(RES / "coord_check_qwen3vl_2b.json")
cal_max = max(abs(v["diff"]) for v in cal.values() if isinstance(v, dict))
q, g6 = Q["G579"]["aggregate"], S["GPT-6 Astra"]["aggregate"]
perf = Q["perf"]


def pct(x):
    return f"{100 * (x or 0):.1f}"


def ci(x):
    return f"{pct(x[0])}–{pct(x[1])}" if x else "—"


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
        r.bold, r.font.size, r.font.color.rgb = True, Pt(9), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(9)
            if k % 2:
                shade(cells[i], "EEF3F8")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(FIG / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def bullets(doc, items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        for k, part in enumerate(re.split(r"\*\*", it)):
            if part:
                p.add_run(part).bold = bool(k % 2)


doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-001 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = ("Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; "
                                 "không suy cho dữ liệu khách")
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

# ----------------------------------------------------------------------------- bia
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Qwen3-VL-2B zero-shot chạy tại chỗ so với GPT-6\nvà các model đã đo ở dự án trước — tập G-579 (Hydro)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-001 · README {VERSION} · DONE"],
    ["Ô slide", "Slide 1 ô 3 / ô 5 · Slide 3 Phase 1: đánh giá VLM mở họ Qwen tại chỗ, so độ chính xác box với model đóng"],
    ["Thiết kế", "LVL-FID-001 v2.0 (đo VLM) · nền: LVL-RPT-002 (khảo sát Qwen)"],
    ["Ngày chạy", "11/10/2026 (lượt chính thức 13:00, 5.488 lượt) · chấm lại bằng code v2.0: 12/10/2026"],
    ["Máy", f"RTX 2060 6 GB · torch {perf['torch']} · transformers {perf['transformers']}"],
    ["Model chạy mới", f"Qwen3-VL-2B-Instruct fp16 (rev {perf['revision'][:10]}…), Apache-2.0, ảnh ≤ 1344×756"],
    ["Model so sánh", "Dự đoán ĐÃ LƯU của dự án trước: GPT-6 Astra, GPT-4o, Qwen2.5-VL-3B, InternVL3-2B, RF-DETR, YOLO11n (không chạy lại)"],
    ["Dữ liệu chấm", f"G-579: {q['n_frames']} khung val cũ · {q['n_gt']} box · {q['n_units']} lỗi vật lý"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], widths=[3.6, 12.9])

# ----------------------------------------------------------------------------- 1
doc.add_heading("1. Tóm tắt điều hành", 1)
bullets(doc, [
    f"**Phép đo hợp lệ (C0 ĐẠT):** bộ chấm LVL tái lập số của dự án trước, lệch tối đa {cal_max:.3f} điểm F1 (ngưỡng 0,2); "
    f"Qwen3-VL-2B chạy đủ {perf['calls']:,} / {perf['expected_calls']:,} lượt (784 khung × 7 lớp).",
    f"**Qwen3-VL-2B kém GPT-6 rõ rệt:** F1 gộp **{pct(q['f1'])}** [{ci(q['f1_ci95'])}] so với GPT-6 **{pct(g6['f1'])}** "
    f"[{ci(g6['f1_ci95'])}] — chênh {pct(g6['f1'] - q['f1'])} điểm, hai khoảng tin cậy không chồng nhau.",
    f"**Đặc điểm của Qwen 2B:** tìm được nhiều (recall {pct(q['recall'])} %) nhưng vẽ thừa rất nhiều (precision {pct(q['precision'])} %) "
    "— khoảng 4 / 5 box là thừa, thường bao cả sợi cáp.",
    f"**Chạy tại chỗ đạt (C4):** VRAM đỉnh {perf['vram_peak_mb']:,} MB, {perf['sec_median']:.2f} s / lượt, không đọc được "
    f"{pct(perf['unparsed_frac'])} %.",
    "**Phần theo lớp KHÔNG kết luận ở đây:** tập G-cân dự định dùng trộn val + test, sai luật chia dữ liệu → bỏ; "
    "phép đo theo lớp làm lại đúng luật ở **EXP-002** (gold v1).",
    "**Mốc tham chiếu:** model có train (RF-DETR / YOLO) đạt 78–80 F1; chỉ với 44 box / lớp vẫn đạt 67–77 → zero-shot còn "
    "cách xa mức dùng được làm nháp.",
])

# ----------------------------------------------------------------------------- 2
doc.add_heading("2. Mục tiêu và phạm vi", 1)
table(doc, ["#", "Câu hỏi", "Tiêu chí"], [
    ["1", "Qwen3-VL zero-shot tại chỗ tìm được từng lớp đến đâu?", "C1 — theo lớp (chuyển sang EXP-002)"],
    ["2", "Qwen3-VL-2B so với Qwen2.5-VL-3B?", "C2 — báo gộp"],
    ["3", "Qwen so với model độc quyền GPT-6 trên cùng ảnh?", "C3 — “ngang” khi |hiệu F1| ≤ 5 và KTC hiệu chứa 0"],
    ["4", "Chạy được trên RTX 2060 6 GB không?", "C4 — VRAM ≤ 5,5 GB · ≤ 10 s / lượt · không đọc được ≤ 5 %"],
    ["—", "Phép đo có hợp lệ không?", "C0 — hiệu chuẩn ≤ 0,2 điểm (EXP ĐẠT khi C0 đạt)"],
], widths=[0.8, 8.4, 7.3])
doc.add_paragraph("Phạm vi: suy luận zero-shot, không train. Hydro là dự án mô phỏng — 7 lớp lỗi coi như 7 lớp người dùng mới "
                  "khai; con số không chuyển sang LineVue.")

# ----------------------------------------------------------------------------- 3
doc.add_heading("3. Phương pháp", 1)
table(doc, ["Bước", "Việc", "Ghi chú"], [
    ["B3 Hiệu chuẩn", "Chấm lại dự đoán đã lưu của 6 model bằng đáp án cũ, so số dự án trước đã công bố", "Lệch > 0,2 → dừng, sửa bộ chấm"],
    ["Chấm lại", "Chấm lại các model đã lưu bằng đáp án đúng (box xoay → box thẳng)", "Không tốn GPU"],
    ["B4 Thang toạ độ", "20 khung DEV (train): chọn cách đọc toạ độ của Qwen", f"Chọn {cc['chosen']}, T3 đạt (README §4.3)"],
    ["B5 Chạy Qwen", "784 khung × 7 lớp, mỗi lớp một câu hỏi viết sẵn, không chỉnh trên gold", "Ảnh ≤ 1344×756 (đo: ảnh gốc 18,7 s / lượt)"],
    ["B6 Chấm", "Hungarian IoU ≥ 0,3; gộp = hợp nháp 7 lớp + NMS 0,5; KTC 95 % bootstrap theo lỗi vật lý", "So GPT trên cùng 579 khung"],
], widths=[2.8, 8.6, 5.1])
doc.add_paragraph("Hai bài toán khác nhau, không được trộn: “gộp 1 lớp” chỉ để hiệu chuẩn và so số cũ; “theo lớp” mới là thang "
                  "của LineVue (slide: once per class).")

# ----------------------------------------------------------------------------- 4
doc.add_heading("4. Kết quả", 1)
doc.add_heading("4.1 Phép đo hợp lệ (C0)", 2)
fig(doc, "fig3_calibration.png", f"Hình 1 — Bộ chấm LVL tái lập số F1 đã công bố của 6 model; lệch tối đa {cal_max:.3f} điểm.")
doc.add_heading("4.2 So sánh các model — gộp, G-579", 2)
fig(doc, "fig1_f1_models.png", "Hình 2 — F1 gộp + KTC 95 %. Xám = model có train (mốc), tím = API độc quyền, cam = Qwen3-VL đo mới, "
    "xanh = VLM mở đã lưu.")
MAIN = [("RF-DETR 7 lớp (train đủ)", "RF-DETR 7cls full", "có train"), ("YOLO11n 7 lớp (train đủ)", "YOLO11n 7cls full", "có train"),
        ("GPT-6 Astra", "GPT-6 Astra", "API, hỏi 1 lần “defect”"), ("Qwen3-VL-2B", None, "tại chỗ, hỏi 7 lần theo lớp"),
        ("Qwen2.5-VL-3B", "Qwen2.5-VL-3B", "hỏi 1 lần"), ("GPT-4o", "GPT-4o", "API, hỏi 1 lần"), ("InternVL3-2B", "InternVL3-2B", "hỏi 1 lần")]
rows = []
for name, key, how in MAIN:
    a = q if key is None else S[key]["aggregate"]
    rows.append([name, how, pct(a["f1"]), ci(a["f1_ci95"]), f"{pct(a['precision'])} / {pct(a['recall'])}", pct(a["f1_iou0.5"]),
                 f"{a['units_found'][0]} / {a['units_found'][1]}"])
table(doc, ["Model", "Cách hỏi / loại", "F1 %", "KTC 95 %", "P / R %", "F1 @0,5", "Lỗi tìm thấy"], rows,
      widths=[3.6, 3.6, 1.4, 2.0, 2.4, 1.6, 1.9])
doc.add_heading("4.3 Vì sao Qwen thấp: vẽ thừa", 2)
fig(doc, "fig2_precision_recall.png", "Hình 3 — Precision / recall. Qwen3-VL-2B tìm được nhiều lỗi nhưng phần lớn box là thừa.", width=12)
doc.add_paragraph(f"Qwen3-VL-2B vẽ {q['n_pred']:,} box cho {q['n_gt']} lỗi thật; {q['tp']} box đúng. Ở bước kiểm thang toạ độ, "
                  "IoU trung vị chỉ 0,04: model thường vẽ box bao gần cả sợi cáp (README §4.3).")
doc.add_heading("4.4 Theo lớp — chỉ mô tả", 2)
fig(doc, "fig4_per_class.png", "Hình 4 — F1 theo lớp trên G-579. Chỉ 3 / 7 lớp có ≥ 5 lỗi vật lý; phép chia cũ lệch lớp → không kết luận.")
doc.add_heading("4.5 Mốc tham chiếu: model có train với rất ít nhãn", 2)
fig(doc, "fig5_few_label_reference.png", "Hình 5 — RF-DETR / YOLO train với chỉ 44 box / lớp (3 seed) vẫn đạt 67–77 F1, vượt xa "
    "zero-shot Qwen; gần mức GPT-6.", width=13)
doc.add_paragraph("Đây không phải đối thủ cùng điều kiện (model có train học từ nhãn Hydro), mà là mốc cho biết zero-shot còn "
                  "cách bao xa — và gợi ý giá trị của Stage 2 (train model riêng của dự án) trong slide 2.")
doc.add_heading("4.6 Chạy tại chỗ (C4)", 2)
table(doc, ["Chỉ số", "Qwen3-VL-2B", "Ngưỡng"], [
    ["VRAM đỉnh", f"{perf['vram_peak_mb']:,} MB", "≤ 5,5 GB"],
    ["Giây / lượt (trung vị · p90)", f"{perf['sec_median']:.2f} · {perf['sec_p90']:.2f}", "≤ 10"],
    ["Không đọc được", f"{perf['unparsed']} / {perf['calls']:,} ({pct(perf['unparsed_frac'])} %)", "≤ 5 %"],
    ["Nạp model", f"{perf['load_sec']} s", "—"],
    ["Độ phân giải ảnh", "≤ 1344×756 (ảnh gốc 1920×1080: 18,7 s / lượt — quá chậm)", "—"],
], widths=[5, 8, 3.5])

# ----------------------------------------------------------------------------- 5
doc.add_heading("5. Giới hạn khi đọc kết quả", 1)
table(doc, ["#", "Giới hạn", "Ảnh hưởng"], [
    ["1", "Cách hỏi khác nhau: GPT / Qwen2.5 / InternVL hỏi 1 lần “defect”; Qwen3-VL hỏi 7 lần theo lớp",
     "So gộp cùng thước đo nhưng khác cách hỏi; hỏi theo lớp làm tăng box thừa"],
    ["2", "GPT / RF-DETR / YOLO được chọn ngưỡng điểm tốt nhất trên chính tập chấm; Qwen không có điểm tin cậy",
     "So sánh nghiêng về GPT (lạc quan cho GPT)"],
    ["3", "GPT chưa có kết quả theo lớp (dự đoán đã lưu không có lớp)", "Không so theo lớp với GPT; gọi lại GPT tốn phí — để sau"],
    ["4", "Model có train ≠ zero-shot", "Chỉ là mốc tham chiếu"],
    ["5", "Ít lỗi vật lý; theo lớp chỉ 3 / 7 lớp ≥ 5 lỗi; tập G-cân bị bỏ", "Theo lớp chuyển sang EXP-002"],
    ["6", "Dữ liệu Hydro mô phỏng; Qwen chạy ảnh thu nhỏ", "Không suy cho LineVue; ảnh gốc có thể cho kết quả khác"],
    ["7", "Lượt chạy chưa commit lúc chạy (git_dirty) — log gốc 2B bị ghi đè khi chấm lại (CA-010)", "Dữ liệu thô còn nguyên; số không mất"],
], widths=[0.8, 9, 6.7])

# ----------------------------------------------------------------------------- 6
doc.add_heading("6. Kết luận và bước tiếp", 1)
table(doc, ["Tiêu chí", "Kết quả"], [
    ["C0 — phép đo hợp lệ", "ĐẠT"],
    ["C1 — theo lớp", "không kết luận ở đây → EXP-002"],
    ["C2 — Qwen3-VL-2B vs Qwen2.5-VL-3B",
     f"{pct(q['f1'])} vs {pct(S['Qwen2.5-VL-3B']['aggregate']['f1'])} — chưa đủ để nói hơn (KTC chồng nhau, khác cách hỏi)"],
    ["C3 — so GPT-6", f"KÉM HƠN: {pct(q['f1'])} vs {pct(g6['f1'])} (−{pct(g6['f1'] - q['f1'])} điểm), KTC không chồng nhau"],
    ["C4 — chạy tại chỗ", "ĐẠT"],
], widths=[5.5, 11])
doc.add_paragraph("Đọc ngắn: Qwen3-VL-2B zero-shot chạy được trên RTX 2060 nhưng chưa đủ dùng làm nháp trên Hydro. Bước tiếp đã "
                  "làm: EXP-002 đo theo lớp trên gold đúng luật và thử 4B (kết quả: 4B không hơn 2B); EXP-003 đo SAM 3 biến box "
                  "thành mask / OBB.")

# ----------------------------------------------------------------------------- phu luc
doc.add_heading("Phụ lục — truy vết và tệp nguồn", 1)
table(doc, ["Mục", "Giá trị"], [
    ["Yêu cầu", "SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005"],
    ["Thiết kế / kế hoạch", f"LVL-FID-001 v2.0 · README EXP-001 {VERSION} · LVL-RPT-005 bước E1"],
    ["Tệp số liệu", "results/calibration.json · stored_rescored.json · metrics_qwen3vl_2b.json · coord_check_qwen3vl_2b.json"],
    ["Dữ liệu thô", "runs/LVL-EXP-001/pred_qwen3vl_2b.jsonl (ngoài git)"],
    ["Kiểm chéo thiết kế", "LVL-CONS-001 (Pilot) · LVL-CONS-002 (GPT) · LVL-CONS-003 (Grok)"],
    ["Hình", "figs/fig1–fig5 (fig_exp001.py)"],
], widths=[3.6, 12.9])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
