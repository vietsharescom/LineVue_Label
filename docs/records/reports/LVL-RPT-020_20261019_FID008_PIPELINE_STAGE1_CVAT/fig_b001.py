"""LVL-RPT-020 — hinh lo b001 (17 khung): nhap Qwen 2B point -> SAM 3 (do, mask to + box) · nhan Andy sau sua (vang) ·
nhan chuyen gia TRAIN moi lop (xanh la, ten lop). Moi o ghi thao tac Andy (DELETE / EDIT / khong nhap) + co "CA CAP" khi box nhap
rong >= 90 % be ngang khung. Chi DOC: projects/hydro_sim/data/{batches,drafts,labels/reviewed}/b001.json + nhan chuyen gia
(hydro_gold._labels, cung cach EXP-010).  python docs/records/reports/LVL-RPT-020_.../fig_b001.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
from lvl import hydro_gold  # noqa: E402
from lvl.geometry import decode_rle  # noqa: E402

D = ROOT / "projects/hydro_sim/data"
TW, TH = 480, 270
WIDE = 0.9


def main():
    batch = json.loads((D / "batches/b001.json").read_text(encoding="utf-8"))
    drafts = json.loads((D / "drafts/b001.json").read_text(encoding="utf-8"))["drafts"]
    rev = json.loads((D / "labels/reviewed/b001.json").read_text(encoding="utf-8"))
    paths = json.loads((ROOT / "runs/pipeline_hydro/b001_push.json").read_text(encoding="utf-8"))["image_paths"]
    raw, pc, *_ = hydro_gold._load(ROOT / "configs/projects/hydro_sim.project.yaml", ROOT / "projects")
    ann, _ = hydro_gold._labels(ROOT / "data/raw/cableinspect_ad", {x["name"]: x["class_id"] for x in pc["classes"]})
    kept = {l["image_id"]: l for l in rev["labels"]}
    frames = sorted(batch["images"])
    cols = 4
    rows = (len(frames) + cols - 1) // cols
    W = Image.new("RGB", (cols * (TW + 8) + 8, rows * (TH + 44) + 60), "white")
    dr = ImageDraw.Draw(W)
    dr.text((8, 6), "LVL-RPT-020 · lo b001 (17 khung TRAIN, lop hoi: welded_strand) — DO: nhap Qwen 2B point -> SAM 3 (mask + box) · "
                    "VANG: nhan Andy sau sua · XANH LA: nhan chuyen gia (moi lop)", fill="black")
    dr.text((8, 24), "Ket qua: 16 nhap tu nhien -> Andy xoa 15, sua 1, chap nhan 0 · chuyen gia: 0 / 17 khung co welded -> nhap dung 0 / 16 · "
                     "12 / 16 nhap box >= 90 % be ngang (mask ca soi cap)", fill="black")
    n_wide = 0
    for k, f in enumerate(frames):
        im = Image.open(paths[f]).convert("RGB")
        sw, sh = im.size
        sx, sy = TW / sw, TH / sh
        arr = np.array(im.resize((TW, TH)))
        ds = [d for d in drafts if d["image_id"] == f and not d["injected_error"]]
        for d in ds:
            if d.get("mask_rle"):
                m = np.array(Image.fromarray(decode_rle(d["mask_rle"]).astype(np.uint8) * 255).resize((TW, TH))) > 127
                arr[m] = (0.5 * arr[m] + 0.5 * np.array([230, 30, 30])).astype(np.uint8)
        t = Image.fromarray(arr)
        g = ImageDraw.Draw(t)
        wide = False
        for d in ds:
            x, y, w, h = d["box"]
            wide |= w >= WIDE * sw
            g.rectangle([x * sx, y * sy, (x + w) * sx, (y + h) * sy], outline=(230, 30, 30), width=2)
        for a in ann.get(f, []):
            x, y, w, h = a["bbox"]
            g.rectangle([x * sx, y * sy, (x + w) * sx, (y + h) * sy], outline=(0, 200, 0), width=2)
            g.text((x * sx + 2, max(0, y * sy - 11)), a["class_id"], fill=(0, 200, 0))
        if f in kept:
            x, y, w, h = kept[f]["bbox"]
            g.rectangle([x * sx, y * sy, (x + w) * sx, (y + h) * sy], outline=(255, 200, 0), width=3)
        n_wide += wide and bool(ds)
        act = "khong nhap (dung: khung khong welded)" if not ds else ("EDIT — Andy giu welded" if f in kept else "DELETE")
        r, c = divmod(k, cols)
        X, Y = 8 + c * (TW + 8), 44 + r * (TH + 44)
        W.paste(t, (X, Y))
        exp = ", ".join(sorted({a["class_id"] for a in ann.get(f, [])})) or "sach"
        dr.text((X, Y + TH + 3), f"{f}  | {act}{'  | CA CAP' if wide and ds else ''}", fill="black")
        dr.text((X, Y + TH + 18), f"chuyen gia: {exp}", fill=(0, 120, 0))
    out = HERE / "figs/b001_17_khung.png"
    W.save(out)
    print("ghi", out, "| khung co nhap box >= 90 %:", n_wide)


if __name__ == "__main__":
    main()
