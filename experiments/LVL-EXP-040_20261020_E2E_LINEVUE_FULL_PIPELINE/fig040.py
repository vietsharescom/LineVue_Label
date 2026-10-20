"""LVL-EXP-040 hinh o 3-5: (1) P / R / F1 @ IoU 0,5 theo lop + KTC F1 + % mask "ca cap" (2) luoi 6 anh Gold LineVue:
box Qwen (vang) + mask SAM 3 (do) + vet gold (xanh la). Chi DOC results/cold_score.json + runs/LVL-EXP-040/*.jsonl + Gold LineVue.
  python experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/fig040.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl.geometry import decode_rle  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs/LVL-EXP-040"
FIG = HERE / "figs"


def bars():
    d = json.loads((HERE / "results/cold_score.json").read_text(encoding="utf-8"))
    cls = [c for c, r in d["classes"].items() if r.get("asked")]
    m = [d["classes"][c]["iou_0.5"] for c in cls]
    x = np.arange(len(cls))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for k, (key, col) in enumerate((("precision", "#4c78a8"), ("recall", "#f58518"), ("f1", "#54a24b"))):
        v = [r[key] or 0 for r in m]
        ax.bar(x + (k - 1) * 0.25, v, 0.25, label=key.upper() if key != "f1" else "F1", color=col)
    ci = np.array([r["f1_ci95"] for r in m])
    f1 = np.array([r["f1"] or 0 for r in m])
    ax.errorbar(x + 0.25, f1, yerr=[f1 - ci[:, 0], ci[:, 1] - f1], fmt="none", ecolor="black", capsize=3, lw=1)
    wc = [d["classes"][c]["sam3"]["whole_cable_frac"] for c in cls]
    for i, (c, w) in enumerate(zip(cls, wc)):
        ax.text(i, 0.93, f"gold {d['classes'][c]['n_gold']}\nca cap {w:.0%}", ha="center", va="top", fontsize=8)
    ax.axhline(C["decide_rule"]["min_precision_at_05"], ls="--", c="grey", lw=1)
    ax.text(len(cls) - 0.5, C["decide_rule"]["min_precision_at_05"] + 0.01, "nguong o 5: P >= 0,5", ha="right", fontsize=8, color="grey")
    ax.set_xticks(x, cls)
    ax.set_ylim(0, 1)
    ax.set_ylabel("@ IoU 0,5 (E10)")
    ax.set_title("LVL-EXP-040 o 3-4 — Qwen3-VL-4B hoi theo lop -> SAM 3 tren Gold LineVue v1 (50 anh train_dev)\n"
                 "don vi: box; KTC 95 % F1 bootstrap theo anh; 'ca cap' = % mask SAM 3 phu >= 90 % chieu dai cap", fontsize=9)
    ax.legend(loc="center right", fontsize=8)
    fig.tight_layout()
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "e40_cold_prf.png", dpi=130)
    print("ghi", FIG / "e40_cold_prf.png")


def grid(n=6, cls="crushed"):
    gd = ROOT / C["data"]["gold_dir"]
    ann = json.loads((gd / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    man = {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}
    s = {(json.loads(x)["image_id"], json.loads(x)["class_id"]): json.loads(x)
         for x in (RUNS / "cold_sam.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    imgs = sorted({a["image_id"] for a in ann if a["class_id"] == cls})[:n]
    TW = 300
    tiles = []
    for i in imgs:
        im = Image.open(ROOT / C["data"]["root"] / man[i]["path"]).convert("RGB")
        W, H = im.size
        k = TW / W
        arr = np.array(im)
        for d in (s.get((i, cls)) or {}).get("dets", []):
            if d["mask_rle"]:
                mm = decode_rle(d["mask_rle"]).astype(bool)
                arr[mm] = (0.55 * arr[mm] + 0.45 * np.array([230, 30, 30])).astype(np.uint8)
        t = Image.fromarray(arr).resize((TW, int(H * k)))
        g = ImageDraw.Draw(t)
        for d in (s.get((i, cls)) or {}).get("dets", []):
            x, y, w, h = d["box_xywh"]
            g.rectangle([x * k, y * k, (x + w) * k, (y + h) * k], outline=(255, 210, 0), width=2)
        for a in ann:
            if a["image_id"] == i and a["class_id"] == cls:
                x, y, w, h = a["bbox"]
                g.rectangle([x * k, y * k, (x + w) * k, (y + h) * k], outline=(0, 220, 0), width=2)
        tiles.append(t)
    th = max(t.size[1] for t in tiles)
    out = Image.new("RGB", (len(tiles) * (TW + 6) + 6, th + 40), "white")
    dr = ImageDraw.Draw(out)
    dr.text((6, 4), f"LVL-EXP-040 o 3-4, lop '{cls}': VANG = box Qwen 4B · DO = mask SAM 3 · XANH LA = vet gold (Andy xac minh)", fill="black")
    for j, t in enumerate(tiles):
        out.paste(t, (6 + j * (TW + 6), 30))
    out.save(FIG / f"e40_cold_examples_{cls}.png")
    print("ghi", FIG / f"e40_cold_examples_{cls}.png")


if __name__ == "__main__":
    bars()
    grid()
