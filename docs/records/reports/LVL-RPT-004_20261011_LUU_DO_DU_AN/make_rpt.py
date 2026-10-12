"""LVL-RPT-004 — báo cáo phân tích lưu đồ dự án v2 (Word).
Chạy: python make_rpt.py figs/luu_do_v2.png LVL-RPT-004_LUU_DO_DU_AN_v0.2.docx (cần figs/hydro_split_imbalance.png, figs/quy_trinh_chia_khach_moi.png từ fig_split.py)"""
import sys
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FIG, OUT = sys.argv[1], sys.argv[2]
import os
FIGDIR = os.path.dirname(FIG)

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
footer.text = "LVL-RPT-004 v0.2 DRAFT · Lưu đồ dự án v2 — đề bài James + thiết kế LVL + dữ liệu vào · 2026-10-11"
footer.runs[0].font.size = Pt(8)
footer.runs[0].font.color.rgb = RGBColor(0x77, 0x77, 0x77)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_runs(p, text, bold=False, italic=False, size=None, color=None):
    # **x** = đậm
    text = text.replace("`", "")
    for i, part in enumerate(text.split("**")):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)


def para(text, bold=False, italic=False, size=None, color=None, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    add_runs(p, text, bold, italic, size, color)
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    add_runs(p, text)


def table(headers, rows, widths, size=8.5, head_fill="1F3A5F"):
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
        for i, v in enumerate(row):
            cells[i].text = ""
            lines = v.split("\n")
            for j, line in enumerate(lines):
                p = cells[i].paragraphs[0] if j == 0 else cells[i].add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                add_runs(p, line, size=size)
            if fill:
                shade(cells[i], fill)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


DATA_FILL = "EEE5F8"
NO_FILL = "FBE3E1"

# ---------------- trang 1 ----------------
doc.add_heading("LVL-RPT-004 — Lưu đồ dự án v2: đề bài James + thiết kế LVL + dữ liệu vào", level=1)
para("ID: LVL-RPT-004 | Version: v0.2 | Status: DRAFT | Date: 2026-10-11 | Owner: Andy Phan | Author: Claude", size=9,
     color="555555")
para("**Mục đích.** Một lưu đồ duy nhất cho dự án LineVue_Label: giữ nguyên luồng 3 slide của James (đánh số ô 0–16 "
     "theo Andy), thêm **lớp thiết kế LVL** — FID nào làm ô nào, trạng thái — và **làn dữ liệu vào**: dữ liệu nào vào "
     "ô nào, để làm gì. Trả lời các câu Andy hỏi 2026-10-11: Hydro vào ở đâu (ô 3 hay ô 16?), khung train Hydro ở đâu, "
     "`hydro_sim` khác Hydro thế nào, khai báo lớp mới khác Hydro cũ thế nào.")
para("**Nguồn và mức tin.** Luồng ô 0–16 + làn E: 3 slide James (`docs/records/source/20261009_james_slides/`, V0). "
     "Thiết kế: FID-001…005, SRS v0.3, SOFTWARE_ARCHITECTURE v0.2 (V0 đọc tệp). Số dữ liệu Hydro: thẻ LVL-DS-001 "
     "(V0 đếm 2026-10-11); 433 khung train đủ mask: Auto_Label CAL-EXP-031 (V1). Phần Claude vẽ thêm ngoài slide "
     "(ô 0 dạng hộp, kho nhãn, vòng 'model đang dùng', làn D) là **diễn giải**, không phải yêu cầu mới.")
para("**Kết luận nhanh.**", after=2)
bullet("**(v0.2) Dữ liệu khách mới — chỉ biết công ty, ngành, chưa biết lớp — có quy trình chia riêng hai bước** (mục 6): chia theo "
       "đơn vị + giữ miền mới ngay lúc nhận; cân theo lớp khi gán gold. **Hydro là dẫn chứng** (mục 7): chia theo số khung làm "
       "bent strand 5 / 1 / 6 lỗi — một nửa dồn vào test.")
bullet("**Ba tập riêng, KHÔNG TRỘN — nhưng KHÔNG chia đủ 3 tập ngay từ đầu** (sửa theo Andy #132): lúc nhận dữ liệu **chưa biết lớp**, "
       "nên ở ô 0 chỉ khoá **bể TRAIN / bể ĐÁNH GIÁ theo đơn vị** (chống rò); **VAL (gold) và TEST** chỉ tách **khi người gán gold "
       "từng lớp ở ô 2** (cân theo lớp). Ngoại lệ: **TEST miền mới** tách ngay ở ô 0 nếu khách có ≥ 2 miền (biết từ metadata); "
       "**Hydro** có nhãn sẵn nên tách đủ 3 tập ngay (train 2.514 · val 579 · test 790). Chi tiết mục 0 và mục 6.")
bullet("**Hydro chủ yếu nằm ở ô 0 → 5 (cold start).** Gold (validation) chỉ để chấm: ô 2 → ô 5 (và ô 16 sau này).")
bullet("**Hydro dùng để làm gì?** Chưa có dữ liệu LineVue, nên Hydro **đóng vai một khách giả** (`hydro_sim`) để **chạy thử cả quy trình** "
       "và **đo** model — **không** dùng để dạy model cho khách (không làm pretrain ở ô 12 / 16). Cụ thể: vào ở **ô 0** như một dự án; "
       "nhãn chuyên gia val **đóng vai gold** ở ô 2; ảnh đưa cho Qwen / GPT **tìm vật** ở ô 3 (đang đo, EXP-001); box đưa cho SAM 3 "
       "**vẽ mask** ở ô 4; **chấm** ở ô 5. Tuỳ chọn: nhãn train Hydro dùng **mô phỏng** \"bao nhiêu nhãn là đủ để train\" (ô 11–12) "
       "— chỉ để ra con số tham khảo, model đó không giao khách.")
bullet("**Khung train Hydro (2.514)** chia 3 việc: ① **dev 20 khung → ô 3** (kiểm thang toạ độ / prompt, không chấm); "
       "② **433 khung đủ mask → ô 4 tầng (a)** (trần chất lượng SAM 3 khi box đúng); ③ **K10 / K25 / K40 × 3 seed → "
       "mô phỏng Stage 2** (CT-009). Train **không bao giờ** vào gold.")
bullet("**Cấm:** Hydro / trọng số train trên Hydro làm pretrain cho model LineVue (ô 12 / 16) — slide 1 *\"Client data is "
       "never pooled\"* + licence Hydro CC BY-NC-SA (không thương mại).")
bullet("**`hydro_sim` = cùng dữ liệu Hydro**, chỉ khác cách dùng: khai như một khách LineVue mới theo luật slide 1.")

# ---------------- lưu đồ ----------------
doc.add_page_break()
doc.add_heading("1. Lưu đồ dự án v2", level=2)
doc.add_picture(FIG, width=Inches(6.9))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Làn D (tím) = dữ liệu vào, thiết kế LVL. Làn A–C = slide 1–2, số ô theo Andy. Làn E = slide 3 (Phase 1). "
     "Khung xanh ngọc dưới mỗi ô = FID làm ô đó + trạng thái. Chữ đỏ = điều cấm.", italic=True, size=8.5, color="555555")

# ---------------- ba tập ----------------
doc.add_page_break()
doc.add_heading("0. Ba tập riêng, không trộn — tách theo 2 bước (Andy 2026-10-11, sửa #132)", level=2)
para("Andy: *\"gold là validation thì làm sao để train. Vậy thì tách từ đầu: khách phải có 3 tập riêng: TRAIN, GOLD "
     "(validation), TEST. Không được trộn.\"* Slide 1: gold *\"is never used for training\"*. Thiết kế đã duyệt khớp ý này: "
     "FID-003 v1.0 (`gold_role` = `decision` / `holdout`, D1 / ADD-05) — mục này gọi tên rõ thành 3 tập. **Lưu ý (Andy #132):** "
     "\"không trộn\" **không có nghĩa** chia đủ 3 tập lúc nhận — khi đó chưa có thông tin lớp để chia VAL / TEST; cột \"Tách lúc nào\" "
     "dưới đây ghi rõ.", size=9)
table(["Tập", "Tách lúc nào (khách mới)", "Dùng ở ô", "Được làm", "KHÔNG được làm", "Hydro (hydro_sim)"],
      [
          (["**① TRAIN**", "**Ô 0** — bể TRAIN theo đơn vị (hash)", "3 (dev), 4 (a), 7–12", "Thử prompt / thang toạ độ (dev); đo trần SAM 3; train model ô 12",
            "Dùng để chấm kết luận", "train 2.514 khung"], DATA_FILL),
          (["**② GOLD = VALIDATION**", "**Ô 2** — từ bể ĐÁNH GIÁ, khi gán gold từng lớp (cân theo lớp)", "2 → 5, 16", "Chấm nháp, so model, người quyết YES / NO, retrain giữ / bỏ",
            "Train; chọn prompt / ngưỡng", "val 579 khung (G-579)"], DATA_FILL),
          (["**③ TEST (holdout)**", "**Ô 2** — nửa còn lại của bể ĐÁNH GIÁ theo lớp; **hoặc ô 0** nếu giữ cả một miền", "5 / 16 — chỉ xác nhận cuối", "Mở **một lần** theo lịch định trước, báo số",
            "Chọn bất cứ gì; mở nhiều lần", "test 790 khung"], DATA_FILL),
      ], [1.3, 2.2, 1.2, 2.0, 1.6, 1.5], size=8)
para("**Cách chia — LVL-FID-009 v0.4: hai bước.** Ô 0: gán **bể** (TRAIN / ĐÁNH GIÁ) ngay khi nhận ảnh, bằng hash ổn định của đơn vị (lô sau không làm đổi bể cũ), `split_manifest` bất biến, kiểm rò bằng code trước mọi lần chấm / train. Ô 2: tách VAL / TEST trong bể ĐÁNH GIÁ theo lớp; gold chỉ chọn trong `val`, holdout chỉ trong `test`. Theo **đơn vị độc lập** (Hydro: lỗi vật lý; khách không khai → video / lượt chụp), "
     "nhóm liên thông đi cùng nhau — một đơn vị chỉ thuộc **một** tập. Hydro: dùng nguyên bảng chia của bộ dữ liệu "
     "(LVL-DS-001, kiểm V0: 0 khung sai tập).", size=9)
para("⚠ **Chỗ đang trái luật 3 tập: G-cân** (EXP-001) lấy khung từ **cả val và test** (442 khung, Andy duyệt Q7 / quyết định "
     "15 trước khi có luật này). Đề xuất: **G-579 (val) = GOLD**, **test 790 = TEST** khoá lại; G-cân bỏ, hoặc dựng lại "
     "**chỉ từ val** (lớp ít — vd bent strand — có thể < 5 đơn vị → chỉ mô tả). Cần Andy chọn trước khi chạy lại GPU.",
     size=9, color="C0392B")

# ---------------- bảng từng ô ----------------
doc.add_page_break()
doc.add_heading("2. Từng ô: đề bài → thiết kế → dữ liệu vào", level=2)
table(["Ô", "Đề bài James (slide)", "Thiết kế LVL (FID · trạng thái)", "hydro_sim (mô phỏng)", "LineVue thật"],
      [
          ["0 · Dự án mới", "\"Runs once per class, per project. Client data is never pooled\" (slide 1)",
           "FID-002 v1.0 ✓ — `project_id`, `ProjectStore` cô lập thư mục", "Dự án `hydro_sim` riêng",
           "Dự án `linevue_<khách>` riêng"],
          ["1 · Define class", "\"Type, anchors, prompts\"", "FID-002 v1.0 ✓ — khuôn khai lớp (mục 4)",
           "7 lớp Hydro khai như lớp mới", "Khách / người khai N lớp"],
          ["2 · Build gold set", "\"People label a small set; never trained on\"",
           "FID-003 v1.0 ✓ — gold theo đơn vị, đóng băng hash, chỉ FID-005 đọc",
           "G-579 (val) + G-cân 442 (val + test): nhãn chuyên gia đóng vai người gán", "Người gán trong CVAT; cỡ OPN-05"],
          ["3 · VLM finds items", "\"Boxes or points. Qwen locally; GPT only if data is public\"",
           "FID-001 v2.0 ✓ — EXP-001 đang đo (2B xong, số tạm; 4B chưa)",
           "784 khung ảnh đo + dev 20 khung train", "Qwen tại chỗ; GPT chỉ nếu công khai (OPN-01)"],
          ["4 · SAM 3 makes masks", "\"Box prompt → mask → OBB\"",
           "FID-004 v0.5 nháp — `Sam3TrackerModel`, prompt box + điểm (quyết định 23), cổng licence (Q1); so SAM 2 / 2.1 (quyết định 22)",
           "Tầng (a): 433 khung train đủ mask · tầng (b): box Qwen trên gold", "Box VLM của lô"],
          ["5 · Good enough?", "\"Score the drafts on the gold set\"", "FID-005 v1.0 ✓ (v1.1 nháp: OBB chính thức) — chấm mask + box + OBB, người quyết YES / NO",
           "Chấm trên gold Hydro", "Chấm trên gold LineVue; ngưỡng OPN-04"],
          ["6.1 / 6.2 · YES / NO", "YES: VLM + SAM 3 draft · NO: people label from scratch",
           "FID-002 sự kiện STAGE1_WITH_DRAFTS / FROM_SCRATCH", "—", "Người quyết"],
          ["7–10 · Stage 1", "Next batch → VLM → SAM 3 → people verify in CVAT",
           "Dùng lại FID-001 / 004; FID-006 (CVAT) **chưa viết**", "(không chạy — Hydro đã có nhãn)",
           "Lô ảnh mới của khách"],
          ["11 · Enough labels?", "\"e.g. [ ] images\" (để trống)", "OPN-02 · CT-009",
           "③ K10/25/40 → mô phỏng 'bao nhiêu là đủ'", "Người quyết theo số CT-009"],
          ["12–13 · Train v1 · drafts", "\"Train model v1 on all verified labels\"", "FID-007 **chưa viết**",
           "Chỉ mô phỏng nội bộ (tuỳ chọn)", "Train trên nhãn đã duyệt, không gold; pretrain công khai"],
          ["14–16 · verify · retrain", "\"N new labels\" · \"Kept if better on the gold set\"",
           "FID-007 + chấm FID-005; OPN-03", "—", "Retrain chỉ giữ nếu tốt hơn trên gold"],
          ["P1-1 / P1-2 / P1-3", "Slide 3: GPT ~50 ảnh · Qwen tại chỗ + so box · pipeline 1 người",
           "SRS-P1-001…007; P1-2 = EXP-001; FID-008 chưa viết", "P1-2 đang đo trên hydro_sim",
           "P1-1 chờ dữ liệu LineVue"],
      ], [1.25, 2.1, 2.35, 2.1, 2.0], size=8)

# ---------------- dữ liệu vào ----------------
doc.add_heading("3. Dữ liệu vào ở đâu, làm gì (làn D)", level=2)
table(["Phần dữ liệu", "Số lượng (nguồn)", "Vào ô", "Làm gì", "Không được làm"],
      [
          (["**Hydro — G-579** (val)", "579 khung · 441 box (EXP-001, V0)", "2 → 5", "Gold: chấm nháp, so với số Auto_Label",
            "Chọn prompt / ngưỡng; train"], DATA_FILL),
          (["**Hydro — G-cân** (val + test) ⚠", "442 khung · 382 có lỗi + 60 sạch (V0)", "2 → 5",
            "**Trộn val + test — trái luật 3 tập** (mục 0) → chờ Andy", "Chọn prompt / ngưỡng; train"], NO_FILL),
          (["**Hydro — TEST**", "790 khung (LVL-DS-001)", "5 / 16 (xác nhận cuối)", "Khoá; mở một lần theo lịch",
            "Chọn bất cứ gì"], DATA_FILL),
          (["**Hydro — ảnh đo**", "784 khung = G-579 ∪ G-cân", "3 (và 4 tầng b)",
            "Đưa ảnh (không nhãn) cho Qwen / SAM 3", "Đưa nhãn gold vào model"], DATA_FILL),
          (["**Hydro — train ① dev**", "20 khung (15 lỗi + 5 sạch)", "3", "Kiểm thang toạ độ, thử prompt",
            "Báo như kết quả chấm"], DATA_FILL),
          (["**Hydro — train ② có mask**", "433 khung đủ mask (CAL-EXP-031, V1)", "4 tầng (a)",
            "Trần chất lượng SAM 3 khi box đúng", "Gộp với số gold"], DATA_FILL),
          (["**Hydro — train ③ K-shot**", "K10 / K25 / K40 × 3 seed (79 / 194 / 303 khung, s0)", "11–12 (mô phỏng)",
            "Đo 'bao nhiêu nhãn là đủ để train' (CT-009)", "Giao model cho khách"], DATA_FILL),
          (["Hydro — excluded", "915 khung (LVL-DS-001)", "—", "Không dùng", "—"], None),
          (["**LineVue thật**", "Chưa có (OPN-01); Phase 1 ~50 ảnh", "0 → mọi ô", "Dự án thật của khách",
            "Gộp với Hydro / dự án khác; GPT nếu không công khai"], None),
          (["**Pretrain cho LineVue**", "—", "12 / 16", "Chỉ trọng số **công khai** của nhà phát triển model",
            "**Trọng số train trên Hydro** (slide 1 + CC BY-NC-SA)"], NO_FILL),
      ], [1.85, 2.25, 1.0, 2.5, 2.2], size=8)

# ---------------- gold chỉ để chấm ----------------
doc.add_heading("3b. Gold (validation) — chỉ để chấm: nằm ở đâu", level=2)
para("Trên lưu đồ: **đường vàng nét đứt ô 2 → ô 5** và nhãn **\"chấm trên GOLD ô 2\" ở ô 16**. Slide 1: *\"Gold set scores "
     "every model, now and later. It is never used for training.\"*", size=9)
table(["Ô", "Gold làm gì", "Cơ chế ép (đã duyệt)", "hydro_sim"],
      [
          ["2 · Build gold set", "Tạo + kiểm + **đóng băng** (hash, phiên bản)", "FID-003 v1.0 §3.3, GOLD_READY",
           "G-579 (val) + G-cân (val + test)"],
          ["3, 4 · VLM, SAM 3", "Chỉ nhận **ảnh**, không nhận nhãn gold", "Nhãn gold chỉ đọc qua `read_for_scoring`",
           "784 khung ảnh đo"],
          ["5 · Good enough?", "**Chấm** nháp (3 + 4) trên gold → người quyết YES / NO", "FID-005 v1.0; `gold_role = decision`",
           "Đang chấm 2B (số tạm)"],
          ["16 · Retrain", "**Chấm** model mới vs cũ; chỉ giữ nếu tốt hơn", "FID-005 + FID-007 (chưa viết)", "—"],
          (["12 · Train / chọn prompt / chọn ngưỡng", "**KHÔNG BAO GIỜ** dùng gold", "FID-007 kiểm hash ảnh + đơn vị gold "
            "trước train; `ProjectStore` chặn đọc `gold/`", "Train chỉ từ khung train"], NO_FILL),
      ], [2.0, 2.9, 3.0, 1.9], size=8)

# ---------------- ô 2 là cổng (v0.2, #124) ----------------
doc.add_heading("3c. Ô 2 Build gold set là CỔNG: không có gold thì không đánh giá được gì phía sau", level=2)
para("Slide 1: *\"Gold set scores every model, now and later\"* — mọi phán quyết phía sau đều **đo trên gold**. Thiếu gold thì "
     "các ô đó **không có thước**, nên không được phép kết luận. Thiết kế đã duyệt ép điều này bằng **trạng thái lớp** "
     "(FID-002 v1.0 §3.2: DEFINED → **GOLD_READY** → DRAFTED → SCORED; chuyển khác bị từ chối).", size=9)
table(["Ô / việc phía sau", "Cần gold để làm gì", "Không có gold thì"],
      [
          ["5 · Good enough?", "Chấm nháp VLM + SAM (mask, box, OBB) → người quyết YES / NO", "**Không chấm được → không được YES**; "
           "lớp đi nhánh **NO** (người gán từ đầu ở Stage 1) — đề xuất V3"],
          ["3, 4 · chọn VLM / SAM", "So Qwen vs GPT, SAM 3 vs SAM 2 (quyết định 22) cùng thước", "Chỉ xem bằng mắt, không có số"],
          ["12 · Train model v1", "Biết model đầu tiên có dùng được không", "Train được nhưng không biết tốt hay xấu"],
          ["16 · Retrain", "*\"Kept only if better on the gold set\"*", "**Không quyết được giữ / bỏ** → không được thay model"],
          ["Báo cáo cho khách", "Số đo có khoảng tin cậy theo đơn vị", "Không có số để bàn giao"],
      ], [2.2, 3.6, 4.0], size=8)
para("**Vì sao phải chia dữ liệu ngay từ đầu (ô 0, FID-009) — kể cả khi ít dữ liệu:**", size=9, after=1)
table(["Rủi ro khi ít dữ liệu", "Nếu KHÔNG chia sớm", "Chia sớm (bể ĐÁNH GIÁ ~30 % theo đơn vị ở ô 0) giải quyết thế nào"],
      [
          ["Gold bị thiếu", "Stage 1 lấy hết ảnh để gán / train, gold còn lại quá ít hoặc rơi vào lớp phổ biến",
           "Bể ĐÁNH GIÁ **giữ chỗ trước** cho VAL + TEST; Stage 1 chỉ lấy lô từ bể TRAIN"],
          ["Rò rỉ", "Cùng một vật / lỗi ở cả train và gold (khung liền nhau, nhiều lượt quay) → điểm đẹp giả",
           "Chia theo **đơn vị**, hash ổn định, nhóm liên thông đi cùng, đệm khung → **0 rò** theo cấu trúc (Hydro: 0 %, RPT-022 §8.3)"],
          ["Lớp hiếm", "Ngẫu nhiên dồn lớp hiếm vào một tập (Hydro bent strand 5 / 1 / 6)",
           "Bước B cân theo lớp: TEST ≥ 1, lớp hiếm trước; **chuyển đơn vị TRAIN → ĐÁNH GIÁ được, trước lượt train đầu**"],
          ["\"Mất\" dữ liệu train", "Lo giữ 30 % làm ít dữ liệu học",
           "**Cold start và Stage 1 không train** (VLM / SAM zero-shot) → giữ chỗ lúc đầu **không tốn gì**; train chỉ bắt đầu ở ô 12"],
          ["Quá ít để kết luận", "Báo số theo lớp từ 1–2 mẫu như thật",
           "< 5 đơn vị / lớp (luật tạm, FID-003 D3) → **REPORTABLE_LOW_N**, chỉ mô tả; kiểm định chéo theo nhóm trên TRAIN + VAL, "
           "**không mượn TEST**"],
          ["Chia lại về sau", "Mọi số cũ hết so được (Auto_Label phải đổi phép chia sau hàng loạt thí nghiệm)",
           "Khoá tỉ lệ + salt sau lô đầu; đổi = chia lại có ghi sự kiện, Andy duyệt"],
      ], [1.6, 3.6, 4.6], size=8)
# ---------------- ô 3 ngân hàng model (v0.2, #125) ----------------
doc.add_heading("3d. Ô 3 / 8 VLM finds items — không chốt một model: thử SONG SONG nhiều họ, chọn theo dữ liệu", level=2)
para("Andy 2026-10-11 (#125, quyết định 27): dự án hiện tập trung GPT + Qwen, nhưng **thiết kế thực tế phải thử song song nhiều "
     "model**, vì dữ liệu khách đa dạng (vật to / nhỏ / mảnh, công khai / riêng, có / chưa có nhãn). Slide 1 ô 3: *\"Qwen locally; "
     "GPT only if data is public\"* — đây là **ràng buộc tối thiểu**, không phải danh sách đóng. Thiết kế giống ô 4 (quyết định 24): "
     "**một giao diện chung** `propose(ảnh, định nghĩa lớp) → box / điểm + điểm tin cậy`, mọi model ghi vào **cùng tệp nháp** "
     "(FID-001), **cùng chấm trên gold** (FID-005), chọn theo **lớp / miền** trên VAL, xác nhận một lần trên TEST.", size=9)
table(["Họ model", "Ví dụ", "Cần nhãn?", "Hợp với dữ liệu", "Bằng chứng trên Hydro", "Ràng buộc"],
      [
          ["VLM đóng (API)", "GPT (GPT-6 Astra…)", "Không (zero-shot)", "Vật mô tả được bằng chữ", "F1 gộp 74,4 (G-579; LVL EXP-001 §4.2 "
           "chấm lại, V0)", "**Chỉ dữ liệu công khai** (slide 1); tốn tiền API"],
          ["VLM mở tại chỗ", "Qwen3-VL 2B / 4B, Qwen2.5-VL, InternVL", "Không (zero-shot)", "Mọi dữ liệu (riêng tư được)",
           "Qwen2.5-VL-3B 23,1; Qwen3-VL-2B 30,6 (số tạm, đang chấm lại); theo lớp ≤ 0,14", "GPU 6 GB → 2B / 4B; chậm hơn detector"],
          ["Detector từ vựng mở", "Grounding DINO, OWLv2 (đã có ở Auto_Label)", "Không (zero-shot, chữ)", "Vật to, tên phổ biến",
           "Grounding DINO chữ-only: P 9,4 % / R 8,6 % trên lỗi cáp nhỏ (CAL-EXP-001, 26 ảnh, V1)", "Kém với lỗi nhỏ trên nền lặp"],
          ["Theo ảnh mẫu (anchors)", "DINOv2 truy hồi + SAM (CAL-EXP-002)", "Vài ảnh mẫu (anchors — slide 1)",
           "Lớp khó mô tả bằng chữ", "AP @ IoU 0,3 gấp ~9 lần chữ-only (spike 26 ảnh, V1)", "Dùng **anchors từ bể TRAIN** (§4c)"],
          ["Detector có giám sát", "RF-DETR, YOLO", "**Có** — K-shot từ anchors / nhãn Stage 1", "**Lỗi mảnh, nhỏ**; chạy nhanh",
           "Train đủ 2.514 khung: RF-DETR 80,5 · YOLO 78,3 (G-579, V0) — **không phải zero-shot**", "Chỉ khi đã có nhãn TRAIN; "
           "kiểm licence (YOLO) "],
      ], [1.35, 1.75, 1.3, 1.5, 2.6, 1.3], size=7.5)
para("**Cách bố trí song song (đề xuất V3):** (1) cold start chạy **mọi họ zero-shot** hợp lệ với dữ liệu (GPT chỉ khi công khai), "
     "theo pha để vừa GPU; (2) khi Stage 1 có vài nhãn **trong bể TRAIN**, thêm RF-DETR / YOLO **K-shot** cùng lượt; (3) mỗi model "
     "chấm riêng trên gold theo lớp và theo miền; người quyết chọn **theo từng lớp** (lớp mảnh có thể chọn RF-DETR, lớp mô tả được "
     "chọn VLM); (4) không chọn trên TEST; (5) gộp nhiều model (ensemble) để sau, có thí nghiệm riêng.", size=9)
para("**Đây là mở rộng so với chữ slide** (slide chỉ nêu Qwen / GPT) → ghi trong báo cáo cho James. Họ \"detector có giám sát\" về "
     "bản chất là bước Stage 2 sớm (cần nhãn), không phải zero-shot — ghi rõ để không so lẫn với VLM zero-shot.", size=8.5, color="555555")
# ---------------- ô 4 ngân hàng model mask (v0.2, #126) ----------------
doc.add_heading("3e. Ô 4 / 9 SAM 3 makes masks — tương tự: nhiều model mask song song, hiện đang thử SAM 3", level=2)
para("Andy 2026-10-11 (#126, quyết định 28, mở rộng quyết định 22 + 24): dữ liệu vào ô 4 cũng đa dạng (vật gọn / vết dài, mảnh / "
     "nhiều mảnh) → **thiết kế song song nhiều model mask** qua giao diện segmenter chung (FID-004 v0.8 §3.2a); hiện đang thử "
     "**SAM 3** (gợi ý slide). OBB luôn suy từ mask nên model nào cũng có OBB (quyết định 25).", size=9)
table(["Họ model mask", "Ví dụ", "Cần nhãn?", "Hợp với", "Bằng chứng Auto_Label (V1)", "Ràng buộc"],
      [
          ["SAM nhắc bằng box / điểm", "**SAM 3** (đang thử), SAM 2 tiny / 2.1 large", "Không", "Vật gọn, biên rõ",
           "Dự phòng licence sạch: SAM 2 tiny 0,447 ≈ SAM 2.1 large 0,445 (CAL-EXP-064); SAM làm mịn tự động trên vết dài: **âm tính** "
           "(CAL-EXP-063)", "SAM License (SAM 3, khoản 1.b.v); SAM 2: kiểm licence"],
          ["SAM chất lượng cao", "HQ-SAM 2 large", "Không", "Biên mảnh, chi tiết", "0,450 ≈ SAM 2 (CAL-EXP-064)", "Kiểm licence"],
          ["Model học mask (có giám sát)", "RF-DETR-Seg, Mask2Former", "**Có** — nhãn mask TRAIN", "**Vết mảnh, dài** (học được "
           "hình dạng)", "RF-DETR-Seg vs SAM: spaced 0,75 vs 0,47 · long scratch 0,46 vs 0,37 (CAL-EXP-031); Mask2Former tốt nhất "
           "0,504 (CAL-EXP-064)", "Chỉ khi có nhãn mask TRAIN (Stage 2 sớm); Mask2Former: rủi ro licence (TP-019 Auto_Label)"],
      ], [1.4, 1.6, 1.0, 1.3, 3.1, 1.4], size=7.5)
para("**Cách bố trí song song (đề xuất V3, theo bằng chứng):** (1) mỗi box / điểm đi qua **mọi model mask hợp lệ** (theo pha "
     "GPU); (2) mỗi model chấm riêng trên gold (FID-005), chọn **theo lớp** — lớp mảnh / dài có thể chọn model học mask khi đã có "
     "nhãn; (3) **không gộp mask** — Auto_Label gộp song song chỉ +0,015 (trong dao động), tốn ~5× thời gian, lỗi dài không tăng "
     "(CAL-EXP-067); (4) dùng **chênh lệch giữa các model làm CỜ cho người duyệt** ở Stage 1 (RF-DETR-Seg làm ý kiến thứ hai bắt "
     "20 / 29 mask kém khi gắn cờ 39 % ảnh — CAL-EXP-064) → người sửa ưu tiên ảnh bị cờ.", size=9)
para("Các số Auto_Label là trên Hydro, một lượt, 101 mask — chỉ chỉ hướng, không thay phép đo trên dữ liệu LineVue. Đổi model "
     "ngoài SAM 3 = ngoài chữ slide → báo James.", size=8.5, color="555555")
# ---------------- ô 10 tiền duyệt tự động (v0.2, #127) ----------------
doc.add_heading("3f. Ô 10 / 14 People verify — xử lý tự động TRƯỚC khi giao người, để giảm tải (theo Auto_Label)", level=2)
para("Andy 2026-10-11 (#127, quyết định 29): trước khi đưa nháp lên CVAT cho người, áp dụng quy trình gán nhãn tự động đã làm ở "
     "Auto_Label để **đề xuất sẵn, sắp thứ tự, gắn cờ** — người chỉ xác nhận / sửa chỗ cần. Slide 2: *\"People verify — fix drafts "
     "in CVAT\"* — người vẫn là bước cuối; tự động chỉ giảm việc, **không tự chấp nhận nhãn**.", size=9)
table(["#", "Bước tự động (trước người)", "Làm gì", "Bằng chứng Auto_Label (V1, Hydro)", "Giảm tải thế nào"],
      [
          ["1", "Hai tầng đề xuất MAIN / SUGGEST", "Không bỏ đề xuất điểm thấp: điểm ≥ ngưỡng → MAIN; dưới ngưỡng nhưng ≥ ngưỡng gợi ý → "
           "SUGGEST (màu khác)", "CAL-FID-212: ngưỡng 0,30 → 0,15 recall 74,4 → 80,7 %; nhưng chỉ ~22 % gợi ý đúng (người xoá ~4/5)",
           "Xoá box sai rẻ hơn tự tìm và vẽ lỗi bị sót"],
          ["2", "Cờ bất đồng giữa model", "Chạy song song ≥ 2 model mask / tìm vật (§3d, §3e); lệch nhau → gắn cờ",
           "CAL-EXP-066: cờ \"một trong hai lệch\" bắt 21 / 24 mask kém; CAL-EXP-064: RF-DETR-Seg bắt 20 / 29 khi cờ 39 % ảnh",
           "Người chỉ soi kỹ ảnh có cờ"],
          ["3", "Hàng đợi ưu tiên", "Thứ tự: (1) có cờ bất đồng · (2) gần ngưỡng · (3) còn lại có đề xuất · (4) khung không có đề xuất "
           "(đo lỗi sót)", "CAL-FID-502 (đã chạy lượt thật R001, 20 khung)", "Việc khó làm trước, lúc người còn tỉnh"],
          ["4", "Xác nhận nhanh", "Người chỉ CHỌN: Đúng / Gần đúng (thiếu đoạn) / Sai / Không chắc — không vẽ",
           "CAL-FID-507: ~3–5 giây / mask (mục tiêu ≤ 6 s); mẫu 12 mask: 8 Đúng, 4 Gần đúng, 0 Sai", "Bỏ phần vẽ cho ca đúng sẵn"],
          ["5", "Hình học từ mask", "Người sửa mask; box + OBB tự tính lại (quyết định 25)", "CAL-FID-212b: box chuyên gia vết mảnh "
           "lệch mask (IoU trung vị 0,27)", "Không phải vẽ box / OBB"],
          ["6", "Luật an toàn", "Không đưa gold / đáp án lên CVAT; không khung TEST; mỗi nhãn ghi nguồn + người + giây",
           "CAL-FID-502 §1 (chống thiên lệch tự động hoá, rò rỉ)", "Đo được công sức thật (FID-006)"],
      ], [0.3, 1.6, 2.6, 3.0, 2.3], size=7.5)
para("**Đo giảm tải (đề xuất V3, FID-006):** giây / ảnh và giây / vật khi có / không có bước 1–4; tỉ lệ Đúng / Gần đúng / Sai; lỗi "
     "sót người tự thêm (ADDED). Đây là con số chứng minh \"giảm tải người\" cho khách. **Chưa làm:** lan truyền nhãn theo đơn vị "
     "qua các khung (gợi ý cùng mã vật — Auto_Label chưa thử, TP-020).", size=9)
para("Giới hạn: số Auto_Label đo trên Hydro val, một lượt, mẫu nhỏ — chỉ hướng. Ngưỡng MAIN / SUGGEST phải chọn trên **VAL** của "
     "dự án, không trên TEST.", size=8.5, color="555555")
# ---------------- ô 11-12 tự kích train + pretrain (v0.2, #128) ----------------
doc.add_heading("3g. Ô 11 → 12: đủ nhãn thì tự chuyển sang train; pretrain lấy từ đâu để không xung đột dữ liệu khách", level=2)
para("**(a) Ngưỡng \"đủ nhãn\" linh động, tự kích train** (Andy #128, quyết định 30). Slide 2 để trống *\"e.g. [ ] images\"* (OPN-02). "
     "Thiết kế: mỗi lớp khai `train_trigger` trong dự án, mặc định đề xuất **≥ 50 ảnh đã duyệt VÀ ≥ N đơn vị độc lập** (đếm đơn vị "
     "vì 50 khung của cùng một vật chỉ là 1 ví dụ — CAL-RPT-022 §1); hệ thống đếm sau mỗi lô ở **bể TRAIN**, đạt ngưỡng thì "
     "**tự chạy train** (ô 12). An toàn vì model mới chỉ được dùng khi **tốt hơn trên gold** (ô 16, *\"Kept only if better\"*) — "
     "train tự động không tự thay model. Con số mặc định được hiệu chỉnh bằng mô phỏng K10 / K25 / K40 trên Hydro (CT-009) trước khi "
     "dùng cho khách; người vẫn đổi được ngưỡng và tắt tự động (`auto_train: false`).", size=9)
para("**(b) Pretrain cho ô 12 — nguồn nào được dùng** (đề xuất V3, chờ Andy):", size=9, after=1)
table(["Nguồn khởi tạo / thêm dữ liệu", "Dùng cho model giao khách?", "Vì sao (dẫn chứng)"],
      [
          (["Trọng số công khai của nhà phát triển (vd COCO của RF-DETR / Mask2Former)", "**ĐƯỢC** — sau khi kiểm licence từng bản",
            "Không chứa dữ liệu khách; ADD-03 bắt ghi licence trước khi dùng. RF-DETR, Mask2Former (Auto_Label ghi MIT) — kiểm lại; "
            "YOLO (Ultralytics) — **kiểm kỹ** điều khoản thương mại"], "DDF1D9"),
          (["Bộ dữ liệu công khai cùng ngành, licence cho thương mại (vd in-pipe-corrosion CC BY 4.0, Wire Rope MIT — LVL #59)",
            "**ĐƯỢC, có điều kiện** — thẻ DS + licence + Andy duyệt", "CAL-RPT-022 §9.1 bước 5: pretrain ngoài trung bình F1 +1,5, báo "
            "nhầm khung sạch 58 → 44, **không ổn định giữa các seed** (V1) → bật theo thí nghiệm, không mặc định"], None),
          (["Tăng dữ liệu **từ chính TRAIN của khách** (dán mask thật lên khung sạch, xoay / lật; hoàn thiện mask bằng model rồi người xác "
            "nhận)", "**ĐƯỢC**", "Không ra ngoài dự án; CAL-RPT-022 §9.1 bước 3–4; chỉ trên bể TRAIN, không chạm VAL / TEST"], None),
          (["Model Auto_Label train trên Hydro (RF-DETR, Mask2Former…)", "**KHÔNG**",
            "Hydro **CC BY-NC-SA 4.0 — không thương mại** (LVL-DS-001); trọng số học từ Hydro mang ràng buộc đó; quyết định 3"], NO_FILL),
          (["Model train trên **hydro_sim** (LVL)", "**KHÔNG** (chỉ nội bộ)", "Cùng dữ liệu Hydro → cùng ràng buộc; chỉ để mô phỏng / "
            "đo (CT-009)"], NO_FILL),
          (["Dữ liệu / model của **khách khác** trong LineVue", "**KHÔNG**", "Slide 1: *\"Client data is never pooled\"*"], NO_FILL),
      ], [3.6, 2.0, 4.2], size=8)
para("**Đưa vào đâu: khai ở ô 0, dùng ở ô 12** (đề xuất). Nguồn pretrain là **quyết định của dự án** (licence, hợp đồng khách) nên "
     "khai ngay khi tạo dự án — khối `pretrain: {weights, source, licence, allowed_for_client}` trong `project.yaml`, qua cổng "
     "licence như SAM 3 (FID-004 §3.1); ô 12 chỉ **đọc** khối đó, thiếu / không hợp lệ → dừng. Không cần \"Stage 0\" riêng: cổng "
     "nằm ở ô 0, việc train ở ô 12. Hydro / hydro_sim **không bao giờ** xuất hiện trong khối này của dự án khách.", size=9)
# ---------------- ô 0 hồ sơ dữ liệu + kế hoạch thử (v0.2, #130) ----------------
doc.add_heading("3h. Ô 0 — Hồ sơ dữ liệu → kế hoạch thử nghiệm cho từng loại dữ liệu (lập TRƯỚC mọi bước)", level=2)
para("Andy 2026-10-11 (#130, quyết định 31): vì ô 3, 4, 12 đều có **nhiều phương án** (§3d, §3e, §3g) và dữ liệu khách mỗi nơi "
     "một khác, nên **ngay ô 0** phải lập **hồ sơ dữ liệu** và từ đó chọn **phương án thử nghiệm** cho dự án. Người (Andy / khách) "
     "duyệt trước khi sang ô 1. Đầu ra: `experiment_plan.yaml` của dự án (khai cùng `project.yaml`).", size=9)
table(["#", "Câu hỏi hồ sơ (ô 0)", "Nếu …", "… thì phương án thử", "hydro_sim (ví dụ)"],
      [
          ["1", "Dữ liệu công khai hay riêng?", "Riêng", "Không GPT; chỉ model tại chỗ (Qwen-VL, detector, SAM)", "Công khai → GPT được"],
          ["", "", "Công khai", "Thêm GPT vào ô 3 song song", ""],
          ["2", "Vật to / gọn hay nhỏ / mảnh / dài?", "To, gọn", "VLM + detector từ vựng mở (GDINO, OWLv2) + SAM", "Lẫn cả hai"],
          ["", "", "Nhỏ, mảnh, dài", "Ưu tiên RF-DETR / YOLO + model học mask (khi có nhãn); OBB quan trọng; ảnh độ phân giải cao "
           "hoặc cắt ô (tile)", "long scratch, spaced strand"],
          ["3", "Mô tả được bằng chữ?", "Được", "prompts là chính", "Tên lớp rõ"],
          ["", "", "Khó", "anchors (ảnh mẫu từ bể TRAIN) là chính", ""],
          ["4", "Ảnh rời hay khung video?", "Khung video", "Chia theo đơn vị + đệm khung + kiểm ảnh gần trùng quanh TEST",
           "Video 10 fps, 15 khung / lỗi"],
          ["5", "Có mã vật / lỗi bền vững?", "Có", "Đơn vị độc lập = mã đó", "anomaly_id"],
          ["", "", "Không", "Lùi về video / lượt chụp + cảnh báo (quyết định 19)", ""],
          ["6", "Có bao nhiêu miền?", "≥ 2", "Giữ một miền làm TEST miền mới (quyết định 26)", "3 cáp"],
          ["7", "Đã có nhãn chưa?", "0 nhãn", "Cold start zero-shot (ô 3–5)", "Có đủ (mô phỏng)"],
          ["", "", "Ít / nhiều", "Thêm K-shot RF-DETR / YOLO, model học mask; tự kích train khi đạt ngưỡng (quyết định 30)", ""],
          ["8", "Licence / hợp đồng cho phép gì?", "Thương mại", "Chỉ pretrain công khai licence thương mại; SAM 3 cần xác nhận "
           "khoản 1.b.v", "Nội bộ, CC BY-NC-SA"],
          ["9", "Lớp hiếm dự kiến?", "Có", "Bể ĐÁNH GIÁ rộng hơn; bù đơn vị trước lượt train đầu; báo REPORTABLE_LOW_N", "bent / welded"],
          ["10", "Tài nguyên (GPU, thời gian, tiền API)?", "GPU 6 GB", "Chạy theo pha; model 2B / 4B; ghi chi phí mỗi lượt (ADD-04)",
           "RTX 2060"],
      ], [0.3, 2.0, 1.1, 4.4, 2.0], size=7.5)
para("**`experiment_plan.yaml` ghi:** họ model thử ở ô 3 và ô 4 (§3d, §3e) · nguồn pretrain được phép (§3g) · tham số chia + giao thức "
     "đánh giá (FID-009) · cỡ gold mục tiêu (OPN-05) · độ đo + tiêu chí \"good enough\" để người quyết (FID-005) · ngưỡng tự kích "
     "train (quyết định 30) · ngân sách GPU / API. Kế hoạch là **định trước** — đổi phương án sau khi đã thấy kết quả trên TEST là "
     "không được; đổi trên cơ sở VAL thì ghi sự kiện + lý do.", size=9)
# ---------------- auto-label ở đâu + thứ tự thử (v0.2, #131) ----------------
doc.add_heading("3i. AUTO-LABEL (gán nhãn tự động) nằm ở ô nào, model nào, kết quả ra từ đâu — và hiện đang thử gì trước", level=2)
para("**Mọi dataset vào ở ô 0** (lưu đồ: nhãn đỏ ở làn D). \"Auto-label\" trong LVL = **máy vẽ nháp, người xác nhận** (slide 2 "
     "*\"fix drafts in CVAT\"*) — có ở **hai chỗ**, cold start chỉ để **đo**:", size=9)
table(["Giai đoạn", "Ô", "Model vẽ nháp", "Kết quả ra ở đâu", "Người làm gì"],
      [
          ["Cold start (đo, chưa giao người)", "3 + 4 → 5", "Ngân hàng ô 3 (VLM / detector) + ô 4 (SAM / mask)",
           "Tệp nháp chung FID-001 · `sam3_<run>.jsonl` FID-004 → tệp chấm FID-005", "Quyết YES / NO cho từng lớp"],
          (["**AUTO-LABEL Stage 1**", "8 + 9 → 10", "Model **đã thắng ở ô 5** cho lớp đó (zero-shot)",
            "Tiền duyệt §3f (MAIN / SUGGEST, cờ, hàng ưu tiên) → task CVAT → **kho nhãn đã duyệt (bể TRAIN)**",
            "Xác nhận nhanh / sửa mask; box + OBB tự tính lại"], "FFF4C2"),
          (["**AUTO-LABEL Stage 2**", "13 → 14", "**Pre-label model riêng dự án**: box RF-DETR / YOLO + mask RF-DETR-Seg / "
            "Mask2Former (dạng tuyến Auto_Label: RF-DETR → mask, CAL-EXP-033)", "Như Stage 1 → kho nhãn → retrain (15, 16)",
            "Như Stage 1; ít sửa hơn khi model tốt dần"], "DDF1D9"),
          ["Kết thúc (V3)", "—", "—", "Kho nhãn đã duyệt (COCO: box + mask + OBB) + model dự án → bàn giao khách", "Duyệt bàn giao"],
      ], [1.5, 0.9, 2.5, 3.1, 1.8], size=8)
para("**Thứ tự thử hiện nay (hydro_sim, Phase 1):**", size=9, after=1)
table(["#", "Việc", "Ô", "Trạng thái"],
      [
          ["1", "Qwen3-VL-2B zero-shot (5.488 lượt) → chấm lại bằng code v2.0 → Qwen3-VL-4B; mốc = dự đoán đã lưu GPT-6, RF-DETR, YOLO "
           "(chấm lại cùng thước)", "3", "2B xong (số tạm F1 gộp 30,6); 4B chưa chạy"],
          ["2", "Chia 3 tập theo FID-009 (bỏ G-cân, phép chia cân lớp cho hydro_sim)", "0", "Chờ Andy FID-009 Q1–Q3"],
          ["3", "SAM 3 trên box Qwen (tầng b) + box chuyên gia TRAIN (tầng a), box + điểm → so SAM 2 / 2.1", "4", "Chờ duyệt FID-004 + licence"],
          ["4", "Chấm mask + box + OBB trên gold, người quyết good enough", "5", "Code FID-005 chưa viết"],
          ["5", "Mô phỏng \"đủ nhãn để train\" bằng K10 / K25 / K40 Hydro", "11–12", "CT-009"],
          ["6", "GPT ~50 ảnh LineVue (chỉ khi dữ liệu công khai)", "3 (P1-1)", "Chờ dữ liệu LineVue"],
      ], [0.3, 6.0, 0.9, 2.6], size=8)
# ---------------- so sánh lớp ----------------
doc.add_page_break()
doc.add_heading("4. Khai báo lớp mới (LVL) so với Hydro cũ (Auto_Label)", level=2)
para("Chuẩn khai lớp = slide 1 ô 1 *\"Define class — Type, anchors, prompts\"*; không có bảng tiêu chuẩn kỹ thuật riêng "
     "(quyết định 7). Khuôn: FID-002 v1.0 §3.1.", size=9)
para("**4a. Ba mục của slide: Type · anchors · prompts**", after=1)
table(["Mục slide", "Nghĩa trong LVL (FID-002)", "Hydro cũ (Auto_Label)", "hydro_sim", "LineVue thật"],
      [
          ["**Type**", "Loại nhãn VLM trả: `box` | `point`. Slide không định nghĩa → **giả định tạm** (OPN-09, hỏi James)",
           "Box xoay + mask chuyên gia (không có bước khai)", "`box`", "Người khai; mặc định `box`"],
          ["**anchors**", "Ảnh mẫu của lớp. **Chỉ khai, chưa dùng** ở Phase 1 zero-shot (OPN-09)",
           "Không có bước Define class", "`[]` (trống)", "Khách có thể đưa vài ảnh mẫu"],
          ["**prompts**", "Câu mô tả lớp đưa VLM. Phase 1 **chỉ dùng câu đầu**; thử câu khác chỉ trên dev, **không trên gold**",
           "1 câu chung \"defect\" cho mọi lớp (prompt GPT, V0 config EXP-001 `agg_run`)",
           "1 câu / lớp, vd \"broken strand on the cable\"", "Người khai viết"],
          ["(thêm của LVL)", "`class_id` (khoá) · `name` · `definition_version` (đổi type / prompts / anchors → +1, cold start "
           "lại) · `description` (định nghĩa cho người gán)", "—", "Có (chưa có tệp `project.yaml`)", "Có"],
      ], [1.0, 3.1, 2.0, 1.8, 1.9], size=8)
para("**4c. (v0.2) Trường dữ liệu: Hydro (chi tiết sẵn) so với dự án mới (khai theo slide James)**", after=1)
para("Andy 2026-10-11: định nghĩa lớp của dự án mới **chưa chi tiết như Hydro**; phải định nghĩa **theo yêu cầu James — Type, "
     "anchors, prompts** (slide 1 ô 1). Bảng dưới so từng trường, kèm dẫn chứng; cột cuối là đề xuất bổ sung (V3, chờ Andy) "
     "để lớp mới đủ rõ như Hydro mà **không vượt** chữ của slide (quyết định 7: không đòi bảng đặc tả kỹ thuật).", size=9)
table(["Mức", "Hydro — có sẵn (dẫn chứng)", "Dự án mới — FID-002 v1.0 (theo slide)", "Khoảng trống", "Đề xuất bổ sung (V3)"],
      [
          ["Định nghĩa lớp", "Table S1 của chuyên gia: định nghĩa chữ + ngưỡng tương đối theo bề rộng sợi (vd bent strand: "
           "\"light < 1 sợi, important > 1 sợi\") — CAL-RPT-022 §3",
           "`description` 1 câu, **tuỳ chọn**", "Không có \"thế nào là CÓ / KHÔNG\"",
           "`description` **bắt buộc** ở dạng định nghĩa vận hành: *là gì · không phải gì · ca biên* (FID-003 đã dùng làm hướng "
           "dẫn người gán)"],
          ["Type", "Box xoay (`rotation`) + mask RLE + `anomaly_id` — §4.1–4.3", "`type: box | point` — giả định tạm (OPN-09)",
           "Slide không định nghĩa \"Type\"", "Giữ `box | point`; mask + OBB luôn sinh ở ô 4 (quyết định 23, 25)"],
          ["Anchors", "Không có khái niệm (Hydro không có bước Define class)", "`anchors: []` — **chỉ khai, chưa dùng** (OPN-09)",
           "Chưa có nội dung, chưa có luật", "**3–5 ảnh mẫu DƯƠNG** (có box / điểm) + **1–3 ảnh ÂM khó** (giống mà không phải); "
           "**chỉ lấy từ bể TRAIN** (không từ VAL / TEST — chống rò, FID-009); đổi anchors = `definition_version` + 1"],
          ["Prompts", "Không có; Auto_Label dùng 1 câu chung \"defect\" cho mọi lớp (config EXP-001 `agg_run`)",
           "`prompts`: Phase 1 dùng câu đầu; thử câu khác chỉ trên dev", "—",
           "Viết từ `description`; ghi ngôn ngữ; thử chỉ trên dev (TRAIN)"],
          ["Mức độ (grade)", "2–3 mức mỗi lớp (`gradation`) — §3", "Không có", "Khách không có thang (quyết định 6)",
           "Không thêm; nếu khách có → trường `attributes` tuỳ chọn"],
          ["Mã vật / lỗi", "`anomaly_id` bền vững qua khung, video — §4.1, Annex A", "`independence_unit` khai trong dự án (D-04)",
           "Khách có thể không có", "Xin lúc nhận (`unit_key`, FID-009 §3.0); không có → video / lượt"],
          ["Miền", "Cáp C01 / C02 / C03, mặt A / B, lượt 1–3 (tên tệp) — Annex A", "Chưa có", "Không đánh giá được \"thiết bị mới\"",
           "`domain_key` lúc nhận (quyết định 26)"],
          ["Ảnh", "`images`: id, file_name, width, height — §4.1", "Ảnh + `image_sha256`", "—",
           "Thêm `seq_index`, `video_or_pass`, ngày chụp (FID-009 §3.0)"],
          ["Nhãn box", "`bbox [x, y, w, h]` + `rotation` (chiều kim đồng hồ, y xuống) — §4.2", "Box thẳng / điểm (FID-001)", "—",
           "Box thẳng do VLM; OBB suy từ mask (quyết định 25)"],
          ["Nhãn mask", "RLE COCO, chỉ lượt 1 (25 % box có mask) — §4.3, §9", "Mask từ ô 4, mask là nhãn chính của gold (FID-003 D5)",
           "—", "Mask **cho mọi** vật gold (RPT-022 §7: mask là nhãn chính)"],
          ["Nguồn nhãn", "Chuyên gia, 5 vòng đồng thuận — §2", "Người gán CVAT; `reviewer` tuỳ chọn", "—",
           "Mỗi nhãn ghi nguồn (người / model nào, lúc nào) — ADD-06"],
          ["Ghép tệp", "Ghép box ↔ mask theo ảnh + `anomaly_id` + lớp (152 id trùng) — §4.1", "Một schema, khoá `class_id` + "
           "`definition_version`", "—", "Không dùng id dòng làm khoá"],
      ], [1.0, 2.25, 1.85, 1.5, 3.2], size=7.5)
para("Dẫn chứng: CAL-RPT-022 v1.1 (§2, §3, §4.1–4.3, §7, §9, Annex A — V1, Auto_Label chỉ đọc); slide 1 ô 1 (V0); LVL-FID-002 v1.0 "
     "§3.1; quyết định 6, 7, 23, 25, 26; LVL-FID-009 v0.4. Ví dụ minh hoạ (V3, Claude viết từ Table S1) `description` dạng vận hành cho một lớp Hydro: "
     "*\"bent strand — một sợi bị uốn lệch khỏi đường xoắn; KHÔNG phải: sợi gãy (broken strand), sợi bị dẹt (crushed); ca biên: "
     "lệch nhỏ hơn bề rộng một sợi vẫn tính là có\"*.", size=8.5, color="555555")
para("**4b. So sánh tổng thể**", after=1)
table(["Mục", "Hydro cũ (Auto_Label)", "hydro_sim (LVL — mô phỏng)", "LineVue thật"],
      [
          ["Dữ liệu", "CableInspect-AD (4.798 khung)", "**Cùng** dữ liệu Hydro", "Dữ liệu khách — chưa có"],
          ["Mục đích", "Làm model tốt cho chính Hydro", "Chạy thử pipeline LineVue khi chưa có dữ liệu",
           "Gán nhãn cho khách"],
          ["Ai đặt lớp", "Bộ dữ liệu có sẵn 7 lớp cố định", "Khai lại 7 lớp **như lớp mới**", "Khách / người khai N lớp bất kỳ"],
          ["Trường mỗi lớp", "Tên lớp + mã lỗi + mức độ", "`class_id` · `name` · `definition_version` · `description` · "
           "`type` · `prompts` · `anchors`", "Như hydro_sim"],
          ["Mức độ (gradation)", "7 mức", "**Không dùng**", "Không có (Andy: khách không có thang mức độ)"],
          ["Đơn vị độc lập", "Lỗi vật lý (cable + `anomaly_id`), cứng trong code",
           "Trường khai `independence_unit` = lỗi vật lý", "Hỏi khách (OPN-06); không có → lượt chụp / video"],
          ["Box", "Box xoay (260 box có góc)", "Khung thẳng bao box xoay (chấm box); **OBB bắt buộc** — suy từ mask, chấm IoU xoay (quyết định 25)", "Theo `type` (box / điểm)"],
          ["Prompt VLM", "1 câu chung \"defect\" (1 lớp gộp)", "1 câu riêng mỗi lớp (vd \"broken strand on the cable\")",
           "Người khai viết"],
          ["Gold", "val dùng cả để chọn / so model", "Chỉ để chấm (`read_for_scoring`); decision / holdout",
           "Người gán; chỉ để chấm"],
          ["Train", "RF-DETR / YOLO train trên Hydro", "Chỉ mô phỏng nội bộ (③)", "Model riêng dự án, pretrain công khai"],
          ["Đổi định nghĩa lớp", "Sửa trực tiếp", "`definition_version` + 1 → cold start lại", "Như hydro_sim"],
          ["Licence / giao khách", "CC BY-NC-SA, nội bộ", "Nội bộ, không giao khách", "Theo hợp đồng khách"],
      ], [1.5, 2.5, 3.1, 2.7], size=8)
para("**Ví dụ khai `hydro_sim` theo FID-002** (1 trong 7 lớp):", after=1)
for line in ("project_id: hydro_sim",
             "independence_unit: physical_defect      # cable + anomaly_id",
             "classes:",
             "  - class_id: broken_strand",
             "    name: broken strand",
             "    definition_version: 1",
             "    description: <thế nào là có / không — chưa viết>",
             "    type: box",
             "    prompts: [\"broken strand on the cable\"]",
             "    anchors: []"):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(line)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
para("⚠ Tệp `project.yaml` của hydro_sim **chưa viết** theo khuôn này — EXP-001 đang dùng khối `class_prompts` cũ trong "
     "config (FID-002 duyệt sau khi lượt đo đã chạy). Đề xuất viết trước khi chạy lại GPU.", size=9, color="C0392B")

# ---------------- quy trình chia dữ liệu khách mới (v0.2) ----------------
doc.add_page_break()
doc.add_heading("6. Quy trình chia dữ liệu cho khách mới — khi chỉ biết công ty, ngành, chưa biết lớp", level=2)
para("**Bài toán.** Khi một khách LineVue giao dữ liệu, ta chỉ biết **tên công ty, ngành, loại thiết bị** — **chưa biết lớp lỗi "
     "nào** (lớp do khách / người khai sau, và *\"Classes join the loop at different times\"* — slide 1). Nếu đợi biết lớp mới "
     "chia, ảnh đã kịp bị dùng lẫn; nếu chia một lần kiểu 70 / 15 / 15 theo ảnh, sẽ rò và lệch lớp (mục 7). Vì vậy LVL có "
     "**quy trình chia riêng, hai bước** (LVL-FID-009 v0.4, nháp):", size=9)
doc.add_picture(os.path.join(FIGDIR, "quy_trinh_chia_khach_moi.png"), width=Inches(9.4))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
table(["Bước", "Lúc nào", "Biết gì", "Làm gì", "Chống được gì"],
      [
          ["0 · Nhận", "Khách giao ảnh", "Công ty, ngành, thiết bị", "Xin mỗi ảnh: `unit_key` (mã vật / lỗi), `domain_key` (thiết bị / "
           "tuyến / camera / lượt giao), video / lượt, thứ tự khung, ngày chụp", "Thiếu thông tin để chia đúng"],
          ["A1 · Miền mới", "Ngay lúc nhận", "Miền (từ metadata)", "≥ 2 miền → giữ nguyên **một miền** làm TEST miền-mới (luật định trước)",
           "Số đẹp giả do model quen thiết bị"],
          ["A2 · Theo đơn vị", "Ngay lúc nhận", "Đơn vị, chưa biết lớp", "Hash ổn định theo đơn vị → **bể TRAIN ~70 % / bể ĐÁNH GIÁ "
           "~30 %**; nhóm liên thông đi cùng; đệm 5 khung; lô sau không đổi bể cũ", "**Rò** giữa train và đánh giá"],
          ["B · Theo lớp", "Khi người gán gold từng lớp (ô 2)", "Lớp của từng đơn vị trong bể ĐÁNH GIÁ",
           "Phân tầng đa mục tiêu **½ VAL / ½ TEST theo đơn vị mỗi lớp**, lớp hiếm trước, TEST ≥ 1, không tách nhóm → "
           "= **70 / 15 / 15 theo đơn vị của từng lớp**", "**Lệch lớp** ở VAL / TEST"],
          ["Bù lớp hiếm", "Trước lượt train đầu", "Lớp thiếu đơn vị", "Được chuyển đơn vị TRAIN → ĐÁNH GIÁ (ghi sự kiện); sau lượt train "
           "đầu khoá → REPORTABLE_LOW_N", "Kết luận lớp hiếm trên 1 mẫu"],
          ["Gác bằng code", "Trước mọi lần chấm / train", "—", "1 đơn vị một tập · 1 nội dung ảnh một tập · gold ⊂ VAL · holdout ⊂ "
           "TEST · nhãn train ⊂ TRAIN · đệm độ giống quanh TEST", "Lỗi người / lỗi code"],
      ], [1.2, 1.4, 1.5, 3.7, 2.0], size=8)
para("**Ba cách đánh giá, báo riêng** (quyết định 26 — theo **miền**, không theo lớp, vì lúc nhận chưa biết lớp): "
     "**trong miền** (vật mới trên thiết bị đã thấy) · **miền mới** (thiết bị / tuyến chưa thấy — gần mục tiêu công nghiệp) · "
     "**kiểm định chéo theo nhóm** (độ bất định lớp hiếm, chỉ trên TRAIN + VAL).", size=9)

# ---------------- Hydro: dẫn chứng ----------------
doc.add_page_break()
doc.add_heading("7. Hydro — trường hợp đặc biệt, và là dẫn chứng mất cân bằng khi không chia tốt từ đầu", level=2)
para("**Vì sao Hydro đặc biệt.** Khác khách mới, Hydro **đã có đủ nhãn chuyên gia** (7 lớp, 193 lỗi vật lý, mã `anomaly_id` theo "
     "dõi từng lỗi qua các khung và video, CAL-RPT-022 v1.1). Vì vậy với Hydro làm được ngay bước B (cân theo lớp), điều không "
     "làm được với khách mới lúc nhận dữ liệu. Nhưng phép chia Hydro **đang dùng** (cả ở Auto_Label lẫn gói LVL-DS-001) là "
     "phép chia cũ v0.2 — và chính nó cho thấy hậu quả khi không chia tốt từ đầu.", size=9)
para("**(a) Rò rỉ do chọn sai đơn vị chia** (CAL-RPT-022 §8.3, V1):", size=9, after=1)
table(["Chia theo", "Lỗi trong test đã có ở train"],
      [["Ảnh ngẫu nhiên (70 / 15 / 15)", "**100 %**"], ["Video ngẫu nhiên", "67 %"],
       ["Lượt quét (lượt 1 + 2 train, lượt 3 test)", "90 %"], ["Lỗi vật lý (`anomaly_id`)", "**0 %**"]],
      [6.0, 3.8], size=8.5)
para("Mỗi lỗi xuất hiện trung vị **15 khung** và thường ở cả 3 lượt quét → chia theo ảnh / video / lượt đều đưa cùng một lỗi vào "
     "cả train lẫn test; điểm số đo \"nhận lại lỗi đã thấy\" chứ không phải \"tìm lỗi mới\".", size=9)
para("**(b) Mất cân bằng do tỉ lệ tính trên SỐ KHUNG** (CAL-RPT-022 Annex A; CAL-RES-021 §4, V1):", size=9, after=1)
doc.add_picture(os.path.join(FIGDIR, "hydro_split_imbalance.png"), width=Inches(9.6))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
table(["Lớp (lỗi trội)", "Tổng lỗi", "Đang dùng: train / val / test", "Cân theo lớp: train / val / test", "Hệ quả của phép chia đang dùng"],
      [
          ["spaced strand", "59", "44 / 7 / 7", "41 / 9 / 9", "—"],
          ["deposit", "39", "27 / 6 / 6", "27 / 6 / 6", "—"],
          ["broken strand", "26", "17 / 4 / 5", "18 / 4 / 4", "—"],
          ["long scratch", "23", "16 / 4 / 3", "17 / 3 / 3", "—"],
          (["crushed", "25", "14 / 4 / 7", "17 / 4 / 4", "Test lấy 28 % số lỗi, train mất 3 lỗi"], NO_FILL),
          (["welded strand", "9", "5 / 3 / 1", "7 / 1 / 1", "Train chỉ 5 lỗi; test 1 lỗi"], NO_FILL),
          (["bent strand", "12", "**5 / 1 / 6**", "**8 / 2 / 2**", "**Một nửa số lỗi dồn vào test**; val 1 lỗi → số theo lớp vô nghĩa"], NO_FILL),
      ], [1.5, 0.8, 2.1, 2.1, 3.3], size=8)
para("**Bài học cho LineVue.** (1) **Đơn vị chia quyết định rò rỉ, không phải tỉ lệ.** (2) **Tỉ lệ phải tính theo đơn vị trong "
     "từng lớp**, không theo số khung của cả bộ. (3) Chia theo lỗi **chữa rò, không chữa thiếu**: lớp hiếm vẫn chỉ 1–2 lỗi ở "
     "val / test → cần kiểm định chéo và báo REPORTABLE_LOW_N. (4) Muốn biết model dùng được ở **thiết bị mới** thì phải giữ "
     "**cả một miền** làm test (Hydro: một cáp — CAL-RPT-022 §8.5). (5) Tất cả phải được **quyết từ lúc nhận dữ liệu** — chia lại "
     "về sau làm mọi kết quả cũ không còn so được (Auto_Label phải đổi phép chia sau khi đã chạy hàng loạt thí nghiệm).", size=9)
table(["Hydro trong LVL", "Phép chia", "Dùng cho"],
      [["Hiệu chuẩn (EXP-001 T1)", "v0.2 cũ (train 2.514 / val 579 / test 790)", "Chỉ để tái lập số Auto_Label — **không** kết luận theo lớp"],
       ["Mô phỏng LineVue (`hydro_sim`)", "Cân theo lớp theo đơn vị (FID-009 bước B, thuật toán CAL-FID-102 v0.3)",
        "Mọi kết luận theo lớp; G-cân (val + test) bỏ — chờ Andy (FID-009 Q2, Q3)"],
       ["Miền mới", "Giữ nguyên một cáp làm TEST (C01 / C02 / C03 luân phiên)", "Đo \"cáp mới\" — báo riêng"]],
      [2.2, 3.8, 3.8], size=8)

# ---------------- việc mở ----------------
doc.add_heading("5. Việc còn mở trên lưu đồ", level=2)
table(["Ô", "Việc", "Ai"],
      [
          ["3", "Chạy lại EXP-001 (chấm 2B bằng code v2.0, chạy 4B) — sau FID-004 (Andy #97) + `project.yaml`", "Claude, chờ Andy"],
          ["4", "Duyệt FID-004 v0.3; Q1 licence SAM 3 (cả hydro_sim); Q3–Q5", "Andy"],
          ["7–10", "FID-006 Stage 1 + CVAT (cài CVAT cần Andy cho phép)", "Claude / Andy"],
          ["11", "CT-009 số nhãn 'đủ để train' — dùng ③ K-shot Hydro", "Claude"],
          ["12–16", "FID-007 train / retrain; OPN-03", "Claude"],
          ["P1-1", "GPT ~50 ảnh — chờ dữ liệu LineVue (OPN-01)", "James / Andy"],
          ["P1-3", "FID-008 pipeline một người dùng", "Claude"],
      ], [0.8, 7.0, 2.0], size=8.5)

doc.save(OUT)
print("saved", OUT)
