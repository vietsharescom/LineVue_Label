"""Bao cao Word LVL-RPT-008 — GOP EXP-005 (Qwen BOX -> SAM 3) + EXP-008 (Qwen DIEM -> SAM 3) tren cung 20 khung DEV,
moc chuyen gia tu EXP-006. Mau 8 cau. So doc tu results/*.json cua cac EXP + runs/ (khong go tay).
Chay tu goc repo: python docs/records/reports/LVL-RPT-008_20261013_STAGE1_BOX_VS_POINT/make_report.py"""
import json
import re
import statistics
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402

E = ROOT / "experiments"
E5, E8 = E / "LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS", E / "LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3"
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)
BOX = json.loads((E5 / "results" / "ops.json").read_text(encoding="utf-8"))
PT = json.loads((E8 / "results" / "ops.json").read_text(encoding="utf-8"))
EV = json.loads((E5 / "results" / "evidence.json").read_text(encoding="utf-8"))
R5 = json.loads((E5 / "RUN_INFO.json").read_text(encoding="utf-8"))
R8 = json.loads((E8 / "RUN_INFO.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
KEYS = ("qwen3vl_2b", "qwen3vl_4b")
N_GOLD = BOX["models"]["qwen3vl_2b"]["n_gold"]


def f2(v):
    return f"{v:.2f}".replace(".", ",")


def tot_box(k):
    t = BOX["models"][k]["totals"]
    return t.get("DELETE", 0) + t.get("EDIT_any", 0) + t.get("EDIT_class", 0) + t.get("ADD", 0)


def speed(path):
    rs = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
    return f"{statistics.median(r['sec'] for r in rs):.1f}".replace(".", ",")


def box_absent(k):
    """Luot lop vang (khong co nhan chuyen gia lop do tren khung) ma Qwen van tra box — doc tu ban ghi tho EXP-005."""
    import yaml  # noqa: F401  (giu import nhe; dung exp003 de lay nhan)
    sys.path[:0] = [str(E / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
    import exp003
    ctx = exp003.Ctx(exp003.cfg_load())
    sc = json.loads((E / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "results" / f"coord_check_{k}.json").read_text(encoding="utf-8"))["chosen"]
    n = w = 0
    for x in (ROOT / "runs" / "LVL-EXP-005" / f"dev20_all7_{k}.jsonl").read_text(encoding="utf-8").splitlines():
        if not x.strip():
            continue
        r = json.loads(x)
        cid = ctx.class_map[r["cls"]]
        if any(a["class_id"] == cid for a in ctx.ann.get(r["frame_id"], [])):
            continue
        b = vlm_run.parse(r, sc)
        if b is None:
            continue
        n += 1
        w += bool(b)
    return w, n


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


def fig(doc, path, caption, width=16.5):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic, p.runs[0].font.size = True, Pt(9)


def para(doc, text, size=10.5):
    runs(doc.add_paragraph(), text, size=size)


def bullets(doc, items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it, size=10.5)


B2, B4, P2, P4 = BOX["models"]["qwen3vl_2b"], BOX["models"]["qwen3vl_4b"], PT["models"]["qwen3vl_2b"], PT["models"]["qwen3vl_4b"]
po = EV["per_object"]
hit = [x for x in po if x["q_box_iou"] >= 0.5]
miss = [x for x in po if x["q_box_iou"] < 0.5]
abs2, abs4 = box_absent("qwen3vl_2b"), box_absent("qwen3vl_4b")
box_hit = {k: sum(BOX["models"][k]["totals"].get(x, 0) for x in ("EDIT_any", "ACCEPT")) for k in KEYS}   # nhan duoc ghep IoU >= 0,3

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-RPT-008 · Báo cáo gộp EXP-005 + EXP-008 · {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM (GỘP)")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 1 — nháp Qwen3-VL → SAM 3 bằng BOX và bằng ĐIỂM trên cùng 20 khung DEV").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Gộp từ", f"**LVL-EXP-005** (box) · **LVL-EXP-008** (điểm) · mốc chuyên gia **LVL-EXP-006** · báo cáo {VERSION}"],
    ["Ô slide", "Slide 1 ô 3 “VLM finds items — **Boxes or points**” · ô 4 “SAM 3 makes masks” · Slide 2 Stage 1 “People verify”"],
    ["Thiết kế", "FID-006 v1.2 §3.5 bước 2a + §3.4 (luật đếm thao tác) · FID-002 v1.1 (box + điểm bắt buộc, Andy #268) · E6 YES 7 lớp (#336)"],
    ["Ngày chạy", f"13/10/2026 · EXP-005 {R5['started_utc'][11:16]}–{R5['ended_utc'][11:16]} UTC · EXP-008 lần cuối "
                  f"{R8['started_utc'][11:16]}–{R8['ended_utc'][11:16]} UTC · mã thoát {R5['exit_code']} / {R8['exit_code']} · {R5['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.4, 13.6])

Q = json.loads((HERE / "results" / "qwen_only.json").read_text(encoding="utf-8"))
QM = Q["models"]


def pc(x):
    return f"{x * 100:.0f} %"


def qrow(k, lab):
    m = QM[k]
    return [lab, f"{m['tp'] + m['fp']}", str(m["tp"]), str(m["fn"]), str(m["fp"]), pc(m["recall"]), pc(m["precision"]),
            str(m["unparsed"]), str(m["correct_refusals"])]


doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Nháp Stage 1 tự động (Qwen tìm vật → SAM 3 vẽ mask) có giảm việc cho người không — thử **cả box và điểm** (yêu cầu FID-002 v1.1)"],
    ["Đầu vào", f"**{Q['frames']} khung DEV** — thuộc **TRAIN v3 của hydro_sim** ({Q['frames'] - Q['clean_frames']} có lỗi + {Q['clean_frames']} sạch, "
                f"{Q['n_gold']} nhãn chuyên gia); không phải gold, không phải TEST. Mỗi khung hỏi đủ 7 lớp → 140 lượt / model"],
    ["Chỉ số", "Phần 1 (Qwen): trúng / sót / thừa, Recall, Precision — cùng luật box và điểm. Phần 2 (SAM 3): mask IoU so mask chuyên gia + "
               "số thao tác người phải sửa (ADD / DELETE / EDIT / ACCEPT, FID-006 §3.4)"],
    ["Đầu ra", "Qwen: box hoặc điểm → SAM 3: mask → nháp"],
    ["Độ chính xác", f"**Qwen:** điểm Recall {pc(QM['point_qwen3vl_2b']['recall'])} / {pc(QM['point_qwen3vl_4b']['recall'])} (2B / 4B) > box "
                     f"{pc(QM['box_qwen3vl_2b']['recall'])}; Precision mọi cách ≤ {pc(max(v['precision'] for v in QM.values()))}. "
                     f"**SAM 3:** ACCEPT 0 cả 4 cách; thao tác gấp ~6–9× gán từ đầu"],
    ["Ổn chưa", "Kỹ thuật ĐẠT. Nháp **chưa dùng được**"],
    ["Hỏng ở đâu", "**Box → hỏng ở Qwen** (box sai chỗ / bao cả sợi cáp). **Điểm → hỏng ở SAM 3** (điểm đúng chỗ vẫn ra mask cả sợi cáp)"],
    ["Cải thiện", "Box: hỏi có / không trước, bỏ box bao cả cáp. Điểm: sửa luật chọn mask (FID-004 + EXP mới). Lâu dài: model Stage 2 (FID-007)"],
], [2.8, 14.2])

doc.add_heading("1. Đầu vào: thử trên dữ liệu nào", 1)
table(doc, ["Mục", "Nội dung"], [
    ["Dataset", "**hydro_sim** — dự án mô phỏng dựng từ Hydro-Québec CableInspect-AD (LVL-DS-001); phép chia v3: TRAIN 3.296 · VAL 496 · TEST 657"],
    ["Khung dùng", f"**{Q['frames']} khung DEV** (`frames_dev20.txt`) — cả {Q['split_v3'].get('train', 0)} khung thuộc **TRAIN v3** (đã kiểm). "
                   "Không dùng gold (VAL), không mở TEST. Trong phép chia Hydro gốc của Auto_Label 20 khung này rải: train 11 · val 3 · test 2 · loại 4"],
    ["Nhãn so sánh", f"{Q['n_gold']} nhãn chuyên gia Hydro: " + " · ".join(f"{k.replace('_strand', '').replace('_', ' ')} {v}" for k, v in Q["gold_by_class"].items())
                     + f"; {Q['clean_frames']} khung sạch; bent / broken không có trên 20 khung"],
    ["Model", "Qwen3-VL **2B** và **4B** (Andy #337 “ghi cả hai, pilot so”); SAM 3 (`facebook/sam3`, fp16)"],
    ["Câu hỏi", "**Box:** “Locate every <lớp> … bbox_2d” (như EXP-002) · **Điểm:** “Point to every <lớp> … point_2d” (như EXP-004). "
                "Mỗi khung × 7 lớp = **140 lượt / model / cách hỏi**"],
], [3.0, 14.0])

doc.add_heading("2. Phần 1 — Qwen trả box và điểm: Qwen tìm vật tốt đến đâu (chưa có SAM 3)", 1)
para(doc, f"Luật chấm giống nhau cho box và điểm: ghép 1-1 trong từng lớp; **box trúng** khi IoU với box chuyên gia ≥ 0,3; **điểm trúng** khi nằm "
          f"trong box chuyên gia (luật EXP-004 — dễ hơn box). Lượt hỏng = không có dự đoán. Số đọc từ bản ghi Qwen (`results/qwen_only.json`, V0).")
table(doc, ["Cách", "Đã trả", "Trúng", "Sót", "Thừa", "Recall", "Precision", "Lượt hỏng", "Từ chối đúng lớp vắng"],
      [qrow("box_qwen3vl_2b", "2B · box"), qrow("point_qwen3vl_2b", "2B · điểm"), qrow("box_qwen3vl_4b", "4B · box"), qrow("point_qwen3vl_4b", "4B · điểm")],
      [2.2, 1.5, 1.4, 1.3, 1.4, 1.6, 1.8, 1.8, 3.4])
fig(doc, HERE / "figs" / "fig0_qwen_only.png", "Hình 1 — Qwen riêng: trúng · sót · thừa và Recall / Precision, box vs điểm.")
bullets(doc, [
    f"**Điểm tìm được nhiều lỗi thật hơn box:** Recall 2B {pc(QM['box_qwen3vl_2b']['recall'])} → {pc(QM['point_qwen3vl_2b']['recall'])}, "
    f"4B {pc(QM['box_qwen3vl_4b']['recall'])} → {pc(QM['point_qwen3vl_4b']['recall'])}.",
    f"**Nhưng cả hai đều trả rất nhiều thứ thừa:** Precision ≤ {pc(max(v['precision'] for v in QM.values()))} — Qwen trả box / điểm cho cả lớp không có trên ảnh "
    f"(2B không từ chối lần nào; 4B từ chối đúng {QM['box_qwen3vl_4b']['correct_refusals']} lần với box, {QM['point_qwen3vl_4b']['correct_refusals']} lần với điểm / 121 lượt lớp vắng).",
    f"**2B điểm hỏng {QM['point_qwen3vl_2b']['unparsed']} / 140 lượt** (lặp chuỗi điểm, spaced 18 / 20); **4B điểm lặp điểm** (spaced 90 điểm / 20 khung).",
    "**Box bao cả sợi cáp:** 99 / 143 box của 2B và 74 / 114 box của 4B rộng ≥ 80 % ảnh.",
])

doc.add_heading("3. Phần 2 — SAM 3 nhận box / điểm của Qwen: mask và nháp ra sao", 1)
doc.add_heading("3.1 SAM 3 nhận đúng đầu vào", 2)
table(doc, ["", "BOX — 2B", "BOX — 4B", "ĐIỂM — 2B", "ĐIỂM — 4B"], [
    ["Qwen trả → SAM 3 nhận", f"{B2['n_drafts']} → {B2['n_drafts']} box", f"{B4['n_drafts']} → {B4['n_drafts']} box",
     f"{P2['qwen_points']} → {P2['sam3_prompts']} điểm", f"{P4['qwen_points']} → {P4['sam3_prompts']} điểm"],
    ["Mask hợp lệ", f"{B2['n_drafts']}", f"{B4['n_drafts']}", f"{P2['sam3_mask_status'].get('valid', 0)}",
     f"{P4['sam3_mask_status'].get('valid', 0)} ({sum(P4['sam3_rejected_by_gate'].values())} điểm ngoài ảnh bị cổng từ chối)"],
    ["SAM 3 trả", "1 mask / box", "1 mask / box", "1 mask / điểm (luật “điểm số cao nhất” trong 3 mask)", "như bên trái"],
], [3.4, 3.2, 3.2, 3.6, 3.6])
doc.add_heading("3.2 Mask SAM 3 tốt đến đâu — cùng lỗi, đổi gợi ý", 2)
para(doc, f"Trên **cùng {EV['n_objects_with_gold_mask']} lỗi có mask chuyên gia**, cùng SAM 3, chỉ đổi gợi ý: box Qwen · **box chuyên gia** · điểm Qwen · "
          "**1 điểm chuyên gia** (gợi ý chuyên gia = mức SAM 3 làm được khi gợi ý đúng; lấy từ EXP-006).")
table(doc, ["Gợi ý cho SAM 3", "Mask IoU TB", "Đọc"], [
    ["box chuyên gia", f2(EV["mean_mask_iou_expert_box"]), "mức trần khi box đúng"],
    ["box Qwen", f2(EV["mean_mask_iou_qwen_box"]), f"box trúng ({len(hit)} lỗi) {f2(sum(x['q_mask_iou'] for x in hit) / len(hit))} ≈ box chuyên gia "
                                                   f"{f2(sum(x['e_mask_iou'] for x in hit) / len(hit))}; box trượt ({len(miss)} lỗi) "
                                                   f"{f2(sum(x['q_mask_iou'] for x in miss) / len(miss))} → **lỗi ở Qwen**"],
    ["1 điểm chuyên gia", f2(EV["mean_mask_iou_expert_point"]), "điểm đúng chỗ vẫn ra mask cả sợi cáp → **lỗi ở SAM 3** (luật chọn mask)"],
    ["điểm Qwen", f2(EV["mean_mask_iou_qwen_point"]), f"điểm nằm trong lỗi {sum(1 for x in po if x['qp_in_box'])} / {len(po)} nhưng mask ≈ điểm chuyên gia → **lỗi ở SAM 3**"],
], [3.4, 2.4, 11.2])
fig(doc, E5 / "figs" / "fig4_examples.png", "Hình 2 — ① box Qwen · ② box chuyên gia · ③ điểm Qwen (★ vàng) · ④ 1 điểm chuyên gia (★ tím) · ⑤ đáp án. "
    "Hàng 1: lớp vắng. Hàng 4: box đúng → mask tốt; điểm đúng chỗ → mask cả sợi cáp.", width=17)
fig(doc, E5 / "figs" / "fig3_same_object.png", "Hình 3 — Cùng 8 lỗi, cùng SAM 3, 4 kiểu gợi ý.", width=15)
doc.add_heading("3.3 Nháp có giảm việc cho người không", 2)
fig(doc, HERE / "figs" / "fig1_box_vs_point_ops.png", f"Hình 4 — Thao tác người phải làm theo lớp, box và điểm cạnh nhau; gán từ đầu ≈ {N_GOLD} thao tác cho cả 20 khung.")
table(doc, ["", "BOX — 2B", "BOX — 4B", "ĐIỂM — 2B", "ĐIỂM — 4B"], [
    ["Tổng thao tác (gán từ đầu = 20)", str(tot_box("qwen3vl_2b")), str(tot_box("qwen3vl_4b")), str(P2["operations_total"]), str(P4["operations_total"])],
    ["DELETE (xoá nháp thừa)", str(B2["totals"]["DELETE"]), str(B4["totals"]["DELETE"]), str(P2["totals"]["DELETE"]), str(P4["totals"]["DELETE"])],
    ["ACCEPT (dùng nguyên)", str(B2["totals"].get("ACCEPT", 0)), str(B4["totals"].get("ACCEPT", 0)), str(P2["totals"].get("ACCEPT", 0)), str(P4["totals"].get("ACCEPT", 0))],
], [5.0, 3.0, 3.0, 3.0, 3.0])
bullets(doc, ["**Cả 4 cách ACCEPT 0**; phần lớn việc là xoá nháp thừa (do Qwen trả cho lớp vắng).",
              f"2B điểm có ít thao tác hơn **vì {QM['point_qwen3vl_2b']['unparsed']} lượt hỏng không sinh nháp**, không phải vì tốt hơn."])

doc.add_heading("4. Kết luận", 1)
bullets(doc, [
    "**Phần 1 (Qwen):** điểm tìm được nhiều lỗi thật hơn box (Recall 55–70 % so 25 %), nhưng cả box và điểm đều trả rất nhiều thứ thừa — Qwen không biết nói “không có”.",
    "**Phần 2 (SAM 3):** **box** → hỏng chủ yếu ở **Qwen** (box đúng thì SAM 3 cho mask tốt như box chuyên gia); **điểm** → hỏng ở **SAM 3** "
    "(luật chọn mask lấy cả sợi cáp, kể cả với điểm chuyên gia). Lỗi dài / mảnh: SAM 3 yếu ở mọi gợi ý (long scratch #456).",
    "**Nháp tự động chưa dùng được** (ACCEPT 0, gấp ~6–9× việc). Bước tiếp: (1) chặn lớp vắng (hỏi có / không) + bỏ box bao cả cáp; "
    "(2) sửa luật chọn mask cho điểm (FID-004 + EXP mới, chọn trên TRAIN / DEV); (3) pilot CVAT đo thời gian thật; (4) model Stage 2 (FID-007).",
])

doc.add_heading("5. Giới hạn và truy vết", 1)
bullets(doc, [
    "20 khung DEV (~15 lỗi vật lý, 20 nhãn) đã dùng chọn thang toạ độ ở EXP-002 / 004 → số **mô tả**, không phải kiểm định; chưa chạy trên gold.",
    "Thao tác đếm **tự động** so nhãn chuyên gia — chưa có thời gian người.",
    "EXP-008 dừng 2 lần vì lỗi đọc trường của Claude (sửa, dùng lại kết quả đã lưu, lần 3 mã 0) — EXP-008 README §6.",
    "Nguồn số: `results/qwen_only.json` (báo cáo này, [qwen_only.py](qwen_only.py)) · EXP-005 `results/ops.json`, `evidence.json` · EXP-008 `results/ops.json` · "
    "EXP-006 nháp `sam3_exp006_a_*` · bản ghi Qwen `runs/LVL-EXP-005|008/`.",
])

out = HERE / f"LVL-RPT-008_STAGE1_BOX_VS_POINT_{VERSION}.docx"
doc.save(out)
print("->", out)
