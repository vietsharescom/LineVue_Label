"""Phong to dai cap (do phan giai goc) cho mot cap anh LineVue de nguoi so vet loi — FID-011 §6 (good nghi co loi).
Chay: python scripts/linevue_pair_zoom.py <good_rel> <anomaly_rel> <x0> <x1> <ten_ra>
@req D-08 D-09"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "LineVue data"
OUT = ROOT / "docs" / "records" / "reports" / "LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT" / "figs"

good, anom, x0, x1, name = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
ims = [Image.open(SRC / p).convert("RGB") for p in (good, anom)]
h = ims[0].height
sheet = Image.new("RGB", (2 * (x1 - x0) + 20, h + 24), "white")
d = ImageDraw.Draw(sheet)
for j, (im, lab) in enumerate(zip(ims, (f"GOOD {Path(good).stem[-24:]}", f"ANOMALY {Path(anom).stem[-24:]}"))):
    sheet.paste(im.crop((x0, 0, x1, h)), (j * (x1 - x0 + 20), 24))
    d.text((j * (x1 - x0 + 20) + 4, 4), lab, fill="red" if j == 0 else "black")
p = OUT / f"{name}.jpg"
sheet.save(p, quality=90)
print(p.relative_to(ROOT))
