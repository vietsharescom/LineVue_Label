"""Anh ghep (contact sheet) nhom anh phu LineVue de nguoi xem — LVL-FID-011 S0-A, RPT-012 figs.
Chay: python scripts/linevue_contact_sheets.py
@req D-07 D-08"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "LineVue data"
OUT = ROOT / "docs" / "records" / "reports" / "LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT" / "figs"
GROUPS = {
    "old_defect_39": ("anomaly", "val_anomaly_old_old_defect_folder_*.jpg"),
    "old_video_200": ("good", "val_normal_old_old_video_*.jpg"),
}
TW, TH, COLS, PER_SHEET = 320, 180, 8, 40


def sheet(files, path):
    rows = (len(files) + COLS - 1) // COLS
    img = Image.new("RGB", (COLS * TW, rows * (TH + 16)), "white")
    d = ImageDraw.Draw(img)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        im.thumbnail((TW, TH))
        x, y = (i % COLS) * TW, (i // COLS) * (TH + 16)
        img.paste(im, (x, y + 16))
        d.text((x + 2, y + 2), f.stem[-28:], fill="black")
    img.save(path, quality=85)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (sub, pat) in GROUPS.items():
        files = sorted((SRC / sub).glob(pat))
        size = Image.open(files[0]).size if files else None
        print(name, len(files), size)
        for k in range(0, len(files), PER_SHEET):
            p = OUT / f"linevue_{name}_{k // PER_SHEET + 1}.jpg"
            sheet(files[k:k + PER_SHEET], p)
            print("  ->", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
