"""LVL-RPT-036 §10.6 Hinh 7: mau box cac lop ung vien trong D:\\Auto_Label\\data\\raw (chi doc) — 4 o / lop, chon ngau nhien co dinh.
  python .../scripts/fig_dataset_ngoai.py D:/Auto_Label/data/raw"""
import json
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
PICK = [("transmission-line.v3i.coco", "Defect"),
        ("high-voltage-transmission-lines.v1i.coco", "Moderate_condition_Stains"),
        ("high-voltage-transmission-lines.v1i.coco", "Out_of_use_Cracks"),
        ("Wire Rope Defects.v1i.coco", "bird_caging"),
        ("Wire Rope Defects.v1i.coco", "broken_wire"),
        ("Wire Rope Defects.v1i.coco", "wear"),
        ("kinectrics_general_sector2/in-pipe-corrosion-and-cracks-3", "Corrosion"),
        ("kinectrics_general_sector2/Pipe-Inspection-1", "crack")]


def boxes(d, cls):
    out = []
    for js in sorted(d.rglob("_annotations.coco.json")):
        j = json.load(open(js, encoding="utf-8"))
        cid = [c["id"] for c in j["categories"] if c["name"] == cls]
        imgs = {i["id"]: i for i in j["images"]}
        out += [(js.parent / imgs[a["image_id"]]["file_name"], a["bbox"]) for a in j["annotations"] if a["category_id"] in cid]
    return out


def tile(path, b):
    im = Image.open(path).convert("RGB")
    x, y, w, h = b
    s = max(160, max(w, h) * 2)
    cx, cy = x + w / 2, y + h / 2
    l, t = max(0, cx - s / 2), max(0, cy - s / 2)
    ImageDraw.Draw(im).rectangle([x, y, x + w, y + h], outline=(237, 161, 0), width=3)
    return im.crop((int(l), int(t), int(min(im.width, l + s)), int(min(im.height, t + s)))).resize((220, 220))


def main(root):
    root = Path(root)
    rnd = random.Random(20261027)
    fig, ax = plt.subplots(len(PICK), 4, figsize=(10, 2.75 * len(PICK)))
    for r, (ds, cls) in enumerate(PICK):
        bx = boxes(root / ds, cls)
        for c, (p, b) in enumerate(rnd.sample(bx, 4)):
            ax[r, c].imshow(tile(p, b))
            ax[r, c].set_xticks([]), ax[r, c].set_yticks([])
        ax[r, 0].set_ylabel(f"{ds.split('/')[-1][:22]}\n{cls}", fontsize=8)
    fig.suptitle("Hình 7 — Mẫu ngẫu nhiên (seed cố định) các lớp ứng viên trong D:\\Auto_Label\\data\\raw — box vàng = nhãn gốc của bộ", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(HERE / "figs" / "fig7_dataset_ngoai.png", dpi=95)


if __name__ == "__main__":
    main(sys.argv[1])
