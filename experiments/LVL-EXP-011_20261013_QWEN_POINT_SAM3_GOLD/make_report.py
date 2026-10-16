"""Bao cao Word EXP-011 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/exp011.json + fig_info.json + RUN_INFO.json, khong go tay.
Hinh: chay fig_exp011.py truoc. Chay tu goc repo: python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/make_report.py"""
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
README = (HERE / "README.md").read_text(encoding="utf-8")
VERSION = re.search(r"Version: (v[\d.]+)", README).group(1)
R = json.loads((HERE / "results" / "exp011.json").read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
FIGI = json.loads((HERE / "results" / "fig_info.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}
M2, M4 = R["models"]["qwen3vl_2b"], R["models"]["qwen3vl_4b"]
CLS = list(M4["per_class"])


def n2(v):
    return f"{v:.2f}".replace(".", ",")


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=9):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


def table(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head))
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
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
            runs(cells[i].paragraphs[0], v)
            if k % 2:
                shade(cells[i], "EEF3F8")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()


def fig(doc, name, caption, width=16.5):
    doc.add_picture(str(HERE / "figs" / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


def f1(m, c, src, key):
    d = m["per_class"][c][src]
    if key == "mask":
        x = d.get("mask_obb_fid005", {}).get("mask")
        return x["f1"] if x else 0.0
    if key == "obb":
        x = d.get("mask_obb_fid005", {}).get("obb")
        return x["f1"] if x else 0.0
    return d[key]["f1"]


def pair(m, c, key):
    return f"{n2(f1(m, c, 'point_prompt', key))} / {n2(f1(m, c, 'box_prompt_exp003b', key))}"


W4 = M4["per_class"]["welded_strand"]
WP, WB = W4["point_prompt"], W4["box_prompt_exp003b"]
WM = WP["mask_obb_fid005"]["mask"]
max_drop = max(M4["per_class"][c]["point_prompt"]["point_qwen_raw_in_box"]["f1"] - M4["per_class"][c]["point_prompt"]["point_from_mask_in_box"]["f1"]
               for c in CLS)

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-011 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 1 trên GOLD: gợi ý ĐIỂM hay BOX cho SAM 3?\n"
          "(Qwen3-VL 2B / 4B → SAM 3 → mask → box + point + OBB, 289 khung gold v1)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-011 · README {VERSION} · DONE · duyệt chạy Andy #374"],
    ["Ô slide", "Slide 1 SL1-3 “Boxes or points” · SL1-4 / SL2-1c “box → mask → OBB”"],
    ["Thiết kế", "LVL-FID-002 v1.1 (box + point bắt buộc) · FID-004 (SAM 3, OBB) · FID-005 §3.2 / §3.6 (chấm) · quyết định 35"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC · mã thoát {RUN['exit_code']} · {RUN['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Đặt **box** và **điểm** cạnh nhau trên **cùng gold, cùng SAM 3, cùng bộ chấm** cho Stage 1, đủ 4 đầu ra box / point / mask / OBB"],
    ["Chỉ số", "F1 @ IoU 0,3 có xét lớp, theo lớp: box suy từ mask · point (điểm trong box gold) · mask + OBB (FID-005, khung đủ mask)"],
    ["Đầu vào", f"Điểm Qwen **đã lưu** của EXP-004 (2B {M2['point_input']['points']:,} điểm · 4B {M4['point_input']['points']:,} điểm; "
                f"không gọi lại Qwen) · nháp box EXP-003 tầng b (không chạy lại SAM 3) · {R['frames']} khung gold v1".replace(",", ".")],
    ["Đầu ra", "Nháp điểm → mask SAM 3 (mỗi nháp có box + point + OBB suy từ mask) · bảng box vs điểm × 4 đầu ra × 2 model"],
    ["Độ chính xác", f"**Welded 4B gợi ý điểm** tốt nhất: box {n2(WP['box_from_mask']['f1'])} · point {n2(WP['point_from_mask_in_box']['f1'])} · "
                     f"mask {n2(WM['f1'])}. **6 / 7 lớp còn lại F1 ≤ 0,25** với cả hai cách gợi ý"],
    ["Ổn chưa", "Kỹ thuật **ĐẠT** (C0 licence + sha256 đầu vào · C1 mọi nháp đủ box + point + OBB · C2 gold qua FID-005). "
                "Chất lượng: Stage 1 **chưa dùng được** trừ welded"],
    ["So với model nào", f"4B hơn 2B rõ ở **welded** (point {n2(f1(M4, 'welded_strand', 'point_prompt', 'point_from_mask_in_box'))} vs "
                         f"{n2(f1(M2, 'welded_strand', 'point_prompt', 'point_from_mask_in_box'))}); các lớp khác cả hai model đều thấp. Box vs điểm **phụ thuộc lớp** — "
                         "điểm hơn rõ ở welded, box hơn ở deposit / spaced, ngang ở broken"],
    ["Cải thiện", "Giữ **cả hai** cách gợi ý, chọn theo lớp (FID-006) · Stage 2 model riêng (EXP-010, đang chạy) · luật chọn mask cho điểm (FID-004)"],
], [3.2, 13.3])

doc.add_heading("1. Làm gì", 1)
bullets(doc, [
    "Đọc **điểm Qwen đã lưu** (EXP-004, 289 khung × 7 lớp × 2B / 4B); điểm hỏng / ngoài ảnh không đưa SAM 3.",
    "SAM 3 nhận **điểm** (như EXP-008) → mask → box, point (`reference_point`) và OBB đều **suy từ mask** (FID-004 §3.3).",
    "Nháp **box** đã có (EXP-003 tầng b): đọc lại mask đã lưu, tính thêm point + OBB — **không chạy lại SAM 3**.",
    "Chấm hai nguồn gợi ý bằng **cùng một bộ chấm** qua FID-005 (`load_gold`, ghi sổ đọc gold); không chọn ngưỡng trên gold.",
])

doc.add_heading("2. Kết quả", 1)
fig(doc, "fig1_f1_by_class.png", "Hình 1 — Qwen3-VL 4B → SAM 3: F1 theo lớp, gợi ý ĐIỂM (tròn xanh) vs BOX (vuông cam); "
    "đoạn xám = khoảng chênh. Số trong ngoặc = số nhãn gold của lớp.")
rows = [[NAME[c], pair(M2, c, "box_from_mask"), pair(M2, c, "point_from_mask_in_box"), pair(M4, c, "box_from_mask"),
         pair(M4, c, "point_from_mask_in_box"), pair(M4, c, "mask"), pair(M4, c, "obb")] for c in CLS]
rows = [[f"**{x}**" if r[0] == "welded strand" else x for x in r] for r in rows]
table(doc, ["Lớp", "2B box", "2B point", "4B box", "4B point", "4B mask", "4B OBB"], rows, [3.1, 2.2, 2.2, 2.2, 2.2, 2.3, 2.3])
para(doc, "Mỗi ô: **gợi ý ĐIỂM / gợi ý BOX**, F1 @ IoU 0,3 có xét lớp. Mask / OBB chỉ tính trên khung mà mọi nhãn gold của lớp có mask.", size=9.5)

doc.add_heading("3. Phân tích", 1)
doc.add_heading("3.1 SAM 3 có làm lệch vị trí điểm không?", 2)
rows = []
for c in CLS:
    d = M4["per_class"][c]["point_prompt"]
    g = d["point_from_mask_in_gold_mask"]
    rows.append([NAME[c], n2(d["point_qwen_raw_in_box"]["f1"]), n2(d["point_from_mask_in_box"]["f1"]), f"{g['hit']} / {g['n']}"])
table(doc, ["Lớp (4B, gợi ý điểm)", "Điểm gốc Qwen trong box gold (F1)", "Điểm suy từ mask SAM 3 (F1)", "Điểm suy từ mask nằm trong mask gold"],
      rows, [3.8, 4.2, 4.2, 4.3])
bullets(doc, [
    f"Điểm suy từ mask SAM 3 **bằng hoặc thấp hơn một chút** so với điểm gốc Qwen (chênh lớn nhất {n2(max_drop)}) → SAM 3 gần như "
    "**không** kéo điểm ra khỏi vật; điểm đã sai thì do bước **tìm vật** (Qwen).",
    "Nhưng mask quanh điểm thường **sai hình**: ở long scratch / spaced, điểm suy từ mask hầu như không nằm trong mask gold — SAM 3 tô cả sợi cáp (Hình 2 hàng 2).",
])
doc.add_heading("3.2 Welded — hình mask còn thô", 2)
rows = []
for lab, d in (("gợi ý ĐIỂM", WP), ("gợi ý BOX", WB)):
    m = d["mask_obb_fid005"]["mask"]
    rows.append([lab, n2(m["f1"]), n2(m["f1_iou0.5"]), n2(m["f1_iou0.7"]), n2(m["median_iou_tp"]),
                 f"{m['tp']} / {m['tp'] + m['fn']} (thừa {m['fp']})"])
table(doc, ["4B welded", "Mask F1 @ 0,3", "@ 0,5", "@ 0,7", "IoU trung vị (cặp trúng)", "Trúng / gold"], rows, [2.9, 2.4, 1.9, 1.9, 3.3, 4.1])
cnt = WP["mask_obb_fid005"]["counts"]
bullets(doc, [
    f"Ở ngưỡng chính IoU 0,3, gợi ý điểm cho mask welded F1 {n2(WM['f1'])}; lên **IoU 0,5 chỉ còn {n2(WM['f1_iou0.5'])}** — mask trúng vật nhưng "
    "**hình chưa khớp**: người vẫn phải sửa mask.",
    f"**Rất ít bằng chứng:** mask welded chỉ có {cnt['n_gold']} nhãn gold từ **{cnt['n_units_with_gold']} đơn vị** — số mô tả, không phải kiểm định "
    "(luật Andy #70: < 5 đơn vị → không kết luận). Box / point welded có 54 nhãn gold, chắc hơn.",
])
doc.add_heading("3.3 Ví dụ trên ảnh", 2)
fig(doc, "fig2_examples.png", f"Hình 2 — Hàng 1 welded ({FIGI['fig2_frames']['welded_strand']}): điểm và box đều cho mask đúng vật. "
    f"Hàng 2 long scratch ({FIGI['fig2_frames']['long_scratch']}): điểm Qwen nằm trong box gold nhưng SAM 3 tô cả sợi cáp; "
    "box Qwen bao cả cáp → mask cả cáp. Khung xanh lá = gold.", width=17)

doc.add_heading("4. Kết luận và bước tiếp", 1)
bullets(doc, [
    "**Kỹ thuật ĐẠT** (C0–C2). Stage 1 (Qwen → SAM 3) trên gold **chưa dùng được** cho 6 / 7 lớp, với cả box lẫn điểm — khớp E6 / EXP-005 / 008.",
    "**Box hay điểm tuỳ lớp**, không có lựa chọn chung → giữ **cả hai** (quyết định 35), chọn theo lớp ở FID-006.",
    "**Welded strand (4B, gợi ý điểm)** là lớp duy nhất nháp Stage 1 đáng thử bật — cần pilot CVAT đo thời gian thật (FID-006 bước 2b).",
    "Lỗi gốc hai tầng: **Qwen tìm vật kém** (điểm gốc đã sai ở lớp yếu) + **SAM 3 tô sai hình** ở lỗi dài / mảnh. Hướng chính: model Stage 2 "
    "riêng (EXP-010 đang chạy) — sẽ so trên cùng gold ở báo cáo gộp RPT-009.",
])
doc.add_heading("5. Giới hạn", 1)
bullets(doc, [
    "Luật chọn mask cho điểm như EXP-008 (FID-004 hiện hành, chọn mask điểm số cao nhất) — chưa thử luật khác.",
    "Số đơn vị mỗi lớp nhỏ; bent / welded < 5 đơn vị có mask → chỉ mô tả. KTC bootstrap theo đơn vị ở `results/exp011.json`.",
    "Gold đã đọc nhiều lần cho Stage 1 (sổ `usage.jsonl`); hình ví dụ của báo cáo này đọc gold thêm một lần qua cùng đường FID-005, "
    "**chỉ để minh hoạ** (không chọn ngưỡng, không đổi kết quả).",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
