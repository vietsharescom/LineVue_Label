"""LVL-RPT-004 v0.3 — viết lại gọn theo dòng chảy ô 0 → 16 (CA-008).
Chạy (trong thư mục báo cáo): python make_rpt_v03.py LVL-RPT-004_LUU_DO_DU_AN_v0.3.docx
Cần hình: figs/luu_do_gon.png, figs/model_song_song.png, figs/quy_trinh_chia_khach_moi.png, figs/hydro_split_imbalance.png"""
import sys
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUT = sys.argv[1]
doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Inches(11), Inches(8.5)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(0.6))
USABLE = 9.8
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
ft = sec.footer.paragraphs[0]
ft.text = "LVL-RPT-004 v0.3 DRAFT · Lưu đồ dự án LineVue_Label — đề bài James + thiết kế LVL · 2026-10-11"
ft.runs[0].font.size = Pt(8)
ft.runs[0].font.color.rgb = RGBColor(0x77, 0x77, 0x77)
NO, OK, HL = "FBE3E1", "DDF1D9", "FFF4C2"


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), hexc)
    tcPr.append(s)


def runs(p, text, bold=False, italic=False, size=None, color=None):
    for i, part in enumerate(text.replace("`", "").split("**")):
        if part:
            r = p.add_run(part)
            r.bold = bold or i % 2 == 1
            r.italic = italic
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = RGBColor.from_string(color)


def para(text, size=10, italic=False, color=None, after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    runs(p, text, italic=italic, size=size, color=color)


def bullet(text, size=10):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    runs(p, text, size=size)


def table(headers, rows, widths, size=8.5):
    assert abs(sum(widths) - USABLE) < 0.05, sum(widths)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        runs(c.paragraphs[0], h, bold=True, size=size, color="FFFFFF")
        shade(c, "1F3A5F")
    for row in rows:
        fill = None
        if isinstance(row, tuple):
            row, fill = row
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            for j, line in enumerate(v.split("\n")):
                p = cells[i].paragraphs[0] if j == 0 else cells[i].add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                runs(p, line, size=size)
            if fill:
                shade(cells[i], fill)
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def pic(path, width):
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def h(text, level=2):
    doc.add_heading(text, level=level)


# ======================= TRANG BÌA + TÓM TẮT =======================
h("LVL-RPT-004 — Lưu đồ dự án LineVue_Label: đề bài James + thiết kế LVL", 1)
para("ID: LVL-RPT-004 | Version: v0.3 | Status: DRAFT | Date: 2026-10-11 | Owner: Andy Phan | Author: Claude", size=9, color="555555")
para("Báo cáo đi **theo đúng thứ tự các ô của lưu đồ** (số ô theo Andy, 0 → 16). Mỗi mục: **đề bài** (slide James, nguồn chính) → "
     "**thiết kế LVL** → **Hydro dùng thế nào** → **trạng thái**. Phần nào là đề xuất của Claude (chưa duyệt) ghi rõ **V3**.", size=9.5)
h("Tóm tắt — 8 điểm", 2)
for b in [
    "**Mọi dữ liệu vào ở ô 0.** Khách mới chỉ biết công ty / ngành, **chưa biết lớp** → ở ô 0 chỉ chia **bể TRAIN / bể ĐÁNH GIÁ theo "
    "đơn vị** (chống rò); **VAL (gold) / TEST** tách ở **ô 2** khi gán gold từng lớp (ngoại lệ: TEST miền mới tách ngay ở ô 0). Ba tập **không bao giờ trộn**.",
    "**Ô 0 lập hồ sơ dữ liệu → kế hoạch thử** (model nào, pretrain nào, chia thế nào) — người duyệt trước khi sang ô 1.",
    "**Hydro = khách giả `hydro_sim`**: dùng để **chạy thử cả quy trình và đo** (chủ yếu ô 0 → 5); **không** dạy model cho khách.",
    "**Gold = validation, chỉ để chấm** (ô 5, ô 16). Đề xuất (V3): không có gold thì không được YES.",
    "**Ô 3 và ô 4 không chốt một model**: thử song song nhiều model, chấm cùng gold, chọn theo lớp. Hiện đang thử **Qwen3-VL** (ô 3), "
    "tiếp theo **SAM 3** (ô 4). **OBB bắt buộc**, luôn suy từ mask.",
    "**Auto-label = máy vẽ nháp, người xác nhận**: Stage 1 ở ô 8 + 9 → 10; Stage 2 ở ô 13 → 14. Trước khi giao người có bước tự động "
    "giảm tải (gợi ý, gắn cờ, xếp hàng ưu tiên, xác nhận nhanh).",
    "**Đủ nhãn thì tự train** (ô 11 → 12, ngưỡng linh động); model mới chỉ được dùng khi **tốt hơn trên gold** (ô 16).",
    "Đề xuất (V3, chờ duyệt): **pretrain chỉ dùng trọng số công khai** có licence cho phép; **không** dùng Hydro hay dữ liệu khách khác cho model giao khách.",
]:
    bullet(b, size=9.5)

# ======================= 1. LƯU ĐỒ =======================
doc.add_page_break()
h("1. Lưu đồ")
pic("figs/luu_do_gon.png", 7.0)
para("Làn tím = dữ liệu vào (thiết kế LVL). Làn A–C = slide 1–2, số ô theo Andy. Đường vàng = gold chỉ để chấm. Chữ xanh đậm = "
     "chỗ máy vẽ nháp (auto-label). Chi tiết model ở mục 5–6 và mục 10.", size=8.5, italic=True, color="555555")

# ======================= 2. Ô 0 =======================
doc.add_page_break()
h("2. Ô 0 — Dự án mới: dữ liệu vào, hồ sơ, chia dữ liệu")
para("**Đề bài:** \"Runs once per class, per project. Client data is never pooled\" (slide 1).", size=9.5)
h("2.1 Hồ sơ dữ liệu → kế hoạch thử (quyết định 31)", 3)
para("Ô 0 trả lời 10 câu dưới đây → ghi `experiment_plan.yaml` (model thử ở ô 3 / 4, nguồn pretrain, tham số chia, cách đánh giá, cỡ gold, "
     "ngưỡng tự train, ngân sách). Kế hoạch **định trước**, không đổi theo kết quả TEST.", size=9.5)
table(["Câu hỏi", "Nếu … thì thử …", "hydro_sim"],
      [["Công khai hay riêng?", "Riêng → không GPT, chỉ model tại chỗ · Công khai → thêm GPT", "Công khai"],
       ["Vật to / gọn hay nhỏ / mảnh / dài?", "To → VLM, detector từ vựng mở, SAM · Mảnh → RF-DETR / YOLO + model học mask, cắt ảnh, OBB", "Có cả hai"],
       ["Mô tả được bằng chữ?", "Được → prompts · Khó → anchors (ảnh mẫu từ bể TRAIN)", "Được"],
       ["Ảnh rời hay khung video?", "Video → chia theo đơn vị + đệm khung + kiểm ảnh gần trùng", "Video"],
       ["Có mã vật / lỗi?", "Có → đơn vị = mã đó · Không → video / lượt chụp", "anomaly_id"],
       ["Mấy miền (thiết bị / tuyến / camera)?", "≥ 2 → giữ một miền làm TEST miền mới", "3 cáp"],
       ["Đã có nhãn?", "0 → zero-shot · Có → thêm K-shot, tự train khi đủ", "Có (mô phỏng)"],
       ["Licence / hợp đồng?", "Thương mại → chỉ pretrain công khai; SAM 3 xác nhận khoản 1.b.v", "Nội bộ"],
       ["Lớp hiếm?", "Có → bể ĐÁNH GIÁ rộng hơn, bù trước lượt train đầu", "bent / welded"],
       ["Tài nguyên?", "GPU 6 GB → chạy theo pha, model 2B / 4B", "RTX 2060"]],
      [2.4, 5.6, 1.8], size=8)
h("2.2 Chia dữ liệu: 3 tập không trộn, tách theo 2 bước (LVL-FID-009, quyết định 21, 26)", 3)
pic("figs/quy_trinh_chia_khach_moi.png", 9.0)
table(["Tập", "Tách lúc nào (khách mới)", "Dùng ở ô", "Không được"],
      [(["① TRAIN", "Ô 0 — bể TRAIN ~70 % theo đơn vị (hash ổn định, lô sau không đổi)", "7–12; dev ở ô 3; tham chiếu ô 4", "Dùng để chấm kết luận"], OK),
       (["② VAL = GOLD", "Ô 2 — từ bể ĐÁNH GIÁ, khi gán gold từng lớp (cân theo lớp)", "2 → 5, 16", "Train, chọn prompt / ngưỡng"], HL),
       (["③ TEST", "Ô 2 — phần còn lại của bể ĐÁNH GIÁ; hoặc ô 0 nếu giữ cả một miền", "Xác nhận cuối, mở 1 lần", "Chọn bất cứ gì"], NO)],
      [1.3, 4.2, 2.0, 2.3], size=8)
para("Tỉ lệ đề xuất **≈ 70 / 15 / 15 tính trên số đơn vị**, không trên số khung (V3, chờ Andy — FID-009 Q1): bể 70 / 30 chia theo hash (chưa biết lớp nên chỉ xấp xỉ theo từng lớp), rồi bể ĐÁNH GIÁ chia đôi VAL / TEST theo từng lớp. Lớp hiếm thiếu đơn "
     "vị: được chuyển TRAIN → ĐÁNH GIÁ **trước** lượt train đầu; sau đó chỉ mô tả, không kết luận. Đánh giá tổng quát hoá **theo miền**, "
     "không theo lớp. Kiểm rò bằng code trước mọi lần chấm / train.", size=9)
h("2.3 Hydro: khách giả, và là dẫn chứng vì sao phải chia đúng từ đầu", 3)
para("Hydro có nhãn sẵn nên tách đủ 3 tập ngay. Nhưng phép chia Hydro đang dùng (v0.2, cả Auto_Label lẫn gói LVL-DS-001) tính "
     "70 / 15 / 15 **theo số khung**, không cân lớp → lệch nặng (CAL-RPT-022 v1.1, V1):", size=9.5)
pic("figs/hydro_split_imbalance.png", 9.2)
table(["Chia theo", "Lỗi trong test đã có ở train (rò)"],
      [["Ảnh ngẫu nhiên", "100 %"], ["Video", "67 %"], ["Lượt quét", "90 %"], ["Lỗi vật lý (đúng)", "0 %"]], [6.0, 3.8], size=8.5)
para("**Bài học:** đơn vị chia quyết định rò rỉ; tỉ lệ phải tính theo đơn vị trong từng lớp; chia sai thì về sau phải chia lại và mọi "
     "số cũ không còn so được. **Hydro trong LVL:** phép chia cũ chỉ để hiệu chuẩn (tái lập số Auto_Label); kết luận theo lớp dùng phép "
     "chia mới cân lớp (chờ Andy — FID-009 Q2); G-cân (trộn val + test) bỏ.", size=9)
h("2.4 Nguồn pretrain — quyết ở ô 0, dùng ở ô 12 (đề xuất V3, chờ Andy)", 3)
table(["Nguồn", "Cho model giao khách?", "Lý do"],
      [(["Trọng số công khai (vd COCO của RF-DETR / Mask2Former)", "Được — sau khi kiểm licence", "Không chứa dữ liệu khách"], OK),
       (["Dữ liệu công khai cùng ngành, licence thương mại", "Được, có điều kiện", "Auto_Label: +1,5 F1 nhưng không ổn định giữa seed"], None),
       (["Tăng dữ liệu từ TRAIN của chính khách", "Được", "Không ra ngoài dự án"], OK),
       (["Model train trên Hydro (Auto_Label / hydro_sim)", "Không", "Hydro CC BY-NC-SA, không thương mại"], NO),
       (["Dữ liệu / model khách khác", "Không", "\"Client data is never pooled\""], NO)],
      [4.0, 2.2, 3.6], size=8)
para("Quyết ở ô 0 vì: train ở ô 12 chạy tự động (không dừng hỏi licence), licence gắn với hợp đồng khách, và khoá lại thì không ai "
     "lỡ nạp trọng số Hydro ở lần retrain sau.", size=9)

# ======================= 3. Ô 1 =======================
doc.add_page_break()
h("3. Ô 1 — Define class: Type · anchors · prompts")
para("**Đề bài:** \"Define class — Type, anchors, prompts\" (slide 1). Không đòi bảng đặc tả kỹ thuật (quyết định 7). Khuôn: FID-002 v1.0.", size=9.5)
table(["Trường", "Hydro cũ (có sẵn — CAL-RPT-022)", "Dự án mới (FID-002)", "Đề xuất bổ sung (V3)"],
      [["Định nghĩa lớp", "Table S1 chuyên gia: chữ + ngưỡng theo bề rộng sợi", "description 1 câu, tuỳ chọn",
        "**description bắt buộc**: là gì · không phải gì · ca biên"],
       ["Type", "Box xoay + mask + anomaly_id", "box | point (giả định, OPN-09)", "Giữ; mask + OBB luôn sinh ở ô 4"],
       ["anchors", "Bộ dữ liệu không có", "[] — khai, chưa dùng", "**3–5 ảnh mẫu dương + 1–3 ảnh âm khó, chỉ từ bể TRAIN**"],
       ["prompts", "Bộ dữ liệu không có; Auto_Label hỏi GPT bằng 1 câu chung \"defect\"", "Phase 1 dùng câu đầu", "Viết từ description; thử chỉ trên dev"],
       ["Mức độ", "2–3 mức / lớp", "Không có", "Không thêm (khách không có thang)"],
       ["Mã vật / miền", "anomaly_id · cáp / mặt / lượt", "independence_unit", "Xin unit_key + domain_key lúc nhận"],
       ["Phiên bản", "Sửa trực tiếp", "definition_version + 1 → cold start lại", "—"]],
      [1.3, 2.7, 2.4, 3.4], size=8)
para("Hydro cũ vs hydro_sim: **cùng dữ liệu**, khác cách dùng — Auto_Label dạy model cho Hydro; hydro_sim khai lại 7 lớp như lớp mới để chạy "
     "thử quy trình LineVue. ⚠ Tệp `project.yaml` của hydro_sim theo khuôn FID-002 **chưa viết**.", size=9)

# ======================= 4. Ô 2 =======================
h("4. Ô 2 — Build gold set: cổng của mọi đánh giá")
para("**Đề bài:** \"People label a small set; it is never trained on\" · \"Gold set scores every model, now and later\" (slide 1).", size=9.5)
table(["Phía sau cần gold để", "Không có gold thì"],
      [["Ô 5: chấm nháp → người quyết YES / NO", "**Không được YES** → lớp đi nhánh NO (đề xuất V3)"],
       ["Ô 3 / 4: so model", "Chỉ xem bằng mắt"],
       ["Ô 16: retrain giữ / bỏ", "Không quyết được, không thay model"]],
      [5.0, 4.8], size=8.5)
para("Gold chỉ chọn từ **bể ĐÁNH GIÁ** (FID-003 v1.2, FID-009 bước B), đóng băng bằng hash, chỉ FID-005 được đọc. Giữ bể ĐÁNH GIÁ từ ô 0 **không tốn gì**: "
     "cold start và Stage 1 không train. Lớp < 5 đơn vị: chỉ mô tả. Hydro: nhãn chuyên gia tập val đóng vai gold (G-579).", size=9)

# ======================= 5. Ô 3 =======================
doc.add_page_break()
h("5. Ô 3 / 8 — VLM finds items: thử song song, chọn theo dữ liệu (quyết định 27)")
para("**Đề bài:** \"Boxes or points. Qwen locally; GPT only if data is public\" (slide 1) — ràng buộc tối thiểu, không phải danh sách "
     "đóng. Mọi model dùng chung giao diện, ghi cùng tệp nháp, chấm cùng gold, chọn **theo lớp / miền** trên VAL.", size=9.5)
table(["Họ", "Ví dụ", "Cần nhãn?", "Bằng chứng Hydro"],
      [["VLM đóng", "GPT", "Không", "GPT-6: F1 gộp 74,4 (G-579) — chỉ dữ liệu công khai"],
       (["VLM mở tại chỗ", "Qwen3-VL 2B / 4B", "Không", "**Đang thử** · Qwen3-VL-2B 30,6 (số tạm) · Qwen2.5-3B 23,1"], HL),
       ["Detector từ vựng mở", "Grounding DINO, OWLv2", "Không", "GDINO chỉ chữ: P 9,4 % / R 8,6 % (lỗi nhỏ, 26 ảnh)"],
       ["Theo ảnh mẫu", "anchors", "Vài ảnh mẫu", "Gấp ~9 lần chỉ chữ (spike 26 ảnh)"],
       ["Detector có giám sát", "RF-DETR, YOLO", "Có (TRAIN)", "80,5 / 78,3 khi train đủ — hợp lỗi mảnh nhỏ, không phải zero-shot"]],
      [1.8, 2.0, 1.2, 4.8], size=8)
para("Điểm prompt: điểm VLM trả đi thẳng vào ô 4 (quyết định 23). Hydro: ô 3 là việc đang làm (EXP-001).", size=9)

# ======================= 6. Ô 4 =======================
h("6. Ô 4 / 9 — SAM 3 makes masks: mask + OBB, thử song song (quyết định 22–25, 28)")
para("**Đề bài:** \"Box prompt → mask → OBB\" (slide 1, 2). SAM 3 là gợi ý của slide; thiết kế cho phép đổi model bằng cấu hình.", size=9.5)
table(["Họ", "Ví dụ", "Bằng chứng Auto_Label (Hydro)"],
      [(["SAM nhắc bằng box / điểm", "**SAM 3 (tiếp theo)**, SAM 2 / 2.1", "SAM 2 tiny 0,447 ≈ SAM 2.1 0,445"], HL),
       ["SAM chất lượng cao", "HQ-SAM", "0,450"],
       ["Model học mask (cần nhãn)", "RF-DETR-Seg, Mask2Former", "Vết mảnh: spaced 0,75 vs SAM 0,47; Mask2Former tốt nhất 0,504"]],
      [2.4, 3.0, 4.4], size=8)
bullet("**Box và điểm** đều làm prompt được; chọn theo hình của từng dự đoán, không theo VLM.", size=9)
bullet("**OBB bắt buộc**, luôn tính từ mask → model nào cũng có; người chỉ sửa mask, OBB tự tính lại; chấm IoU xoay trên gold.", size=9)
bullet("**Không gộp mask** nhiều model (Auto_Label: +0,015, tốn 5×); chênh lệch giữa model dùng làm **cờ cho người duyệt**.", size=9)
bullet("SAM 3 cần xác nhận licence khoản 1.b.v theo từng dự án (FID-004 Q1).", size=9)

# ======================= 7. Ô 5 =======================
h("7. Ô 5 — Good enough? Chấm trên gold, người quyết")
para("**Đề bài:** \"Score the drafts on the gold set\" → YES (nháp VLM + SAM, người kiểm) / NO (người gán từ đầu). Chấm **mask (chính) + "
     "box + OBB** theo lớp, có khoảng tin cậy theo đơn vị (FID-005). Ngưỡng không đặt trước (OPN-04): người quyết, ghi lý do.", size=9.5)

# ======================= 8. Stage 1 =======================
doc.add_page_break()
h("8. Ô 7–11 — Stage 1 và AUTO-LABEL Stage 1")
para("**Đề bài:** next batch → VLM → SAM 3 → \"People verify — fix drafts in CVAT\" → \"Enough labels to train? e.g. [ ] images\" (slide 2).", size=9.5)
para("**Auto-label Stage 1:** model thắng ở ô 5 vẽ nháp (ô 8 + 9) cho lô ảnh **chỉ lấy từ bể TRAIN** → bước tự động trước người → người "
     "xác nhận (ô 10) → kho nhãn đã duyệt. Bước tự động (theo Auto_Label, quyết định 29):", size=9.5)
table(["Bước", "Làm gì", "Bằng chứng Auto_Label"],
      [["Hai tầng gợi ý", "Không bỏ đề xuất điểm thấp: MAIN / SUGGEST", "Recall 74 → 81 %, nhưng ~22 % gợi ý đúng (xoá rẻ hơn vẽ thêm)"],
       ["Cờ bất đồng", "≥ 2 model lệch nhau → gắn cờ", "Bắt 21 / 24 mask kém"],
       ["Hàng ưu tiên", "Có cờ → gần ngưỡng → còn lại → khung trống", "Đã chạy lượt thật 20 khung"],
       ["Xác nhận nhanh", "Chọn Đúng / Gần đúng / Sai / Không chắc", "Mục tiêu ~3–5 giây / mask (thiết kế CAL-FID-507, chưa đo); mẫu 12 mask: 8 Đúng, 4 Gần đúng"],
       ["An toàn", "Không đưa gold lên CVAT; không khung TEST; không tự chấp nhận", "—"]],
      [1.8, 4.0, 4.0], size=8)
para("**Ô 11 (quyết định 30):** ngưỡng \"đủ nhãn\" **linh động theo lớp** (đề xuất ≥ 50 ảnh đã duyệt **và** ≥ N đơn vị), đạt thì **tự "
     "train**; tắt được. Con số được hiệu chỉnh bằng mô phỏng K10 / K25 / K40 trên Hydro (CT-009).", size=9.5)

# ======================= 9. Stage 2 =======================
h("9. Ô 12–16 — Stage 2 và AUTO-LABEL Stage 2")
para("**Đề bài:** \"Train model v1 on all verified labels\" → model drafts → people verify → \"Retrain due? N new labels\" → "
     "\"Kept if better on the gold set\" (slide 2).", size=9.5)
bullet("**Ô 12:** train trên kho nhãn đã duyệt (= TRAIN), **không gold**; pretrain chỉ nguồn đã duyệt ở ô 0.", size=9.5)
bullet("**Ô 13 → 14 (auto-label Stage 2):** model riêng dự án — box RF-DETR / YOLO + mask RF-DETR-Seg / Mask2Former (dạng tuyến Auto_Label) "
       "vẽ nháp → cùng bước tự động → người xác nhận.", size=9.5)
bullet("**Ô 15–16:** đủ N nhãn mới → retrain; **chỉ giữ nếu tốt hơn trên gold**.", size=9.5)
bullet("**Kết thúc (V3, slide không ghi):** bàn giao kho nhãn (box + mask + OBB) + model dự án.", size=9.5)

# ======================= 10. Thứ tự thử =======================
doc.add_page_break()
h("10. Model thử song song và thứ tự thử hiện nay")
pic("figs/model_song_song.png", 9.4)
table(["#", "Việc (hydro_sim)", "Ô", "Trạng thái"],
      [["1", "Qwen3-VL-2B → chấm lại bằng code v2.0 → 4B; mốc = GPT-6 / RF-DETR / YOLO đã lưu", "3", "2B xong (số tạm 30,6)"],
       ["2", "Chia 3 tập theo FID-009, bỏ G-cân", "0", "Chờ Andy"],
       ["3", "SAM 3 (box + điểm), rồi so SAM 2 / 2.1", "4", "Chờ duyệt FID-004 + licence"],
       ["4", "Chấm mask + box + OBB, người quyết", "5", "Chấm box đã có (FID-001); chấm mask / OBB chưa viết"],
       ["5", "Mô phỏng \"đủ nhãn để train\"", "11–12", "CT-009"],
       ["6", "GPT ~50 ảnh LineVue (khi công khai)", "3", "Chờ dữ liệu LineVue"]],
      [0.3, 6.0, 0.8, 2.7], size=8.5)

# ======================= 11. Chờ Andy =======================
h("11. Cần Andy quyết")
for q in ["FID-009: tỉ lệ 70 / 15 / 15 theo đơn vị mỗi lớp (Q1) · Hydro dùng phép chia mới cân lớp (Q2) · bỏ G-cân (Q3)",
          "Chính sách pretrain (mục 2.4) · \"không có gold thì đi nhánh NO\" (mục 4) · description bắt buộc + anchors (mục 3)",
          "Duyệt lại FID-003 v1.2, FID-005 v1.1 (OBB chính thức); duyệt FID-004 v0.8; licence SAM 3 cho hydro_sim",
          "Cho viết FID-006 (Stage 1 + tự động trước người), FID-010 (model song song)",
          "Viết project.yaml hydro_sim theo FID-002 trước khi chạy lại GPU"]:
    bullet(q, size=9.5)
para("**Nguồn và mức tin:** slide James (V0) · FID-001…005, 009 (V0 đọc tệp) · số Hydro: LVL-DS-001 (V0), CAL-RPT-022 v1.1, CAL-FID-102 / 212 / "
     "502 / 507, CAL-EXP-001 / 002 / 031 / 063 / 064 / 066 / 067 (V1, Auto_Label chỉ đọc). Phần ghi V3 là đề xuất của Claude, chưa duyệt.",
     size=8.5, color="555555")

doc.save(OUT)
print("saved", OUT)
