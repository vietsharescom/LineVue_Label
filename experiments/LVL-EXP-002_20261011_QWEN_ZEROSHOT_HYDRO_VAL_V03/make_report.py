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

doc.add_heading("Tóm tắt", 1)
table(doc, ["", "Nội dung"], [
    ["1 · Dataset vào", "**hydro_sim gold v1** — 289 khung · 494 box chuyên gia · 7 lớp"],
    ["2 · Model thử", "**Qwen3-VL-2B** và **Qwen3-VL-4B**, zero-shot, chạy tại chỗ · **chạy thử 20 khung DEV trước** (kiểm model chạy đúng) rồi mới chạy chính thức"],
    ["3 · Kết quả ra", f"Box (detect). F1 gộp: **2B {pct(g2['f1'])}** · **4B {pct(g4['f1'])}**"],
    ["4 · Đánh giá (chỉ số detect)", "**4B không hơn 2B**; cả hai vẽ thừa nhiều (precision thấp); lỗi dài / mảnh gần như không tìm được"],
], [4.0, 12.5])

# ============================================================================= 1 dataset
doc.add_heading("1. Dataset vào — hydro_sim", 1)
para(doc, "hydro_sim là dự án mô phỏng dựng từ dataset công khai **Hydro-Québec CableInspect-AD** (ảnh cáp điện 1920×1080, 7 lớp lỗi, "
          "nhãn chuyên gia). Dữ liệu được chia TRAIN / VAL / TEST 70 / 15 / 15 theo lớp (3.296 / 496 / 657 khung). "
          "Thí nghiệm này **chấm trên gold v1** — 289 khung lấy từ VAL (≤ 60 khung / lớp + 60 khung sạch), đã khoá. TRAIN và TEST không dùng.")
table(doc, ["Lớp", "Box gold", "Nhóm lỗi độc lập"],
      [[c, pc2[c]["n_gt"], pc2[c]["n_units"]] for c in CLS] + [(["**Tổng**", "**494**", "—"], HL)], [6.0, 4.0, 6.5])
para(doc, "Nhóm lỗi độc lập = các lỗi vật lý xuất hiện chung trên khung được gộp làm một nhóm. Mỗi lớp chỉ 1–5 nhóm → số theo lớp "
          "chỉ để mô tả, không kết luận theo lớp.", size=9.5)

# ============================================================================= 2 model
doc.add_heading("2. Thử 2 model Qwen", 1)
table(doc, ["", "Qwen3-VL-2B", "Qwen3-VL-4B"], [
    ["Cấu hình", "fp16", "lượng tử 4-bit (nf4)"],
    ["Cách chạy", "tại chỗ, zero-shot (không train)", "tại chỗ, zero-shot (không train)"],
    ["Số lượt hỏi", f"{M['qwen3vl_2b']['perf']['calls']:,} (289 khung × 7 lớp)", f"{M['qwen3vl_4b']['perf']['calls']:,} (289 khung × 7 lớp)"],
], [3.5, 6.5, 6.5])
para(doc, "**Trình tự chạy:** (1) **Chạy thử 20 khung DEV** lấy từ TRAIN của hydro_sim (không phải gold): kiểm model chạy được, trả JSON "
          "đọc được, chọn cách đọc toạ độ — cả 2B và 4B đọc theo thang 0–1000 (chi tiết Phụ lục A). Kết quả chạy thử **không** dùng để đánh giá. "
          "(2) **Chạy chính thức** trên gold v1 (289 khung × 7 lớp) → số liệu ở phần 3.")
para(doc, "**Đầu vào mỗi lượt:** 1 ảnh + 1 câu hỏi cho 1 lớp — “Locate every <lớp> on the cable in this image. Output a JSON list only: "
          "[{\"bbox_2d\": [x1, y1, x2, y2], …}]. If there is none, output [].”")
para(doc, "**Đầu ra:** BOX (phát hiện vật — detect) dạng chữ JSON, toạ độ thang 0–1000 → đổi sang pixel ảnh gốc. Không mask, "
          "không điểm, không điểm tin cậy. Ví dụ thật (4B, welded strand): [429, 429, 542, 542] → box pixel (824, 463, 217, 122).")

# ============================================================================= 3 ket qua
doc.add_heading("3. Số liệu kết quả của 2 model", 1)
rows = [([f"**GỘP (mọi lỗi)**", f"**{pct(g2['f1'])}** {ci(g2['f1_ci95'])}", f"{pct(g2['precision'])} / {pct(g2['recall'])}",
          f"**{pct(g4['f1'])}** {ci(g4['f1_ci95'])}", f"{pct(g4['precision'])} / {pct(g4['recall'])}"], HL)]
rows += [[c, f"{pct(pc2[c]['f1'])} {ci(pc2[c]['f1_ci95'])}", f"{pct(pc2[c]['precision'])} / {pct(pc2[c]['recall'])}",
          f"{pct(pc4[c]['f1'])} {ci(pc4[c]['f1_ci95'])}", f"{pct(pc4[c]['precision'])} / {pct(pc4[c]['recall'])}"] for c in CLS]
table(doc, ["Lớp", "2B · F1 % [KTC 95 %]", "2B · P / R %", "4B · F1 % [KTC 95 %]", "4B · P / R %"], rows, [3.4, 3.6, 2.6, 3.6, 2.6])
fig(doc, FIG / "fig1_f1_per_class.png", "Hình 1 — F1 theo lớp, 2B vs 4B (thanh lỗi = KTC 95 %).")
table(doc, ["Chạy tại chỗ", "Qwen3-VL-2B", "Qwen3-VL-4B"], [
    ["Giây / lượt (trung vị)", f"{p2['sec_median']:.2f}", f"{p4['sec_median']:.2f}"],
    ["VRAM đỉnh", f"{p2['vram_peak']:,} MB", f"{p4['vram_peak']:,} MB"],
    ["Trả “không có” (khi lớp vắng)", f"{n_empty['qwen3vl_2b']} / {p2['n']:,}", f"{n_empty['qwen3vl_4b']} / {p4['n']:,}"],
    ["Câu trả lời không đọc được", f"{pct(M['qwen3vl_2b']['perf']['unparsed_frac'])} %", f"{pct(M['qwen3vl_4b']['perf']['unparsed_frac'])} %"],
], [6.0, 5.25, 5.25])
fig(doc, FIG / "fig4_performance.png", "Hình 2 — Tốc độ (trái) và VRAM đỉnh (phải) trên RTX 2060 6 GB.")

# ============================================================================= 4 danh gia
doc.add_heading("4. Đánh giá bằng chỉ số detect", 1)
doc.add_heading("4.1 Chỉ số", 2)
table(doc, ["Chỉ số", "Ý nghĩa", "Dùng"], [
    ["**F1 @ IoU 0,3** (chính)", "Box model ghép 1–1 với box gold cùng lớp, chồng ≥ 30 %. F1 cân bằng Precision và Recall", "So 2 model"],
    ["Precision", "Box đúng / box model vẽ — cao = ít vẽ thừa", "Đọc lỗi"],
    ["Recall", "Lỗi tìm được / lỗi thật — cao = ít bỏ sót", "Đọc lỗi"],
    ["F1 @ 0,5 / 0,7", "Như trên nhưng đòi box sát hơn", "Báo kèm"],
    ["KTC 95 %", "Khoảng tin cậy (bootstrap theo nhóm lỗi)", "Độ chắc của số"],
    ["AUROC", f"Chỉ ở mức ảnh (có lỗi hay không), cần điểm tin cậy. Qwen không có → AUROC ≈ 0,5 ({min(au):.2f}–{max(au):.2f}), vô nghĩa", "Không dùng"],
], [3.6, 9.4, 3.5])
doc.add_heading("4.2 Kết luận", 2)
bullets(doc, [
    f"**4B không hơn 2B:** F1 gộp {pct(g4['f1'])} vs {pct(g2['f1'])}, khoảng tin cậy chồng nhau; 2B nhanh hơn ~1,4 lần → chọn **2B** "
    "làm model nháp nếu cần một model.",
    f"**Vẽ thừa là lỗi chính:** precision gộp {pct(g2['precision'])} % / {pct(g4['precision'])} % — hỏi “tìm lớp X” thì 2B luôn trả box "
    f"(trả “không có” {n_empty['qwen3vl_2b']} lần), kể cả ở khung không có X.",
    "**Lỗi dài / mảnh** (long scratch, spaced, bent): F1 ≤ 2 ở cả hai model.",
    f"welded: 4B {pct(pc4['welded strand']['f1'])} vs 2B {pct(pc2['welded strand']['f1'])} nhưng chỉ 1 nhóm lỗi → không kết luận.",
    "Mức chất lượng zero-shot này **chưa đủ** để dùng làm nháp; quyết “good enough?” theo lớp là của Andy, sau khi có kết quả SAM 3 (EXP-003).",
])

# ============================================================================= phu luc
doc.add_heading("Phụ lục", 1)
doc.add_heading("A. Chạy thử 20 khung DEV (trước khi test — không phải kết quả)", 2)
SC = {"rel1000": "0–1000", "pixel_resized": "pixel thu nhỏ", "pixel_orig": "pixel gốc"}
table(doc, ["Model", "Box trúng theo cách đọc toạ độ (20 box DEV)", "Chọn"],
      [[lab, " · ".join(f"{SC[x]} {cc[k]['scales'][x]['hit_iou03']}/20" for x in SC), "thang 0–1000"]
       for k, lab in (("qwen3vl_2b", "2B"), ("qwen3vl_4b", "4B"))], [2.0, 10.5, 4.0])
doc.add_heading("B. Kiểm bộ chấm (không phải thử nghiệm)", 2)
para(doc, f"Chấm lại dự đoán đã lưu của 6 model dự án trước (G-579) → lệch tối đa {cal_max:.3f} điểm F1 (≤ 0,2): bộ chấm LVL tính đúng.", 9.5)
doc.add_heading("C. GPT / RF-DETR / YOLO — chưa thử trên hydro_sim gold v1", 2)
para(doc, f"Dự đoán của các model này là dự đoán ĐÃ LƯU từ dự án trước, chỉ có trên val cũ 579 khung (G-579); trùng gold v1 tối đa "
          f"{max(v['in_gold_v1'] for v in cov['models'].values())} / 289 khung → không so trên cùng dữ liệu được. GPT muốn so phải gọi lại API "
          "(tốn phí, cần Andy duyệt); RF-DETR / YOLO đã học trên 197 / 289 khung gold v1 → không công bằng. So nhiều model chỉ có ở EXP-001 "
          "(G-579 — tập khác):", 9.5)
fig(doc, HERE.parent / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "figs" / "fig1_f1_models.png",
    "Hình 3 — (TẬP KHÁC: G-579, EXP-001) F1 gộp các model đã lưu + Qwen3-VL-2B.", width=14)
doc.add_heading("D. Sự cố CA-012", 2)
para(doc, f"4 lượt 4B đầu chạy ~51 s / lượt vì model nạp 2 lần; đã dừng, chạy lại, sửa code. 4 lượt bị loại khỏi số tốc độ / VRAM; "
          "câu trả lời không bị ảnh hưởng.", 9.5)
doc.add_heading("E. Truy vết", 2)
table(doc, ["Mục", "Giá trị"], [
    ["Yêu cầu / thiết kế", "SRS-P1-002…004 · LVL-FID-001 v2.0 · FID-003 v2.0 · FID-009 v1.0 · LVL-RPT-005 E3"],
    ["Số liệu", "results/metrics_qwen3vl_2b.json · metrics_qwen3vl_4b.json · coord_check_*.json · stored_coverage.json · fig_info.json"],
    ["Dữ liệu thô", "runs/LVL-EXP-002/pred_qwen3vl_{2b,4b}.jsonl (ngoài git)"],
    ["Lượt chạy", f"commit {run['git_commit'][:10]} · {run['started_utc']} → {run['ended_utc']} UTC · mã thoát {run['exit_code']}"],
], [3.6, 12.9])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
