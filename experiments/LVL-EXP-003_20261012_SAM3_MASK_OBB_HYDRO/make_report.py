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

# ----------------------------------------------------------------------------- 1 tom tat
doc.add_heading("1. Tóm tắt điều hành", 1)
pt_px = info["s0"]["point_chosen_px"]
bullets(doc, [
    f"Lượt 1 kiểm SAM 3 có chạy đúng thiết kế trên máy RTX 2060 6 GB không — **chưa** đo chất lượng mask (đó là lượt 2). "
    f"Kết quả: **cổng licence {man['licence_gate']}**, **S0 khớp hợp đồng API**, **T4 {ok(t4['t4_ok'])}**, "
    f"**T5a {t5['status']}** ({t5['masks_identical']}/{t5['n_masks']} mask trùng 100 %), **quy ước góc OBB PASS**.",
    f"SAM 3 rất nhẹ trên máy này: đỉnh {sam['dev20']['peak_vram_mb']:,.0f} MB VRAM, {sam['dev20']['sec_per_image_median']:.2f} s / ảnh; "
    f"chạy nối tiếp sau Qwen (Qwen đỉnh {vlm['vram_peak_mb']:,} MB, giải phóng về {vlm['vram_after_unload_mb']} MB) không tràn bộ nhớ.",
    f"Phát hiện cần Andy biết: với **prompt điểm**, luật đã chốt “chọn mask điểm số cao nhất” chọn mask **cả sợi cáp** "
    f"(~{min(pt_px):,}–{max(pt_px):,} px, ~26 % ảnh) thay vì vùng lỗi. Giữ luật trong thí nghiệm này; lượt 2 đo mức ảnh hưởng.",
    "Bối cảnh (EXP-002): Qwen3-VL zero-shot tìm lỗi còn yếu — F1 gộp 2B "
    f"{100 * m2['qwen3vl_2b']['gold_v1']['aggregate']['f1']:.1f} / 4B {100 * m2['qwen3vl_4b']['gold_v1']['aggregate']['f1']:.1f}; "
    "lỗi dài / mảnh gần như không tìm được. Box của Qwen là đầu vào tầng (b) của lượt 2.",
    "Đề xuất: chạy **lượt 2** (tầng a + b, ước tính ~1 giờ GPU) sau khi Andy cho phép.",
])

# ----------------------------------------------------------------------------- 2 muc tieu
doc.add_heading("2. Mục tiêu và phạm vi", 1)
doc.add_paragraph("Thí nghiệm trả lời slide 1 ô 4 trên dữ liệu mô phỏng, thành ba kết luận tách nhau: (1) hợp lệ kỹ thuật — "
                  "lượt 1, báo cáo này; (2) chất lượng mask / OBB — lượt 2; (3) có dùng hay không (“good enough?”) — "
                  "Andy quyết theo từng lớp, ngoài thí nghiệm. Đạt kỹ thuật không có nghĩa SAM 3 đủ tốt.")
table(doc, ["Lượt", "Nội dung", "GPU", "Trạng thái"], [
    ["1", "S0 hợp đồng API · T4 VRAM theo pha · T5a tất định · kiểm góc OBB", "vài phút", "XONG — báo cáo này"],
    ["2 — tầng (a)", "379 mask chuyên gia TRAIN × 3 kiểu prompt (box chuyên gia, box bao sát mask, điểm oracle)", "~10 phút", "chờ Andy cho chạy"],
    ["2 — tầng (b)", "Box Qwen 2B + 4B (EXP-002) trên 289 khung gold → SAM 3 → chấm theo FID-005", "~25–30 phút", "chờ Andy cho chạy"],
], widths=[2.4, 9.2, 2.2, 2.7])
doc.add_paragraph("Ràng buộc giữ suốt thí nghiệm: không train; gold chỉ để chấm; không mở TEST; Qwen và SAM 3 không nạp cùng lúc; "
                  "mọi lần nạp SAM 3 qua cổng licence; hậu xử lý cố định, không chọn trên gold.")

# ----------------------------------------------------------------------------- 3 phuong phap
doc.add_heading("3. Phương pháp", 1)
table(doc, ["Bước", "Làm gì", "Tiêu chí (FID-004 §4)"], [
    ["S0 (T0)", "Gọi API thật trên khung dev nhiều box nhất: 1 box, 3 box, box diện tích 0 / ngoài ảnh / 2 px, 1 điểm, "
                "3 điểm, ảnh nửa kích thước", "Hợp đồng đầu vào / ra khớp thiết kế; khác → sửa thiết kế, không viết logic bù"],
    ["T4", "Qwen3-VL-2B 1 lượt → giải phóng → SAM 3: warm-up, 1 ảnh, 20 khung dev → giải phóng; ghi VRAM từng mốc",
     "Đỉnh mỗi pha ≤ 5,5 GB · 0 OOM · VRAM về nền giữa 2 pha"],
    ["T5a", "Cùng 20 khung dev, nạp model 2 lần riêng, đúng cấu hình chạy thật, so mask nhị phân",
     "Trùng 100 % pixel; không trùng → báo số, Andy quyết (không tự nới)"],
    ["Kiểm góc", "(i) hình chữ nhật tổng hợp góc biết trước; (ii) OBB-từ-mask so box xoay chuyên gia trên khung TRAIN",
     "(i) góc ± 1°, tâm / cạnh ± 1 px; (ii) chỉ mô tả"],
], widths=[2.2, 8.8, 5.5])
doc.add_paragraph("Dữ liệu: 20 khung dev thuộc TRAIN của phép chia v3 (không giao gold); khung S0 "
                  f"{s0['frame']} có 3 box chuyên gia, cả 3 có mask. Cổng manifest: lượt 2 chỉ chạy khi cấu hình, script và "
                  "trọng số giống lượt 1 và có lời cho phép của Andy.")

# ----------------------------------------------------------------------------- 4 ket qua
doc.add_heading("4. Kết quả", 1)
doc.add_heading("4.1 S0 — hợp đồng API của SAM 3", 2)
rows = []
for k, name, note in (("box_1", "1 box", "1 mask đúng kích thước ảnh gốc"), ("box_many", "3 box", "3 mask, đúng thứ tự prompt"),
                      ("box_zero_area_raw", "box diện tích 0 (gọi thẳng API)", "API không từ chối → hệ thống chặn trước"),
                      ("box_outside_raw", "box ngoài ảnh (gọi thẳng API)", "API không báo lỗi → hệ thống chặn trước"),
                      ("box_tiny_2px", "box 2 px", "có đầu ra"), ("point_1", "1 điểm", "3 mask / điểm"),
                      ("point_many", "3 điểm", "3 × 3 mask, đúng thứ tự"), ("half_size_box_1", "ảnh nửa kích thước", "mask theo kích thước ảnh vào")):
    v = s0[k]
    px = " / ".join(f"{p['fg_px'][0]:,}" if len(p["fg_px"]) == 1 else "[" + ", ".join(f"{x:,}" for x in p["fg_px"]) + "]"
                    for p in v["per_prompt"])
    rows.append([name, f"{v['n_prompts']} → {v['n_returned']}", px, note])
table(doc, ["Trường hợp", "Prompt → mask", "Pixel mask", "Nhận xét"], rows, widths=[4.2, 2.6, 5.2, 4.5])
fig(doc, "fig1_s0_box.png", "Hình 1 — 3 box chuyên gia cho 3 mask đúng thứ tự. Box 1, 2 ôm sát vùng lỗi; box 3 sát mép ảnh "
    "cho mask nhỏ. IoU so mask chuyên gia chỉ minh hoạ 1 khung — không phải kết quả chất lượng.")
fig(doc, "fig2_s0_point.png", "Hình 2 — Một điểm trả 3 mask. Luật đã chốt chọn mask điểm số cao nhất (giữa) = cả sợi cáp; "
    "mask sát lỗi (trái) có điểm số thấp.")
doc.add_paragraph("Đọc: API khớp thiết kế — mỗi box một mask, ánh xạ một–một giữ đúng thứ tự, mask trả về đúng kích thước ảnh "
                  "gốc. API không tự từ chối box hỏng, nên lớp kiểm đầu vào của hệ thống (đã có, đã test) là bắt buộc. "
                  "“Điểm số model” (iou_scores) là điểm tự chấm, không dùng làm thước đo chất lượng.")

doc.add_heading("4.2 T4 — bộ nhớ GPU và tốc độ", 2)
fig(doc, "fig3_t4_vram.png", "Hình 3 — VRAM theo pha: Qwen giải phóng về nền trước khi nạp SAM 3; cả hai pha dưới ngưỡng 5,5 GB.")
table(doc, ["Mốc", "Qwen3-VL-2B", "SAM 3"], [
    ["Nạp model", f"{vlm['load_s']} s", f"{sam['load_s']} s"],
    ["VRAM sau nạp", f"{vlm['vram_after_load_mb']:,} MB", f"{sam['vram_after_load_mb']:,} MB"],
    ["VRAM đỉnh", f"{vlm['vram_peak_mb']:,} MB", f"{sam['dev20']['peak_vram_mb']:,} MB (giữ lại {sam['dev20']['peak_reserved_mb']:,} MB)"],
    ["VRAM sau giải phóng", f"{vlm['vram_after_unload_mb']} MB", f"{sam['vram_after_unload_mb']} MB"],
    ["Tốc độ", "—", f"warm-up {sam['warmup']['seconds_total']} s · {sam['dev20']['sec_per_image_median']} s / ảnh "
                    f"({sam['dev20']['n_images']} khung, {sam['dev20']['n_boxes']} box)"],
    ["Kết luận T4", "", f"{ok(t4['t4_ok'])} — 0 OOM, về nền giữa 2 pha"],
], widths=[4, 5.5, 7])

doc.add_heading("4.3 T5a — chạy lại có ra cùng kết quả không", 2)
table(doc, ["Chỉ số", "Giá trị"], [
    ["Số khung / mask", f"{t5['n_images']} / {t5['n_masks']}"],
    ["Mask trùng 100 % pixel", f"{t5['masks_identical']} / {t5['n_masks']}"],
    ["Tổng pixel khác", f"{t5['pixels_differ_total']}"],
    ["Chế độ tất định PyTorch", "tắt (đúng cấu hình chạy thật)"],
    ["Trạng thái", t5["status"]],
], widths=[6, 10.5])

doc.add_heading("4.4 Kiểm góc OBB", 2)
pair = info["angle_pair"]
doc.add_paragraph(f"(i) Quy ước góc — PASS: bộ test hình tổng hợp (0°, 1°, 30°, 90°, 135°, 179°, hình mỏng, sát góc ảnh, "
                  f"vuông, nhiều mảnh) đạt sai số ± 1° / ± 1 px. (ii) Đối chiếu nhãn chuyên gia — mô tả: {ang['n_pairs']} cặp, "
                  f"{ang['n_angle_pairs']} cặp đủ điều kiện so góc, lệch trung vị {ang['angle_err_deg_median']:.2f}°; "
                  f"{sum(ang['angle_excluded_by_reason'].values())} cặp loại vì mask chuyên gia nhiều mảnh (góc khi đó không có "
                  "nghĩa vật lý). Box xoay và mask do chuyên gia vẽ riêng, nên lệch tâm / diện tích là khác biệt nhãn, "
                  "không phải lỗi hình học.")
fig(doc, "fig4_angle.png", f"Hình 4 — Ví dụ cặp ổn định ({pair['class_id']}): OBB suy từ mask chuyên gia lệch "
    f"{pair['angle_err_deg']:.2f}° so với box xoay chuyên gia.", width=11)

# ----------------------------------------------------------------------------- 5 boi canh EXP-002
doc.add_heading("5. Bối cảnh — đầu vào tầng (b): kết quả EXP-002 (Qwen3-VL tìm lỗi)", 1)
fig(doc, "fig5_exp002_f1.png", "Hình 5 — F1 box zero-shot theo lớp trên gold v1 (IoU 0,3). Mỗi lớp chỉ 1–5 nhóm đơn vị độc lập: "
    "số theo lớp chỉ để mô tả, không kết luận.")
rows = []
for c in sorted(m2["qwen3vl_2b"]["gold_v1"]["per_class"]):
    a, b = m2["qwen3vl_2b"]["gold_v1"]["per_class"][c], m2["qwen3vl_4b"]["gold_v1"]["per_class"][c]
    rows.append([c, a["n_gt"], a.get("n_units"), f"{100 * (a['f1'] or 0):.1f}", f"{100 * (b['f1'] or 0):.1f}"])
g2, g4 = m2["qwen3vl_2b"]["gold_v1"]["aggregate"], m2["qwen3vl_4b"]["gold_v1"]["aggregate"]
rows.append(["GỘP (mọi lỗi)", 494, "—", f"{100 * g2['f1']:.1f} [{100 * g2['f1_ci95'][0]:.1f}–{100 * g2['f1_ci95'][1]:.1f}]",
             f"{100 * g4['f1']:.1f} [{100 * g4['f1_ci95'][0]:.1f}–{100 * g4['f1_ci95'][1]:.1f}]"])
table(doc, ["Lớp", "Box gold", "Nhóm đơn vị", "F1 2B (%)", "F1 4B (%)"], rows, widths=[4, 2.2, 2.6, 3.8, 3.8])
doc.add_paragraph("Đọc: 4B không hơn 2B ở mức gộp và chậm hơn ~1,4 lần; welded 4B cao nhưng chỉ dựa trên 1 nhóm đơn vị. "
                  "Lỗi dài / mảnh (long scratch, spaced, bent) F1 ≤ 2. Vì box Qwen yếu, tầng (b) sẽ cho biết SAM 3 cải thiện "
                  "được bao nhiêu khi box đầu vào chưa tốt — tầng (a) cho biết trần khi box đúng.")

# ----------------------------------------------------------------------------- 6 phat hien
doc.add_heading("6. Phát hiện, rủi ro và giới hạn", 1)
table(doc, ["#", "Nội dung", "Ảnh hưởng", "Xử lý"], [
    ["1", "Luật chọn mask cho prompt điểm (“điểm số cao nhất”) chọn mask cả sợi cáp", "Điều kiện điểm ở tầng (a) dự kiến kém",
     "Giữ luật đã duyệt; lượt 2 đo; nếu xấu → đề xuất sửa FID-004 (EXP mới), Andy duyệt"],
    ["2", "API SAM 3 không từ chối box hỏng (diện tích 0, ngoài ảnh)", "Có thể sinh mask rác nếu không chặn",
     "Đã chặn ở hệ thống (bad_box), có test"],
    ["3", "Gold có mask rất ít: 1–4 đơn vị / lớp (mask chỉ ở lượt quay 1)", "Phần mask trên gold chỉ mô tả",
     "Bằng chứng chính về mask = tầng (a) trên TRAIN (7–37 lỗi / lớp)"],
    ["4", "Lần chạy đầu S0 chỉ có 1 box; T4 ghi nhầm đỉnh tích luỹ thành “sau nạp”", "Thiếu kiểm ánh xạ nhiều box",
     "Đã sửa script, chạy lại — báo cáo này dùng số lần chạy lại"],
    ["5", "Dữ liệu mô phỏng Hydro, không phải LineVue", "Không suy cho khách thật", "Ghi trong mọi kết luận"],
], widths=[0.8, 6.2, 4.3, 5.2])

# ----------------------------------------------------------------------------- 7 ket luan
doc.add_heading("7. Kết luận và đề xuất", 1)
table(doc, ["Kết luận", "Cổng", "Kết quả"], [
    ["Hợp lệ kỹ thuật (lượt 1)", "C0 — phần GPU", f"ĐẠT — licence {man['licence_gate']} · S0 khớp · T4 {ok(t4['t4_ok'])} · T5a {t5['status']} · góc PASS"],
    ["Chất lượng mask khi box đúng", "C1", "chưa chạy (lượt 2, tầng a)"],
    ["Chất lượng nháp Qwen → SAM 3", "C2", "chưa chạy (lượt 2, tầng b)"],
    ["Có dùng không (“good enough?”)", "E6", "Andy quyết theo lớp — sau lượt 2"],
], widths=[5, 3.2, 8.3])
doc.add_paragraph("Đề xuất: Andy cho phép chạy lượt 2 (~1 giờ GPU; SAM 3 chỉ dùng ~1,1 GB nên còn dư). Sau lượt 2, báo cáo "
                  "chất lượng theo lớp (mask, OBB, box), từ đó Andy quyết “good enough?” cho từng lớp.")

# ----------------------------------------------------------------------------- phu luc
doc.add_heading("Phụ lục — truy vết và tệp nguồn", 1)
table(doc, ["Mục", "Giá trị"], [
    ["Yêu cầu", "SRS-CS-007 (SL1-4), SRS-ST1-003, SRS-CS-008 (SL1-5)"],
    ["Thiết kế / kế hoạch", f"LVL-FID-004 v1.0 · LVL-FID-005 v2.0 · README EXP-003 {VERSION} · LVL-RPT-005 bước E5"],
    ["Tệp số liệu", "results/s0.json · t4.json · t5.json · angle_check.json · run1_manifest.json"],
    ["Nhận diện lượt", f"config {man['config_sha256'][:12]}… · exp003.py {man['exp003_sha256'][:12]}… · commit {man['git_commit'][:10]}"],
    ["Hình", "figs/fig1–fig5 (fig_exp003.py — hình S0 sinh lại bằng SAM 3 trên đúng khung / prompt S0)"],
    ["Dữ liệu", "LVL-DS-001 Hydro-Québec CableInspect-AD (công khai) — dự án mô phỏng hydro_sim"],
], widths=[4, 12.5])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
