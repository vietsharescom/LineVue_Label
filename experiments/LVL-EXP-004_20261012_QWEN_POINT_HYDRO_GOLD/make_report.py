"""Bao cao Word EXP-004 (Andy #317: "chi tiet, ro, tap trung cau hoi muc dich" + "mo ta bang hinh anh va bieu do").
Cau truc theo 3 CAU HOI MUC DICH cua README §1, moi muc co hinh / bieu do; trang 1 = tom tat 8 cau (EXP_TEMPLATE §0).
So doc tu results/*.json (EXP-004 + EXP-002) — khong go tay. Chay tu goc repo:
  python experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/make_report.py   (sau fig_exp004.py)
Ra: report_v<VERSION>.docx."""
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
E2 = HERE.parent / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03"
E3 = HERE.parent / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
RES, FIG = HERE / "results", HERE / "figs"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
STATUS = re.search(r"Status: (\w+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
HL = "FFF4C2"
KEYS = ("qwen3vl_2b", "qwen3vl_4b")


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


PT = {k: J(RES / f"metrics_{k}.json") for k in KEYS}
BX = {k: J(E2 / "results" / f"metrics_{k}.json") for k in KEYS}
CC = {k: J(RES / f"coord_check_{k}.json") for k in KEYS}
FI = J(RES / "fig_info.json")
PPA = FI["points_per_answer"]
gp = {k: PT[k]["gold_v1"]["aggregate"] for k in KEYS}
gb = {k: BX[k]["gold_v1"]["aggregate"] for k in KEYS}
cp = {k: PT[k]["gold_v1"]["per_class"] for k in KEYS}
cb = {k: BX[k]["gold_v1"]["per_class"] for k in KEYS}
CLS = sorted(cp["qwen3vl_2b"])
THIN = ("long scratch", "spaced strand")
S0 = J(E3 / "results" / "fig_info.json")["s0"]["point_chosen_px"]


def pct(x):
    return f"{100 * (x or 0):.1f}"


def ci(x):
    return f"[{pct(x[0])}–{pct(x[1])}]" if x else "—"


def shade(cell, hex_):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tc.append(sh)


def runs(par, text, size=9, bold=False):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bold or bool(k % 2), Pt(size)


def table(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        runs(c.paragraphs[0], h, bold=True)
        c.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        fill = None
        if isinstance(row, tuple):
            row, fill = row
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v)
            if fill or k % 2:
                shade(cells[i], fill or "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, path, caption, width=17):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.italic, r.font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def answer(doc, text):
    """O tra loi cau hoi muc dich — nen vang, in dam."""
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    c = t.rows[0].cells[0]
    c.text = ""
    runs(c.paragraphs[0], text, size=10.5)
    shade(c, HL)
    c.width = Cm(16.5)
    doc.add_paragraph()


doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-004 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

# ============================================================================= bia
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Qwen3-VL (2B · 4B) trả ĐIỂM thay vì BOX — có tìm lỗi tốt hơn không? (hydro_sim gold v1)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-004 · README {VERSION} · {STATUS} · duyệt chạy Andy #268: \"box và point là hai yêu cầu trong scope … thử ngay\""],
    ["Ô slide", "Slide 1 ô 3 “VLM finds items — Boxes or **points**” · đầu vào thứ hai của ô 4 (SAM 3)"],
    ["So với", "LVL-EXP-002 (cùng ảnh, cùng gold, cùng model — chỉ khác: xin box)"],
    ["Ngày chạy", "12/10/2026 · RTX 2060 6 GB · 2 × 2.023 lượt hỏi"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Trả lời 3 câu: (1) Qwen **có trả được điểm** không? (2) **Điểm hay box** tìm lỗi tốt hơn, nhất là lỗi dài / mảnh? "
                 "(3) Điểm có dùng làm **đầu vào SAM 3** được không?"],
    ["Chỉ số", "Precision / **Recall** / F1, gộp + theo lớp. **Điểm đúng = nằm trong box gold** (dễ hơn box: IoU ≥ 0,3). Không AUROC (không có điểm tin cậy)"],
    ["Đầu vào", "Ảnh **hydro_sim gốc**: 289 khung gold v1 × 1 câu hỏi cho mỗi lớp trong 7 lớp — “Point to every <lỗi> …”"],
    ["Đầu ra", "**Điểm** (x, y), thang 0–1000 → pixel"],
    ["Độ chính xác", f"Recall **2B {pct(gp['qwen3vl_2b']['recall'])} · 4B {pct(gp['qwen3vl_4b']['recall'])}** (box: "
                     f"{pct(gb['qwen3vl_2b']['recall'])} / {pct(gb['qwen3vl_4b']['recall'])}) · F1 {pct(gp['qwen3vl_2b']['f1'])} / "
                     f"{pct(gp['qwen3vl_4b']['f1'])} (box {pct(gb['qwen3vl_2b']['f1'])} / {pct(gb['qwen3vl_4b']['f1'])})"],
    ["Ổn chưa", "(1) **Có** trả điểm — 4B ổn định, 2B hỏng định dạng 18 % · (2) điểm **tìm được nhiều lỗi hơn** box nhưng **thừa rất nhiều** → "
                "chưa làm nháp trực tiếp được · (3) **chưa trả lời** — cần thí nghiệm điểm → SAM 3"],
    ["So với model nào", "Điểm vs box (EXP-002), 2B vs 4B, cùng gold v1"],
    ["Cải thiện", "Ghép box + điểm (H1) · loại câu trả lời lặp · điểm → SAM 3 + lọc (H2) · nhiều điểm / ảnh (H3) — LVL-RPT-007"],
], [3.4, 13.1])

# ============================================================================= 1 thu gi
doc.add_heading("1. Thử gì, chấm thế nào", 1)
para(doc, "**Giống hệt EXP-002** (ảnh, 289 khung gold v1, 7 lớp, 2 model, luật ghép, bootstrap), **chỉ đổi câu hỏi**: xin **điểm** "
          "“Point to every <lỗi> on the cable in this image. Output a JSON list only: [{\"point_2d\": [x, y], …}]. If there is none, output [].” "
          "→ so được trực tiếp **điểm vs box** trên cùng dữ liệu. Trước lượt chính thức chạy thử 20 khung DEV (TRAIN, không phải gold) "
          "để chọn thang toạ độ.")
fig(doc, FIG / "fig4_evaluation.png", "Hình 1 — Cách chấm điểm (trên) và chứng minh Precision / Recall / F1 từ số điểm đúng (TP), thừa (FP), "
    "lỗi bị sót (FN) của mỗi model (dưới). Gold v1, gộp 7 lớp.")

# ============================================================================= Q1
doc.add_heading("2. Câu hỏi 1 — Qwen có trả được điểm không?", 1)
SC = {"rel1000": "thang 0–1000", "pixel_resized": "pixel ảnh thu nhỏ", "pixel_orig": "pixel ảnh gốc"}
table(doc, ["", "Qwen3-VL 2B", "Qwen3-VL 4B"], [
    ["Chạy thử 20 khung DEV: điểm trúng theo cách đọc toạ độ",
     " · ".join(f"{SC[s]} {CC['qwen3vl_2b']['scales'][s]['hit_iou03']}" for s in SC),
     " · ".join(f"{SC[s]} {CC['qwen3vl_4b']['scales'][s]['hit_iou03']}" for s in SC)],
    ["Thang chọn", "0–1000 (Andy chấp nhận ngoại lệ T3, #269)", "0–1000 (T3 đạt)"],
    ["Lượt chính thức", f"{PPA['qwen3vl_2b']['calls']:,}", f"{PPA['qwen3vl_4b']['calls']:,}"],
    ["Câu trả lời **không đọc được**", f"**{PPA['qwen3vl_2b']['unparsed']} ({100 * PPA['qwen3vl_2b']['unparsed'] / PPA['qwen3vl_2b']['calls']:.1f} %)** — vượt ngưỡng 5 %",
     f"{PPA['qwen3vl_4b']['unparsed']} ({100 * PPA['qwen3vl_4b']['unparsed'] / PPA['qwen3vl_4b']['calls']:.1f} %) — đạt"],
    ["Trả **đúng 1 điểm**", f"{PPA['qwen3vl_2b']['one_point']:,} / {PPA['qwen3vl_2b']['calls']:,}", f"{PPA['qwen3vl_4b']['one_point']:,} / {PPA['qwen3vl_4b']['calls']:,}"],
    ["Câu trả lời **lặp ≥ 6 điểm** (điểm sinh ra)", f"{PPA['qwen3vl_2b']['runaway_calls']} ({PPA['qwen3vl_2b']['runaway_points']} điểm)",
     f"**{PPA['qwen3vl_4b']['runaway_calls']} ({PPA['qwen3vl_4b']['runaway_points']} / {PPA['qwen3vl_4b']['points']} điểm = "
     f"{100 * PPA['qwen3vl_4b']['runaway_points'] / PPA['qwen3vl_4b']['points']:.0f} %)**"],
    ["Tốc độ · VRAM", f"{PT['qwen3vl_2b']['perf']['sec_median']:.2f} s / lượt · {PT['qwen3vl_2b']['perf']['vram_peak_mb']:,} MB",
     f"{PT['qwen3vl_4b']['perf']['sec_median']:.2f} s / lượt · {PT['qwen3vl_4b']['perf']['vram_peak_mb']:,} MB"],
], [5.2, 5.6, 5.7])
fig(doc, FIG / "fig3_points_per_answer.png", "Hình 2 — (A) Số điểm trong mỗi câu trả lời: gần như luôn đúng 1 điểm, kể cả khi ảnh có ≥ 2 lỗi cùng lớp. "
    "(B) Phần điểm đến từ câu trả lời lặp (≥ 6 điểm): 4B 43 % tổng điểm — nguồn điểm thừa chính.")
answer(doc, "**Trả lời câu hỏi 1: CÓ** — cả hai model trả điểm theo thang 0–1000. **4B ổn định** (không đọc được 0,8 %); **2B hỏng định dạng 18 %** "
            "(lặp chuỗi điểm tới khi bị cắt). Cả hai **gần như luôn trả đúng 1 điểm / câu hỏi** → mỗi câu hỏi tìm tối đa 1 lỗi; "
            "4B thỉnh thoảng **lặp ≥ 6 điểm** và chính các câu đó sinh 43 % điểm thừa.")

# ============================================================================= Q2
doc.add_heading("3. Câu hỏi 2 — Điểm hay box tìm lỗi tốt hơn?", 1)
rows = []
for k, nm in (("qwen3vl_2b", "2B"), ("qwen3vl_4b", "4B")):
    for kind, g in (("box (EXP-002)", gb[k]), ("**điểm (EXP-004)**", gp[k])):
        rows.append([f"{nm} · {kind}", f"{pct(g['f1'])} {ci(g['f1_ci95'])}", pct(g["precision"]), f"**{pct(g['recall'])}**" if "điểm" in kind else pct(g["recall"]),
                     f"{g['tp']} / {g['fp']} / {g['fn']}"])
table(doc, ["Model · đầu ra", "F1 % [KTC 95 %]", "Precision %", "Recall %", "Đúng / thừa / sót"], rows, [4.2, 3.6, 2.4, 2.4, 3.9])
fig(doc, FIG / "fig1_point_vs_box.png", "Hình 3 — Điểm vs box cùng gold v1. Trên: gộp 7 lớp (Recall tăng, Precision giảm). Dưới: từng lớp, "
    "Recall / Precision của box (nhạt) và điểm (đậm) cho 2B và 4B.")
rows = [[c, f"{pct(cb['qwen3vl_2b'][c]['recall'])} → **{pct(cp['qwen3vl_2b'][c]['recall'])}**",
         f"{pct(cb['qwen3vl_4b'][c]['recall'])} → **{pct(cp['qwen3vl_4b'][c]['recall'])}**",
         f"{pct(cp['qwen3vl_2b'][c]['precision'])} / {pct(cp['qwen3vl_4b'][c]['precision'])}", cp["qwen3vl_2b"][c]["n_units"]] for c in CLS]
table(doc, ["Lớp", "Recall 2B box → điểm", "Recall 4B box → điểm", "Precision điểm 2B / 4B", "Nhóm độc lập"], rows, [3.2, 3.6, 3.6, 3.6, 2.5])
fig(doc, FIG / "fig2_point_examples.png", "Hình 4 — Điểm trên ảnh thật (cùng 4 khung Hình 3 của EXP-002). Chấm xanh dương = điểm đúng · chấm đỏ = "
    "điểm thừa · khung xanh lá = lỗi được tìm thấy · khung vàng = lỗi bị sót. 4B: các cụm chấm đỏ là câu trả lời lặp.")
answer(doc, f"**Trả lời câu hỏi 2: điểm TÌM ĐƯỢC NHIỀU LỖI HƠN box, nhưng THỪA nhiều hơn.** Recall gộp 2B {pct(gb['qwen3vl_2b']['recall'])} → "
            f"**{pct(gp['qwen3vl_2b']['recall'])}**, 4B {pct(gb['qwen3vl_4b']['recall'])} → **{pct(gp['qwen3vl_4b']['recall'])}**; tăng mạnh ở lỗi gọn "
            f"(bent, crushed, welded, deposit). Precision giảm (2B {pct(gp['qwen3vl_2b']['precision'])}, 4B {pct(gp['qwen3vl_4b']['precision'])} %) nên "
            "**F1 thấp hơn box**. Lỗi dài / mảnh vẫn thấp: " + " · ".join(
                f"{c} {pct(cp['qwen3vl_2b'][c]['recall'])} / {pct(cp['qwen3vl_4b'][c]['recall'])} %" for c in THIN) +
            " (2B / 4B) — một điểm khó đại diện cho vết dài. Lưu ý: luật điểm dễ hơn box, nên một phần Recall tăng là nhờ luật.")
bullets(doc, [
    "**Vì sao thừa nhiều:** model trả 1 điểm cho **mọi** câu hỏi lớp, kể cả lớp không có trên ảnh; nhiều điểm của các câu hỏi khác nhau chỉ vào "
    "**cùng một chỗ hỏng** (chỉ 1 điểm được tính đúng); 4B có câu trả lời lặp.",
    "**welded strand 4B** là ngoại lệ tốt: Recall " + pct(cp["qwen3vl_4b"]["welded strand"]["recall"]) + " %, Precision "
    + pct(cp["qwen3vl_4b"]["welded strand"]["precision"]) + " % — nhưng chỉ 1 nhóm lỗi độc lập → chưa tin được.",
    "Số theo lớp chỉ mô tả: mỗi lớp 1–5 nhóm lỗi độc lập (gold v1 tổng 9 nhóm).",
])

# ============================================================================= Q3
doc.add_heading("4. Câu hỏi 3 — Điểm có dùng làm đầu vào SAM 3 được không?", 1)
para(doc, "EXP-004 **không chạy SAM 3**, nên câu này **chưa trả lời bằng số**. Bằng chứng hiện có:")
bullets(doc, [
    f"**EXP-003 lượt 1 (LVL):** với 1 điểm, luật “chọn mask điểm số cao nhất” của SAM 3 chọn mask **cả sợi cáp** "
    f"(~{min(S0):,}–{max(S0):,} px, ~26 % ảnh) thay vì vùng lỗi.",
    "**Auto_Label (CAL-RPT-018, tham khảo):** SAM 2 / 2.1 / SAM 3 nhận điểm **tô tràn cả thân cáp** trên khe dài (IoU 0,01–0,02), "
    "chỉ ổn với vết dạng mảng (0,585).",
    "**EXP-003 lượt 2 (đang chạy):** tầng (a) đo SAM 3 với **điểm chuẩn** từ mask chuyên gia → cho biết mức trần trước khi thử điểm Qwen.",
])
answer(doc, "**Trả lời câu hỏi 3: CHƯA** — cần thí nghiệm “điểm Qwen → SAM 3” (H2, LVL-RPT-007) sau khi có tầng (a) EXP-003. "
            "Khả năng **chỉ hợp lỗi gọn** (bent, crushed, welded, deposit); với lỗi dài / mảnh bằng chứng hiện tại **không ủng hộ** (đang hỏi tư vấn LVL-CONS-022).")

# ============================================================================= 5 ket luan
doc.add_heading("5. Kết luận — mỗi kết luận kèm số và hình", 1)
table(doc, ["#", "Kết luận", "Số liệu (gold v1)", "Hình"], [
    ["1", "Qwen **trả được điểm**; 4B ổn định, 2B hỏng định dạng",
     f"Không đọc được 2B {100 * PPA['qwen3vl_2b']['unparsed'] / PPA['qwen3vl_2b']['calls']:.1f} % · 4B "
     f"{100 * PPA['qwen3vl_4b']['unparsed'] / PPA['qwen3vl_4b']['calls']:.1f} %", "Hình 2"],
    ["2", "**Điểm tìm được nhiều lỗi hơn box**",
     f"Recall 2B {pct(gb['qwen3vl_2b']['recall'])} → {pct(gp['qwen3vl_2b']['recall'])} · 4B {pct(gb['qwen3vl_4b']['recall'])} → {pct(gp['qwen3vl_4b']['recall'])}",
     "Hình 3"],
    ["3", "**Điểm thừa rất nhiều** → F1 thấp hơn box",
     f"Thừa / đúng: 2B {gp['qwen3vl_2b']['fp']} / {gp['qwen3vl_2b']['tp']} · 4B {gp['qwen3vl_4b']['fp']} / {gp['qwen3vl_4b']['tp']}", "Hình 1, 4"],
    ["4", "Model **trả 1 điểm / câu hỏi**; 4B **lặp** tạo phần lớn điểm thừa",
     f"1 điểm: {PPA['qwen3vl_2b']['one_point']} / {PPA['qwen3vl_4b']['one_point']} lượt · lặp 4B: "
     f"{PPA['qwen3vl_4b']['runaway_points']} / {PPA['qwen3vl_4b']['points']} điểm", "Hình 2"],
    ["5", "**Lỗi dài / mảnh vẫn khó** với điểm",
     " · ".join(f"{c} R {pct(cp['qwen3vl_2b'][c]['recall'])} / {pct(cp['qwen3vl_4b'][c]['recall'])} %" for c in THIN), "Hình 3"],
    ["6", "Điểm → SAM 3: **chưa đo**; bằng chứng hiện có không ủng hộ cho lỗi dài", "EXP-003 lượt 1 · CAL-RPT-018", "—"],
], [0.7, 5.4, 7.9, 2.5])
doc.add_heading("Giải pháp cần thử (LVL-RPT-007 Giai đoạn 2)", 2)
table(doc, ["Vấn đề đo được", "Giải pháp", "GPU", "Mã"], [
    ["Điểm thừa (KL 3)", "**Ghép box + điểm**: chỉ giữ box có điểm nằm trong", "không", "H1"],
    ["Câu trả lời lặp (KL 4)", "**Loại câu trả lời ≥ N điểm** (N chọn trên DEV)", "không", "H1 / H3"],
    ["1 điểm / câu hỏi (KL 4)", "**Cắt ảnh thành ô** / hỏi lặp để lấy nhiều điểm", "ít", "H3"],
    ["Lỗi dài / mảnh (KL 5)", "Điểm → SAM 3 + lọc (lỗi gọn); lỗi dài: chờ tư vấn CONS-022", "~30 phút", "H2"],
], [4.2, 7.4, 1.8, 3.1])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
