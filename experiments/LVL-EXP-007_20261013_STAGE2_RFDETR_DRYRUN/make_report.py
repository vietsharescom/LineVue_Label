"""Bao cao Word EXP-007 (mau 8 cau, EXP_TEMPLATE §0) — so doc tu results/dryrun.json + RUN_INFO.json, khong go tay.
Hinh: chay fig_exp007.py truoc. Chay tu goc repo: python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/make_report.py"""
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
VERSION = re.search(r"Version: (v[\d.]+)", (HERE / "README.md").read_text(encoding="utf-8")).group(1)
D = json.loads((HERE / "results" / "dryrun.json").read_text(encoding="utf-8"))
RUN = json.loads((HERE / "RUN_INFO.json").read_text(encoding="utf-8"))
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
B, M = D["branches"]["box"], D["branches"]["mask"]
S = D["selection"]


def d1(x):
    return f"{x:.1f}".replace(".", ",")


def gb(mb):
    return f"{mb / 1024:.2f}".replace(".", ",")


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


lk = D["leak_check"]
c2m = D["c2_format"]["mask"]
n_train = len(S["train_full_mask"]) + len(S["train_box_only"]) + len(S["train_clean"])

doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(10.5)
for s in ("Heading 1", "Heading 2"):
    doc.styles[s].font.color.rgb = NAVY
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.header.paragraphs[0].text = f"LineVue_Label · LVL-EXP-007 · Báo cáo thử nghiệm {VERSION}"
sec.header.paragraphs[0].runs[0].font.size = Pt(8)
sec.footer.paragraphs[0].text = "Nội bộ — dữ liệu Hydro-Québec CableInspect-AD (công khai, CC BY-NC-SA) dùng mô phỏng; không suy cho dữ liệu khách"
sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BÁO CÁO THỬ NGHIỆM")
r.bold, r.font.size, r.font.color.rgb = True, Pt(22), NAVY
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Stage 2 — thử khô train RF-DETR (box) và RF-DETR-Seg (mask) trên RTX 2060:\nchạy được không, tốn bao nhiêu, dữ liệu vào đúng chưa?").font.size = Pt(13)
table(doc, ["Mục", "Nội dung"], [
    ["Mã thí nghiệm", f"LVL-EXP-007 · README {VERSION} · DONE · duyệt cổng 2 + 3 Andy #352, cho chạy #353"],
    ["Ô slide", "Slide 2 Stage 2: “Train model v1 — On all verified labels” · “boxes and masks” (SRS-ST2-001 / 002)"],
    ["Thiết kế", "LVL-FID-007 v1.0 §3.7 bước 0–1 + §3.2 (hai nhánh box / mask) · PA-015 (pretrain chỉ trọng số công khai)"],
    ["Ngày chạy", f"13/10/2026 {RUN['started_utc'][11:16]}–{RUN['ended_utc'][11:16]} UTC · mã thoát {RUN['exit_code']} · {RUN['gpu']} · "
                  f"rfdetr {D['env']['rfdetr']} · torch {D['env']['torch']}"],
    ["Người lập / duyệt", "Claude (lập) · Andy Phan (Owner, duyệt)"],
], [3.6, 12.9])

doc.add_heading("Tóm tắt", 1)
table(doc, ["Câu hỏi", "Trả lời"], [
    ["Mục đích", "(0) Chốt checkpoint nào được dùng (licence đúng bản) · (1) kiểm train chạy được, định dạng dữ liệu đúng, VRAM / thời gian "
                 "trên RTX 2060 — **trước khi** train thật (EXP-010)"],
    ["Chỉ số", "Kiểm kỹ thuật C0–C3: cổng licence + chống rò · chạy hết không OOM · định dạng COCO đúng · lưu / nạp lại checkpoint ổn định. "
               "**Không đo chất lượng**"],
    ["Đầu vào", f"{n_train + len(S['valid_full_mask'])} khung TRAIN v3: train {len(S['train_full_mask'])} đủ mask + {len(S['train_box_only'])} "
                f"chỉ-có-box + {len(S['train_clean'])} sạch · valid {len(S['valid_full_mask'])} đủ mask, khác lỗi vật lý với train. Không gold, không TEST"],
    ["Đầu ra", "2 checkpoint thử (box NANO, Seg NANO) — không phải model v1 · `results/dryrun.json`"],
    ["Độ chính xác", "Không đo (2 epoch / 48 khung — mAP trong log không mang nghĩa chất lượng)"],
    ["Ổn chưa", f"**ĐẠT C0–C3.** Box {d1(B['seconds_per_epoch'])} s / epoch, VRAM reserved {gb(B['vram_peak_mb']['torch_reserved'])} GB · "
                f"Seg {d1(M['seconds_per_epoch'])} s / epoch, {gb(M['vram_peak_mb']['torch_reserved'])} GB — dưới trần 5,5 GB"],
    ["So với model nào", "—"],
    ["Cải thiện", "Đã dùng cho EXP-010 (train thật). Bài học sau EXP-010: bật `num_workers` > 0; giải phóng VRAM giữa các lần train; đóng ứng dụng "
                  "chiếm VRAM trước khi chạy dài (mục 4)"],
], [3.2, 13.3])

doc.add_heading("1. Bước 0 — licence checkpoint", 1)
table(doc, ["Checkpoint", "Licence (nguồn chính, đọc 13/10/2026)", "Quyết định lúc đó"], [
    ["RF-DETR Detection Nano–Large", "Apache 2.0 — README `github.com/roboflow/rf-detr` mục License", "Dùng (nhánh box)"],
    ["RF-DETR Segmentation Nano–Large", "Apache 2.0 — cùng nguồn", "Dùng (nhánh mask)"],
    ["RF-DETR XL / 2XL, Atto–Pico (`rfdetr_plus`)", "PML 1.0", "Không dùng"],
    ["Mask2Former swin-tiny COCO", "Hugging Face “License: other”, không có điều khoản", "Chưa dùng ở EXP-007 — **sau đó** Andy #364 chọn Q15 = A: "
     "chỉ nội bộ hydro_sim (FID-007 v1.1 A2)"],
    ["Code `rfdetr` 1.8.3", "Apache-2.0 — tệp LICENSE trong gói đã cài", "Dùng"],
], [4.6, 6.4, 5.5])
para(doc, f"Trọng số NANO tải bằng `scripts/fetch_rfdetr_weights.py`, md5 khớp `rfdetr` 1.8.3; sha256 box `{D['c0_pretrain']['box']['weights_sha256'][:12]}…`, "
          f"mask `{D['c0_pretrain']['mask']['weights_sha256'][:12]}…`; `allowed_for_client: false` (dữ liệu Hydro CC BY-NC-SA).", size=9.5)

doc.add_heading("2. Bước 1 — kết quả thử khô", 1)
table(doc, ["#", "Tiêu chí", "Box — RFDETRNano", "Mask — RFDETRSegNano", "Kết luận"], [
    ["C0", "Cổng licence + chống rò", "qua", "qua", f"**ĐẠT** — mọi khung ∈ TRAIN v3, {len(lk['frames_in_val_test'])} khung val / test, "
                                                       f"{len(lk['units_train_x_valid'])} lỗi chung train–valid, {lk['duplicate_frames']} khung trùng"],
    ["C1", "2 epoch, 0 OOM, VRAM ≤ 5,5 GB", f"{d1(B['train_seconds'])} s · reserved {gb(B['vram_peak_mb']['torch_reserved'])} GB",
     f"{d1(M['train_seconds'])} s · reserved {gb(M['vram_peak_mb']['torch_reserved'])} GB", "**ĐẠT**"],
    ["C2", "Định dạng COCO", f"train {D['datasets']['box']['counts']['train']['images']} ảnh / {D['datasets']['box']['counts']['train']['annotations']} nhãn",
     f"train {D['datasets']['mask']['counts']['train']['images']} / {D['datasets']['mask']['counts']['train']['annotations']} · "
     f"{len(c2m['train']['box_only_frames_present'])} khung chỉ-box · {c2m['train']['empty_masks']} mask rỗng", "**ĐẠT**"],
    ["C3", "Nạp lại checkpoint 2 lần", f"lệch {B['c3']['reload1_vs_reload2_maxdiff'][0]} / {B['c3']['reload1_vs_reload2_maxdiff'][1]}",
     f"lệch {M['c3']['reload1_vs_reload2_maxdiff'][0]} / {M['c3']['reload1_vs_reload2_maxdiff'][1]} · {M['c3']['masks_reload'][0]} mask / khung", "**ĐẠT**"],
], [0.9, 3.4, 3.8, 4.4, 4.0])
fig(doc, "fig1_resources.png", "Hình 1 — Thời gian mỗi epoch và VRAM đỉnh (3 cách đo) của hai nhánh; đường đứt = trần C1 5,5 GB.")
fig(doc, "fig2_data.png", "Hình 2 — Trái: khung vào từng nhánh (khung chỉ-có-box chỉ vào nhánh box). Phải: số nhãn train theo lớp — đủ 7 lớp ở cả hai nhánh.")
fig(doc, "fig3_examples.png", "Hình 3 — Ba loại khung train: đủ mask (cả hai nhánh) · chỉ có box (chỉ nhánh box) · sạch (mẫu âm).", width=17)

doc.add_heading("3. Phân tích", 1)
bullets(doc, [
    "**Máy đủ sức:** nhánh mask nặng hơn (≈ 1,4× thời gian, ≈ 1,3× VRAM) nhưng vẫn còn dư dưới trần; cho phép thử cỡ model lớn hơn NANO "
    "(EXP-010 dùng Small).",
    "**Dữ liệu vào đúng luật FID-007:** khung thiếu mask không lọt vào nhánh mask (C2: 0 khung chỉ-box), nên model mask không học "
    "“không có mask” từ khung chỉ được vẽ box.",
    "**Phải nạp lại checkpoint khi dự đoán:** model còn trong bộ nhớ sau `train()` cho kết quả khác checkpoint tốt nhất (khác danh sách lớp top 20) "
    "— từ đây mọi dự đoán / chấm đều nạp `checkpoint_best_total.pth`.",
    "**Chống rò kiểm trực tiếp:** `stage2.build_manifest` từ chối đúng thiết kế (chưa lớp nào đủ nhãn) → thử khô kiểm rò bằng code riêng; "
    "train thật phải đi qua manifest.",
])

doc.add_heading("4. Bài học sau khi chạy thật (EXP-010, 14/10)", 1)
bullets(doc, [
    "Thử khô chạy `num_workers` = 0 (tải ảnh tuần tự) — đủ cho 48 khung nhưng làm chậm train thật; EXP-012 / 013 đặt 2.",
    "Trần VRAM 5,5 GB đo trên **một** model; EXP-010 train nhiều model nối tiếp trong cùng tiến trình và VRAM bị tràn sang RAM hệ thống "
    "(chậm ~6×) khi ứng dụng khác chiếm VRAM. Cần: giải phóng VRAM giữa các lần train và đóng ứng dụng nặng trước khi chạy dài.",
])

doc.add_heading("5. Kết luận và giới hạn", 1)
bullets(doc, [
    f"**ĐẠT C0–C3** — `rfdetr` {D['env']['rfdetr']} train được cả box và mask trên RTX 2060 với dữ liệu xuất từ hydro_sim; checkpoint khôi phục ổn định.",
    "**Giới hạn:** 2 epoch / 48 khung — không nói gì về chất lượng; khung sạch không kiểm lân cận thời gian với valid; manifest chưa chạy (đúng FID).",
    "Chất lượng thật của Stage 2: EXP-010 (đang chạy) → báo cáo gộp RPT-009.",
])

out = HERE / f"report_{VERSION}.docx"
doc.save(out)
print("->", out)
