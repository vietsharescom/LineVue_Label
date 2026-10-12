"""LVL-RPT-004 v0.4 — v0.3 + mục 2.3 "Vì sao chia dữ liệu theo hướng này" (FID-009 v0.5, LVL-CONS-016 / 017 / 018).
Chạy (trong thư mục báo cáo): python make_rpt_v04.py LVL-RPT-004_LUU_DO_DU_AN_v0.4.docx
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
ft.text = "LVL-RPT-004 v0.4 DRAFT · Lưu đồ dự án LineVue_Label — đề bài James + thiết kế LVL · 2026-10-11"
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
para("ID: LVL-RPT-004 | Version: v0.4 | Status: DRAFT | Date: 2026-10-11 | Owner: Andy Phan | Author: Claude", size=9, color="555555")
para("Báo cáo đi **theo đúng thứ tự các ô của lưu đồ** (số ô theo Andy, 0 → 16). Mỗi mục: **đề bài** (slide James, nguồn chính) → "
     "**thiết kế LVL** → **Hydro dùng thế nào** → **trạng thái**. Phần nào là đề xuất của Claude (chưa duyệt) ghi rõ **V3**.", size=9.5)
h("Tóm tắt — 8 điểm", 2)
for b in [
    "**Mọi dữ liệu vào ở ô 0.** Khách mới chỉ biết công ty / ngành, **chưa biết lớp** → ở ô 0 chỉ chia **bể TRAIN / bể ĐÁNH GIÁ theo "
    "đơn vị** (chống rò); **VAL (gold) / TEST** tách ở **ô 2** khi gán gold từng lớp (ngoại lệ: khách có ≥ 4 miền thì giữ một miền làm TEST ngay ở ô 0). "
    "Ba tập **không bao giờ trộn**. Vì sao cách này tốt hơn các cách khác: mục 2.3.",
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
       ["Mấy miền (thiết bị / tuyến / camera)?", "≥ 4 → giữ một miền làm TEST miền mới · 2–3 → chỉ khảo sát leave-one-domain-out", "3 cáp → chỉ khảo sát"],
       ["Đã có nhãn?", "0 → zero-shot · Có → thêm K-shot, tự train khi đủ", "Có (mô phỏng)"],
       ["Licence / hợp đồng?", "Thương mại → chỉ pretrain công khai; SAM 3 xác nhận khoản 1.b.v", "Nội bộ"],
       ["Lớp hiếm?", "Có → bể ĐÁNH GIÁ rộng hơn; chỉ bù bằng đơn vị chưa từng vào Stage 1", "bent / welded"],
       ["Tài nguyên?", "GPU 6 GB → chạy theo pha, model 2B / 4B", "RTX 2060"]],
      [2.4, 5.6, 1.8], size=8)
h("2.2 Chia dữ liệu: 3 tập không trộn, tách theo 2 bước (LVL-FID-009 v0.5, quyết định 21, 26)", 3)
pic("figs/quy_trinh_chia_khach_moi.png", 9.0)
table(["Tập", "Tách lúc nào (khách mới)", "Dùng ở ô", "Không được"],
      [(["① TRAIN", "Ô 0 — bể TRAIN ~70 % theo đơn vị (hash ổn định, lô sau không đổi)", "7–12; dev ở ô 3 (chọn prompt / ngưỡng / checkpoint); tham chiếu ô 4", "Dùng để chấm kết luận"], OK),
       (["② VAL = GOLD", "Ô 2 — từ bể ĐÁNH GIÁ, khi gán gold từng lớp (cân theo lớp)", "2 → 5, 16", "Train, chọn prompt / ngưỡng / checkpoint, k-fold"], HL),
       (["③ TEST", "Ô 2 — phần còn lại của bể ĐÁNH GIÁ; hoặc ô 0 nếu giữ cả một miền (≥ 4 miền)", "Xác nhận cuối; xem kết quả 1 lần / bản model", "Chọn bất cứ gì"], NO)],
      [1.3, 4.2, 2.0, 2.3], size=8)
para("Tỉ lệ **mục tiêu ≈ 70 / 15 / 15 tính trên số đơn vị của từng lớp**, không trên số khung, và **không bảo đảm** — lệch thì báo số thật "
     "(FID-009 Q1, mặc định khai lại được trong project.yaml). Lớp hiếm thiếu đơn vị: chỉ được bù bằng đơn vị **chưa từng vào lô Stage 1** "
     "(trước lượt train đầu); không có thì báo REPORTABLE_LOW_N. Kiểm rò bằng code trước mọi lần chấm / train.", size=9)

# ---- 2.3 Vì sao chia theo hướng này (Andy #159) ----
h("2.3 Vì sao chia dữ liệu theo hướng này — lý do, ví dụ, dẫn chứng", 3)
para("**Ràng buộc của đề bài** quyết định gần hết lựa chọn: khách giao ảnh với **0 nhãn**; lớp khai **dần dần** (\"Classes join the loop at "
     "different times\"); gold \"**never trained on**\" và \"scores every model, now and later\"; Stage 1 nhận ảnh theo **từng lô** "
     "(\"Next batch of client images\"); model mới \"**kept if better on the gold set**\" (slide 1–2). Cách chia phải đúng với cả năm điều "
     "này cùng lúc. Bảng dưới so các cách chia thường gặp với cách LVL chọn.", size=9.5)
table(["Cách chia", "Vấn đề", "Ví dụ / dẫn chứng", "Kết luận"],
      [(["Ảnh ngẫu nhiên 70 / 15 / 15", "Ảnh cùng một lỗi (khung liền nhau) rơi vào cả train lẫn test → điểm đẹp giả",
         "Hydro: **100 %** lỗi trong test đã có ở train (CAL-RPT-022 §8.3, V1)", "Loại"], NO),
       (["Theo video / lượt quét", "Một lỗi xuất hiện ở nhiều video / lượt → vẫn rò",
         "Hydro: rò **67 %** (video) · **90 %** (lượt quét) (CAL-RPT-022 §8.3)", "Loại"], NO),
       (["Theo đơn vị (lỗi vật lý), không cân lớp", "Hết rò nhưng lớp hiếm lệch hẳn về một tập",
         "Hydro v0.2: rò **0 %** nhưng bent strand **6 / 1 / 8** lỗi, welded chỉ **1** lỗi ở test (CAL-FID-102 v0.2, CAL-RES-021)", "Không đủ"], None),
       (["Chia một lần theo lớp ngay khi nhận", "Lúc nhận ảnh **chưa có nhãn** → không biết lớp nào để cân",
         "Đề bài: khách mới 0 nhãn, lớp đến sau (slide 1). Đề xuất này đã bị loại ở LVL-CONS-016", "Không làm được"], NO),
       (["Đợi gán nhãn xong rồi mới chia", "Người đã xem / sửa nháp Stage 1 trên chính ảnh sẽ làm gold → gold \"sao chép\" nháp, điểm cao giả",
         "Slide: gold (ô 2) có **trước** Stage 1 (ô 7). LVL-CONS-018: Grok Q2a, GPT P0-2", "Loại"], NO),
       (["**LVL: 2 bước** — A theo đơn vị lúc nhận, B cân theo lớp khi gán gold", "Đáp ứng cả 5 ràng buộc; giá trị phải trả: bể ĐÁNH GIÁ giữ 30 % đơn vị",
         "Hydro chia lại theo đơn vị trong từng lớp: bent strand 5 / 1 / 6 → **8 / 2 / 2** (CAL-RPT-022 Annex A, V1)", "**Chọn**"], OK)],
      [2.0, 2.8, 3.8, 1.2], size=8)
para("**Từng chi tiết của thiết kế và lý do** (FID-009 v0.5; S1–S9 là các sửa sau 3 lượt phản biện LVL-CONS-016 / 017 / 018):", size=9.5)
table(["Chi tiết", "Lý do", "Ví dụ"],
      [["Chia theo **đơn vị**, nhóm liên thông đi cùng", "Rò do đơn vị chia, không do tỉ lệ (bảng trên)",
        "Ảnh chứa lỗi U1 + U2 → cả hai cùng một tập"],
       ["Gán bể bằng **hash** đơn vị, không bốc ngẫu nhiên", "Stage 1 nhận ảnh theo lô; lô mới **không được làm đổi** chỗ đơn vị cũ",
        "Lô 2 có thêm ảnh của lỗi U7 (đã ở TRAIN) → vẫn TRAIN; lỗi mới U9 → hash quyết"],
       ["Bể ĐÁNH GIÁ **30 %**, không 15 + 15 ngay", "Lớp hiếm cần đủ đơn vị để còn chia đôi VAL / TEST khi có nhãn",
        "Lớp 15 đơn vị: 30 % ≈ 4–5 đơn vị → 2 VAL / 2 TEST; 15 % chỉ còn ≈ 2 → một tập trống"],
       ["Cân theo lớp **khi gán gold** (bước B), lớp hiếm trước", "Lớp đến lúc khác nhau; chỉ lúc có nhãn mới biết đơn vị nào có lớp nào",
        "Lớp A tuần 1, lớp B tuần 3 → B phân tầng trên phần chưa gán; đơn vị đã khoá cho A **không đổi**"],
       ["70 / 15 / 15 là **mục tiêu**, báo lệch (S5)", "Không chuyển đơn vị chỉ để đẹp tỉ lệ; lệch là sự thật cần thấy", "Lớp B lệch 9 / 3 / 1 → ghi trong split_report"],
       ["Chỉ chuyển đơn vị **chưa từng vào Stage 1** (S3)", "\"Chưa train\" ≠ \"chưa tiếp xúc\": cùng một người sửa nháp rồi gán gold",
        "Đơn vị U3 đã sửa nháp ở lô 1 → **cấm** đưa sang gold"],
       ["k-fold **chỉ trên TRAIN** (S4)", "VAL = gold; k-fold trên TRAIN + VAL sẽ train trên gold, trái \"never trained on\"",
        "Lỗi này có ở FID-009 v0.4; GPT phát hiện (LVL-CONS-018 Q5)"],
       ["Ngưỡng / prompt / checkpoint chọn trên **dev** (S1)", "Gold chọn gì thì thành tập luyện, điểm lạc quan", "Thử 3 câu prompt → chấm trên dev, không trên gold"],
       ["≥ 4 miền giữ 1 miền làm TEST; 2–3 miền chỉ khảo sát (S6)", "Ít miền mà bỏ hẳn một miền → TRAIN mất 33–50 % dữ liệu và mất cả miền đó",
        "Hydro 3 cáp → chỉ leave-one-domain-out để khảo sát"],
       ["Lớp < 5 đơn vị: gold theo quy tắc chọn mẫu, TEST được trống (S7)", "\"Mỗi lớp có gold\" ≠ \"mọi đơn vị vào gold\" (Andy)",
        "2 / 2 đơn vị trúng → KTC 95 % ≈ **15,8 %–100 %** (V0 tính lại) → chỉ mô tả"],
       ["Xem kết quả TEST **1 lần / bản model** (S8)", "Dùng lại một tập để chọn nhiều lần thì kết quả lạc quan dần (Dwork et al., The Reusable Holdout, Science 2015 — V2)",
        "Bản v2 xem TEST → sửa prompt → lần chấm sau ghi \"không còn độc lập\""],
       ["Vùng đệm độ giống phải **hiệu chỉnh**, chưa hiệu chỉnh thì tắt (S9)", "Ảnh gần trùng làm sai đánh giá; ngưỡng cố định của dự án khác không chắc hợp",
        "Auto_Label: gộp bắc cầu tạo nhóm **209 khung** (CAL-FID-102 §12.4, V1); CIFAR có ảnh gần trùng giữa train / test (V2)"]],
      [2.6, 3.9, 3.3], size=7.8)
para("**Giới hạn — vì sao nói \"tốt nhất\" có điều kiện:** đây là cách tốt nhất **trong các cách đã so, dưới 5 ràng buộc của đề bài**, "
     "không phải chuẩn duy nhất (GroupKFold của scikit-learn chỉ giải phần \"không chia nhóm ra hai phía\", không giải phần nhãn đến dần). "
     "Các số mặc định (70 / 30, ½ / ½, 5 khung, ≥ 4 miền) là **luật vận hành đề xuất**, không phải chuẩn thống kê — khai lại trong "
     "project.yaml khi biết dữ liệu khách. \"Với ít miền, kết quả của một miền đơn lẻ không đủ để kết luận khả năng tổng quát hóa trên các "
     "miền khác.\" (Andy). Phản biện: Pilot, Grok, GPT (LVL-CONS-018 — 36 ý, đối chiếu từng ý với tệp thật).", size=9)

h("2.4 Hydro: khách giả, và là dẫn chứng vì sao phải chia đúng từ đầu", 3)
para("Hydro có nhãn sẵn nên tách đủ 3 tập ngay. Nhưng phép chia Hydro đang dùng (v0.2, cả Auto_Label lẫn gói LVL-DS-001) tính "
     "70 / 15 / 15 **theo số khung**, không cân lớp → lệch nặng (CAL-RPT-022 v1.1, V1):", size=9.5)
pic("figs/hydro_split_imbalance.png", 9.2)
table(["Chia theo", "Lỗi trong test đã có ở train (rò)"],
      [["Ảnh ngẫu nhiên", "100 %"], ["Video", "67 %"], ["Lượt quét", "90 %"], ["Lỗi vật lý (đúng)", "0 %"]], [6.0, 3.8], size=8.5)
para("**Bài học:** đơn vị chia quyết định rò rỉ; tỉ lệ phải tính theo đơn vị trong từng lớp; chia sai thì về sau phải chia lại và mọi "
     "số cũ không còn so được. **Hydro trong LVL:** phép chia cũ chỉ để hiệu chuẩn (tái lập số Auto_Label); kết luận theo lớp dùng phép "
     "chia mới cân lớp (chờ Andy — FID-009 Q2); G-cân (trộn val + test) bỏ.", size=9)
h("2.5 Nguồn pretrain — quyết ở ô 0, dùng ở ô 12 (đề xuất V3, chờ Andy)", 3)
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
       ["2", "Chia 3 tập theo FID-009, bỏ G-cân", "0", "FID-009 v0.5 chờ duyệt (S6–S8 Andy đã chốt)"],
       ["3", "SAM 3 (box + điểm), rồi so SAM 2 / 2.1", "4", "Chờ duyệt FID-004 + licence"],
       ["4", "Chấm mask + box + OBB, người quyết", "5", "Chấm box đã có (FID-001); chấm mask / OBB chưa viết"],
       ["5", "Mô phỏng \"đủ nhãn để train\"", "11–12", "CT-009"],
       ["6", "GPT ~50 ảnh LineVue (khi công khai)", "3", "Chờ dữ liệu LineVue"]],
      [0.3, 6.0, 0.8, 2.7], size=8.5)

# ======================= 11. Chờ Andy =======================
h("11. Cần Andy quyết")
for q in ["Duyệt FID-009 v0.5 (S1–S9; S6 / S7 / S8 đã chốt) → Q1 tỉ lệ mục tiêu · Q2 Hydro phép chia mới cân lớp · Q3 bỏ G-cân",
          "Chính sách pretrain (mục 2.5) · \"không có gold thì đi nhánh NO\" (mục 4) · description bắt buộc + anchors (mục 3)",
          "Duyệt lại FID-003 v1.2, FID-005 v1.1 (OBB chính thức); duyệt FID-004 v0.8; licence SAM 3 cho hydro_sim",
          "Cho viết FID-006 (Stage 1 + tự động trước người), FID-010 (model song song)",
          "Viết project.yaml hydro_sim theo FID-002 trước khi chạy lại GPU"]:
    bullet(q, size=9.5)
para("**Nguồn và mức tin:** slide James (V0) · FID-001…005, 009 v0.5 (V0 đọc tệp) · LVL-CONS-016 / 017 / 018 (V0) · số Hydro: LVL-DS-001 (V0), "
     "CAL-RPT-022 v1.1, CAL-FID-102 / 212 / 502 / 507, CAL-EXP-001 / 002 / 031 / 063 / 064 / 066 / 067 (V1, Auto_Label chỉ đọc) · "
     "Dwork et al. 2015, CIFAR near-duplicates, scikit-learn GroupKFold (V2 — do GPT dẫn, Claude chưa mở link). "
     "Phần ghi V3 là đề xuất của Claude, chưa duyệt.", size=8.5, color="555555")

doc.save(OUT)
print("saved", OUT)
