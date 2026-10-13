"""Bao cao Word EXP-002 cho Andy — 4 phan (Andy #265): 1 dataset vao (hydro_sim) · 2 hai model Qwen · 3 so lieu ket qua 2 model ·
4 danh gia bang chi so detect. Phu luc: chay thu DEV, kiem bo cham, su co CA-012, so voi GPT / RF-DETR / YOLO, truy vet.
So doc tu results/*.json va runs/LVL-EXP-002/*.jsonl — khong go tay. Chay tu goc repo:
  python experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/make_report.py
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
RES, FIG, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-002"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
KEYS = ("qwen3vl_2b", "qwen3vl_4b")
FAULT_SEC = 40
HL = "FFF4C2"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


M = {k: J(RES / f"metrics_{k}.json") for k in KEYS}
cal = J(RES / "calibration.json")
cc = {k: J(RES / f"coord_check_{k}.json") for k in KEYS}
info = J(RES / "fig_info.json")
cov = J(RES / "stored_coverage.json")
run = J(HERE / "RUN_INFO.json")
CLS = sorted(M["qwen3vl_2b"]["gold_v1"]["per_class"])
pc2, pc4 = M["qwen3vl_2b"]["gold_v1"]["per_class"], M["qwen3vl_4b"]["gold_v1"]["per_class"]
g2, g4 = M["qwen3vl_2b"]["gold_v1"]["aggregate"], M["qwen3vl_4b"]["gold_v1"]["aggregate"]
p2, p4 = info["perf_clean"]["qwen3vl_2b"], info["perf_clean"]["qwen3vl_4b"]


def _empty(r):
    return r["raw"].strip().strip("`").replace("json", "").strip() in ("[]", "")


rows_raw = {k: [json.loads(x) for x in (RUNS / f"pred_{k}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] for k in KEYS}
n_empty = {k: sum(_empty(r) for r in rows_raw[k] if r["sec"] < FAULT_SEC) for k in KEYS}
cal_max = max(abs(v["diff"]) for v in cal.values() if isinstance(v, dict))
au = [pc2[c]["image"]["auroc"] for c in CLS if pc2[c].get("image")]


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
    """rows: list hoac (list, mau). **...** in dam."""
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


def fig(doc, path, caption, width=16.5):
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


doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-002 · Báo cáo thử nghiệm {VERSION}"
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
p.add_run("So sánh 2 model Qwen3-VL (2B · 4B) tìm lỗi (detect) trên dataset hydro_sim").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-002 · README {VERSION} · DONE · duyệt kế hoạch: Andy #220"],
    ["Ô slide", "Slide 1 ô 3 “VLM finds items — Qwen locally” · Slide 3 Phase 1 (đánh giá VLM mở họ Qwen tại chỗ)"],
    ["Ngày chạy", "12/10/2026 · máy RTX 2060 6 GB"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)                     # mau 8 cau — EXP_TEMPLATE §0 (Andy #275)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Chọn **Qwen3-VL 2B hay 4B** để tìm lỗi (slide 1 ô 3), chấm trên **gold v1** của hydro_sim"],
    ["Chỉ số", "**F1 @ IoU 0,3** (+ Precision / Recall, KTC 95 %). Không dùng AUROC: Qwen không trả điểm tin cậy"],
    ["Đầu vào", "Ảnh **hydro_sim** gốc (không lấy từ model trước): 289 khung gold v1 × 1 câu hỏi cho mỗi lớp trong 7 lớp. "
                "Chạy thử 20 khung DEV trước để kiểm model chạy đúng"],
    ["Đầu ra", "**Box** (4 toạ độ góc). Qwen trả thang 0–1000, code đổi sang pixel ảnh gốc để so với box gold"],
    ["Độ chính xác", f"F1 gộp **2B {pct(g2['f1'])}** {ci(g2['f1_ci95'])} · **4B {pct(g4['f1'])}** {ci(g4['f1_ci95'])}; "
                     f"P {pct(g2['precision'])} / {pct(g4['precision'])} %"],
    ["Ổn chưa", "Chạy hợp lệ (C0, C4 ĐẠT). **Hiệu quả chưa cao, tốn công review**: nhiều box thừa, lỗi dài / mảnh F1 ≤ 2"],
    ["So với model nào", "**2B ≈ 4B** (KTC chồng nhau, 2B nhanh hơn ~1,4 lần). GPT / RF-DETR / YOLO chưa chạy trên gold v1"],
    ["Cải thiện", "(1) Thử **điểm** thay box — EXP-004 · (2) GPT trên gold v1 (tốn phí, cần duyệt) · (3) Box → SAM 3 (EXP-003 tầng b)"],
], [3.4, 13.1])

# ============================================================================= 1 dataset
doc.add_heading("1. Dataset vào — hydro_sim", 1)
para(doc, "hydro_sim là dự án mô phỏng dựng từ dataset công khai **Hydro-Québec CableInspect-AD** (ảnh cáp điện 1920×1080, 7 lớp lỗi, "
          "nhãn chuyên gia). Dữ liệu được chia TRAIN / VAL / TEST 70 / 15 / 15 theo lớp (3.296 / 496 / 657 khung). "
          "Thí nghiệm này **chấm trên gold v1** — 289 khung lấy từ VAL (≤ 60 khung / lớp + 60 khung sạch), đã khoá. TRAIN và TEST không dùng.")
para(doc, "**Hydro gốc và hydro_sim khác nhau thế nào?** **Hydro gốc** là dataset công khai CableInspect-AD của Hydro-Québec — "
          "7 lớp cố định, 193 lỗi vật lý, lệch lớp. **hydro_sim** là **dự án LVL dựng từ ảnh Hydro gốc để mô phỏng một dự án LineVue** "
          "(chưa có dữ liệu LineVue — OPN-01): khai lớp như một khách, chia 3 tập, dựng gold riêng. Kết quả chỉ nói về dữ liệu mô phỏng; "
          "Hydro không dùng để thiết kế (Andy 2026-10-11: “Hydro chỉ là mô phỏng”).")
table(doc, ["Tiêu chí", "Hydro gốc (CableInspect-AD)", "hydro_sim — dựng để mô phỏng LineVue", "Yêu cầu LineVue tương ứng"], [
    ["Nguồn", "Hydro-Québec, công khai (CC BY-NC-SA) · 4.798 khung video · 3 cáp · 18 video",
     "Dự án LVL riêng tên hydro_sim, dùng ảnh Hydro gốc", "1 khách = 1 dự án, không gộp dữ liệu"],
    ["Lớp", "**7 lớp cố định** do Hydro định nghĩa", "7 lớp **khai lại như một khách** (type · prompts) trong project.yaml",
     "Khách tự khai lớp bất kỳ (type · anchors · prompts)"],
    ["Lỗi vật lý / cân bằng", "**193 lỗi vật lý, lệch lớp** (15 bent → 80 spaced); 37 lỗi mang > 1 lớp",
     "Gold v1: **27 lỗi trong 9 nhóm** độc lập → số theo lớp chỉ mô tả", "Chưa biết (chờ dữ liệu LineVue)"],
    ["Nhãn", "Chuyên gia Hydro: 3.864 box · 976 mask", "**Gold v1** = 289 khung · 494 box lấy từ nhãn chuyên gia, đóng băng, chỉ để chấm",
     "Gold do người gán, không bao giờ train"],
    ["Chia dữ liệu", "Phép chia Auto_Label: train 2.514 · val 579 · test 790 · loại 915",
     "Chia lại v3: TRAIN 3.296 · VAL 496 · TEST 657 (70 / 15 / 15 theo lớp)", "3 tập không trộn, chia khi tạo dự án (ô 0)"],
    ["Thông tin công ty / sản phẩm", "Không có", "Không dùng; câu hỏi chung “<lỗi> on the cable”", "Không dùng"],
    ["Đã dùng cho", "Auto_Label: train RF-DETR / YOLO, thử GPT / VLM (tập G-579)",
     "Thử model (EXP-001…004); sau này chạy toàn dây chuyền", "Phase 1: thử model + pipeline một người dùng"],
], [3.0, 4.4, 4.8, 4.3])
para(doc, "**Định nghĩa lớp.** Hydro gốc chỉ có **tên lớp** (mục categories trong tệp nhãn COCO; mỗi nhãn kèm rotation · gradation · anomaly_id), "
          "không có mô tả / prompt / ảnh mẫu. hydro_sim **khai lại 7 lớp như một khách** theo slide 1 ô 1 “type · anchors · prompts” "
          "(configs/projects/hydro_sim.project.yaml, definition_version 1):")
import yaml as _yaml
_pj = _yaml.safe_load((HERE.parents[1] / "configs" / "projects" / "hydro_sim.project.yaml").read_text(encoding="utf-8"))
_cats = {c["name"]: c["id"] for c in J(HERE.parents[1] / "data" / "raw" / "cableinspect_ad" / "cable_1.json")["categories"]}
table(doc, ["Hydro gốc (id · tên)", "hydro_sim class_id", "type", "prompt (câu hỏi cho VLM)", "anchors"],
      [[f"{_cats[c['name']]} · {c['name']}", c["class_id"], c["type"], f"“{c['prompts'][0]}”", "[] trống (OPN-09)"]
       for c in sorted(_pj["classes"], key=lambda c: _cats[c["name"]])], [3.4, 3.2, 1.4, 5.6, 2.9])
# ============================================================================= 2 model
doc.add_heading("2. Thử 2 model Qwen", 1)
para(doc, "**Trình tự chạy:** (1) **Chạy thử 20 khung DEV** lấy từ TRAIN của hydro_sim (không phải gold): kiểm model chạy được, trả JSON "
          "đọc được, chọn cách đọc toạ độ — cả 2B và 4B đọc theo thang 0–1000. Kết quả chạy thử **không** dùng để đánh giá. "
          "(2) **Chạy chính thức** trên gold v1 (289 khung × 7 lớp) → số liệu ở phần 3.")
para(doc, "**Đầu vào mỗi lượt:** 1 ảnh + 1 câu hỏi cho 1 lớp — “Locate every <lớp> on the cable in this image. Output a JSON list only: "
          "[{\"bbox_2d\": [x1, y1, x2, y2], …}]. If there is none, output [].”")
para(doc, "**Đầu ra:** BOX (phát hiện vật — detect) dạng chữ JSON, toạ độ thang 0–1000 → đổi sang pixel ảnh gốc. Không mask, "
          "không điểm, không điểm tin cậy. Ví dụ thật (4B, welded strand): [429, 429, 542, 542] → box pixel (824, 463, 217, 122).")

# ============================================================================= 3 ket qua
doc.add_heading("3. Số liệu kết quả của 2 model", 1)
rows = [([f"**GỘP (7 lớp = 1 lớp “lỗi”)**", f"**{pct(g2['f1'])}** {ci(g2['f1_ci95'])}", f"{pct(g2['precision'])} / {pct(g2['recall'])}",
          f"**{pct(g4['f1'])}** {ci(g4['f1_ci95'])}", f"{pct(g4['precision'])} / {pct(g4['recall'])}"], HL)]
rows += [[c, f"{pct(pc2[c]['f1'])} {ci(pc2[c]['f1_ci95'])}", f"{pct(pc2[c]['precision'])} / {pct(pc2[c]['recall'])}",
          f"{pct(pc4[c]['f1'])} {ci(pc4[c]['f1_ci95'])}", f"{pct(pc4[c]['precision'])} / {pct(pc4[c]['recall'])}"] for c in CLS]
table(doc, ["Lớp", "2B · F1 % [KTC 95 %]", "2B · P / R %", "4B · F1 % [KTC 95 %]", "4B · P / R %"], rows, [3.4, 3.6, 2.6, 3.6, 2.6])
fig(doc, FIG / "fig6_results_overview.png", "Hình 1 — Kết quả 2 model: Cột trái GỘP (7 lớp = 1 lớp “lỗi”, chỉ cần đúng chỗ): (A) F1 / P / R · (D) F1 khi đòi box sát hơn. Cột phải TÁCH 7 LỚP (phải đúng tên lớp): (B) F1 · (C) Precision vs Recall (cỡ chấm = số box gold) (fig_results.py).", width=17)

# ============================================================================= 4 danh gia
doc.add_heading("4. Đánh giá bằng chỉ số detect", 1)
fig(doc, FIG / "fig7_evaluation.png", "Hình 2 — Cách đánh giá detect (trên) và chứng minh F1 / Precision / Recall: tính trực tiếp từ số box đúng (TP), thừa (FP), sót (FN) của mỗi model (dưới) — gold v1, gộp, IoU ≥ 0,3.", width=17)
fig(doc, FIG / "fig8_gold_examples.png", "Hình 3 — Ảnh thật: model vẽ box ở đâu so với đáp án. Mỗi hàng 1 khung gold, trái 2B, phải 4B. "
    "Xanh lá = đáp án được tìm thấy · vàng = đáp án bị SÓT · xanh dương = box ĐÚNG · đỏ = box THỪA. "
    "Thấy rõ: box đỏ dài bao cả sợi cáp (kết luận 3) và lỗi dài / mảnh bị sót màu vàng (kết luận 4). Chỉ để minh hoạ, không dùng so 2B / 4B.", width=17)
fb3 = J(RES / "fp_breakdown.json")
para(doc, "**Kết luận Hình 3: với 2B và 4B, nháp tự động chưa giảm được công review.** Trên ảnh thật, cả hai model gặp cùng hai kiểu sai:")
bullets(doc, [
    "**Sót lỗi (vàng):** lỗi thật đáng lẽ phải thành box xanh dương (tìm đúng) thì vẫn là box vàng (model không vẽ). Nặng nhất ở lỗi "
    f"**dài / mảnh**: Recall long scratch {pct(pc2['long scratch']['recall'])} / {pct(pc4['long scratch']['recall'])} % · "
    f"spaced {pct(pc2['spaced strand']['recall'])} / {pct(pc4['spaced strand']['recall'])} % · "
    f"bent {pct(pc2['bent strand']['recall'])} / {pct(pc4['bent strand']['recall'])} % (2B / 4B).",
    f"**Vẽ thừa (đỏ):** box bao cả sợi cáp chiếm {100 * fb3['qwen3vl_2b']['fp_wide_frac']:.0f} % / "
    f"{100 * fb3['qwen3vl_4b']['fp_wide_frac']:.0f} % box thừa (2B / 4B).",
    "**Hệ quả cho người duyệt:** trên gần như mọi ảnh phải vừa **xoá box thừa** vừa **tự vẽ lại lỗi bị sót** → nháp không giúp "
    "được, có khi tốn công hơn gán từ đầu. Model chỉ ổn với lỗi tập trung, dễ nhìn (mảng deposit, chỗ welded).",
])
doc.add_heading("4.1 Kết luận — mỗi kết luận kèm số liệu và hình", 2)
fb = J(RES / "fp_breakdown.json")
r2, r4 = fb["qwen3vl_2b"], fb["qwen3vl_4b"]
thin = ("long scratch", "spaced strand", "bent strand")
table(doc, ["#", "Kết luận", "Số liệu (gold v1)", "Hình"], [
    ["1", "**2B ≈ 4B** — chọn 2B nếu cần 1 model (nhanh hơn)",
     f"F1 gộp 2B {pct(g2['f1'])} {ci(g2['f1_ci95'])} · 4B {pct(g4['f1'])} {ci(g4['f1_ci95'])} — KTC chồng nhau; "
     f"tốc độ {p2['sec_median']:.2f} vs {p4['sec_median']:.2f} s / lượt", "Hình 1A"],
    ["2", "**Vẽ thừa là lỗi chính** (Precision thấp)",
     f"Box thừa / box đúng: 2B {g2['fp']} / {g2['tp']} · 4B {g4['fp']} / {g4['tp']} (gần gấp 3)", "Hình 2"],
    ["3", "**Box thừa chủ yếu là 1 box bao cả sợi cáp**",
     f"Box rộng ≥ 80 % ảnh chiếm {100 * r2['fp_wide_frac']:.0f} % box thừa của 2B ({r2['fp_wide_cable']} / {r2['fp']}) và "
     f"{100 * r4['fp_wide_frac']:.0f} % của 4B ({r4['fp_wide_cable']} / {r4['fp']})", "Hình 3 (khung đỏ dài)"],
    ["4", "**Lỗi dài / mảnh gần như không tìm được**",
     " · ".join(f"{c} R {pct(pc2[c]['recall'])} / {pct(pc4[c]['recall'])} %" for c in thin) + " (2B / 4B)", "Hình 1B, 1C · Hình 3 (vàng)"],
    ["5", "**Box đặt lệch** — đòi sát hơn thì F1 giảm hơn nửa",
     f"F1 gộp IoU 0,3 → 0,7: 2B {pct(g2['f1'])} → {pct(g2['f1_iou0.7'])} · 4B {pct(g4['f1'])} → {pct(g4['f1_iou0.7'])}", "Hình 1D"],
    ["6", "welded 4B cao **chưa tin được**",
     f"F1 4B {pct(pc4['welded strand']['f1'])} vs 2B {pct(pc2['welded strand']['f1'])} nhưng chỉ {pc2['welded strand']['n_units']} nhóm độc lập", "Hình 1B (nền xám)"],
], [0.7, 5.0, 8.3, 2.5])
doc.add_heading("4.2 Tổng kết và giải pháp cần thử", 2)
para(doc, f"Qua so sánh trên hydro_sim gold v1, **2B và 4B cho hiệu quả tương đương và chưa cao** (F1 gộp {pct(g2['f1'])} / {pct(g4['f1'])}), "
          "và **tốn công review**: người duyệt phải xoá box thừa và vẽ lại lỗi bị sót, nhất là lỗi dài / mảnh. "
          "Để nháp tự động giảm được công review, cần thử các giải pháp sau — mỗi giải pháp nhắm đúng một vấn đề đo được ở 4.1:")
table(doc, ["Vấn đề đo được", "Giải pháp cần thử", "Thí nghiệm", "Trạng thái"], [
    ["Lỗi dài / mảnh bị sót (KL 4)", "Model trả **điểm** thay box", "EXP-004", "đang chạy GPU"],
    ["Box lệch, box bao cả sợi cáp (KL 3, 5)", "Box Qwen → **SAM 3** tạo mask sát lỗi → box / OBB", "EXP-003 tầng (b)", "Andy đã cho chạy, sau EXP-004"],
    ["Điểm → SAM 3", "Điểm Qwen → **SAM 3**", "EXP mới", "sau EXP-004"],
    ["Mốc so sánh", "**GPT** trên cùng gold v1", "EXP mới", "cần Andy duyệt (tốn phí)"],
], [4.6, 5.4, 2.8, 3.7])

# ============================================================================= 5 boi canh: so nhieu model (EXP-001, Andy #292)
doc.add_heading("5. Bối cảnh — Qwen so với các model khác (thử nghiệm trước, tập G-579)", 1)
para(doc, "Thí nghiệm này so **chi tiết Qwen 2B với 4B** trên gold v1. Để thấy Qwen đứng đâu so với các model khác, dưới đây là kết quả "
          "**EXP-001**: cùng dữ liệu Hydro nhưng trên **tập G-579** (579 khung val của dự án Auto_Label trước), cùng cách chấm **gộp F1 @ IoU 0,3**. "
          "Số của GPT / RF-DETR / YOLO là dự đoán đã lưu từ Auto_Label, chấm lại bằng bộ chấm LVL.")
table(doc, ["", "Hình 4 — so nhiều model (EXP-001)", "Báo cáo này — 2B vs 4B (EXP-002)"], [
    ["Dataset", "Hydro CableInspect-AD — tập **G-579** (val của Auto_Label)", "Hydro CableInspect-AD — **gold v1** (từ VAL v3 của LVL)"],
    ["Số khung / box gold", "579 khung · 441 box", "289 khung · 494 box"],
    ["Số lớp", "7 lớp lỗi cáp (chấm gộp)", "7 lớp lỗi cáp (gộp + tách từng lớp)"],
    ["Model", "7 model: RF-DETR, YOLO11n (có train) · GPT-6, GPT-4o · Qwen3-VL-2B, Qwen2.5-VL-3B, InternVL3-2B", "Qwen3-VL-2B · Qwen3-VL-4B"],
    ["Chỉ số", "F1 gộp @ IoU 0,3", "F1 gộp + theo lớp @ IoU 0,3"],
], [3.0, 6.9, 6.6])
fig(doc, HERE.parent / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "figs" / "fig1_f1_models.png",
    "Hình 4 — (TẬP G-579, EXP-001) F1 gộp các model. Xám = có train trên Hydro · tím = API độc quyền zero-shot · "
    "cam = Qwen3-VL tại chỗ · xanh = VLM mở đã lưu.", width=16.5)
bullets(doc, [
    "**Qwen thấp hơn các model khác trên G-579:** Qwen3-VL-2B **30,6** so với GPT-6 **74,4** (zero-shot, API) và RF-DETR / YOLO **~78–80** (có train).",
    "Qwen3-VL vẫn hơn các VLM mở cũ (Qwen2.5-VL-3B 23,1 · InternVL3-2B 2,8) và GPT-4o (7,0).",
    "**Lưu ý so sánh:** tập G-579 khác gold v1; RF-DETR / YOLO đã học trên ảnh Hydro nên không phải zero-shot — chỉ là mốc tham chiếu. "
    "GPT chưa chạy trên gold v1 (tốn phí, cần Andy duyệt).",
])
out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
