"""Bao cao Word EXP-003 (luot 1 kiem ky thuat + luot 2 tang a / b) + bang E6 cho Andy. So doc tu results/*.json
(gom fig_info.json, tier_a.json, tier_b.json), EXP-002 va EXP-004 results — khong go tay.
Chay tu goc repo: python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/make_report.py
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
E4 = ROOT / "experiments" / "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD" / "results"
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


s0, t4, t5, ang, man = (J(RES / f) for f in ("s0.json", "t4.json", "t5.json", "angle_check.json", "run1_manifest.json"))
info = J(RES / "fig_info.json")
ta, tb, run = J(RES / "tier_a.json")["per_class"], J(RES / "tier_b.json"), J(HERE / "RUN_INFO.json")
MODELS = ("qwen3vl_2b", "qwen3vl_4b")
m2 = {k: J(E2 / f"metrics_{k}.json")["gold_v1"]["per_class"] for k in MODELS}
m4 = {k: J(E4 / f"metrics_{k}.json")["gold_v1"]["per_class"] for k in MODELS}
vlm, sam = t4["phases"][0], t4["phases"][1]
CLS = list(ta)                                     # class_id
NAME = {c: c.replace("_", " ") for c in CLS}       # ten lop trong tep chấm EXP-002 / 004


def pct(x):
    return f"{x * 100:.1f}".replace(".", ",")


def d2(x):
    return f"{x:.2f}".replace(".", ",")


def ci(v, f=d2):
    return f"[{f(v[0])}–{f(v[1])}]"


def shade(cell, hex_):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_)
    tc.append(sh)


def runs(par, text, size=9):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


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
            runs(cells[i].paragraphs[0], v)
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


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    """Gach dau dong; doan **...** in dam (khong de lai dau sao trong Word)."""
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def helps(m, c, thr):
    return tb[m]["per_class"][c]["sam_helps_box"][thr]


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
r = t.add_run("SAM 3 — Box / điểm → Mask → OBB trên dữ liệu mô phỏng hydro_sim\n"
              "Lượt 1: kiểm kỹ thuật · Lượt 2: chất lượng mask (tầng a) + nháp Qwen → SAM 3 trên gold (tầng b) · Bảng E6")
r.font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-003 · README {VERSION} · DONE (kế hoạch APPROVED Andy #236; lượt 2 Andy #277)"],
    ["Ô slide", "Slide 1 ô 4 — “SAM 3 makes masks: Box prompt → mask → OBB” · ô 5 “Good enough?” (bảng E6)"],
    ["Thiết kế", "LVL-FID-004 v1.0 (SAM 3) · LVL-FID-005 v2.0 (chấm) · phản biện LVL-CONS-020 (GPT · Grok · Pilot)"],
    ["Ngày chạy", f"12/10/2026 — lượt 1 (chạy lại sau khi bổ sung S0) · lượt 2 {run['started_utc'][11:16]}–{run['ended_utc'][11:16]} UTC, "
                  f"mã thoát {run['exit_code']}"],
    ["Máy", f"{s0['env']['gpu']} 6 GB · torch {s0['env']['torch']} · transformers {s0['env']['transformers']} · CUDA {s0['env']['cuda']}"],
    ["Model", f"facebook/sam3 (Sam3TrackerModel) · revision {man['model_revision'][:12]}… · fp16 · trọng số có sẵn, không tải"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], widths=[4, 12.5])

# ----------------------------------------------------------------------------- tom tat (mau 8 cau — EXP_TEMPLATE §0, Andy #275)
box_mean = {c: ta[c]["box"]["mask_iou_mean"] for c in CLS}
compact, thin = ["welded_strand", "deposit", "broken_strand"], ["long_scratch", "bent_strand", "spaced_strand"]
dall = [helps(m, c, t)["delta"] for m in MODELS for c in CLS for t in ("iou0.3", "iou0.5", "iou0.7")]
doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Tầng (a) — SAM 3 một mình", "Tầng (b) — Qwen → SAM 3"], [
    ["Mục đích", "SAM 3 tạo mask tốt đến đâu khi được đưa box / điểm ĐÚNG (lấy từ nhãn chuyên gia)",
     "Chuỗi Qwen + SAM 3 tự tạo nháp tốt đến đâu, chấm trên gold v1"],
    ["Chỉ số", "IoU mask so mask chuyên gia (trung bình + KTC 95 %, bootstrap cụm theo lỗi), theo lớp",
     "F1 box-từ-mask − F1 box Qwen @ IoU 0,3 / 0,5 / 0,7 (SAM 3 giúp hay hại); mask chỉ mô tả"],
    ["Đầu vào", "Ảnh TRAIN hydro_sim + box / box bao sát / 1 điểm lấy từ nhãn chuyên gia (379 mask)",
     "Box OUTPUT của Qwen3-VL 2B / 4B (EXP-002) trên 289 khung gold v1"],
    ["Đầu ra", "Mask → OBB", "Mask → OBB → box"],
    ["Độ chính xác", f"Lỗi gọn IoU TB **{d2(min(box_mean[c] for c in compact))}–{d2(max(box_mean[c] for c in compact))}** "
                     f"(welded · deposit · broken); lỗi dài / mảnh **{d2(min(box_mean[c] for c in thin))}–"
                     f"{d2(max(box_mean[c] for c in thin))}** (long scratch · bent · spaced)",
     f"SAM 3 đổi F1 box **{pct(min(dall))} … +{pct(max(dall))} điểm** — mọi KTC chứa / chạm 0"],
    ["Ổn chưa", "Kỹ thuật **ĐẠT** (C0). Mask đủ dùng làm nháp cho lỗi gọn; **chưa** cho lỗi dài / mảnh",
     "**Chưa** — nháp yếu vì **box Qwen** (F1 theo lớp ≤ 19 %, trừ welded 4B 48,9 %), SAM 3 không bù được"],
    ["So với model nào", "So mask chuyên gia + mốc “lấp đầy box” (SAM 3 hơn mốc 6 / 7 lớp). SAM 2.1 = thí nghiệm riêng",
     "2B vs 4B: như nhau ở mức box (cùng gold đã dùng ở EXP-002 — quan sát, không chọn model)"],
    ["Cải thiện", "Lỗi dài / mảnh: nhiều điểm dọc vết / điểm âm / mask nhãn để train model riêng (FID-007, CONS-022)",
     "Cải thiện **bước tìm vật** (điểm EXP-004 · model có train Stage 2), không phải SAM 3"],
], widths=[2.8, 6.85, 6.85])

# ----------------------------------------------------------------------------- 1 dataset
doc.add_heading("1. Dataset — hydro_sim", 1)
para(doc, "hydro_sim = dự án mô phỏng từ Hydro-Québec CableInspect-AD (công khai), chia TRAIN / VAL / TEST 70 / 15 / 15 theo lớp. "
          "Tầng (a) dùng mask chuyên gia trên **TRAIN** (ngoài gold); tầng (b) chấm trên **gold v1** (289 khung VAL). TEST không mở.")
table(doc, ["Phần dùng", "Ảnh", "Trạng thái"], [
    ["Lượt 1 — kiểm chạy được (không phải kết quả)", "20 khung DEV (thuộc TRAIN)", "XONG — ĐẠT"],
    ["Tầng (a)", "379 mask chuyên gia trên TRAIN (≤ 60 / lớp, rải theo lỗi vật lý)", "XONG — lượt 2"],
    ["Tầng (b)", "289 khung gold v1 (VAL); mask chỉ khung lượt quay 1", "XONG — lượt 2"],
    ["TEST (657 khung)", "không mở", "chỉ dùng khi chạy toàn dây chuyền chính thức"],
], widths=[4.2, 7.3, 5])

# ----------------------------------------------------------------------------- 2 tang a
doc.add_heading("2. Tầng (a) — SAM 3 khi gợi ý đúng", 1)
fig(doc, "fig6_tier_a.png", "Hình 1 — IoU mask theo lớp, 3 điều kiện gợi ý (chấm = trung bình, vạch = KTC 95 %) + mốc lấp đầy box "
    "chuyên gia (không SAM). Lớp xếp theo điều kiện box chuyên gia.")
rows = []
for c in sorted(CLS, key=lambda c: -box_mean[c]):
    b, tbx, pt = ta[c]["box"], ta[c]["tight_box_minus_box"], ta[c]["point_minus_box"]
    rows.append([f"{NAME[c]} ({b['n']} · {b['n_units']})", f"{d2(b['mask_iou_mean'])} {ci(b['mask_iou_mean_ci95'])}",
                 f"{pct(b['mask_iou_ge_0.5'])} %", f"{b['sam_minus_box_fill']['mean']:+.2f} {ci(b['sam_minus_box_fill']['ci95'])}".replace(".", ","),
                 f"{tbx['mean']:+.2f} {ci(tbx['ci95'])}".replace(".", ","), f"{pt['mean']:+.2f} {ci(pt['ci95'])}".replace(".", ",")])
table(doc, ["Lớp (mask · lỗi)", "IoU TB box chuyên gia", "IoU ≥ 0,5", "SAM 3 − lấp đầy", "box bao sát − box", "1 điểm − box"],
      rows, widths=[3.4, 3.0, 1.6, 2.8, 2.8, 2.9])
bullets(doc, [
    "**SAM 3 hơn mốc lấp đầy box** ở 6 / 7 lớp (KTC > 0); bent không phân biệt được.",
    "**Box bao sát mask > box chuyên gia** ở mọi lớp → box chuyên gia vẽ riêng, lệch mask một phần. Kể cả box bao sát (oracle), "
    f"spaced chỉ {d2(ta['spaced_strand']['tight_box']['mask_iou_mean'])}, long scratch {d2(ta['long_scratch']['tight_box']['mask_iou_mean'])} "
    "→ giới hạn của SAM 3 với vật dài / mảnh.",
    f"**1 điểm oracle kém box** ở 5 / 7 lớp; trung vị điểm long scratch {d2(ta['long_scratch']['point']['mask_iou_median'])} · "
    f"spaced {d2(ta['spaced_strand']['point']['mask_iou_median'])} — luật “điểm số cao nhất” chọn mask cả sợi cáp (đã thấy ở S0). "
    "Điểm là oracle 1 điểm: không kết luận “điểm kém box trong thực tế”.",
])

# ----------------------------------------------------------------------------- 3 tang b
doc.add_heading("3. Tầng (b) — Qwen → SAM 3 trên gold v1", 1)
fig(doc, "fig7_tier_b.png", "Hình 2 — F1 box suy từ mask SAM 3 trừ F1 box Qwen gốc, IoU 0,5, KTC 95 % ghép cặp theo đơn vị.")
rows = []
for c in CLS:
    row = [NAME[c]]
    for m in MODELS:
        row.append(" / ".join(f"{helps(m, c, t)['delta'] * 100:+.1f}".replace(".", ",") for t in ("iou0.3", "iou0.5", "iou0.7")))
    rows.append(row)
table(doc, ["Lớp", "2B: Δ F1 điểm @ 0,3 / 0,5 / 0,7", "4B: Δ F1 điểm @ 0,3 / 0,5 / 0,7"], rows, widths=[4, 6.2, 6.2])
rows = []
for c in sorted(CLS, key=lambda c: -tb["qwen3vl_4b"]["per_class"][c]["gold"]["units_with_mask"]):
    g = tb["qwen3vl_2b"]["per_class"][c]["gold"]
    row = [f"{NAME[c]} ({g['units_with_mask']} · {g['masks_scored']})"]
    for m in MODELS:
        md = sorted(x["best_mask_iou"] for x in tb[m]["per_class"][c]["mask_descriptive"])
        med = md[len(md) // 2] if len(md) % 2 else (md[len(md) // 2 - 1] + md[len(md) // 2]) / 2
        row.append(f"{d2(med)} · {sum(x >= 0.5 for x in md)} / {len(md)}")
    rows.append(row)
para(doc, "**Mask trên khung gold có mask — CHỈ MÔ TẢ** (1–4 đơn vị / lớp, không F1 / KTC; Q1 = A): IoU tốt nhất của từng mask gold.")
table(doc, ["Lớp (đơn vị · mask gold)", "2B: trung vị · số ≥ 0,5", "4B: trung vị · số ≥ 0,5"], rows, widths=[5, 5.7, 5.7])
bullets(doc, [
    "**SAM 3 không sửa được nháp Qwen:** mọi hiệu F1 box nằm trong ±2,5 điểm. Nút thắt là **box Qwen** — SAM 3 chỉ nhận box Qwen "
    "nên không tìm được vật Qwen bỏ sót, và không loại được box thừa.",
    "Lỗi gọn (welded, broken) mask khá khi Qwen trúng; lỗi dài / mảnh (long scratch, spaced, bent) gần 0.",
])

# ----------------------------------------------------------------------------- 4 bang E6
doc.add_heading("4. Bảng E6 — dữ liệu cho quyết định “Good enough?” từng lớp (Andy quyết)", 1)
para(doc, "Gộp số theo lớp của ba thí nghiệm trên **cùng gold v1** (EXP-002 box · EXP-004 điểm) và tầng (a) EXP-003 (TRAIN). "
          "Gold mỗi lớp chỉ **1–5 nhóm đơn vị** → theo luật Andy #70 mọi số theo lớp là **mô tả**, quyết định là của người (FID-005). "
          "Cột cuối là **gợi ý của Claude (V3)**, không phải quyết định.", size=10)
rows = []
for c in sorted(CLS, key=lambda c: -box_mean[c]):
    n = NAME[c]
    bx = " / ".join(pct(m2[m][n]["f1"]) for m in MODELS)
    pf = " / ".join(f"{pct(m4[m][n]['f1'])} (R {pct(m4[m][n]['recall'])})" for m in MODELS)
    best = max(max(m2[m][n]["f1"], m4[m][n]["f1"]) for m in MODELS)
    if best >= 0.5 and box_mean[c] >= 0.6:
        sug = (f"**Thử YES** có đo (FID-006 §3.4): nháp điểm 4B + SAM 3 — gold lớp này chỉ "
               f"{tb['qwen3vl_4b']['per_class'][c]['gold']['units_all']} đơn vị, số dễ dao động")
    elif box_mean[c] >= 0.6:
        sug = "**NO** tạm — mask SAM 3 khá nhưng bước tìm vật yếu; xem lại khi có model Stage 2"
    else:
        sug = ("**NO** — người gán từ đầu; lỗi dài / mảnh, SAM 3 chưa đủ" if c in thin
               else "**NO** — người gán từ đầu; bước tìm vật yếu và mask SAM 3 < 0,6")
    rows.append([n, bx, pf, f"{d2(box_mean[c])} {ci(ta[c]['box']['mask_iou_mean_ci95'])}", sug])
table(doc, ["Lớp", "Box F1 % 2B / 4B (EXP-002)", "Điểm F1 % (Recall) 2B / 4B (EXP-004)", "SAM 3 IoU TB, box chuyên gia (EXP-003 a)",
            "Gợi ý (Claude, V3)"], rows, widths=[2.6, 2.6, 4.2, 3.0, 4.1])
bullets(doc, [
    "Luật gợi ý (V3, đặt sau khi xem số — không phải tiêu chí đã chốt): Thử YES khi F1 tốt nhất (box hoặc điểm) ≥ 50 % **và** SAM 3 IoU TB ≥ 0,6; "
    "còn lại NO. YES ở đây chỉ là **vào nhánh đo** của FID-006 (sửa nháp vs gán từ đầu, theo lớp) — nếu nháp làm chậm thì lớp về gán từ đầu.",
    "F1 điểm chấm “điểm nằm trong box gold” — luật dễ hơn box, không so ngang với F1 box.",
    "Kết quả chỉ cho dữ liệu mô phỏng Hydro; không suy cho LineVue.",
])

# ----------------------------------------------------------------------------- 5 luot 1 (ky thuat)
doc.add_heading("5. Lượt 1 — kiểm kỹ thuật (tóm tắt)", 1)
table(doc, ["Phép đo", "Kết quả", "Đạt?"], [
    ["Licence", "Cổng licence trước mọi lần nạp SAM 3", "ĐẠT"],
    ["S0 — hợp đồng API", "1 box → 1 mask; 3 box → 3 mask đúng thứ tự; 3 điểm → 3 × 3 mask đúng thứ tự; box hỏng chặn trước", "ĐẠT"],
    ["T4 — VRAM", f"SAM 3 đỉnh {d2(sam['dev20']['peak_vram_mb'] / 1000)} GB (≤ 5,5); sau giải phóng {d2(sam['vram_after_unload_mb'] / 1000)} GB; 0 OOM; {d2(sam['dev20']['sec_per_image_median'])} s / ảnh", "ĐẠT"],
    ["T5a — lặp lại", "20 / 20 mask trùng 100 % (2 lần nạp riêng)", "ĐẠT"],
    ["Quy ước góc OBB", "test tổng hợp T2", "ĐẠT"],
], widths=[3.6, 10.4, 2.5])
fig(doc, "fig2_s0_point.png", "Hình 3 — S0: 1 điểm → 3 mask; luật “điểm số cao nhất” chọn mask cả sợi cáp (giữa), không phải vùng lỗi (trái).",
    width=14)

# ----------------------------------------------------------------------------- 6 tiep theo
doc.add_heading("6. Bước tiếp", 1)
bullets(doc, [
    "**Andy quyết E6** từng lớp (bảng §4) → ghi quyết định qua FID-005 `decide.record` (YES → Stage 1 có nháp, NO → gán từ đầu).",
    "Sau E6: #298 (type → [box, point], definition_version 2, đóng băng lại gold) + anchors 7 lớp.",
    "Lỗi dài / mảnh: hỏi phản biện (LVL-CONS-022) — nhiều điểm dọc vết, polyline, model có train (FID-007).",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
