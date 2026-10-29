"""LVL-RPT-036 §10.7 Hinh 8: mau box lop ung vien trong C:\\Users\\PC\\Downloads\\NewData (chi doc, doc anh tu zip, khong giai nen).
  python -I .../scripts/fig_newdata.py C:/Users/PC/Downloads/NewData"""
import io
import json
import random
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]


def zip_boxes(zp, cls):
    z = zipfile.ZipFile(zp)
    out = []
    for n in z.namelist():
        if n.endswith("_annotations.coco.json"):
            j = json.loads(z.read(n))
            cid = [c["id"] for c in j["categories"] if c["name"] == cls]
            im = {i["id"]: i["file_name"] for i in j["images"]}
            base = n.rsplit("/", 1)[0]
            out += [(z, f"{base}/{im[a['image_id']]}", a["bbox"]) for a in j["annotations"] if a["category_id"] in cid]
    return out


def mpcd_boxes(root):
    out = []
    for t in sorted((root / "MulticableData/detection_brokencable/labels").rglob("*.txt")):
        img = root / "MulticableData/images" / t.parent.name / (t.stem + ".jpg")
        for ln in t.read_text(errors="ignore").splitlines():
            p = ln.split()
            if len(p) == 5 and img.exists():
                out.append((None, img, [float(v) for v in p[1:]]))
    return out


def tile(z, path, b, yolo=False):
    im = Image.open(io.BytesIO(z.read(path)) if z else path).convert("RGB")
    if yolo:
        cx, cy, w, h = b
        b = [(cx - w / 2) * im.width, (cy - h / 2) * im.height, w * im.width, h * im.height]
    x, y, w, h = b
    s = max(160, max(w, h) * 1.6)
    l, t = max(0, x + w / 2 - s / 2), max(0, y + h / 2 - s / 2)
    ImageDraw.Draw(im).rectangle([x, y, x + w, y + h], outline=(237, 161, 0), width=3)
    return im.crop((int(l), int(t), int(min(im.width, l + s)), int(min(im.height, t + s)))).resize((220, 220))


def main(root):
    root = Path(root)
    rnd = random.Random(20261028)
    rows = [("cable damage · break", zip_boxes(root / "cable damage.v1i.coco.zip", "break"), False),
            ("cable damage · thunderbolt", zip_boxes(root / "cable damage.v1i.coco.zip", "thunderbolt"), False),
            ("cable-damage-algo · heat_damage", zip_boxes(root / "cable-damage-algo.v1i.coco.zip", "heat_damage"), False),
            ("cable-damage-algo · wear", zip_boxes(root / "cable-damage-algo.v1i.coco.zip", "wear"), False),
            ("MPCD (drone) · broken strand", mpcd_boxes(root), True)]
    fig, ax = plt.subplots(len(rows), 4, figsize=(10, 2.75 * len(rows)))
    for r, (lab, bx, yolo) in enumerate(rows):
        for c, (z, p, b) in enumerate(rnd.sample(bx, 4)):
            ax[r, c].imshow(tile(z, p, b, yolo))
            ax[r, c].set_xticks([]), ax[r, c].set_yticks([])
        ax[r, 0].set_ylabel(lab, fontsize=8)
    fig.suptitle("Hình 8 — Mẫu ngẫu nhiên (seed cố định) lớp ứng viên trong NewData — box vàng = nhãn gốc của bộ", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(HERE / "figs" / "fig8_newdata.png", dpi=95)


if __name__ == "__main__":
    main(sys.argv[1])
