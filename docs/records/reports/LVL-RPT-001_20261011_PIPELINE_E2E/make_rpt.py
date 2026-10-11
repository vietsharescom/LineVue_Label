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
footer.text = "LVL-RPT-001 v0.1 DRAFT · Lưu đồ pipeline end-to-end LineVue_Label · 2026-10-11"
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


# màu theo slide
Y, B, O, G, D, N = "FFF4C2", "DCEBFA", "FCE3D3", "DDF1D9", "FFFFFF", "EFEFEF"

# ---------------- trang 1 ----------------
h = doc.add_heading("Lưu đồ pipeline end-to-end — LineVue_Label (LVL)", level=0)
h.runs[0].font.size = Pt(20)
para("ID: LVL-RPT-001 | Version: v0.1 | Status: DRAFT | Date: 2026-10-11", size=9, color="555555", after=0)
para("Truy vết: SRS-CS-001…012, SRS-ST1-001…007, SRS-ST2-001…006, SRS-P1-001…007 (docs/iso/SRS.md v0.3)",
     size=9, color="555555", after=0)
para("Người viết: Claude · Người duyệt: Andy Phan · Đọc cho: Andy (chủ dự án)", size=9, color="555555", after=8)

doc.add_heading("1. Tài liệu này là gì, đọc thế nào", level=1)
para("Tài liệu vẽ **toàn bộ đường đi của một dự án LineVue** từ lúc nhận khách mới đến khi có nhãn và model riêng "
     "của dự án, rồi giải thích từng bước: dùng model gì, thuật toán gì, dữ liệu nào dùng làm gì, người kiểm ở đâu, "
     "vòng lặp chạy thế nào.")
para("**Đây không phải yêu cầu mới.** Nội dung tổng hợp từ SRS v0.3 + SOFTWARE_ARCHITECTURE v0.1, cả hai dựng "
     "chỉ từ `docs/records/source/` (3 slide James 09/10). Chưa có FID nào được duyệt, chưa có code. Mỗi ô ghi nguồn:")
table(["Ký hiệu", "Nghĩa", "Mức tin"],
      [["**SL1-… / SL2-… / SL3-…**", "Ô trên slide James (mã ở SRS §0) — **đề bài**", "Chắc chắn (đọc trực tiếp slide)"],
       ["**D-01…05**", "Quyết định của Andy (SRS §5b) — không phải đề bài James, có thể đổi", "Andy đã nói"],
       ["**V3**", "Claude đề xuất / suy luận để điền chỗ slide chưa nói", "Chưa duyệt — chỉ là gợi ý"],
       ["**OPN-…**", "Câu hỏi mở (SRS §7), chờ James / khách / đo", "Chưa biết"],
       ["**ADD-…**", "Đề xuất bổ sung trong SRS §4, chờ Andy chọn Giữ / Bỏ (PA-009)", "Chưa duyệt"]],
      [1.8, 5.2, 2.8])

# ---------------- lưu đồ ----------------
doc.add_page_break()
doc.add_heading("2. Lưu đồ end-to-end", level=1)
doc.add_picture(FIG, width=Inches(8.7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Hình 1 — Pipeline LineVue: A cold start (slide 1) → B Stage 1 (slide 2 trên) → C Stage 2 (slide 2 dưới). "
     "Màu theo chú thích của slide. Khung nét đứt xám “KẾT THÚC” là đề xuất V3 — slide không ghi điểm dừng.",
     italic=True, size=8.5, color="555555")

doc.add_heading("Đọc lưu đồ trong 5 câu", level=2)
bullet("**Mỗi khách là một dự án riêng; dữ liệu không bao giờ gộp** → dự án nào cũng bắt đầu từ cold start (SL1-a).")
bullet("**Cold start (A)** chạy một lần cho mỗi lớp: khai lớp → người gán gold set → VLM tìm vật → SAM 3 tạo mask → "
       "chấm nháp trên gold set. Đạt thì Stage 1 có nháp máy; không đạt thì Stage 1 người gán từ đầu (SL1).")
bullet("**Stage 1 (B)** lặp theo lô ảnh: máy nháp (VLM + SAM 3), người sửa trong CVAT, nhãn lưu vào kho — "
       "đến khi **đủ nhãn để train** (số ảnh chưa chốt, OPN-02) (SL2-1).")
bullet("**Stage 2 (C)** train **model pre-label riêng của dự án** trên mọi nhãn đã duyệt; model nháp lô mới, người sửa; "
       "khi đủ N nhãn mới thì train lại — **chỉ giữ model mới nếu tốt hơn trên gold set** (SL2-2).")
bullet("**Gold set** do người gán, **không bao giờ dùng để train**, là thước đo duy nhất cho mọi quyết định "
       "“good enough?” và “giữ model” (SL1-2, SL1-b).")

# ---------------- bảng pipeline ----------------
doc.add_page_break()
doc.add_heading("3. Từng bước từ vào đến kết thúc", level=1)
para("Một dòng = một khối trên lưu đồ. Nền màu = màu khối trên slide.", italic=True, size=8.5, color="555555")
H = ["#", "Bước (ô slide)", "Làm gì", "Model", "Thuật toán / cách làm", "Dữ liệu — dùng làm gì",
     "Người kiểm ở đâu", "Vòng lặp / quyết định"]
Wd = [0.35, 1.15, 1.45, 1.15, 1.55, 1.5, 1.3, 1.35]
rows = [
    (["A0", "Dự án mới\n(SL1-a)", "Nhận khách mới; lập dự án riêng. Mỗi dự án bắt đầu từ cold start",
      "—", "—", "Ảnh của riêng khách này; **không gộp** với dự án khác (SL1-a). Lưu ngoài git (`data/`)",
      "Andy lập dự án (Phase 1: một người dùng, SL3-3)", "Mỗi lớp mới của dự án → chạy A1–A5 một lần; lớp vào vòng ở thời điểm khác nhau"], N),
    (["A1", "Define class\n(SL1-1)", "Khai lớp cần gán nhãn", "—",
      "Khai báo cấu hình: **type, anchors, prompts** (nghĩa từng mục → OPN-09). Định dạng YAML (quyết định Andy 11)",
      "anchors / prompts: đầu vào cho VLM ở A3 (cách dùng chờ OPN-09)", "Người khai lớp (Andy / khách)", "Một lần cho mỗi lớp"], O),
    (["A2", "Build gold set\n(SL1-2, SL1-b)", "Người gán một tập nhỏ làm chuẩn", "—",
      "Gán tay (công cụ: CVAT — V3 cho gold, slide ghi CVAT cho Stage 1). Chia theo đơn vị độc lập (D-04)",
      "**Gold set: chỉ để CHẤM mọi model, không bao giờ train.** Cỡ, ai gán → OPN-05",
      "**Người gán = người kiểm** (chuẩn đúng)", "Tạo một lần; dùng mãi cho mọi lần chấm"], O),
    (["A3", "VLM finds items\n(SL1-3)", "Tìm vật thuộc lớp trên ảnh, trả **box hoặc điểm**",
      "**Qwen** (họ VLM mở) chạy tại chỗ; **GPT chỉ khi dữ liệu công khai**. Bản Qwen cụ thể chọn sau đo P1-002…004 (tham khảo LVL-REF-001 Qwen3-VL)",
      "Hỏi VLM bằng prompt lớp (+ anchors?) → toạ độ box / điểm (grounding — V3 cách gọi chi tiết, viết ở FID)",
      "Ảnh lô cold start: **đầu vào**, không train", "Không trực tiếp; nháp được chấm ở A5", "—"], Y),
    (["A4", "SAM 3 makes masks\n(SL1-4)", "Biến box thành mask, rồi OBB", "**SAM 3** (segmentation)",
      "Box prompt → mask (SL1-4). OBB = hình chữ nhật xoay nhỏ nhất bao mask (V3, vd minAreaRect)",
      "Ảnh + box từ A3: đầu vào", "Không trực tiếp; chấm ở A5", "—"], B),
    (["A5", "Good enough?\n(SL1-5)", "Chấm nháp A3 + A4 trên gold set", "— (chấm, không model)",
      "So nháp với nhãn gold. Độ đo + ngưỡng **chưa có** (OPN-04); V3 gợi ý: IoU box / mask, precision / recall",
      "**Gold set = thước đo**", "**Andy quyết YES / NO** dựa trên điểm", "YES → A6 · NO → A7"], D),
    (["A6", "YES · VLM + SAM 3 draft\n(SL1-Y)", "Vào Stage 1 có nháp máy", "Qwen / GPT + SAM 3", "Như A3 + A4",
      "—", "Người kiểm và sửa nháp (B4)", "→ B1"], O),
    (["A7", "NO · People label\n(SL1-N)", "Vào Stage 1 không có nháp", "—", "Gán tay từ đầu trong **CVAT**",
      "—", "Người gán từ đầu", "→ B1 (bỏ qua B2, B3)"], O),
    (["B1", "Next batch\n(SL2-1a)", "Lấy lô ảnh mới của khách", "—", "Chia lô (cỡ lô chưa có — V3, viết ở FID ST1)",
      "Ảnh chưa nhãn của khách", "—", "Bắt đầu mỗi vòng Stage 1"], N),
    (["B2", "VLM finds items\n(SL2-1b)", "Nháp box / điểm cho lô", "Qwen tại chỗ; GPT nếu công khai",
      "Như A3", "Ảnh lô: đầu vào", "—", "Bỏ qua nếu cold start = NO (SRS-ST1-007)"], Y),
    (["B3", "SAM 3 masks\n(SL2-1c)", "Nháp mask + OBB", "SAM 3", "Như A4", "Ảnh + box B2", "—",
      "Bỏ qua nếu cold start = NO"], B),
    (["B4", "People verify\n(SL2-1d)", "Sửa nháp, lưu nhãn", "—", "Sửa tay trong **CVAT**",
      "Nhãn đã sửa → **kho nhãn đã duyệt** (dữ liệu train cho C1)", "**ĐIỂM KIỂM CHÍNH**: người xem và sửa từng ảnh", "—"], O),
    (["B5", "Enough labels to train?\n(SL2-1e)", "Đủ nhãn để train chưa?", "—",
      "Đếm số ảnh đã duyệt so với ngưỡng “e.g. [ ] images” — **số chưa chốt** (OPN-02; Claude khảo sát CT-009, D-05)",
      "Kho nhãn đã duyệt", "Andy xác nhận chuyển Stage 2 (V3)", "NO → lô tiếp, lặp B1–B4 · YES → C1"], D),
    (["C1", "Train model v1\n(SL2-2a)", "Train model pre-label riêng của dự án",
      "**Pre-label model** — loại **chưa chốt**. Slide: phải nháp “boxes and masks”. Ứng viên V3 (chọn ở FID ST2, kiểm licence ADD-03): model detection + instance segmentation, vd họ YOLO-seg, Mask R-CNN",
      "Học có giám sát trên **mọi nhãn đã duyệt**", "Kho nhãn đã duyệt = **train**; **gold set loại ra**",
      "—", "Một lần → C2"], G),
    (["C2", "Model drafts\n(SL2-2b)", "Model nháp lô mới", "Model đang dùng (v1, v2…)", "Suy luận (inference) → box + mask. OBB ở Stage 2: slide không ghi (OPN-08)",
      "Ảnh lô mới: đầu vào", "—", "Mỗi lô"], B),
    (["C3", "People verify\n(SL2-2c)", "Sửa nháp, lưu nhãn", "—", "Sửa tay trong **CVAT**",
      "Nhãn mới → kho nhãn đã duyệt", "**ĐIỂM KIỂM CHÍNH** (như B4)", "—"], O),
    (["C4", "Retrain due?\n(SL2-2d)", "Đến hạn train lại chưa?", "—",
      "Đếm nhãn mới kể từ lần train trước ≥ **N** (N chưa có — OPN-03)", "Kho nhãn đã duyệt",
      "Tự đếm; Andy xác nhận (V3)", "NO → lô tiếp, lặp C2–C3 · YES → C5"], D),
    (["C5", "YES · Retrain\n(SL2-2e)", "Train lại, so với model đang dùng", "Pre-label model bản mới",
      "Train lại trên mọi nhãn đã duyệt → chấm cả hai model **trên gold set** (cùng độ đo A5) → **chỉ giữ nếu tốt hơn**",
      "Kho nhãn = train · **gold set = chấm**", "**Andy duyệt giữ / thay model** (AIMS L4)",
      "Giữ mới hoặc giữ cũ → quay lại C2"], G),
    (["END", "Kết thúc\n(V3 — không có trên slide)", "Slide không ghi điểm dừng", "—",
      "Đề xuất: hết lô ảnh của khách → bàn giao nhãn đã duyệt (box + mask + OBB, định dạng chuẩn — ADD-07) + model của dự án",
      "Dữ liệu và model **ở lại trong dự án**, không sang dự án khác (SL1-a)", "Andy duyệt bàn giao",
      "Lớp mới của cùng dự án → quay lại A1"], N),
]
table(H, rows, Wd, size=7.5)

# ---------------- model ----------------
doc.add_heading("4. Model và thuật toán", level=1)
table(["Model / công cụ", "Vai trò", "Ở bước", "Chạy ở đâu", "Luật (slide)", "Còn mở"],
      [(["**Qwen** (VLM mở)", "Tìm vật: box / điểm", "A3, B2", "Tại chỗ — desktop GPU (laptop không có GPU NVIDIA, AIMS §11c)",
         "Mặc định cho mọi dữ liệu khách (SL1-3, SL2-1b)", "Bản / cỡ nào chạy được và đủ tốt → đo SRS-P1-002…004"], Y),
       (["**GPT** (model độc quyền)", "Tìm vật (thay Qwen) + mốc so sánh", "A3, B2; Phase 1 SL3-1, SL3-2", "API (cloud)",
         "**Chỉ dữ liệu công khai** (SL1-3)", "Dữ liệu LineVue gửi cloud được không? (OPN-01); chi phí (ADD-04, OPN-07)"], Y),
       (["**SAM 3**", "Box → mask → OBB", "A4, B3", "Tại chỗ — desktop GPU", "Box prompt (SL1-4)",
         "Licence trọng số (ADD-03); OBB có bắt buộc? (OPN-08)"], B),
       (["**Pre-label model** của dự án", "Nháp box + mask ở Stage 2", "C1, C2, C5", "Tại chỗ — desktop GPU",
         "Train trên nhãn đã duyệt; chỉ giữ khi tốt hơn trên gold (SL2-2)", "**Loại model chưa chọn** (ứng viên V3 ở mục 3, dòng C1) → FID ST2"], G),
       (["**CVAT**", "Công cụ người gán / sửa", "A2 (V3), A7, B4, C3", "Chưa chốt cách cài (V3)",
         "Người sửa nháp trong CVAT (SL1-N, SL2-1d, SL2-2c)", "—"], O),
       (["Chấm trên gold set", "Đo chất lượng nháp / model", "A5, C5", "Script trong LVL (code viết mới, D-02)",
         "Gold chấm mọi model (SL1-b)", "Độ đo + ngưỡng (OPN-04)"], D)],
      [1.45, 1.5, 1.05, 1.85, 2.0, 1.95], size=8)

# ---------------- dữ liệu ----------------
doc.add_heading("5. Dữ liệu — dùng làm gì", level=1)
table(["Dữ liệu", "Dùng làm gì", "KHÔNG được dùng làm gì", "Ở bước", "Nguồn"],
      [["**Gold set**", "Chấm mọi model, bây giờ và sau này; quyết định “good enough?” và “giữ model”",
        "**Train** — ở bất kỳ bước nào", "A2, A5, C5", "SL1-2, SL1-b · cỡ / ai gán: OPN-05 · tách 2 phần: ADD-05 (V3)"],
       ["**Ảnh lô của khách**", "Đầu vào cho VLM / SAM 3 / model nháp", "Gộp với dự án khác", "B1, C2", "SL2-1a, SL1-a"],
       ["**Anchors, prompts**", "Mô tả lớp cho VLM", "—", "A1 → A3, B2", "SL1-1 · nghĩa: OPN-09"],
       ["**Kho nhãn đã duyệt**", "Train model pre-label (v1 và các lần train lại); đếm “đủ nhãn?” / “đến hạn?”",
        "Chứa nhãn gold set", "B4, C3 → B5, C1, C4, C5", "SL2-2a “on all verified labels” · ghi nguồn nhãn: ADD-06 (V3)"],
       ["**Mẫu ~50 ảnh LineVue**", "Phase 1: thử GPT, xem bằng mắt; so box Qwen với GPT", "—", "Phase 1 (mục 7)",
        "SL3-1, SL3-2"],
       ["**Dataset thay thế** (Hydro / cáp cùng loại, dataset khó hơn)", "Thử khi **chưa có dữ liệu LineVue**",
        "Thiết kế khuôn dữ liệu (Hydro chỉ mô phỏng); thay dữ liệu LineVue trong kết luận", "Phase 1",
        "Andy D-01, D-03 · chọn + licence: CT-010"],
       ["**Dữ liệu công khai**", "Được gửi GPT", "—", "A3, B2, Phase 1", "SL1-3"]],
      [1.75, 2.6, 2.0, 1.35, 2.1], size=8)

# ---------------- người ----------------
doc.add_heading("6. Người kiểm tra ở đâu", level=1)
table(["Điểm", "Người làm gì", "Công cụ", "Hậu quả nếu bỏ qua", "Nguồn"],
      [["A1 Define class", "Khai type / anchors / prompts", "Tệp cấu hình", "VLM tìm sai lớp", "SL1-1"],
       ["A2 Gold set", "Gán chuẩn đúng cho tập nhỏ", "CVAT (V3)", "Không còn thước đo → mọi quyết định mù", "SL1-2"],
       ["A5 Good enough?", "Xem điểm trên gold, quyết YES / NO", "Báo cáo điểm", "Nháp kém đưa vào Stage 1 → người sửa nhiều hơn vẽ mới", "SL1-5"],
       ["B4 / C3 People verify", "**Xem và sửa từng ảnh** — chỉ nhãn đã qua bước này mới được train", "CVAT",
        "Nhãn sai vào train → model học sai", "SL2-1d, SL2-2c"],
       ["B5 Đủ nhãn? · C4 Đến hạn?", "Xác nhận chuyển bước (luật đếm tự động — V3)", "Số đếm", "Train quá sớm / quá muộn", "SL2-1e, SL2-2d"],
       ["C5 Giữ model?", "Duyệt giữ / thay model theo điểm gold", "Báo cáo so sánh", "Model kém ghi đè model tốt (R-04)", "SL2-2e, AIMS L4"],
       ["Trước khi gọi GPT", "Xác nhận dữ liệu là công khai", "—", "Lộ dữ liệu khách", "SL1-3"]],
      [1.75, 2.85, 1.2, 2.5, 1.5], size=8)

# ---------------- vòng lặp ----------------
doc.add_heading("7. Vòng lặp chạy thế nào", level=1)
table(["Vòng", "Lặp cái gì", "Lặp đến khi", "Thoát sang", "Ngưỡng", "Nguồn"],
      [["**L0 · Theo lớp**", "Cold start A1–A5", "Một lần cho mỗi lớp, mỗi dự án; lớp mới đến thì chạy lại", "Stage 1 của lớp đó",
        "—", "SL1-a"],
       ["**L1 · Stage 1**", "B1 → B2 → B3 → B4 → B5 (mỗi lô)", "Đủ nhãn để train", "C1 Train v1", "[ ] ảnh — OPN-02 / CT-009", "SL2-1e"],
       ["**L2 · Stage 2 trong**", "C2 → C3 → C4 (mỗi lô)", "Đủ N nhãn mới", "C5 Retrain", "N — OPN-03", "SL2-2d"],
       ["**L3 · Train lại**", "C5 → chấm gold → giữ / bỏ → C2", "Không dừng theo slide (END là V3)", "C2 với model đang dùng",
        "“tốt hơn trên gold” — độ đo OPN-04", "SL2-2e"]],
      [1.4, 2.2, 2.2, 1.35, 1.65, 1.0], size=8)

# ---------------- phase 1 ----------------
doc.add_heading("8. Phase 1 — 3 việc trước mắt gắn vào pipeline", level=1)
table(["Việc (SL3)", "Nội dung slide", "Chạm bước nào", "Máy", "Khi nào"],
      [["**1 · LineVue GPT Test** (SL3-1)", "Dữ liệu LineVue · ~50 ảnh · xem bằng mắt chất lượng",
        "A3 / B2 (VLM = GPT)", "Laptop hoặc desktop (API), chỉ dữ liệu công khai",
        "Kế hoạch EXP viết ở Sprint S1; chạy từ S2 sau cổng BASELINE (quyết định 13)"],
       ["**2 · Open Source Models** (SL3-2)", "Họ Qwen · đo hiệu năng tại chỗ · so độ chính xác box với model độc quyền",
        "A3 / B2 (VLM = Qwen)", "Desktop (GPU)", "Như trên"],
       ["**3 · Pipeline Build** (SL3-3)", "Pipeline một người dùng · tích hợp vòng gán nhãn lõi · hạ tầng thử Phase 1",
        "Toàn bộ A → B → C", "Desktop", "FID-001…008 viết ở S1; code từ S2"]],
      [2.0, 2.9, 1.5, 1.9, 1.5], size=8)
para("Chưa có dữ liệu LineVue → thử trên dataset thay thế (D-01); mọi kết quả phải ghi rõ dataset (SRS R-02).",
     italic=True, size=8.5, color="555555")

# ---------------- mở ----------------
doc.add_heading("9. Chỗ còn trống trên lưu đồ (cần James / khách / đo)", level=1)
for t in ["**OPN-01** LineVue là gì; dữ liệu gửi cloud được không (quyết GPT)",
          "**OPN-02** Stage 1 “đủ nhãn” = bao nhiêu ảnh (Claude khảo sát CT-009)",
          "**OPN-03** N nhãn mới để train lại",
          "**OPN-04** “Good enough?” chấm thế nào, ngưỡng nào — cũng là độ đo cho “tốt hơn trên gold”",
          "**OPN-05** Gold set cỡ bao nhiêu, ai gán · **OPN-06** đơn vị độc lập để chia gold / lô / train",
          "**OPN-08** OBB có bắt buộc không · **OPN-09** type / anchors / prompts cụ thể là gì",
          "**Loại pre-label model** (C1) và **điểm kết thúc** (END): slide không nói — chờ FID ST2 / Andy"]:
    bullet(t)

doc.save(OUT)
print("saved", OUT)
