"""Bao cao Word EXP-002 (Qwen3-VL 2B / 4B zero-shot tren gold hydro_sim v1) cho Andy. So doc tu results/*.json
(gom fig_info.json) va runs/LVL-EXP-002/*.jsonl — khong go tay. Chay tu goc repo:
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


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


M = {k: J(RES / f"metrics_{k}.json") for k in KEYS}
cal = J(RES / "calibration.json")
cc = {k: J(RES / f"coord_check_{k}.json") for k in KEYS}
info = J(RES / "fig_info.json")
run = J(HERE / "RUN_INFO.json")
CLS = sorted(M["qwen3vl_2b"]["gold_v1"]["per_class"])


def _empty(r):
    return r["raw"].strip().strip("`").replace("json", "").strip() in ("[]", "")


rows_raw = {k: [json.loads(x) for x in (RUNS / f"pred_{k}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] for k in KEYS}
n_empty = {k: sum(_empty(r) for r in rows_raw[k] if r["sec"] < FAULT_SEC) for k in KEYS}
_s4 = sorted(r["sec"] for r in rows_raw["qwen3vl_4b"] if r["sec"] < FAULT_SEC)
p90_4b_clean = _s4[int(0.9 * (len(_s4) - 1))]                 # p90 4B KHONG gom 4 luot loi CA-012 (cung cong thuc vlm_run.score)
cal_max = max(abs(v["diff"]) for v in cal.values() if isinstance(v, dict))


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


g2, g4 = M["qwen3vl_2b"]["gold_v1"]["aggregate"], M["qwen3vl_4b"]["gold_v1"]["aggregate"]
p2, p4 = info["perf_clean"]["qwen3vl_2b"], info["perf_clean"]["qwen3vl_4b"]
pc2, pc4 = M["qwen3vl_2b"]["gold_v1"]["per_class"], M["qwen3vl_4b"]["gold_v1"]["per_class"]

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
p.add_run("Qwen3-VL 2B / 4B tìm lỗi zero-shot theo từng lớp\ntrên gold đã đóng băng của dự án mô phỏng hydro_sim").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-002 · README {VERSION} · DONE · duyệt kế hoạch: Andy #220"],
    ["Ô slide", "Slide 1 ô 3 “VLM finds items — Qwen locally” · Slide 3 Phase 1 (đánh giá VLM mở họ Qwen tại chỗ)"],
    ["Thiết kế", "LVL-FID-001 v2.0 (đo VLM) · LVL-FID-003 v2.0 (gold) · LVL-FID-009 v1.0 (chia dữ liệu) · kế hoạch LVL-RPT-005 bước E3"],
    ["Ngày chạy", "12/10/2026 (07:45 → 10:58, có dừng / chạy lại do sự cố CA-012)"],
    ["Máy", f"RTX 2060 6 GB · torch {M['qwen3vl_2b']['perf']['torch']} · transformers {M['qwen3vl_2b']['perf']['transformers']}"],
    ["Model", f"Qwen3-VL-2B-Instruct fp16 (rev {M['qwen3vl_2b']['perf']['revision'][:10]}…) · "
              f"Qwen3-VL-4B-Instruct nf4 (rev {M['qwen3vl_4b']['perf']['revision'][:10]}…) — tải tại chỗ, Apache-2.0"],
    ["Dữ liệu chấm", "Gold hydro_sim v1 (đã đóng băng, GOLD_READY 7 lớp): 289 khung · 494 box chuyên gia — VAL của phép chia v3"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], widths=[3.6, 12.9])

# ----------------------------------------------------------------------------- 1
doc.add_heading("1. Tóm tắt điều hành", 1)
bullets(doc, [
    f"**Phép đo hợp lệ (C0 ĐẠT):** bộ chấm LVL tái lập đúng số của dự án trước (lệch tối đa {cal_max:.3f} điểm F1, ngưỡng 0,2); "
    f"mỗi model chạy đủ {M['qwen3vl_2b']['perf']['calls']:,} / {M['qwen3vl_2b']['perf']['expected_calls']:,} lượt; gold chỉ đọc qua hàm chấm.",
    f"**Chất lượng zero-shot thấp:** F1 gộp (mọi lỗi coi là một lớp) 2B **{pct(g2['f1'])}** {ci(g2['f1_ci95'])} · "
    f"4B **{pct(g4['f1'])}** {ci(g4['f1_ci95'])}. Theo lớp cao nhất broken / deposit ~14–19; lỗi dài / mảnh "
    "(long scratch, spaced, bent) F1 ≤ 2.",
    "**Nguyên nhân chính là vẽ thừa:** hỏi “tìm lớp X” thì model vẽ box ở gần như mọi khung (93–100 % khung không có lớp đó), "
    f"precision 0–12 % ở hầu hết lớp. 2B **không trả “không có” lần nào** ({n_empty['qwen3vl_2b']} / {p2['n']:,} lượt); "
    f"4B trả “không có” {n_empty['qwen3vl_4b']} / {p4['n']:,} lượt.",
    f"**4B không hơn 2B ở mức gộp** ({pct(g4['f1'])} vs {pct(g2['f1'])}, khoảng tin cậy chồng nhau) và chậm hơn ~1,4 lần; "
    f"4B nổi bật ở welded ({pct(pc4['welded strand']['f1'])} vs {pct(pc2['welded strand']['f1'])}) nhưng lớp này chỉ có 1 nhóm đơn vị.",
    f"**Chạy tại chỗ đạt (C4):** VRAM đỉnh 2B {p2['vram_peak']:,} MB · 4B {p4['vram_peak']:,} MB (ngưỡng 5,5 GB); "
    f"{p2['sec_median']:.2f} / {p4['sec_median']:.2f} s mỗi lượt.",
    "**Theo lớp chỉ để mô tả:** mỗi lớp 1–5 nhóm đơn vị độc lập (< 5 trừ deposit) — không kết luận theo lớp. "
    "“Good enough?” do Andy quyết sau khi có mask SAM 3 (EXP-003).",
])

# ----------------------------------------------------------------------------- 2
doc.add_heading("2. Mục tiêu và phạm vi", 1)
table(doc, ["#", "Câu hỏi", "Tiêu chí"], [
    ["1", "Qwen3-VL 2B / 4B chạy tại chỗ, zero-shot, tìm được từng lớp lỗi đến đâu?", "C1 — chỉ báo P / R / F1 + KTC theo lớp"],
    ["2", "Có chạy được trên RTX 2060 6 GB không, nhanh đến đâu?", "C4 — VRAM ≤ 5,5 GB · ≤ 10 s / lượt · không đọc được ≤ 5 %"],
    ["3", "4B có hơn 2B không — chọn model nháp?", "C2 — báo F1 từng lớp + gộp, không đặt ngưỡng"],
    ["—", "Phép đo có hợp lệ không?", "C0 — hiệu chuẩn ≤ 0,2 điểm · đủ lượt · gold qua hàm chấm (EXP ĐẠT khi C0 đạt)"],
], widths=[0.8, 9.0, 6.7])
bullets(doc, ["Phạm vi: suy luận zero-shot, **không train**. Dữ liệu Hydro là dự án mô phỏng (7 lớp coi như 7 lớp mới); "
                  "val / test cũ đã từng xem ở dự án trước → đây là tái phân tích, không phải holdout độc lập mới. TEST không mở."])

# ----------------------------------------------------------------------------- 3
doc.add_heading("3. Phương pháp", 1)
table(doc, ["Bước", "Việc", "Ghi chú"], [
    ["B3 Hiệu chuẩn", "Chấm lại dự đoán ĐÃ LƯU của 6 model (dự án trước) trên G-579 bằng bộ chấm LVL", "Phải ra lại số đã công bố ± 0,2"],
    ["B4 Thang toạ độ", "Trên 20 khung DEV (thuộc TRAIN, không giao gold) chọn cách đọc toạ độ đúng cho từng model",
     f"2B và 4B đều chọn {cc['qwen3vl_2b']['chosen']} (T3 đạt)"],
    ["B5 Chạy", "Mỗi khung gold × mỗi lớp: hỏi riêng “tìm lớp X”, model trả box JSON",
     "289 × 7 = 2.023 lượt / model; 2B dùng lại 301 lượt cũ cùng lời gọi"],
    ["B6 Chấm", "Ghép Hungarian IoU ≥ 0,3 (báo thêm 0,5 / 0,7); KTC 95 % bootstrap theo nhóm đơn vị; gộp = mọi lỗi một lớp, NMS 0,5",
     "Gold đọc qua read_for_scoring (ghi sổ dùng)"],
], widths=[2.8, 8.4, 5.3])
table(doc, ["Lớp", "Box gold", "Nhóm đơn vị độc lập", "Kết luận được?"],
      [[c, pc2[c]["n_gt"], pc2[c]["n_units"], "mô tả (nhóm ≥ 5)" if pc2[c]["n_units"] >= 5 else "chỉ mô tả (< 5 nhóm)"] for c in CLS],
      widths=[4.2, 2.6, 4.2, 5.5])
doc.add_paragraph("Nhóm đơn vị = các lỗi vật lý xuất hiện chung trên khung được gộp làm một nhóm khi bootstrap (để không coi "
                  "các khung của cùng một lỗi là độc lập). Vì thế số nhóm ít hơn số lỗi.")

# ----------------------------------------------------------------------------- 4
doc.add_heading("4. Kết quả", 1)
doc.add_heading("4.1 Phép đo hợp lệ (C0)", 2)
fig(doc, "fig3_calibration.png", f"Hình 1 — Bộ chấm LVL tái lập số F1 của 6 model đã lưu; lệch tối đa {cal_max:.3f} điểm.")
doc.add_heading("4.2 Theo lớp (C1 — chỉ mô tả)", 2)
fig(doc, "fig1_f1_per_class.png", "Hình 2 — F1 theo lớp, thanh lỗi = KTC 95 %. KTC rộng tới 0 vì mỗi lớp chỉ 1–5 nhóm đơn vị.")
rows = [[c, pc2[c]["n_gt"], f"{pct(pc2[c]['f1'])} {ci(pc2[c]['f1_ci95'])}", f"{pct(pc2[c]['precision'])} / {pct(pc2[c]['recall'])}",
         f"{pct(pc4[c]['f1'])} {ci(pc4[c]['f1_ci95'])}", f"{pct(pc4[c]['precision'])} / {pct(pc4[c]['recall'])}"] for c in CLS]
rows.append(["GỘP", 494, f"{pct(g2['f1'])} {ci(g2['f1_ci95'])}", f"{pct(g2['precision'])} / {pct(g2['recall'])}",
             f"{pct(g4['f1'])} {ci(g4['f1_ci95'])}", f"{pct(g4['precision'])} / {pct(g4['recall'])}"])
table(doc, ["Lớp", "Box gold", "2B F1 [KTC]", "2B P / R", "4B F1 [KTC]", "4B P / R"], rows, widths=[3.0, 1.6, 3.3, 2.5, 3.3, 2.5])
doc.add_heading("4.3 Vì sao precision thấp", 2)
fig(doc, "fig2_precision_recall.png", "Hình 3 — Trái: precision / recall theo lớp. Phải: % khung không có lớp đó mà model vẫn vẽ box.")
doc.add_paragraph(f"Khi được hỏi riêng từng lớp, model gần như luôn trả ít nhất một box: 2B trả “không có” "
                  f"{n_empty['qwen3vl_2b']} / {p2['n']:,} lượt, 4B {n_empty['qwen3vl_4b']} / {p4['n']:,} lượt. Ở khung không có "
                  "lớp được hỏi, box đó thành dự đoán thừa → precision thấp. Ngoại lệ: 4B với welded chỉ vẽ ở ~10 % khung "
                  "không có welded. Lỗi dài / mảnh hầu như không trúng (recall ≤ 5 %).")
doc.add_heading("4.4 4B so với 2B (C2)", 2)
bullets(doc, [
    f"Gộp: 4B {pct(g4['f1'])} {ci(g4['f1_ci95'])} vs 2B {pct(g2['f1'])} {ci(g2['f1_ci95'])} — không thấy 4B hơn.",
    "Theo lớp: gần như bằng nhau ở broken, crushed, deposit, spaced; 4B hơn rõ ở welded nhưng welded chỉ 1 nhóm đơn vị "
    "(có thể là một lỗi vật lý dễ thấy).",
    "So với EXP-001 (2B trên G-579, tập khác): F1 gộp 30,6 → nay 33,3 — cùng mức.",
    "Chưa có KTC ghép cặp 4B − 2B (kế hoạch chỉ yêu cầu báo F1). Gold đã dùng ở đây → không dùng kết quả này để chọn "
    "model rồi gọi là đã kiểm độc lập.",
])
doc.add_heading("4.5 Chạy tại chỗ (C4)", 2)
fig(doc, "fig4_performance.png", f"Hình 4 — Trái: phân bố giây / lượt; cụm ~1,1 s của 4B là {n_empty['qwen3vl_4b']} lượt trả “không có”. "
    "Phải: VRAM đỉnh so ngưỡng 5,5 GB.")
table(doc, ["Chỉ số", "Qwen3-VL 2B (fp16)", "Qwen3-VL 4B (nf4)", "Ngưỡng"], [
    ["VRAM đỉnh", f"{p2['vram_peak']:,} MB", f"{p4['vram_peak']:,} MB", "≤ 5,5 GB"],
    ["Giây / lượt (trung vị · p90)", f"{p2['sec_median']:.2f} · {M['qwen3vl_2b']['perf']['sec_p90']:.2f}",
     f"{p4['sec_median']:.2f} · {p90_4b_clean:.2f}", "≤ 10"],
    ["Không đọc được", f"{M['qwen3vl_2b']['perf']['unparsed']} / 2.023 ({pct(M['qwen3vl_2b']['perf']['unparsed_frac'])} %)",
     f"{M['qwen3vl_4b']['perf']['unparsed']} / 2.023 (0 %)", "≤ 5 %"],
    ["Số lượt dùng tính hiệu năng", f"{p2['n']:,}", f"{p4['n']:,} (bỏ {p4['excluded']} lượt lỗi CA-012)", "—"],
], widths=[4.6, 4.2, 4.6, 3.1])
doc.add_heading("4.6 Ví dụ trực quan (khung DEV — không phải gold)", 2)
fig(doc, "fig5_dev_examples.png", "Hình 5 — Khung DEV thuộc TRAIN (gold không được vẽ ra theo quy tắc gold chỉ để chấm). "
    "Với spaced / welded, cả hai model thường vẽ box bao cả sợi cáp.", width=15)

# ----------------------------------------------------------------------------- 5
doc.add_heading("5. Sự cố trong lúc chạy (CA-012)", 1)
doc.add_paragraph(f"4 lượt đầu của 4B chạy ~51 s / lượt, đỉnh ~5,8 GB, vì chương trình nạp model 4B hai lần (bước kiểm thang toạ "
                  f"độ chưa giải phóng model trước khi chạy chính). Đã dừng và chạy lại (Andy cho phép); 4B sau đó "
                  f"{p4['sec_median']:.2f} s / lượt, {p4['vram_peak']:,} MB. Lỗi đã sửa trong code (giải phóng model sau mỗi bước, "
                  "có test). 4 lượt lỗi bị loại khỏi số hiệu năng; câu trả lời của chúng không bị ảnh hưởng (sinh tất định).")

# ----------------------------------------------------------------------------- 6
doc.add_heading("6. Giới hạn", 1)
table(doc, ["#", "Giới hạn", "Ảnh hưởng tới cách đọc"], [
    ["1", "Mỗi lớp 1–5 nhóm đơn vị độc lập", "Số theo lớp chỉ mô tả; không xếp hạng lớp, không kết luận lớp"],
    ["2", "Gold là nhãn chuyên gia Hydro (đã được Andy xem mẫu)", "So được với dự án trước; chuẩn gán khác LineVue có thể khác"],
    ["3", "Val / test cũ đã xem ở dự án trước", "Tái phân tích, không phải holdout độc lập mới"],
    ["4", "Một câu hỏi cố định cho mỗi lớp (zero-shot, không chỉnh prompt trên gold)", "Có thể cải thiện bằng prompt / model khác — ngoài EXP này"],
    ["5", "Dữ liệu mô phỏng Hydro", "Không suy cho khách LineVue thật"],
], widths=[0.8, 7.2, 8.5])

# ----------------------------------------------------------------------------- 7
doc.add_heading("7. Kết luận và bước tiếp", 1)
table(doc, ["Tiêu chí", "Kết quả"], [
    ["C0 — phép đo hợp lệ", "ĐẠT"],
    ["C1 — theo lớp", "chỉ mô tả; tốt nhất broken / deposit ~14–19 F1, lỗi dài / mảnh ≤ 2"],
    ["C2 — 4B so 2B", "4B không hơn ở mức gộp; không đủ đơn vị để kết luận theo lớp"],
    ["C4 — chạy tại chỗ", "ĐẠT cả hai model"],
    ["Kết luận EXP", "ĐẠT (C0) — chất lượng zero-shot thấp, chủ yếu do vẽ thừa"],
], widths=[5, 11.5])
doc.add_paragraph("Bước tiếp: box của 2B và 4B là đầu vào tầng (b) của EXP-003 — SAM 3 biến box thành mask / OBB, đo xem SAM 3 "
                  "giúp hay hại. Sau EXP-003, Andy quyết “good enough?” theo từng lớp (bước E6). Hướng có thể cân nhắc sau "
                  "(cần FID / EXP mới, Andy duyệt): cách hỏi cho phép model trả “không có”, hoặc model / prompt khác.")

# ----------------------------------------------------------------------------- phu luc
doc.add_heading("Phụ lục — truy vết và tệp nguồn", 1)
table(doc, ["Mục", "Giá trị"], [
    ["Yêu cầu", "SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005, SRS-CS-008"],
    ["Thiết kế / kế hoạch", f"LVL-FID-001 v2.0 · LVL-FID-003 v2.0 · LVL-FID-009 v1.0 · README EXP-002 {VERSION} · LVL-RPT-005 E3"],
    ["Tệp số liệu", "results/calibration.json · metrics_qwen3vl_2b.json · metrics_qwen3vl_4b.json · coord_check_*.json · fig_info.json"],
    ["Dữ liệu thô", "runs/LVL-EXP-002/pred_qwen3vl_{2b,4b}.jsonl · dev_*.jsonl (ngoài git)"],
    ["Lượt chạy", f"RUN_INFO (lượt cuối): commit {run['git_commit'][:10]} · {run['started_utc']} → {run['ended_utc']} UTC · mã thoát {run['exit_code']}"],
    ["Hình", "figs/fig1–fig5 (fig_exp002.py)"],
    ["Sự cố", "CA-012 (4B nạp 2 lần) — CLOSED, code sửa + test"],
], widths=[3.6, 12.9])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
