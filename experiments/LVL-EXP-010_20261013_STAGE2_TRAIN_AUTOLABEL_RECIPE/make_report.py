"""Bao cao Word EXP-010 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/eval_full.json + keep_o16.json + train_full.json +
data_full.json + EXP-009 results (moc) + RUN_HISTORY.jsonl, khong go tay. Hinh: chay fig_exp010.py truoc.
Chay tu goc repo: python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/make_report.py"""
import json
import re
from pathlib import Path

import numpy as np
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)


def J(p):
    return json.loads(p.read_text(encoding="utf-8"))


EV = J(HERE / "results" / "eval_full.json")
K16 = J(HERE / "results" / "keep_o16.json")
TR = J(HERE / "results" / "train_full.json")
DATA = J(HERE / "results" / "data_full.json")
E9 = J(ROOT / "experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/results/exp009.json")["gold"]["strict44"]
HIST = [json.loads(x) for x in (HERE / "RUN_HISTORY.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}
SEEDS = sorted(EV["seeds"])
CLS = sorted(NAME, key=lambda c: -np.median([EV["seeds"][s]["gold289"]["per_class"][c]["box"]["f1"] for s in SEEDS]))


def G(s):
    return EV["seeds"][s]["gold289"]


def f2(v):
    return f"{v:.2f}"


def rng(vals):
    lo, hi = min(vals), max(vals)
    return f2(lo) if f2(lo) == f2(hi) else f"{f2(lo)}–{f2(hi)}"


def shade(cell, hex_):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    cell._tc.get_or_add_tcPr().append(sh)


def runs(par, text, size=9):
    for k, part in enumerate(re.split(r"\*\*", str(text))):
        if part:
            r = par.add_run(part)
            r.bold, r.font.size = bool(k % 2), Pt(size)


def table(doc, head, rows, widths, size=9):
    t = doc.add_table(rows=1, cols=len(head))
    t.style, t.alignment = "Table Grid", WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(size), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], v, size)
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


ca = [G(s)["box_class_aware"] for s in SEEDS]
agn = [G(s)["box_class_agnostic"]["f1"] for s in SEEDS]
pt = [G(s)["point_class_aware"]["f1"] for s in SEEDS]
c44 = [EV["seeds"][s]["clean44"]["box_class_agnostic"]["f1"] for s in SEEDS]
vs = [G(s)["vs_stage1"] for s in SEEDS]
s1 = EV["stage1_baseline_box_class_aware"]
kept = [K16["candidates"][f"exp010_s{s}"]["outcome"] for s in SEEDS]
ok_cls = [c for c, v in K16["candidates"][f"exp010_s{SEEDS[0]}"]["classes"].items() if v["status"] == "OK"]
leak = DATA["leak"]
vram = max(v["vram_reserved_mb"] for v in TR.values() if isinstance(v, dict) and "vram_reserved_mb" in v)
med_ca = float(np.median([x["f1"] for x in ca]))

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for st in ("Heading 1", "Heading 2"):
    doc.styles[st].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-010 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; model chỉ dùng nội bộ hydro_sim"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 2 — model riêng của dự án (RF-DETR box + Mask2Former mask) train trên TRAIN v3:\n"
          "có tốt hơn nháp zero-shot trên cùng gold không?").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-010 · README {VERSION} · DONE · duyệt Andy #369 / #370"],
    ["Ô slide", "Slide 2 Stage 2: “Train model v1 — On all verified labels” · “boxes and masks” · “Kept if better on the gold set” (ô 16)"],
    ["Thiết kế", "LVL-FID-007 v1.1 / v1.3 (A1–A10: RF-DETR Small, Mask2Former, ghép G1, cờ, box + point, OBB) · REF-003 (công thức Auto_Label)"],
    ["Ngày chạy", f"13/10 11:53 → 14/10 10:58 (giờ máy) · 2 tiến trình (mục 1) · {HIST[-1]['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Train model Stage 2 v1 của LVL theo công thức tốt nhất của Auto_Label, chấm trên đủ 289 khung gold, so với nháp zero-shot Stage 1"],
    ["Chỉ số", "Box F1 @ IoU 0,3 **có xét lớp** (cổng ô 16) · kèm không xét lớp · point · mask / OBB theo lớp · 3 seed"],
    ["Đầu vào", f"TRAIN v3: train {DATA['counts']['train']} khung · train-val {DATA['counts']['trainval']} (chọn epoch / ngưỡng) · nhánh mask "
                f"{DATA['counts']['train_full_mask']} khung đủ mask"],
    ["Đầu ra", "3 seed × (box RF-DETR Small 7 lớp + Mask2Former) + 1 RF-DETR-Seg (cờ) · nháp box + point + mask + OBB + cờ trên gold"],
    ["Độ chính xác", f"**Box F1 có xét lớp {rng([x['f1'] for x in ca])}** (precision {rng([x['precision'] for x in ca])}, recall "
                     f"{rng([x['recall'] for x in ca])}) · không xét lớp {rng(agn)} · point {rng(pt)}"],
    ["Ổn chưa", f"**ĐẠT C0–C3.** Ô 16 mô phỏng: **{' / '.join(kept)}** (3 seed) — chưa ghi sổ, chờ Andy"],
    ["So với model nào", f"Zero-shot Qwen 2B / 4B → SAM 3 cùng gold, có xét lớp: {f2(s1['qwen3vl_2b']['f1'])} / {f2(s1['qwen3vl_4b']['f1'])} → "
                         f"EXP-010 **~{med_ca / s1['qwen3vl_2b']['f1']:.0f}×**. Checkpoint Auto_Label trên cùng 44 khung sạch: "
                         f"{f2(E9['box_class_agnostic']['f1'])} vs EXP-010 {rng(c44)}"],
    ["Cải thiện", "Lớp yếu: long scratch, bent · pilot CVAT đo thời gian sửa nháp · đường học (EXP-012 / 013) để biết cần bao nhiêu nhãn"],
], [3.2, 13.3])

doc.add_heading("1. Làm gì", 1)
bullets(doc, [
    "Khởi tạo **chỉ từ trọng số COCO công khai** (không dùng checkpoint Auto_Label — đã thấy gold → rò).",
    f"**Chống rò (C0):** mọi khung train ∈ TRAIN v3 = {leak['train_in_TRAINv3']}; khung gold trong train = {leak['gold_frames_in_train']}; "
    f"đơn vị chung train / train-val = {leak['units_train_x_trainval']}; đơn vị chung với VAL / TEST = {leak['units_x_val_test']}.",
    "Ngưỡng điểm box **chọn trên train-val**, không trên gold; gold chỉ đọc để chấm ứng viên cuối.",
    "**Hai tiến trình:** tiến trình 1 bị chậm ~3× từ Mask2Former s0 epoch 9 vì VRAM tràn sang RAM (ứng dụng desktop chiếm VRAM); dừng lúc "
    "08:38 14/10 (Andy chọn) và chạy phần còn lại trong tiến trình mới (192 s / epoch thay vì ~1.200 s). Cùng code, cùng seed → không đổi kết quả.",
])

doc.add_heading("2. Kết quả", 1)
rows = []
for s, c, a, pp, cc, v in zip(SEEDS, ca, agn, pt, c44, vs):
    d = v["qwen3vl_2b"]
    rows.append([s, f2(EV["seeds"][s]["threshold"]), str(G(s)["n_drafts"]), f"{f2(c['precision'])} / {f2(c['recall'])} / **{f2(c['f1'])}**",
                 f2(a), f2(pp), f2(cc), f"+{f2(d['delta'])} [{f2(d['delta_ci95'][0])}; {f2(d['delta_ci95'][1])}]"])
table(doc, ["Seed", "Ngưỡng", "Nháp", "Box có xét lớp P / R / F1", "Box không xét lớp", "Point", "44 khung sạch", "Δ vs Qwen 2B [KTC 95 %]"],
      rows, [1.1, 1.4, 1.2, 3.6, 2.0, 1.4, 2.0, 3.8], size=8.5)
para(doc, "Δ = hiệu F1 có xét lớp ghép cặp theo đơn vị lỗi (bootstrap 2.000 lần). KTC không chứa 0 → cải thiện thật.", size=9.5)
fig(doc, "fig1_per_class.png", "Hình 1 — Box F1 theo lớp: mốc Stage 1 tốt nhất có box của từng lớp (đóng băng, ô 16) và EXP-010 (trung vị, vạch = khoảng 3 seed).")
fig(doc, "fig2_outputs.png", "Hình 2 — Precision / Recall / F1 theo đầu ra (trung vị 3 seed, vạch = khoảng).")

doc.add_heading("3. Phân tích", 1)
rows = []
for c in CLS:
    b = [G(s)["per_class"][c]["box"]["f1"] for s in SEEDS]
    m = [G(s)["per_class"][c]["mask_obb"]["mask"]["f1"] for s in SEEDS]
    k = K16["candidates"][f"exp010_s{SEEDS[0]}"]["classes"][c]
    rows.append([NAME[c], str(G(SEEDS[0])["per_class"][c]["n_gold"]), str(K16["class_unit_groups"][c]), f2(K16["baseline_pick"][c]["f1"]),
                 f"**{f2(float(np.median(b)))}**", f2(float(np.median(m))), k["status"]])
table(doc, ["Lớp", "Nhãn gold", "Nhóm lỗi", "Stage 1 tốt nhất", "EXP-010 box (trung vị)", "Mask F1", "Ô 16 theo lớp"], rows,
      [3.0, 1.7, 1.6, 2.4, 2.9, 1.8, 3.6], size=8.5)
bullets(doc, [
    "**Tăng mạnh** ở các lớp zero-shot gần như bằng 0: spaced, crushed, broken, deposit. Welded vốn khá với zero-shot nay lên ~0,9.",
    "**Còn yếu:** long scratch (lỗi dài / mảnh, box quá rộng) và bent (chỉ 1 nhóm lỗi trên gold, 99 nhãn train) — để gán tay.",
    f"**Precision {rng([x['precision'] for x in ca])} > ~0,5** (mức hoà vốn ước từ số thao tác, RPT-011 §5) — lần đầu nháp nhiều khả năng tiết kiệm công.",
    f"**Ô 16 theo lớp:** chỉ {', '.join(NAME[c] for c in ok_cls)} có ≥ 5 nhóm lỗi trên gold → 6 lớp còn lại `INSUFFICIENT_CLASS_EVIDENCE` "
    "(không bật, không loại) — gold hydro_sim quá ít lỗi độc lập cho quyết định theo lớp.",
])
fig(doc, "fig3_mask.png", "Hình 3 — Mask F1 theo lớp ở IoU 0,3 và 0,5 (khung đủ mask; ít lỗi độc lập → chỉ mô tả).")
fig(doc, "fig4_examples.png", "Hình 4 — Gold (trái) và nháp EXP-010 seed 0 (phải): spaced / welded tìm đúng; một broken strand bị gán nhầm welded; "
    "long scratch box quá rộng, mask rời rạc.", width=17)
fl = [G(s)["flags"] for s in SEEDS]
bullets(doc, [
    "**Cờ MASK_DISAGREE / MASK_SHARED** gắn cho khoảng một nửa số nháp ("
    + " · ".join(f"{f['MASK_DISAGREE']} / {f['MASK_SHARED']} trên {G(s)['n_drafts']}" for s, f in zip(SEEDS, fl))
    + ") — như EXP-009: dùng để xếp ưu tiên người xem, chưa dùng để tự loại nháp.",
])

doc.add_heading("4. Kết luận và bước tiếp", 1)
bullets(doc, [
    f"**ĐẠT C0–C3.** Model Stage 2 train trên nhãn đã duyệt đạt box F1 có xét lớp **{rng([x['f1'] for x in ca])}** trên đủ gold — "
    f"**~{med_ca / s1['qwen3vl_2b']['f1']:.0f}×** nháp zero-shot (Qwen → SAM 3). Hướng Stage 2 của slide 2 được xác nhận trên hydro_sim.",
    f"**Ô 16 (mô phỏng): {' / '.join(kept)}** cả 3 seed so với mốc Stage 1 — **chưa ghi sổ** `record_keep`, chờ Andy quyết.",
    "Bước tiếp: EXP-012 / 013 (cần bao nhiêu nhãn — đang chạy) · pilot CVAT (thời gian sửa nháp EXP-010) · lớp dài / mảnh · RPT-009 báo cáo gộp.",
])
doc.add_heading("5. Giới hạn", 1)
bullets(doc, [
    "Nhãn TRAIN v3 là nhãn chuyên gia → đây là **trần**, chưa phải nhãn qua người sửa nháp (FID-007 §3.7).",
    "6 / 7 lớp < 5 nhóm lỗi trên gold → kết luận theo lớp chỉ mô tả; mask / OBB còn ít đơn vị hơn.",
    "Model chỉ nội bộ hydro_sim (Hydro CC BY-NC-SA; Mask2Former Q15 = A) — LineVue phải train trên nhãn của chính LineVue.",
    f"VRAM reserved tối đa {vram:,} MB (RF-DETR-Seg) — sát trần 5,5 GB trên RTX 2060 6 GB; chạy dài cần đóng ứng dụng chiếm VRAM.".replace(",", "."),
    "Hình ví dụ đọc gold thêm qua đường FID-005 (ghi sổ), chỉ để minh hoạ.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
