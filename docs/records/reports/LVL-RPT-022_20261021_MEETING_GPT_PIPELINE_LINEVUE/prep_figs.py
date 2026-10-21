"""LVL-RPT-022 — cắt / ghép hình minh hoạ cho deck (Andy #1334 "bổ sung hình ảnh tương ứng vào trong slide") từ figs đã có
của EXP-037 / 038 / 041 (không tạo số mới). -> figs/*.jpg trong thư mục báo cáo.
Chạy: python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/prep_figs.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E37 = ROOT / "experiments" / "LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH" / "figs"
E38 = ROOT / "experiments" / "LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50" / "figs"
E41 = ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO" / "figs"
OUT = HERE / "figs"
OUT.mkdir(exist_ok=True)


def stack(img, bands):
    parts = [img.crop((0, a, img.width, b)) for a, b in bands]
    out = Image.new("RGB", (img.width, sum(p.height for p in parts)), "white")
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    return out


def save(im, name, max_w=2000):
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.convert("RGB").save(OUT / name, quality=88)
    print("->", OUT / name, im.size)


# 1 · LineVue: Qwen box / GPT box / GPT điểm — hàng 1 (ảnh lỗi) + hàng 3 (ảnh lỗi nhiều vết)
save(stack(Image.open(E37 / "l50_gpt_vs_qwen.jpg"), [(50, 362), (682, 994)]), "r22_gpt_vs_qwen.jpg")
# 2 · Hydro: hỏi mở vs hỏi từng lớp — hàng 2 (GPT gán 4 lớp cho một vùng)
save(stack(Image.open(E37 / "h20_examples.jpg"), [(366, 680), (997, 1314)]), "r22_per_class.jpg")   # + hàng 4 (long scratch)

# 2b · cùng hình + dải chú thích dưới đáy: câu hỏi đã gửi GPT ở từng cột (Andy #1342) — tóm tắt câu hỏi thật trong
#      EXP-037 config.yaml prompts A_box / J_box / Jd_suffix
COLQ = {
    "vi": ["HỎI MỞ (1 lần / ảnh):\n\"Tìm mọi lỗi trên cáp có thể cần sửa. Mỗi lỗi cho 1 khung và 1 tên ngắn.\"",
           "HỎI ĐÓNG TỪNG LỚP (7 lần / ảnh):\n\"Tìm mọi vết loại 'deposit' trên cáp. Không có 'deposit' thì trả rỗng.\"\n"
           "→ lặp lại với broken strand, crushed, welded strand…",
           "HỎI ĐÓNG + ĐỊNH NGHĨA (7 lần / ảnh):\nNhư cột giữa, thêm cuối câu: \"Định nghĩa 'deposit': vật lạ bám trên bề mặt…\""],
    "en": ["OPEN QUESTION (1 call / image):\n\"Find every defect on the cable that may need repair. Give one box and a short name each.\"",
           "CLOSED, ONE CLASS AT A TIME (7 calls / image):\n\"Find every instance of 'deposit' on the cable. If there is none, output [].\"\n"
           "→ repeated for broken strand, crushed, welded strand…",
           "CLOSED + DEFINITION (7 calls / image):\nSame as the middle, plus: \"Definition of 'deposit': foreign material on the surface…\""],
}


def caption_band(img, texts, size=19, pad=12, widths=None):
    """Dải ghi chú dưới đáy hình: mỗi phần một ô (dòng đầu đậm). widths = tỉ lệ bề ngang từng ô (mặc định chia đều)."""
    import textwrap

    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
    bold = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
    widths = widths or [1 / len(texts)] * len(texts)
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + int(img.width * w))
    wrapped = []
    for t, w in zip(texts, widths):
        cw = int(img.width * w)
        lines = []
        for k, para in enumerate(t.split("\n")):
            for ln in textwrap.wrap(para, width=max(10, int((cw - 2 * pad) / (size * 0.6)))) or [""]:
                lines.append((ln, k == 0))
        wrapped.append(lines)
    lh = int(size * 1.3)
    bh = pad * 2 + lh * max(len(w) for w in wrapped)
    out = Image.new("RGB", (img.width, img.height + bh), "white")
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, img.height, img.width, img.height + bh], fill=(241, 243, 245))
    for c, lines in enumerate(wrapped):
        for j, (ln, is_head) in enumerate(lines):
            d.text((xs[c] + pad, img.height + pad + j * lh), ln, fill=(11, 11, 11), font=bold if is_head else font)
        if c:
            d.line([xs[c], img.height, xs[c], img.height + bh], fill=(200, 200, 200), width=2)
    return out


base = Image.open(OUT / "r22_per_class.jpg")
for lang in ("vi", "en"):
    save(caption_band(base, COLQ[lang]), f"r22_per_class_{lang}.jpg")

# Andy #1345 "làm tương tự cho tất cả các hình bên dưới có ghi note": dải ghi chú cho 5 hình còn lại (VI + EN)
NOTES = {
    "r22_gpt_vs_qwen.jpg": (None, {
        "vi": ["QWEN 4B · hỏi theo lớp · khung:\nkhoanh bu-lông / cả sợi cáp — không trúng vết",
               "GPT · hỏi mở · khung:\nkhoanh đúng vết nhỏ trên sợi; SAM 3 tô gọn trong khung",
               "GPT · hỏi mở · điểm:\nmột điểm trên sợi xoắn → SAM 3 tô tím cả sợi cáp"],
        "en": ["QWEN 4B · per-class question · box:\nboxes bolts / the whole cable — misses the mark",
               "GPT · open question · box:\nboxes the small mark on the strand; SAM 3 mask stays inside",
               "GPT · open question · point:\none dot on twisted strands → SAM 3 paints the whole cable"]}),
    "r22_crop_input.jpg": ([0.84, 0.16], {
        "vi": ["LẦN 1 · gửi GPT cả khung 1920 × 1080:\ncáp chỉ là phần trong khung đỏ; phần còn lại là nền, giá đỡ, kẹp → GPT tìm 29 vết",
               "LẦN 2 · chỉ dải cáp, phóng ×2:\nGPT tìm 58 vết, độ chính xác gần như giữ nguyên"],
        "en": ["PASS 1 · full 1920 × 1080 frame sent to GPT:\nthe cable is only the red-boxed part; the rest is ground, brackets, clamps → GPT finds 29 defects",
               "PASS 2 · cable strip only, ×2:\nGPT finds 58, same precision"]}),
    "r22_gpt_misses.jpg": ([1.0], {
        "vi": ["CÁCH ĐỌC · mỗi ô là 1 ảnh, 3 dải cạnh nhau: GOLD (đáp án Andy, màu theo lớp) · LẦN 1 = GPT cả khung (khung vàng) · LẦN 2 = GPT dải cáp ×2 (khung xanh lơ).\n"
               "Dòng chữ dưới ô: trúng / thừa / sót và P · R · F1. Ảnh G002, G004, G007, G009: GPT sót toàn bộ — vết nhỏ, mảnh, mờ. Chữ đỏ = khách gắn 'good' nhưng Andy thấy có vết."],
        "en": ["HOW TO READ · each tile is one image, 3 strips side by side: GOLD (Andy's answer key, colour = class) · PASS 1 = GPT full frame (yellow box) · PASS 2 = GPT cable strip ×2 (cyan box).\n"
               "Caption under each tile: hits / extra / missed and P · R · F1. Images G002, G004, G007, G009: GPT misses everything — small, thin, faint marks. Red caption = customer said 'good' but Andy found defects."]}),
    "r22_k9_multi.jpg": (None, {
        "vi": ["1 · QWEN TRẢ VỀ:\nbox xám = Qwen khoanh trên từng ô cắt (chấm trắng = ranh giới ô)",
               "2 · SAU LỌC → SAM 3:\nbox cam = nháp giữ lại · xanh dương = mask SAM 3 tô từ box đó",
               "3 · ĐỌC LẠI TỪ CVAT + ĐÁP ÁN:\ntím = mask đọc lại từ CVAT (trùng khít mask SAM 3) · xanh lá = gold Andy (10 vết)"],
        "en": ["1 · QWEN OUTPUT:\ngrey box = what Qwen boxed on each tile (white dots = tile borders)",
               "2 · FILTERED → SAM 3:\norange box = kept draft · blue = SAM 3 mask from that box",
               "3 · READ BACK FROM CVAT + KEY:\npurple = mask read back from CVAT (matches SAM 3 exactly) · green = Andy's gold (10 defects)"]}),
    "r22_qwen_whole_tile.jpg": (None, {
        "vi": ["1 · QWEN TRẢ VỀ:\n3 box đỏ nét đứt = Qwen khoanh gần cả ô → bộ lọc bỏ",
               "2 · SAU LỌC:\nkhông còn nháp nào → SAM 3 không có gì để tô",
               "3 · ĐÁP ÁN ANDY:\n2 vết thật (xanh lá) — bị sót hoàn toàn"],
        "en": ["1 · QWEN OUTPUT:\n3 red dashed boxes = Qwen boxed almost the whole tile → filtered out",
               "2 · AFTER FILTER:\nno drafts left → nothing for SAM 3 to paint",
               "3 · ANDY'S KEY:\n2 real defects (green) — completely missed"]}),
}
SIZE = {"r22_k9_multi.jpg": 46, "r22_qwen_whole_tile.jpg": 46, "r22_gpt_misses.jpg": 32}   # hình đứng / nhỏ trên slide → chữ to hơn
for name, (widths, txt) in NOTES.items():
    base = Image.open(OUT / name)
    for lang in ("vi", "en"):
        save(caption_band(base, txt[lang], size=SIZE.get(name, max(19, base.width // 75)), widths=widths),
             name.replace(".jpg", f"_{lang}.jpg"))
# 3 · cách đưa ảnh cho GPT: cả khung vs dải cáp ×2
save(Image.open(E38 / "l1_vs_l2_input.jpg"), "r22_crop_input.jpg")
# 4 · GPT bỏ sót: G001–G010 (G002 / G004 / G007 / G009 sót hết)
save(Image.open(E38 / "per_image_G001_G010.jpg"), "r22_gpt_misses.jpg")
# 5 · K9: toạ độ ảnh → SAM 3 → CVAT khít (ảnh nhiều vết)
save(Image.open(E41 / "k9v2_multi_ied_f00000072_000346.png"), "r22_k9_multi.jpg")
# 6 · Qwen khoanh cả ô → bị lọc, 0 nháp (ảnh vết lớn)
save(Image.open(E41 / "k9v2_large_ied_f00030299_000111.png"), "r22_qwen_whole_tile.jpg")
