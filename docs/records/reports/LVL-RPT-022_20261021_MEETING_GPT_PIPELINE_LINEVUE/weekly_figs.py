"""LVL-RPT-022 v0.4 — hình cho bộ họp tuần (AIMS_MANUAL §15, Andy #1357): bản EN sạch chữ tiếng Việt (S3), hình "GPT bỏ sót"
gọn 6 ảnh (4 sót hết + 2 trúng) có chú thích theo ngôn ngữ. Chỉ dùng hình / kết quả đã có của EXP-037 / 038 (không số mới).
-> figs/w_*.jpg. Chạy (cần dữ liệu LineVue + gold ngoài git trên máy làm việc):
  python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/weekly_figs.py"""
import sys
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E38D = ROOT / "experiments" / "LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50"
FIG = HERE / "figs"
ARIAL, ARIALB = "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"


def save(im, name, max_w=2000):
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.convert("RGB").save(FIG / name, quality=88)
    print("->", FIG / name, im.size)


def caption_band(img, texts, size=19, pad=12, widths=None):
    """Dải ghi chú dưới đáy hình, mỗi cột một ô (dòng đầu đậm) — như prep_figs.py."""
    font, bold = ImageFont.truetype(ARIAL, size), ImageFont.truetype(ARIALB, size)
    widths = widths or [1 / len(texts)] * len(texts)
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + int(img.width * w))
    wrapped = []
    for t, w in zip(texts, widths):
        lines = []
        for k, para in enumerate(t.split("\n")):
            for ln in textwrap.wrap(para, width=max(10, int((img.width * w - 2 * pad) / (size * 0.55)))) or [""]:
                lines.append((ln, k == 0))
        wrapped.append(lines)
    lh = int(size * 1.3)
    bh = pad * 2 + lh * max(len(w) for w in wrapped)
    out = Image.new("RGB", (img.width, img.height + bh), "white")
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, img.height, img.width, img.height + bh], fill=(241, 243, 245))
    for c, lines in enumerate(wrapped):
        for j, (ln, head) in enumerate(lines):
            d.text((xs[c] + pad, img.height + pad + j * lh), ln, fill=(11, 11, 11), font=bold if head else font)
        if c:
            d.line([xs[c], img.height, xs[c], img.height + bh], fill=(200, 200, 200), width=2)
    return out


def white_bands(img, thr=235, frac=0.93, min_h=12):
    """Các dải hàng gần như trắng (chú thích chữ nằm trên nền trắng)."""
    a = np.asarray(img.convert("RGB"))
    white = (a.min(axis=2) > thr).mean(axis=1) >= frac
    bands, y = [], 0
    while y < len(white):
        if white[y]:
            y0 = y
            while y < len(white) and white[y]:
                y += 1
            if y - y0 >= min_h:
                bands.append((y0, y))
        y += 1
    return bands


# 1 · Hydro hỏi mở / hỏi từng lớp: thay dòng chú thích tiếng Việt in sẵn ("chuyên gia") bằng tiếng Anh (nội dung y nguyên hình gốc
#     EXP-037 figs/h20_examples.jpg hàng 2 + 4) rồi thêm dải câu hỏi từng cột
PER_CLASS_EN = [["A-box | expert: welded strand, spaced strand | GPT: Strand damage",
                 "J-box | expert: welded strand, spaced strand | GPT: broken strand, crushed, deposit, welded strand",
                 "Jd-box | expert: welded strand, spaced strand | GPT: broken strand, crushed, deposit, welded strand"],
                ["A-box | expert: long scratch | GPT: Strand abrasion",
                 "J-box | expert: long scratch | GPT: bent strand, crushed, long scratch, spaced strand, welded strand",
                 "Jd-box | expert: long scratch | GPT: bent strand, broken strand, crushed, long scratch, spaced strand, …"]]
COLQ_EN = ["OPEN QUESTION (1 call / image):\n\"Find every defect on the cable that may need repair. Give one box and a short name each.\"",
           "CLOSED, ONE CLASS AT A TIME (7 calls / image):\n\"Find every instance of 'deposit' on the cable. If there is none, output [].\" "
           "→ repeated for broken strand, crushed, welded strand…",
           "CLOSED + DEFINITION (7 calls / image):\nSame as the middle, plus: \"Definition of 'deposit': foreign material on the surface…\""]
im = Image.open(FIG / "r22_per_class.jpg").convert("RGB")
caps = [b for b in white_bands(im, frac=0.5) if b[0] > 50][:2]   # dòng chữ dày → ngưỡng trắng 50 % để lấy trọn dải
if len(caps) != 2:
    raise SystemExit(f"per_class: tìm được {len(caps)} dải chú thích, cần 2 — kiểm lại hình")
d = ImageDraw.Draw(im)
fs = max(14, im.width // 90)
f = ImageFont.truetype(ARIAL, fs)
for (y0, y1), row in zip(caps, PER_CLASS_EN):
    d.rectangle([0, y0, im.width, y1], fill="white")
    for c, t in enumerate(row):
        for j, ln in enumerate(textwrap.wrap(t, width=int(im.width / 3 / (fs * 0.55)))[:2]):
            d.text((c * im.width // 3 + 4, y0 + 3 + j * int(fs * 1.25)), ln, fill="black", font=f)
save(caption_band(im, COLQ_EN, size=max(19, im.width // 75)), "w_per_class_en.jpg")
save(Image.open(FIG / "r22_per_class_vi.jpg"), "w_per_class_vi.jpg")

# 2 · cả khung vs dải cáp ×2: bỏ dòng tiêu đề tiếng Việt in sẵn ở đỉnh hình EXP-038 figs/l1_vs_l2_input.jpg (bản EN)
im = Image.open(E38D / "figs" / "l1_vs_l2_input.jpg").convert("RGB")
top = white_bands(im, frac=0.6)
y_photo = top[0][1] if top and top[0][0] < 5 else 0
a = np.asarray(im)
while y_photo < im.height and (a[y_photo].min(axis=1) > 235).mean() > 0.6:
    y_photo += 1
im = im.crop((0, y_photo, im.width, im.height))
save(caption_band(im, ["PASS 1 · full 1920 × 1080 frame sent to GPT:\nthe cable is only the red-boxed part; the rest is ground, "
                       "brackets, clamps → GPT finds 29 defects",
                       "PASS 2 · cable strip only, zoomed ×2:\nGPT finds 58, same precision"],
                  size=max(19, im.width // 75), widths=[0.8, 0.2]), "w_crop_input_en.jpg")
save(Image.open(FIG / "r22_crop_input_vi.jpg"), "w_crop_input_vi.jpg")

# 3 · Qwen / GPT box / GPT điểm trên LineVue: hình EN đã sạch (chữ trong ảnh là tiếng Anh) → dùng lại
for lang in ("en", "vi"):
    save(Image.open(FIG / f"r22_gpt_vs_qwen_{lang}.jpg"), f"w_gpt_vs_qwen_{lang}.jpg")

# 4 · GPT bỏ sót: 6 ảnh Gold — 4 ảnh GPT sót hết (G002 / G004 / G007 / G009) + 2 ảnh GPT trúng (G005 / G012) để so
sys.path.insert(0, str(E38D))
import fig038_per_image as F  # noqa: E402

F.SW, F.SH = 210, 630
CODES = ["G002", "G004", "G007", "G009", "G005", "G012"]
TXT = {"en": {"strips": ("GOLD", "PASS 1", "PASS 2"), "cust": "customer: {c}", "gold": "Gold: {n} defects ({cls})",
              "p": "Pass {k}: hit {h} · extra {e} · missed {m}"},
       "vi": {"strips": ("GOLD", "LẦN 1", "LẦN 2"), "cust": "khách: {c}", "gold": "Gold: {n} vết ({cls})",
              "p": "Lần {k}: trúng {h} · thừa {e} · sót {m}"}}
BAND = {"en": ["HOW TO READ · each tile = one LineVue image, 3 strips: GOLD (answer key, colour = class) · PASS 1 = GPT full frame "
               "(yellow box) · PASS 2 = GPT cable strip ×2 (cyan box)\nG002 / G004 / G007 / G009: GPT misses every defect in both passes — small, "
               "thin, faint marks. G005 / G012: GPT hits most defects. Red name = customer tagged the image 'good', but it has defects."],
        "vi": ["CÁCH ĐỌC · mỗi ô = 1 ảnh LineVue, 3 dải: GOLD (đáp án, màu theo lớp) · LẦN 1 = GPT cả khung (khung vàng) · "
               "LẦN 2 = GPT dải cáp ×2 (khung xanh lơ)\nG002 / G004 / G007 / G009: GPT sót toàn bộ vết ở cả 2 lần — vết nhỏ, mảnh, mờ. "
               "G005 / G012: GPT trúng phần lớn. Tên đỏ = khách gắn 'good' nhưng ảnh có vết."]}


def misses_fig(lang):
    import json
    its = {i["image_id"]: i for i in F.E.items()}
    gv = ROOT / "projects/linevue/gold_linevue/v1"
    rows = {r["code"]: r for r in json.loads((gv / "images.json").read_text(encoding="utf-8"))}
    gb = {}
    for a_ in json.loads((gv / "annotations.json").read_text(encoding="utf-8"))["annotations"]:
        gb.setdefault(a_["image_id"], []).append(a_)
    g37, s2 = F.A.gpt_rows(), F.E._jl(F.E.RUNS / "gpt_crop.jsonl")
    T = TXT[lang]
    bw, cap = 3 * F.SW + 24, 130
    canvas = Image.new("RGB", (3 * bw, 2 * (F.SH + cap)), "white")   # 2 hàng × 3 ảnh: chữ đọc được trên slide
    dc = ImageDraw.Draw(canvas)
    f1, f2, f3 = ImageFont.truetype(ARIALB, 24), ImageFont.truetype(ARIAL, 20), ImageFont.truetype(ARIALB, 20)
    for n, code in enumerate(CODES):
        r = rows[code]
        iid = r["image_id"]
        img = Image.open(its[iid]["path"]).convert("RGB")
        W, H = img.size
        gs = gb.get(iid, [])
        gboxes = [g["bbox"] for g in gs]
        gm = [(F.decode_rle(g["mask"]).astype(bool), F.COL.get(g["class_id"], (255, 255, 255))) for g in gs]
        l1 = [x["box"] for x in (F.A.parse(g37[f"L50|{iid}|A-box|"]["raw"], W, H) or []) if x.get("box")]
        l2 = s2[iid]["boxes_xywh"]
        h1, h2 = F.match(l1, gboxes), F.match(l2, gboxes)
        crop, x0, y0 = its[iid]["crop"], (n % 3) * bw + 8, (n // 3) * (F.SH + cap)
        canvas.paste(F.strip(img, crop, masks=gm), (x0, y0))
        canvas.paste(F.strip(img, crop, boxes=l1, color=F.GPT1), (x0 + F.SW, y0))
        canvas.paste(F.strip(img, crop, boxes=l2, color=F.GPT2), (x0 + 2 * F.SW, y0))
        for j, t in enumerate(T["strips"]):
            dc.text((x0 + j * F.SW + 6, y0 + 6), t, fill="white", font=f3, stroke_width=3, stroke_fill="black")
        cls = ", ".join(sorted({g["class_id"] for g in gs})) or "-"
        red = r["client_label"] == "good" and r["andy_label"] != "Good"
        yc = y0 + F.SH
        dc.text((x0, yc + 6), f"{code} · " + T["cust"].format(c=r["client_label"]), fill="red" if red else "black", font=f1)
        dc.text((x0, yc + 38), T["gold"].format(n=len(gs), cls=cls)[:52], fill="black", font=f2)
        for k, (h, lp) in enumerate(((h1, l1), (h2, l2)), 1):
            dc.text((x0, yc + 40 + 26 * k), T["p"].format(k=k, h=h, e=len(lp) - h, m=len(gs) - h), fill="black", font=f2)
    save(caption_band(canvas, BAND[lang], size=30), f"w_misses_{lang}.jpg")


for lang in ("en", "vi"):
    misses_fig(lang)

# 5 · Thử lại trên Colab (notebook Phần B, Andy chạy 22/10, ảnh gold G012, so 6 cách hỏi + SAM 3 — Andy #1388): ảnh chụp kết quả
#     notebook figs/colab_g012_question_mark_sam3_v016.png (chữ trong hình đã là tiếng Anh) → cắt nền trắng đáy + dải ghi chú từng vùng
G012_BAND = {"en": ["BOX · OPEN QUESTION (2nd panel):\n3 small boxes on the marks; SAM 3 masks stay inside. The same "
                    "image in the scored experiment: 3 boxes, 3 hits (answer key: 5 defects).",
                    "BOX · CLOSED / CLOSED + DEFINITION (3rd, 4th):\n7 and 9 boxes, some as long as the cable; the same spot "
                    "gets 2–3 class names (welded strand + deposit + crushed) — false agreement.",
                    "POINT · open / closed / closed + definition (last 3):\n3, 9 and 13 points; from one dot SAM 3 paints the "
                    "whole cable purple — a point cannot say where a defect starts or ends."],
             "vi": ["BOX · HỎI MỞ (ô 2):\n3 box nhỏ đúng vết; mask SAM 3 nằm gọn trong box. Cùng ảnh trong thí nghiệm "
                    "đã chấm: 3 box, trúng 3 (đáp án: 5 vết).",
                    "BOX · HỎI ĐÓNG / ĐÓNG + ĐỊNH NGHĨA (ô 3, 4):\n7 và 9 box, có box dài hết cáp; cùng một chỗ bị gán "
                    "2–3 tên lớp (welded strand + deposit + crushed) — đồng ý giả.",
                    "ĐIỂM · mở / đóng / đóng + định nghĩa (3 ô cuối):\n3, 9 và 13 điểm; từ một điểm SAM 3 tô tím cả sợi cáp — "
                    "điểm không cho biết vết bắt đầu, kết thúc ở đâu."]}
# ảnh chụp 2 hàng (4 + 3 ô, mỗi ô 482 px) quá cao cho slide → xếp lại 1 hàng 7 ô, cắt mỗi ô quanh sợi cáp (giữ tên lớp bên phải),
# tiêu đề ô vẽ lại (số box / điểm chép từ tiêu đề in sẵn trong ảnh chụp)
G012_SRC = Image.open(FIG / "colab_g012_question_mark_sam3_v016.png").convert("RGB")
G012_X, G012_Y, G012_PW, G012_PH = (18, 518, 1017, 1517), (122, 899), 482, 677   # dò bằng dải không trắng (đã kiểm 22/10)
G012_CUT = (130, 482)                                                               # phần ô giữ lại: sợi cáp + tên lớp
G012_PANELS = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)]              # (hàng, cột) theo thứ tự đọc
G012_HEAD = {"en": [("original", ""), ("open · box", "3 boxes"), ("closed · box", "7 boxes · 2/5 places 2+ classes"),
                    ("closed + definition · box", "9 boxes · 2/6 places 2+ classes"), ("open · point", "3 points"),
                    ("closed · point", "9 points · 2/7 places 2+ classes"),
                    ("closed + definition · point", "13 points · 3/7 places 2+ classes")],
             "vi": [("ảnh gốc", ""), ("hỏi mở · box", "3 box"), ("hỏi đóng · box", "7 box · 2/5 chỗ ≥ 2 lớp"),
                    ("đóng + định nghĩa · box", "9 box · 2/6 chỗ ≥ 2 lớp"), ("hỏi mở · điểm", "3 điểm"),
                    ("hỏi đóng · điểm", "9 điểm · 2/7 chỗ ≥ 2 lớp"), ("đóng + định nghĩa · điểm", "13 điểm · 3/7 chỗ ≥ 2 lớp")]}


def g012_fig(lang):
    w, gap, head, fs = G012_CUT[1] - G012_CUT[0], 10, 64, 19
    canvas = Image.new("RGB", (len(G012_PANELS) * (w + gap) - gap, G012_PH + head), "white")
    d = ImageDraw.Draw(canvas)
    fb, fr = ImageFont.truetype(ARIALB, fs), ImageFont.truetype(ARIAL, fs - 2)
    for n, ((r, c), txt) in enumerate(zip(G012_PANELS, G012_HEAD[lang])):
        x, y = G012_X[c] + G012_CUT[0], G012_Y[r]
        canvas.paste(G012_SRC.crop((x, y, x + w, y + G012_PH)), (n * (w + gap), head))
        for j, ln in enumerate(txt):
            f = fb if j == 0 else fr
            tw = d.textlength(ln, font=f)
            d.text((n * (w + gap) + (w - tw) / 2, 6 + j * (fs + 8)), ln, fill="black", font=f)
    return caption_band(canvas, G012_BAND[lang], size=22, widths=[2 / 7, 2 / 7, 3 / 7])


for lang in ("en", "vi"):
    save(g012_fig(lang), f"w_colab_g012_{lang}.jpg", max_w=2600)
