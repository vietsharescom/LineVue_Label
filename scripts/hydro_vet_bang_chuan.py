"""Bảng chuẩn vết LineVue 1 trang (LVL-DEC-001) cho người vẽ / chấm: 16 ô lớp × cấp Hydro
(hình ví dụ + định nghĩa Table S1 + cỡ box chuyên gia theo sợi) + luật C1–C8.

  python scripts/hydro_vet_bang_chuan.py [--dir projects/linevue/chuan_vet]

Đọc `<dir>/hydro_vet_chuan.json` + `<dir>/fig_*.jpg` (do scripts/hydro_vet_chuan.py sinh) → `<dir>/bang_chuan_vet.png`.
"""
import argparse, json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = "C:/Windows/Fonts/arial.ttf"
FONT_B = "C:/Windows/Fonts/arialbd.ttf"

# Định nghĩa cấp — Table S1, arXiv 2409.20353 (V1), dịch sát
DEF = {
    ("bent strand", "light"): "Sợi cong: biến dạng < bề rộng 1 sợi",
    ("bent strand", "important"): "Sợi cong: biến dạng > bề rộng 1 sợi",
    ("broken strand", "partial"): "Đứt một phần: sợi biến dạng, còn nối",
    ("broken strand", "complete"): "Đứt hẳn: sợi cắt rời nhưng còn tại chỗ",
    ("broken strand", "extracted"): "Đứt lòi: sợi cắt, một phần lòi ra ngoài cáp",
    ("crushed", "light"): "Dập: phần dập < bề rộng 1 sợi",
    ("crushed", "important"): "Dập: phần dập > bề rộng 1 sợi",
    ("deposit", "light"): "Bám bẩn: vết bám < bề rộng 1 sợi",
    ("deposit", "important"): "Bám bẩn: vết bám > bề rộng 1 sợi",
    ("long scratch", "light"): "Xước dài: bề rộng vết < 1/3 bề rộng sợi",
    ("long scratch", "important"): "Xước dài: bề rộng vết > 1/3 bề rộng sợi",
    ("spaced strand", "light"): "Hở sợi nhẹ: chưa thấy lớp sợi bên dưới",
    ("spaced strand", "important"): "Hở sợi nặng: thấy lớp sợi bên dưới",
    ("welded strand", "superficial"): "Hàn nông: vẫn nhận ra từng sợi",
    ("welded strand", "partial"): "Hàn một phần: các sợi dính vào nhau",
    ("welded strand", "deep"): "Hàn sâu: một sợi bị tách rời do nóng chảy",
}
ORDER = [("bent strand", "light"), ("bent strand", "important"),
         ("broken strand", "partial"), ("broken strand", "complete"), ("broken strand", "extracted"),
         ("crushed", "light"), ("crushed", "important"),
         ("deposit", "light"), ("deposit", "important"),
         ("long scratch", "light"), ("long scratch", "important"),
         ("spaced strand", "light"), ("spaced strand", "important"),
         ("welded strand", "superficial"), ("welded strand", "partial"), ("welded strand", "deep")]
RULES = [
    "C1  Đơn vị = bề rộng 1 sợi (vạch vàng trong hình). Đếm sợi bằng mắt, không đổi ra pixel.",
    "C2  Lớp = 7 lớp Hydro dưới đây. Không thuộc 7 lớp → 'other' + ghi chú.",
    "C3  MỘT VẾT = vùng liên tục của một loại hư hại → 1 box bao trọn, lề ~½ sợi. Không chia vết thành nhiều chấm.",
    "C4  Một vết nhiều lớp → mỗi lớp 1 box, cùng mã vết.",
    "C5  CHỈ VẼ khi phần hư hại ≥ ~1 sợi (Hydro: 95 % box ≥ 1,08 sợi). Nhỏ hơn = very light → không vẽ. Ngoại lệ: đứt / hàn rõ → luôn vẽ.",
    "C6  Cấp ghi kèm (bảng dưới), KHÔNG dùng để chấm.",
    "C7  KHÔNG phải lỗi: xước / đổi màu do mòn tự nhiên đều trên cáp, nền, kẹp, băng đánh dấu. Sơn cam: chưa định (hỏi James).",
    "C8  Box thẳng theo trục ảnh (CVAT rectangle).",
]


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="projects/linevue/chuan_vet")
    args = ap.parse_args()
    d = ROOT / args.dir
    res = json.loads((d / "hydro_vet_chuan.json").read_text(encoding="utf-8"))
    f_t, f_b, f_s, f_r = (ImageFont.truetype(FONT_B, 30), ImageFont.truetype(FONT_B, 19),
                          ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 18))
    COLS, CW, IH, TH = 4, 470, 250, 110
    rows = (len(ORDER) + COLS - 1) // COLS
    W = COLS * CW + 20
    head = 70 + 26 * len(RULES) + 20
    H = head + rows * (IH + TH + 14) + 50
    page = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(page)
    dr.text((10, 12), "BẢNG CHUẨN VẾT LINEVUE — theo chuyên gia Hydro CableInspect-AD (LVL-DEC-001, QĐ 104)", font=f_t, fill="black")
    y = 60
    for r in RULES:
        dr.text((14, y), r, font=f_r, fill=(20, 20, 120)); y += 26
    y = head
    for i, (k, g) in enumerate(ORDER):
        cx, cy = 10 + (i % COLS) * CW, y + (i // COLS) * (IH + TH + 14)
        dr.rectangle([cx, cy, cx + CW - 10, cy + IH + TH], outline=(160, 160, 160))
        fp = d / f"fig_{k.replace(' ', '_')}_{g}.jpg"
        if fp.exists():
            im = Image.open(fp).convert("RGB")
            sc = min((CW - 20) / im.width, (IH - 10) / im.height)
            im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))))
            page.paste(im, (cx + (CW - 10 - im.width) // 2, cy + 5 + (IH - 10 - im.height) // 2))
        st = res["grade"].get(f"{k}|{g}")
        ty = cy + IH + 4
        dr.text((cx + 6, ty), f"{k}  /  {g}", font=f_b, fill=(180, 0, 0)); ty += 24
        for ln in wrap(dr, DEF[(k, g)], f_s, CW - 24):
            dr.text((cx + 6, ty), ln, font=f_s, fill="black"); ty += 20
        if st:
            dr.text((cx + 6, ty), f"Box chuyên gia (sợi): dài {st['W_along_q'][1]:.1f} × cao {st['H_across_q'][1]:.1f}   · {st['n_defects']} lỗi",
                    font=f_s, fill=(0, 100, 0))
    dr.text((10, H - 40), "Hình: box đỏ = box chuyên gia Hydro; vạch vàng = 1 sợi. Dài = dọc cáp, cao = ngang cáp (trung vị). "
            "Nguồn: arXiv 2409.20353 Table S1 (V1) + đo nhãn / ảnh Hydro (V0, scripts/hydro_vet_chuan.py). Ảnh Hydro CC BY-NC-SA 4.0.",
            font=ImageFont.truetype(FONT, 15), fill=(90, 90, 90))
    out = d / "bang_chuan_vet.png"
    page.save(out)
    print(out, page.size)


if __name__ == "__main__":
    main()
