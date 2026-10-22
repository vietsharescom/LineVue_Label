"""LVL-RPT-022 — deck họp dự án (CT-052, Andy #1331): (1) thử GPT EXP-037 / 038 — nổi bật / chưa được;
(2) pipeline LineVue của Andy — đã làm, đang làm, GPT áp dụng ở đâu. Mọi số V0 từ tệp kết quả ghi trong speaker notes.
Chạy: python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/build_deck.py"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_v0.3.pptx"   # v0.2: + hình + lời thuyết trình trong ghi chú · v0.3: ý chính dưới biểu đồ slide 4 / 6

# màu: thực thể (validate_palette.js PASS, light) · trung tính
QWEN, GPT, HEAT, ANDY = "2A78D6", "EB6834", "1BAF7A", "6250D6"
INK, INK2, MUTED = "0B0B0B", "52514E", "8A8984"
DARK, LIGHT, CARD, GRID = "1E2A33", "FCFCFB", "F1F3F5", "E3E5E8"
P_COL, R_COL = "52514E", "6250D6"      # chuỗi chỉ số Precision / Recall
HEAD, BODY = "Cambria", "Calibri"
W, H = Inches(13.333), Inches(7.5)


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         name=None):
    """runs: str | [(str, {opts})] | [[...para1 runs], [...para2 runs]] (đoạn)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = [[(runs, {})]] if isinstance(runs, str) else (runs if runs and isinstance(runs[0], list) else [runs])
    for k, pr in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        for item in pr:
            t, o = (item, {}) if isinstance(item, str) else item
            r = p.add_run()
            r.text = t
            r.font.name = o.get("font", font)
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
            r.font.color.rgb = rgb(o.get("color", color))
    return tb


def title(slide, t, sub=None, dark=False):
    text(slide, Inches(0.6), Inches(0.4), Inches(12.1), Inches(0.8), t, size=32, bold=True, font=HEAD,
         color=LIGHT if dark else INK, name="Title")
    if sub:
        text(slide, Inches(0.6), Inches(1.15), Inches(12.1), Inches(0.5), sub, size=16, color="C9CED3" if dark else INK2,
             name="Subtitle")


def card(slide, x, y, w, h, fill=CARD, name=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


def stat(slide, x, y, w, big, label, color=INK, fill=CARD, big_size=40):
    card(slide, x, y, w, Inches(1.55), fill=fill)
    text(slide, x + Inches(0.25), y + Inches(0.15), w - Inches(0.5), Inches(0.75), big, size=big_size, bold=True,
         color=color, font=HEAD)
    text(slide, x + Inches(0.25), y + Inches(0.92), w - Inches(0.5), Inches(0.6), label, size=13, color=INK2)


def dot(slide, x, y, d, color, label, size=16):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, d, d)
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(color)
    s.line.fill.background()
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size, r.font.bold, r.font.name = Pt(size), True, HEAD
    r.font.color.rgb = rgb(LIGHT)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


def takeaway(slide, x, y, w, h, msg, color=INK):
    card(slide, x, y, w, h, fill="FFFFFF")
    text(slide, x + Inches(0.25), y + Inches(0.2), w - Inches(0.5), h - Inches(0.4), msg, size=15, color=color)


def style_chart(ch, title_txt, legend=False, maxv=None, pct=False):
    ch.has_title = True
    ch.chart_title.text_frame.text = title_txt
    tp = ch.chart_title.text_frame.paragraphs[0]
    tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(14), True, BODY
    tp.runs[0].font.color.rgb = rgb(INK)
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size, ch.legend.font.name = Pt(12), BODY
        ch.legend.font.color.rgb = rgb(INK2)
    ca, va = ch.category_axis, ch.value_axis
    for ax in (ca, va):
        ax.tick_labels.font.size, ax.tick_labels.font.name = Pt(12), BODY
        ax.tick_labels.font.color.rgb = rgb(INK2)
        ax.format.line.color.rgb = rgb(GRID)
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb(GRID)
    va.minimum_scale = 0
    if maxv is not None:
        va.maximum_scale = maxv
    va.tick_labels.number_format = '0%' if pct else '0.0#'
    va.tick_labels.number_format_is_linked = False
    ca.has_major_gridlines = False
    pl = ch.plots[0]
    pl.gap_width = 60
    pl.overlap = -10 if legend else 0
    pl.has_data_labels = True
    dl = pl.data_labels
    dl.font.size, dl.font.name = Pt(12), BODY
    dl.font.color.rgb = rgb(INK)
    dl.number_format = '0%' if pct else '0.00'
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END


def bar(slide, x, y, w, h, cats, series, title_txt, colors, per_point=None, maxv=None, pct=False, horizontal=False):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    kind = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    ch = slide.shapes.add_chart(kind, x, y, w, h, cd).chart
    style_chart(ch, title_txt, legend=len(series) > 1, maxv=maxv, pct=pct)
    for k, s in enumerate(ch.series):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = rgb(colors[k])
        s.format.line.color.rgb = rgb(LIGHT)
        s.invert_if_negative = False
    if per_point:
        for k, c in enumerate(per_point):
            pt = ch.series[0].points[k]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = rgb(c)
    if horizontal:
        ch.category_axis.reverse_order = True
    return ch


def legend_row(slide, x, y, items):
    for k, (c, lab) in enumerate(items):
        xx = x + Inches(2.6) * k
        s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, xx, y + Inches(0.06), Inches(0.22), Inches(0.22))
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(c)
        s.line.fill.background()
        text(slide, xx + Inches(0.32), y, Inches(2.2), Inches(0.35), lab, size=12, color=INK2)


def source(slide, s):
    text(slide, Inches(0.6), Inches(7.0), Inches(12.1), Inches(0.3), s, size=10, color=MUTED)


def new(dark=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, DARK if dark else LIGHT)
    return s


def apply_script(lines, src_label):
    """Ghi chú người nói = lời thuyết trình (script_text.py, Andy #1335) + ghi chú nguồn cũ phía dưới."""
    if len(lines) != len(prs.slides):
        raise SystemExit(f"script {len(lines)} mục ≠ {len(prs.slides)} slide — sửa script_text.py")
    for (_, say), s in zip(lines, prs.slides):
        old = s.notes_slide.notes_text_frame.text.strip()
        s.notes_slide.notes_text_frame.text = say + (f"\n\n[{src_label}] {old}" if old else "")


FIG = HERE / "figs"                      # hình cắt từ figs EXP-037 / 038 / 041 (prep_figs.py)


def img_slide(t, sub, img, src_txt, side=None, notes=None):
    """Slide hình minh hoạ: ảnh vừa khung (giữ tỉ lệ); `side` = đoạn chữ bên phải (ảnh thu hẹp còn ~8")."""
    from PIL import Image
    s = new()
    title(s, t, sub)
    p = FIG / img
    iw, ih = Image.open(p).size
    bw, bh = (Inches(8.0) if side else Inches(12.1)), Inches(5.1)
    sc = min(bw / iw, bh / ih)
    w, h = int(iw * sc), int(ih * sc)
    x = Inches(0.6) + (0 if side else (bw - w) // 2)
    pic = s.shapes.add_picture(str(p), x, Inches(1.7), w, h)
    pic.name = img
    if side:
        takeaway(s, Inches(0.6) + w + Inches(0.3), Inches(1.7), Inches(12.1) - w - Inches(0.3), Inches(5.1), side)
    source(s, src_txt)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


# 1 — bìa
s = new(dark=True)
text(s, Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.4), "LineVue: thử nghiệm GPT và tiến độ pipeline gán nhãn",
     size=40, bold=True, font=HEAD, color=LIGHT)
text(s, Inches(0.8), Inches(3.75), Inches(11.5), Inches(0.6),
     "Báo cáo họp dự án · EXP-037 / 038 (GPT) · EXP-039 / 040 / 041 (pipeline)", size=20, color="C9CED3")
text(s, Inches(0.8), Inches(5.6), Inches(11.5), Inches(0.5), "Andy Phan · Maple Leaf Group · 21/10/2026", size=16,
     color="C9CED3")
s.notes_slide.notes_text_frame.text = ("Deck v0.1 (Claude soạn theo CT-052, Andy duyệt trước khi dùng). Mọi số là V0 — đọc từ tệp kết "
                                        "quả trong repo; nguồn ghi ở chân mỗi slide và trong ghi chú.")

# 2 — tóm tắt
s = new()
title(s, "Ba điều cần nhớ")
msgs = [(GPT, "1", "GPT khoanh vùng lỗi tốt nhất trong các nguồn đã đo",
         "F1 cấp vết 0,44 trên 50 ảnh LineVue (cắt cáp, phóng ×2) — nhưng vẫn sót 130 / 188 vết và không gọi đúng tên lớp."),
        (QWEN, "2", "Pipeline một người dùng đã chạy thật từ đầu đến cuối",
         "Ô 1–10 trên ảnh khách, Stage 2 qua pipeline trên Hydro, toạ độ ảnh ↔ CVAT lệch 0 px, 391 test tự động."),
        (HEAT, "3", "Hướng tốt nhất hiện tại: GPT + bản đồ vùng nóng → model riêng",
         "GPT S2 + vùng nóng đạt F1 0,58 trên tập phát triển (chưa độc lập). Bước tiếp: kiểm mù trên ảnh mới + train RF-DETR.")]
for k, (c, n, h1, h2) in enumerate(msgs):
    y = Inches(1.6) + Inches(1.75) * k
    card(s, Inches(0.6), y, Inches(12.1), Inches(1.5))
    dot(s, Inches(0.9), y + Inches(0.4), Inches(0.7), c, n, size=20)
    text(s, Inches(1.9), y + Inches(0.22), Inches(10.5), Inches(0.5), h1, size=20, bold=True, font=HEAD)
    text(s, Inches(1.9), y + Inches(0.78), Inches(10.5), Inches(0.6), h2, size=15, color=INK2)
s.notes_slide.notes_text_frame.text = ("Nguồn: EXP-038 results/score_gold_v1.json (GPT S2 P 0,773 R 0,309 F1 0,441); EXP-040 README §5; "
                                        "EXP-041 results/k9.json, results/screen.json; pytest 391 passed (2026-10-21).")

# 3 — section 1
s = new(dark=True)
text(s, Inches(0.8), Inches(2.7), Inches(11.5), Inches(1.0), "Phần 1 — Thử nghiệm GPT", size=40, bold=True, font=HEAD,
     color=LIGHT)
text(s, Inches(0.8), Inches(3.8), Inches(11.5), Inches(0.8),
     "EXP-037: GPT nhìn ảnh LineVue + box hay điểm (19/10) · EXP-038: dựng Gold LineVue 188 vết, chấm lại mọi nguồn (19/10)",
     size=18, color="C9CED3")

# 4 — EXP-037 box vs point
s = new()
title(s, "GPT chỉ chỗ bằng box tốt hơn hẳn bằng điểm",
      "Hydro 20 ảnh (có nhãn chuyên gia) · cùng SAM 3 vẽ mask")
bar(s, Inches(0.6), Inches(1.75), Inches(7.3), Inches(3.3),
    ["GPT hỏi mở · box", "GPT hỏi mở · điểm", "GPT hỏi từng lớp · box", "GPT từng lớp + định nghĩa", "Qwen 4B từng lớp · box"],
    [("Box F1 @ IoU 0,3", (0.69, 0.32, 0.20, 0.20, 0.08))], "Box F1 @ IoU 0,3 (Hydro, 20 ảnh)", [GPT],
    per_point=[GPT, GPT, GPT, GPT, QWEN], maxv=1.0, horizontal=True)
takeaway(s, Inches(0.6), Inches(5.2), Inches(7.3), Inches(1.65),   # v0.3: ý chính trên slide (Andy #1351)
         [[("Hỏi mở: ", {"bold": True}), "F1 0,69 — hỏi từng lớp chỉ 0,20 vì thêm nhiều box sai."],
          [("Dùng box: ", {"bold": True}), "mask SAM 3 từ box GPT 0,425 — từ điểm chỉ 0,137."],
          [("Lưu ý: ", {"bold": True}), "Qwen ở đây chỉ được hỏi từng lớp — chưa đo với câu hỏi mở."]])
stat(s, Inches(8.3), Inches(1.75), Inches(4.4), "0,425", "Mask từ box GPT (mIoU)", color=GPT)
stat(s, Inches(8.3), Inches(3.45), Inches(4.4), "0,483", "Mask từ box chuyên gia — mốc tham chiếu")
stat(s, Inches(8.3), Inches(5.15), Inches(4.4), "0,137", "Mask từ điểm GPT — SAM 3 tô cả sợi cáp")
source(s, "Nguồn: EXP-037 v1.3 README §0, §4 · 750 lượt GPT, ~5 USD · mẫu nhỏ (20 ảnh, 8 vết có mask) — không có KTC")
s.notes_slide.notes_text_frame.text = ("Thông điệp: dùng box cho SAM 3. Điểm trên cấu trúc sợi lặp lại không xác định được ranh giới vết. "
                                        "0,483 là mốc khi SAM 3 nhận box chuyên gia, không phải trần lý thuyết (sửa theo CA-039).")

img_slide("Ví dụ trên LineVue: box GPT trúng vết, điểm GPT tô cả sợi",
          "Cùng ảnh: Qwen 4B box (trái) · GPT box (giữa) · GPT điểm (phải) — vàng = chỗ model chỉ, tím = mask SAM 3",
          "r22_gpt_vs_qwen_vi.jpg", "Hình: EXP-037 figs/l50_gpt_vs_qwen.jpg (hàng 1, 3) · Qwen khoanh bu-lông / cả cáp, GPT box khoanh vết trên sợi")

# 5 — EXP-037 per-class
s = new()
title(s, "Hỏi GPT theo từng lớp tạo ra \"đồng ý giả\"",
      "Tìm vị trí trước, gán lớp sau — không để VLM tự đặt tên lớp")
tiles = [("61 / 121", "lượt hỏi một lớp KHÔNG có trong ảnh vẫn trả vùng", GPT),
         ("19 / 52", "vùng bị gán từ 2 lớp trở lên", GPT),
         ("0,20", "F1 hỏi từng lớp — thêm định nghĩa chuyên gia vẫn 0,20", GPT),
         ("46 / 50", "ảnh giữ cùng quyết định có / không lỗi giữa 2 lượt — ổn định", INK)]
for k, (b, l, c) in enumerate(tiles):
    x = Inches(0.6) + Inches(3.08) * k
    stat(s, x, Inches(1.9), Inches(2.85), b, l, color=c, big_size=34)
takeaway(s, Inches(0.6), Inches(3.9), Inches(12.1), Inches(2.0),
         [[("Đã đo: ", {"bold": True}), "khi được hỏi \"có deposit không?\", GPT hay tìm một vùng rồi gọi nó là deposit, kể cả khi ảnh "
           "không có lớp đó. Tên lỗi tự do giữa hai lượt chỉ trùng ~46 % (Jaccard 0,46)."],
          [("Chưa chứng minh: ", {"bold": True}), "GPT không thể phân lớp — mới chỉ thử vài prompt zero-shot; chưa thử ảnh mẫu, "
           "phân cấp lớp, hay phân loại riêng trên ô cắt."],
          [("Áp dụng: ", {"bold": True}), "nháp chỉ mang vị trí; lớp do Andy gán trên CVAT hoặc model đã train (FID-008 P19)."]])
source(s, "Nguồn: EXP-037 v1.3 README §0 Q3, §4 · phản biện GPT (Andy_Note/GPT.md dòng 282–299)")

img_slide("Một vùng — GPT gán 4–5 lớp khi được hỏi từng lớp",
          "Hydro: xanh lá = box chuyên gia · đỏ = GPT · tím = mask SAM 3 · cột: hỏi mở · hỏi 1 lớp / lượt · + định nghĩa",
          "r22_per_class_vi.jpg", "Hình: EXP-037 figs/h20_examples.jpg (hàng 2, 4) · chuyên gia: welded + spaced strand / long scratch; GPT hỏi từng lớp: 4–5 lớp cho mỗi vùng")

# 6 — EXP-038 F1 by source
s = new()
title(s, "Trên LineVue, GPT cắt cáp ×2 là nguồn mạnh nhất",
      "Gold LineVue v1: 50 ảnh, 188 vết — Andy xác minh qua 2 vòng CVAT · F1 cấp vết @ IoU 0,3")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(3.3),
    ["GPT cắt cáp ×2 (S2)", "GPT nguyên khung", "Qwen 4B nguyên khung*", "GPT chỉ bằng điểm"],
    [("F1", (0.44, 0.26, 0.07, 0.04))], "F1 cấp vết (Gold LineVue v1)", [GPT], per_point=[GPT, GPT, QWEN, GPT], maxv=0.6)
takeaway(s, Inches(0.6), Inches(5.2), Inches(7.6), Inches(1.65),   # v0.3: ý chính trên slide (Andy #1351)
         [[("Cắt cáp + phóng ×2: ", {"bold": True}), "số vết tìm được 29 → 58, precision gần như giữ nguyên."],
          [("Vẫn sót: ", {"bold": True}), "130 / 188 vết (recall 0,31)."],
          [("Nhãn khách: ", {"bold": True}), "20 / 25 ảnh 'good' có vết → không dùng nhãn cấp ảnh để đo được."]])
stat(s, Inches(8.6), Inches(1.75), Inches(4.1), "0,77", "Precision GPT S2 — ít nháp sai", color=GPT)
stat(s, Inches(8.6), Inches(3.45), Inches(4.1), "58 / 188", "vết GPT S2 tìm được (recall 0,31)", color=GPT)
stat(s, Inches(8.6), Inches(5.15), Inches(4.1), "20 / 25", "ảnh khách gắn 'good' thực ra có vết")
source(s, "Nguồn: EXP-038 v1.2 results/score_gold_v1.json · *Qwen chấm trên 20 ảnh (EXP-036), không cùng điều kiện · S2: 50 lượt, ~0,30 USD, 7,6 s / ảnh")
s.notes_slide.notes_text_frame.text = ("Cắt dải cáp + phóng ×2 nhân đôi số vết GPT tìm được (29 → 58) mà precision gần như giữ nguyên. "
                                        "Nhãn good / anomaly cấp ảnh của khách không đủ để đo: 20 / 25 ảnh 'good' có vết.")

img_slide("Cách đưa ảnh cho GPT: cả khung so với dải cáp phóng ×2",
          "Bỏ nền + kẹp, phóng dải cáp → GPT tìm gấp đôi số vết (29 → 58), precision gần như giữ nguyên",
          "r22_crop_input_vi.jpg", "Hình: EXP-038 figs/l1_vs_l2_input.jpg · dải cáp lấy từ mask cáp S0 (EXP-022)")

# 7 — what GPT can't do
s = new()
title(s, "Điều GPT chưa làm được: 69 % vết vẫn bị sót",
      "Nguồn gốc 188 vết Gold — mỗi nguồn tìm một nhóm vết khác nhau")
bar(s, Inches(0.6), Inches(1.75), Inches(6.6), Inches(4.9),
    ["Chỉ bản đồ vùng nóng", "Có GPT tham gia", "Andy vẽ thêm", "Qwen"],
    [("Số vết", (126, 60, 2, 0))], "Số vết Gold theo nguồn ứng viên", [HEAT], per_point=[HEAT, GPT, ANDY, QWEN], maxv=150)
ch = s.shapes[-1].chart
ch.value_axis.tick_labels.number_format = '0'
ch.plots[0].data_labels.number_format = '0'
takeaway(s, Inches(7.6), Inches(1.75), Inches(5.1), Inches(4.9),
         [[("Sót 130 / 188 vết ", {"bold": True, "color": GPT}), "dù đã cắt cáp và phóng to."],
          [("Vết nhỏ, mảnh, mờ: ", {"bold": True}), "4 ảnh (G002, G004, G007, G009) bị sót toàn bộ."],
          [("spaced_strand (khe sợi): ", {"bold": True}), "GPT 1–3 / 36 — gần như không thấy."],
          [("Bản đồ vùng nóng ", {"bold": True, "color": HEAT}),
           "(DINOv2 / PatchCore / AnomalyCLIP, chạy tại chỗ, 0,15 s / ảnh) góp 126 vết GPT không có."],
          [("Lưu ý: ", {"bold": True}), "Gold dựng từ ứng viên máy → nguồn góp ứng viên được lợi khi chấm."]])
source(s, "Nguồn: đếm provenance gold_linevue/v1/annotations.json (2026-10-21) · EXP-038 README §4 · EXP-031 (DINOv2 129 s / 880 ảnh)")
s.notes_slide.notes_text_frame.text = ("Đính chính CA-039: trước đây Claude nói 'gold thiên GPT' — sai; chỉ 60 / 188 có GPT. "
                                        "Phản biện GPT ghi 114 vết chỉ vùng nóng; đếm lại V0 là 126.")

img_slide("Vết GPT bỏ sót: nhỏ, mảnh, mờ",
          "Mỗi ảnh 3 dải: GOLD (Andy) · GPT nguyên khung (vàng) · GPT cắt cáp ×2 (xanh lơ) — G002, G004, G007, G009 sót toàn bộ",
          "r22_gpt_misses_vi.jpg", "Hình: EXP-038 figs/per_image_G001_G010.jpg · chữ đỏ = ảnh khách gắn 'good' nhưng Andy thấy có vết")

# 8 — section 2
s = new(dark=True)
text(s, Inches(0.8), Inches(2.7), Inches(11.5), Inches(1.0), "Phần 2 — Pipeline LineVue của Andy", size=40, bold=True,
     font=HEAD, color=LIGHT)
text(s, Inches(0.8), Inches(3.8), Inches(11.5), Inches(0.8),
     "Quy trình 13 ô theo slide James · EXP-039 (Stage 2 Hydro) · EXP-040 (chạy hết LineVue) · EXP-041 (sửa đầu vào, so model)",
     size=18, color="C9CED3")

# 9 — pipeline map
s = new()
title(s, "Quy trình đã chạy thật tới đâu", "Trạng thái theo nhóm ô của slide James")
stages = [("Cold start", "ô 0–5", "Chia dữ liệu v4 · 7 lớp + other · Gold 50 ảnh / 188 vết · VLM + SAM 3 · chấm + cổng GP5",
           "ĐÃ CHẠY, ĐO XONG", HEAT),
          ("Stage 1", "ô 6–11", "Nháp → CVAT → Andy sửa → pull · lô 20 ảnh LineVue (EXP-040)",
           "CHẠY TỚI Ô 10 · nháp Qwen chậm hơn vẽ tay", GPT),
          ("Stage 2", "ô 12–16", "Nhập model → keep → nháp model · RF-DETR 0,31 s / khung, 986 MB (Hydro)",
           "CHẠY QUA PIPELINE TRÊN HYDRO · chưa train LineVue", QWEN),
          ("Nền tảng", "sổ + cổng", "Sổ sự kiện · vai trò dữ liệu (gold_dev / gold_final / hold) · CONFIG_LOCKED · chặn rò",
           "XONG · 391 test", ANDY)]
for k, (n, cells, desc, st, c) in enumerate(stages):
    x = Inches(0.6) + Inches(3.08) * k
    card(s, x, Inches(1.8), Inches(2.85), Inches(4.3))
    dot(s, x + Inches(0.25), Inches(2.05), Inches(0.6), c, str(k + 1), size=18)
    text(s, x + Inches(1.0), Inches(2.05), Inches(1.75), Inches(0.35), n, size=20, bold=True, font=HEAD)
    text(s, x + Inches(1.0), Inches(2.42), Inches(1.75), Inches(0.3), cells, size=13, color=MUTED)
    text(s, x + Inches(0.25), Inches(3.0), Inches(2.4), Inches(1.6), desc, size=14, color=INK2)
    text(s, x + Inches(0.25), Inches(4.8), Inches(2.4), Inches(1.0), st, size=14, bold=True, color=INK)
source(s, "Nguồn: EXP-039 README §A5 + results/infer_s0.json · EXP-040 v1.4 README §5 · EXP-041 README §4b–§4d · FID-008 v1.2")
s.notes_slide.notes_text_frame.text = ("EXP-040: thông suốt ô 1–10 với model gọi thật; Andy dừng ở ô 10 (#1224) vì nháp Qwen hỏi theo lớp "
                                        "làm tốn thời gian hơn vẽ tay → Phase 1B KHÔNG ĐẠT. EXP-039: Phase 1A các bước Stage 2 chạy đúng trên sổ thật; "
                                        "đo công sửa M / D còn mở (CT-047).")

# 10 — foundation stats
s = new()
title(s, "Nền tảng kỹ thuật đã kiểm được bằng số", "Sửa đầu vào trước khi kết luận về model (EXP-041 chặng 1)")
tiles = [("0 px", "lệch toạ độ ảnh → ô cắt → SAM 3 → CVAT (7 / 7 ảnh audit)", QWEN),
         ("1,0", "IoU mask đọc lại từ CVAT so mask SAM 3 (13 mask)", QWEN),
         ("150/150", "ô Qwen nhận đúng độ phóng thiết kế (K5)", QWEN),
         ("391", "test tự động xanh (sổ, cổng, chấm, CVAT)", ANDY)]
for k, (b, l, c) in enumerate(tiles):
    x = Inches(0.6) + Inches(3.08) * k
    stat(s, x, Inches(1.9), Inches(2.85), b, l, color=c, big_size=36)
takeaway(s, Inches(0.6), Inches(3.9), Inches(12.1), Inches(1.7),
         [[("Vì sao quan trọng: ", {"bold": True}), "kết quả kém ở EXP-040 trước đây bị trộn với lỗi đầu vào "
           "(SAM 3 ép méo ảnh, độ phóng thực ×1,6 thay vì ×2, hỏi ép theo lớp). EXP-041 sửa từng chỗ và kiểm bằng số trước khi chạy GPU."],
          [("Kết quả: ", {"bold": True}), "mọi so sánh model sau đây dùng cùng ảnh, cùng gold, cùng cách chấm, có khoảng tin cậy "
           "bootstrap theo đơn vị vật lý."]])
source(s, "Nguồn: EXP-041 results/k9.json, README §4b · RPT-021 (vì sao EXP-040 kém) · pytest 2026-10-21")

img_slide("Kiểm toạ độ xuyên suốt: ảnh → SAM 3 → CVAT khít nhau",
          "Ảnh nhiều vết · 3 ô: Qwen thô · sau lọc + mask SAM 3 · mask đọc lại từ CVAT + gold Andy",
          "r22_k9_multi_vi.jpg", "Hình: EXP-041 figs/k9v2_multi_ied_f00000072_000346.png · K9 7 / 7 ảnh, lệch 0 px, IoU 1,0",
          side=[[("Đọc hình: ", {"bold": True}), "box cam (Qwen) → mask xanh (SAM 3) → mask tím (CVAT) trùng khít."],
                [("Trúng: ", {"bold": True}), "3 / 3 nháp nằm đúng vết gold (crushed, long_scratch)."],
                [("Sót: ", {"bold": True}), "6 / 10 vết crushed nhỏ — Qwen chỉ trả 1 box / ô."]])

# 11 — Qwen ladder
s = new()
title(s, "Qwen 4B tại chỗ: tốt nhất F1 0,19 sau 13 cấu hình",
      "50 ảnh gold_dev, 188 vết · F1 cấp vết @ IoU 0,3 · GPT S2 làm mốc")
cats = ["A0 nguyên khung", "A1 cắt cũ", "A3 mask cáp + 3 ô", "A9 che vùng", "A10 hỏi 4 nhóm", "A8 lật ảnh", "A11 bỏ phiếu",
        "GPT S2 (mốc)"]
bar(s, Inches(0.6), Inches(1.75), Inches(8.3), Inches(4.9), cats,
    [("F1", (0.019, 0.086, 0.132, 0.145, 0.146, 0.156, 0.194, 0.441))], "F1 cấp vết theo cấu hình", [QWEN],
    per_point=[QWEN] * 7 + [GPT], maxv=0.5)
takeaway(s, Inches(9.2), Inches(1.75), Inches(3.5), Inches(4.9),
         [[("Nút thắt: ", {"bold": True}), "Qwen trả ≤ 1 box mỗi lượt khi hỏi mở (146 / 150 ô) và 51 % box phủ cả ô."],
          [("Thêm lượt hỏi ", {"bold": True}), "tăng recall nhưng giảm precision."],
          [("Cổng GP5 ", {"bold": True}), "(P ≥ 0,5 và R ≥ 0,3): không cấu hình nào đạt."],
          [("Quyết định: ", {"bold": True}), "dừng tối ưu Qwen 4B (QĐ 94)."]], color=INK)
source(s, "Nguồn: EXP-041 results/ladder.json, README §4c · A11 bỏ phiếu: ΔF1 +0,06 so A3, KTC chưa hiệu chỉnh 13 cấu hình (thăm dò)")

img_slide("Nút thắt của Qwen: khoanh cả ô thay vì khoanh vết",
          "Ảnh vết lớn · đỏ nét đứt = box phủ ≥ 90 % ô → bị lọc · xanh lá = gold Andy",
          "r22_qwen_whole_tile_vi.jpg", "Hình: EXP-041 figs/k9v2_large_ied_f00030299_000111.png · 3 / 3 ô bị khoanh cả ô → 0 nháp",
          side=[[("Đọc hình: ", {"bold": True}), "cả 3 ô Qwen đều trả một box gần bằng ô (đỏ) → bộ lọc bỏ hết → ảnh không còn nháp."],
                [("Trên 50 ảnh: ", {"bold": True}), "51 % box của Qwen là box cả ô; GPT cùng đường chỉ 7 %."]])

# 12 — CT-050 G3
s = new()
title(s, "Cùng đường xử lý: GPT tìm gấp ~4 lần số vết của Qwen",
      "CT-050: GPT chạy đúng 150 ô + câu hỏi của Qwen A3 · ~0,77 USD")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(4.9), ["Qwen A3", "GPT G3 (cùng đường A3)", "GPT S2 (đường riêng)"],
    [("Precision", (0.243, 0.190, 0.773)), ("Recall", (0.090, 0.330, 0.309))], "Precision và recall @ IoU 0,3",
    [P_COL, R_COL], maxv=1.0)
takeaway(s, Inches(8.6), Inches(1.75), Inches(4.1), Inches(4.9),
         [[("Đã đo: ", {"bold": True}), "thay Qwen bằng GPT trên cùng ô, cùng câu hỏi → 62 vs 17 vết (ΔR +0,24, KTC [+0,14; +0,34])."],
          [("Đã đo: ", {"bold": True}), "đổi sang đường S2 → precision 0,19 → 0,77 (khác cả cắt ảnh, câu hỏi, số lượt — chưa tách nguyên nhân)."],
          [("Kết luận: ", {"bold": True}), "đường ô + câu hỏi mở hợp Qwen, không hợp GPT; giữ S2 cho GPT."]])
source(s, "Nguồn: EXP-041 results/ladder.json (G3), README §4c · 150 / 150 ô, 166 k token vào + 44 k ra (giá V2)")

# 13 — S2 + heat
s = new()
title(s, "Ứng viên tốt nhất: GPT S2 + bản đồ vùng nóng",
      "Giữ toàn bộ box GPT, thêm 1–5 vùng nóng / ảnh không trùng · chỉ tính lại, không gọi model")
bar(s, Inches(0.6), Inches(1.75), Inches(7.6), Inches(4.9), ["GPT S2", "S2 + 1 vùng", "S2 + 3 vùng", "S2 + 5 vùng"],
    [("Precision", (0.773, 0.672, 0.529, 0.438)), ("Recall", (0.309, 0.447, 0.633, 0.755))],
    "Precision và recall khi thêm vùng nóng", [P_COL, R_COL], maxv=1.0)
stat(s, Inches(8.6), Inches(1.75), Inches(4.1), "0,44 → 0,58", "F1: S2 → S2 + 3 vùng (ΔF1 +0,14, KTC [+0,03; +0,26])",
     color=HEAT, big_size=34)
takeaway(s, Inches(8.6), Inches(3.45), Inches(4.1), Inches(3.2),
         [[("Cảnh báo (P0): ", {"bold": True, "color": "D03B3B"}), "126 / 188 vết Gold sinh từ chính các vùng nóng → recall bị thổi phồng."],
          [("Chưa chứng minh ", {"bold": True}), "trên ảnh độc lập. Cần tập ảnh mới, Andy vẽ mù rồi chấm một lần."],
          [("Công duyệt: ", {"bold": True}), "+1 vết đúng cần xem ~3 đề xuất thêm (top 3 so top 1)."]])
source(s, "Nguồn: EXP-041 results/screen.json, README §4d · S2 + G3 (mọi cách gộp) đều kém S2 — đóng nhánh này")

# 14 — where GPT is used
s = new()
title(s, "GPT đang được dùng ở đâu trong dự án", "Và chỗ cố ý KHÔNG dùng")
rows = [("1", GPT, "Nguồn ứng viên khi dựng Gold", "60 / 188 vết Gold có ứng viên GPT; Andy quyết giữ / sửa / xoá (EXP-038)."),
        ("2", GPT, "Mốc so sánh model", "GPT S2 F1 0,44 là thước đo mọi cấu hình; CT-050 chạy GPT cùng đường Qwen (~0,77 USD)."),
        ("3", HEAT, "Ứng viên nháp Stage 1", "GPT S2 + vùng nóng — chờ kiểm độc lập trước khi đưa vào lô thật."),
        ("4", ANDY, "Phản biện thiết kế", "GPT / Grok / Pilot rà kế hoạch và kết quả (CONS-036 / 037); đã sửa câu chữ quá mức (CA-039).")]
for k, (n, c, h1, h2) in enumerate(rows):
    y = Inches(1.7) + Inches(1.08) * k
    dot(s, Inches(0.7), y + Inches(0.12), Inches(0.6), c, n, size=18)
    text(s, Inches(1.6), y + Inches(0.05), Inches(4.0), Inches(0.8), h1, size=18, bold=True, font=HEAD)
    text(s, Inches(5.6), y + Inches(0.08), Inches(7.1), Inches(0.8), h2, size=15, color=INK2)
card(s, Inches(0.6), Inches(6.0), Inches(12.1), Inches(0.85), fill="FDEEEA")
text(s, Inches(0.85), Inches(6.17), Inches(11.6), Inches(0.6),
     [("Không dùng: ", {"bold": True}), "GPT tự gán lớp · train model từ nhãn GPT chưa duyệt · dữ liệu khác ngoài LineVue (QĐ 36). "
      "Tổng chi GPT tới nay ≈ 6 USD."], size=15)
source(s, "Nguồn: EXP-037 (~5 USD) · EXP-038 S2 (~0,30 USD) · CT-050 (~0,77 USD) · giá V2")

# 15 — next
s = new(dark=True)
title(s, "Bước tiếp và quyết định cần thống nhất", dark=True)
nxt = [("1", "Kiểm mù độc lập", "50 ảnh hold mới, Andy vẽ không xem đề xuất → chấm một lần S2 · S2 + 1 vùng · S2 + 3 vùng (cần sửa FID-008)."),
       ("2", "Stage 2 trên LineVue", "Lô D / M tạo nhãn người duyệt → RF-DETR Small một lớp \"defect\" → đo recall vết nhỏ, spaced_strand."),
       ("3", "Mục tiêu \"vượt GPT\"", "Trên tập độc lập: precision ≥ 0,70 · recall ≥ 0,50 · F1 ≥ 0,58 — và Andy sửa nhanh hơn GPT-only."),
       ("4", "Hỏi James", "spaced_strand và vết ố / đổi màu có tính là lỗi không, định nghĩa cụ thể (PA-046).")]
for k, (n, h1, h2) in enumerate(nxt):
    y = Inches(1.55) + Inches(1.3) * k
    dot(s, Inches(0.8), y + Inches(0.1), Inches(0.6), [HEAT, QWEN, GPT, ANDY][k], n, size=18)
    text(s, Inches(1.7), y, Inches(3.6), Inches(0.9), h1, size=20, bold=True, font=HEAD, color=LIGHT)
    text(s, Inches(5.3), y + Inches(0.05), Inches(7.4), Inches(1.1), h2, size=15, color="C9CED3")
s.notes_slide.notes_text_frame.text = ("Mục tiêu 'vượt GPT' là đề xuất (phản biện GPT, Andy_Note/GPT.md dòng 522–530), chưa phải cổng đã duyệt; "
                                        "không thay cổng GP5. Kế hoạch chi tiết: PROJECT_STATUS CT-053.")

import sys  # noqa: E402

sys.path.insert(0, str(HERE))
from script_text import VI  # noqa: E402

apply_script(VI, "Nguồn / ghi chú")
prs.save(OUT)
print("->", OUT)
