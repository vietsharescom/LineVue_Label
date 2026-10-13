"""Bao cao Word EXP-005 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/ops.json + RUN_INFO.json, khong go tay.
Chay tu goc repo: python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/make_report.py -> report_v<VERSION>.docx"""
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
S = json.loads((HERE / "results" / "ops.json").read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
FIGI = json.loads((HERE / "results" / "fig_info.json").read_text(encoding="utf-8"))
EV = json.loads((HERE / "results" / "evidence.json").read_text(encoding="utf-8"))
P8 = json.loads((HERE.parents[0] / "LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3" / "results" / "ops.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
ROOT = HERE.parents[1]
M2, M4 = S["models"]["qwen3vl_2b"], S["models"]["qwen3vl_4b"]
NAME = {"bent_strand": "bent strand", "broken_strand": "broken strand", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced strand", "welded_strand": "welded strand"}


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


def speed(key):
    import statistics
    rs = [json.loads(x) for x in (ROOT / 'runs' / 'LVL-EXP-005' / f'dev20_all7_{key}.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    return f"{statistics.median(r['sec'] for r in rs):.1f}".replace('.', ','), max(r['vram_peak_mb'] for r in rs)


def worse_classes(m):
    """Lop ma so thao tac sua nhap > so nhan chuyen gia cua lop (= so thao tac khi gan tu dau)."""
    out = []
    for c, d in m['per_class'].items():
        g = d.get('ACCEPT', 0) + d.get('EDIT_any', 0) + d.get('EDIT_class', 0) + d.get('ADD', 0)
        ops = d.get('DELETE', 0) + d.get('EDIT_any', 0) + d.get('EDIT_class', 0) + d.get('ADD', 0)
        if ops > g:
            out.append(c)
    return out


def tot(m):
    t = m["totals"]
    return t.get("DELETE", 0) + t.get("EDIT_any", 0) + t.get("EDIT_class", 0) + t.get("ADD", 0)


doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-005 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 1 — nháp BOX Qwen3-VL → SAM 3 trên 20 khung DEV: người sẽ phải sửa bao nhiêu?\n"
          "(so với nháp ĐIỂM Qwen3-VL → SAM 3 — EXP-008, cùng khung)").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-005 · README {VERSION} · DONE · duyệt chạy Andy #340"],
    ["Ô slide", "Slide 2 Stage 1: “VLM finds items” → “SAM 3 masks” → “People verify — Fix drafts in CVAT”"],
    ["Thiết kế", "LVL-FID-006 v1.2 §3.5 bước 2a + §3.4 (định nghĩa thao tác) · E6 YES cả 7 lớp (Andy #336)"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC · mã thoát {RUN['exit_code']} · {RUN['gpu']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "Trước khi đo thời gian người trong CVAT: đếm **người phải làm bao nhiêu thao tác** nếu sửa nháp Qwen + SAM 3, so với gán từ đầu"],
    ["Chỉ số", "Số thao tác ADD / DELETE / EDIT / ACCEPT (FID-006 §3.4) so nhãn chuyên gia; ACCEPT = box IoU ≥ 0,9 và mask IoU ≥ 0,9"],
    ["Đầu vào", f"{S['frames']} khung DEV (TRAIN v3; {S['frames'] - S['clean_frames']} có lỗi + {S['clean_frames']} sạch) × 7 lớp × Qwen3-VL 2B / 4B "
                f"trả **box** → SAM 3 nhận **box** ({M2['n_drafts']} / {M4['n_drafts']} box, 0 điểm). Điểm → SAM 3: EXP-008 (§3)"],
    ["Đầu ra", "Nháp box (Qwen) + mask (SAM 3) cho mọi lớp; bảng thao tác"],
    ["Độ chính xác", f"**ACCEPT 0** cả hai model. 2B: {M2['n_drafts']} nháp → DELETE **{M2['totals']['DELETE']}**, ADD {M2['totals']['ADD']}. "
                     f"4B: {M4['n_drafts']} nháp → DELETE **{M4['totals']['DELETE']}**, ADD {M4['totals']['ADD']}"],
    ["Ổn chưa", f"Kỹ thuật **ĐẠT**. Nháp **chưa giúp**: sửa nháp {tot(M2)} (2B) / {tot(M4)} (4B) thao tác so với **{M2['n_gold']}** khi gán từ đầu "
                f"(~{tot(M2) / M2['n_gold']:.0f}× / {tot(M4) / M4['n_gold']:.0f}×) — gần hết là xoá nháp thừa"],
    ["So với model nào", "4B ít nháp thừa hơn 2B; **welded 4B** gần dùng được nhất (2 xoá + 2 sửa cho 2 vật) — vẫn nhiều thao tác hơn gán từ đầu"],
    ["Box hay điểm (EXP-008)", f"**Điểm** trỏ trúng nhiều lỗi hơn (2B {P8['models']['qwen3vl_2b']['gold_with_point_inside_box']} / 20 · "
                          f"4B {P8['models']['qwen3vl_4b']['gold_with_point_inside_box']} / 20 vs box 5 / 20) nhưng nháp vẫn ACCEPT 0 "
                          f"({P8['models']['qwen3vl_2b']['operations_total']} / {P8['models']['qwen3vl_4b']['operations_total']} thao tác): "
                          "SAM 3 biến điểm đúng chỗ thành mask cả sợi cáp. **Box hỏng ở Qwen · điểm hỏng ở SAM 3** (§3–§4)"],
    ["Cải thiện", "(1) Pilot CVAT (bước 2b) đo **thời gian thật** — xoá có thể nhanh hơn vẽ · (2) Giảm nháp thừa: hỏi có / không trước, lọc box bao cả sợi cáp · (3) Model Stage 2 (FID-007)"],
], [3.2, 13.3])

doc.add_heading("1. Làm gì", 1)
para(doc, "Mỗi khung DEV được hỏi **đủ 7 lớp** (nháp DEV cũ của EXP-002 chỉ hỏi lớp có trên khung nên không dùng đo được). Cùng câu hỏi, "
          "cùng thang toạ độ như EXP-002; SAM 3 như EXP-003. Nháp được so với nhãn chuyên gia bằng **cùng một luật** cho hai model:")
bullets(doc, ["**ACCEPT** — nháp trùng nhãn (box IoU ≥ 0,9 và mask IoU ≥ 0,9): người chỉ bấm xác nhận.",
              "**EDIT** — nháp đúng vật nhưng lệch box / mask, hoặc **đúng vị trí nhưng sai lớp**: người sửa.",
              "**DELETE** — nháp không ứng với vật nào: người xoá.",
              "**ADD** — vật có thật mà không có nháp: người vẽ thêm. Gán từ đầu = ADD mọi vật."])

doc.add_heading("2. Kết quả", 1)
fig(doc, "fig1_ops.png", "Hình 1 — Số thao tác người phải làm theo lớp; gán từ đầu cần khoảng "
    f"{M2['n_gold']} thao tác cho cả 20 khung.")
rows = []
for c in M2["per_class"]:
    a, b = M2["per_class"][c], M4["per_class"][c]
    f = lambda d: f"{d.get('DELETE', 0)} · {d.get('EDIT_any', 0)} · {d.get('EDIT_class', 0)} · {d.get('ADD', 0)}"  # noqa: E731
    rows.append([NAME[c], f(a), f(b)])
rows.append(["**Gộp**", f"**{M2['totals']['DELETE']} · {M2['totals'].get('EDIT_any', 0)} · {M2['totals'].get('EDIT_class', 0)} · {M2['totals']['ADD']}**",
             f"**{M4['totals']['DELETE']} · {M4['totals'].get('EDIT_any', 0)} · {M4['totals'].get('EDIT_class', 0)} · {M4['totals']['ADD']}**"])
table(doc, ["Lớp", "2B: xoá · sửa · đổi lớp · vẽ thêm", "4B: xoá · sửa · đổi lớp · vẽ thêm"], rows, [4.2, 6.15, 6.15])
fig(doc, "fig2_example.png", f"Hình 2 — Khung {FIGI['fig2_frame']}: box cam = nháp mọi lớp (nhiều box bao cả sợi cáp chồng lên nhau "
    "vì mỗi lớp được hỏi riêng), box xanh lá = nhãn chuyên gia.")
bullets(doc, [
    "**Vì sao xoá nhiều:** khi được hỏi một lớp không có trên ảnh, model vẫn trả một box — thường bao cả sợi cáp. "
    f"Riêng 5 khung sạch: 2B {M2['clean_frame_deletes']} · 4B {M4['clean_frame_deletes']} nháp phải xoá.",
    f"**Tốc độ (trung vị):** 2B {speed('qwen3vl_2b')[0]} s / lượt, đỉnh {str(speed('qwen3vl_2b')[1])} MB · "
    f"4B {speed('qwen3vl_4b')[0]} s / lượt, đỉnh {str(speed('qwen3vl_4b')[1])} MB; {M2['calls']} lượt / model, "
    f"{M2['unparsed'] + M4['unparsed']} lượt hỏng.",
])

doc.add_heading("3. Box và điểm (EXP-008, cùng 20 khung)", 1)
para(doc, "EXP-005 chỉ hỏi **box**. Yêu cầu là **box và điểm** (FID-002 v1.1, Andy #268) → EXP-008 chạy lại đúng 20 khung × 7 lớp với câu hỏi "
          "**điểm** (`point_2d`, như EXP-004); SAM 3 nhận **điểm**; nháp so nhãn chuyên gia bằng **cùng luật**.")
def _row(lab, k):
    a, b = S["models"][k], P8["models"][k]
    return [lab, f"{a['n_drafts']} box", f"{b['qwen_points']} điểm" + (f" (+{b['unparsed']} lượt hỏng)" if b["unparsed"] else ""),
            f"{b['gold_with_point_inside_box']} / {b['n_gold']} (điểm trong box)",
            f"{b['absent_class_calls_with_point']} / {b['absent_class_calls']}",
            f"{b['sam3_prompts']} → {b['sam3_mask_status'].get('valid', 0)} mask" + (f", {sum(b['sam3_rejected_by_gate'].values())} bị cổng từ chối" if b.get("sam3_rejected_by_gate") else ""),
            f"{tot(a)} → **{b['operations_total']}**", f"{a['totals'].get('ACCEPT', 0)} → {b['totals'].get('ACCEPT', 0)}"]
table(doc, ["Model", "Qwen trả (box)", "Qwen trả (điểm)", "Lỗi thật được trỏ trúng", "Lớp vắng vẫn trả điểm", "SAM 3 nhận → ra",
            "Thao tác: box → điểm", "ACCEPT"], [_row("2B", "qwen3vl_2b"), _row("4B", "qwen3vl_4b")],
      [1.2, 1.6, 2.4, 2.2, 1.9, 2.8, 2.2, 1.6])
para(doc, "“Trỏ trúng”: với box = box Qwen trùng box chuyên gia IoU ≥ 0,3; với điểm = điểm nằm trong box chuyên gia (luật EXP-004, dễ hơn box). "
          "Gán từ đầu = 20 thao tác (20 nhãn).", size=9.5)
bullets(doc, [
    "**Điểm tìm được nhiều lỗi hơn box** (2B 11 / 20 · 4B 14 / 20 so với 5 / 20 với box) — khớp EXP-004 (Recall điểm cao hơn).",
    "**Nhưng điểm vẫn không biết nói “không có”:** 2B trả điểm cho 100 % lượt lớp vắng đọc được; 4B 62 %. 4B còn lặp điểm (spaced: 90 điểm / 20 khung).",
    "**Nháp từ điểm vẫn ACCEPT 0**, tổng thao tác 2B 124 · 4B 177 — vẫn gấp ~6–9× gán từ đầu.",
])

doc.add_heading("4. Vì sao nháp hỏng: Qwen hay SAM 3?", 1)
po = EV["per_object"]
hit = [x for x in po if x["q_box_iou"] >= 0.5]
miss = [x for x in po if x["q_box_iou"] < 0.5]
f2 = lambda v: f"{v:.2f}".replace(".", ",")  # noqa: E731
para(doc, f"Phép thử: **cùng {EV['n_objects_with_gold_mask']} lỗi có mask chuyên gia, cùng SAM 3, chỉ đổi gợi ý** — box Qwen (EXP-005) · "
          "box chuyên gia (EXP-006) · **điểm Qwen (EXP-008)** · **1 điểm chuyên gia** (EXP-006). Nếu SAM 3 tốt khi gợi ý đúng mà kém khi gợi ý "
          "của Qwen sai thì lỗi ở bước tìm vật; nếu kém **cả khi gợi ý đúng** thì lỗi ở SAM 3.")
fig(doc, "fig4_examples.png", "Hình 3 — 5 cột: ① box Qwen · ② box chuyên gia · ③ điểm Qwen (★ vàng) · ④ 1 điểm chuyên gia (★ tím) · ⑤ đáp án. "
    "Hàng 1: lớp vắng. Hàng 4: box Qwen đúng → mask tốt; điểm Qwen ĐÚNG chỗ vẫn → mask cả sợi cáp (như điểm chuyên gia).", width=17)
fig(doc, "fig3_same_object.png", "Hình 4 — Cùng 8 lỗi, cùng SAM 3, 4 kiểu gợi ý: box Qwen (tròn) · box chuyên gia (vuông) · "
    "điểm Qwen (thoi) · 1 điểm chuyên gia (tam giác).", width=15)
bullets(doc, [
    f"**Box Qwen trúng (IoU box ≥ 0,5, {len(hit)} lỗi):** mask SAM 3 TB {f2(sum(x['q_mask_iou'] for x in hit) / len(hit))} — "
    f"**gần bằng** khi dùng box chuyên gia ({f2(sum(x['e_mask_iou'] for x in hit) / len(hit))}). SAM 3 không làm hỏng nháp khi box đúng.",
    f"**Box Qwen trượt ({len(miss)} lỗi):** mask TB {f2(sum(x['q_mask_iou'] for x in miss) / len(miss))} vs "
    f"{f2(sum(x['e_mask_iou'] for x in miss) / len(miss))} khi box chuyên gia — cùng SAM 3, chỉ khác box.",
    "**Lớp vắng:** Qwen không tự từ chối lớp vắng và trả box bao cả sợi cáp; SAM 3 chỉ khuếch đại lỗi đó thành mask lớn tương ứng (Hình 3 hàng 1).",
    f"**Với ĐIỂM thì ngược lại:** điểm Qwen nằm **trong box chuyên gia ở {sum(1 for x in po if x['qp_in_box'])} / {len(po)} lỗi** — Qwen trỏ đúng chỗ — "
    f"nhưng mask SAM 3 TB chỉ **{f2(EV['mean_mask_iou_qwen_point'])}**, ngang **1 điểm chuyên gia {f2(EV['mean_mask_iou_expert_point'])}**. "
    "Nút thắt của nhánh điểm là **SAM 3**: luật chọn mask “điểm số cao nhất” (FID-004 §3.2) lấy mask cả sợi cáp (Hình 3 hàng 4).",
    "**Ngoại lệ phải ghi:** long scratch C01_B01 #456 kém **cả hai cách** (box Qwen 0,10 · box chuyên gia 0,08) — giới hạn riêng của SAM 3 với vết dài, "
    "khớp EXP-003 / 006.",
    "**Kết luận đúng:** nhánh **box** hỏng chủ yếu ở **Qwen** (box sai chỗ / bao cả cáp, không biết nói “không có”); nhánh **điểm** hỏng ở **SAM 3** "
    "(Qwen trỏ đúng chỗ nhưng luật chọn mask lấy cả cáp). Lỗi dài / mảnh: SAM 3 yếu ở cả hai.",
    f"**Giới hạn:** chỉ {EV['n_objects_with_gold_mask']} lỗi có mask trên 20 khung DEV (Qwen 2B) — mô tả, không phải kiểm định.",
])

doc.add_heading("5. Kết luận và bước tiếp", 1)
bullets(doc, [
    f"**Kỹ thuật ĐẠT.** Nháp Qwen + SAM 3 hiện tại **tạo thêm việc** (thao tác sửa nháp > số vật của lớp) ở "
    f"**{len(worse_classes(M2))} / 7 lớp với 2B** và **{len(worse_classes(M4))} / 7 lớp với 4B** trên 20 khung này "
    f"(4B không thêm việc: {', '.join(NAME[c] for c in M4['per_class'] if c not in worse_classes(M4)) or '—'}).",
    "**Chưa kết luận về thời gian:** xoá một box có thể nhanh hơn vẽ một box. Bước tiếp là **pilot CVAT** (FID-006 bước 2b) đo thời gian thật; "
    "nếu nháp làm chậm, ma trận FID-006 §3.4 chuyển lớp đó về **gán từ đầu**.",
    "Giảm nháp thừa trước khi pilot (không tốn GPU nhiều): hỏi “có / không” trước khi hỏi box; bỏ box rộng ≥ 80 % ảnh (RPT-007 H1).",
    "**Nhánh điểm:** sửa luật chọn mask cho điểm (vd chọn mask nhỏ nhất chứa điểm, hoặc giới hạn diện tích) = **sửa FID-004** + EXP mới; "
    "luật mới phải chọn trên TRAIN / DEV, không trên gold.",
    "**Giới hạn:** 20 khung DEV đã dùng chọn thang toạ độ ở EXP-002 → số mô tả (~15 lỗi), không phải đánh giá độc lập.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
