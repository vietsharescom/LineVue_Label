"""LVL-EXP-038 — 50 anh theo thu tu Gold (G001–G050), moi anh 3 dai cap canh nhau: Gold LineVue (Andy, mau theo lop) ·
GPT lan 1 (EXP-037 A-box, anh nguyen khung, cham truoc bang nhan khach) · GPT lan 2 (EXP-038 S2, cat cap phong to x2).
Chu thich: nhan khach -> nhan Andy · so vet Gold · lan 1 / lan 2: trung / thua / sot (box IoU >= 0,3). Andy #1129.
  python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/fig038_per_image.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E37 = ROOT / "experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH"
sys.path[:0] = [str(ROOT / "src"), str(E37), str(HERE)]
import analyze037 as A  # noqa: E402
import exp038 as E  # noqa: E402
from lvl.geometry import decode_rle  # noqa: E402

COL = {"spaced_strand": (255, 212, 0), "deposit": (0, 64, 255), "broken_strand": (255, 0, 0), "long_scratch": (255, 0, 255),
       "crushed": (255, 128, 0), "welded_strand": (148, 0, 211), "bent_strand": (0, 255, 64), "other": (173, 255, 47),
       "missed_defect": (247, 131, 142)}
GPT1, GPT2 = (255, 255, 0), (0, 255, 255)
SW, SH, CAP = 150, 450, 70


def font(n):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def match(P, G):
    if not P or not G:
        return 0
    M = np.array([[A.iou(p, g) for g in G] for p in P])
    r, c = linear_sum_assignment(-M)
    return int(sum(M[i, j] >= 0.3 for i, j in zip(r, c)))


def prf(hit, npred, ngold):
    """P / R / F1 tung anh (box IoU >= 0,3); '-' khi khong xac dinh."""
    p = hit / npred if npred else None
    r = hit / ngold if ngold else None
    f = 2 * p * r / (p + r) if p and r else (0.0 if (p == 0 or r == 0) else None)
    s = lambda v: "-" if v is None else f"{v:.2f}"  # noqa: E731
    return f"P {s(p)} R {s(r)} F1 {s(f)}"


def strip(img, crop, boxes=(), masks=(), color=(255, 255, 0)):
    x1, y1, x2, y2 = crop
    pad = 40
    x1, x2 = max(0, x1 - pad), min(img.width, x2 + pad)
    a = np.asarray(img).astype(np.float32)
    for m, c in masks:
        a[m] = a[m] * 0.35 + np.array(c) * 0.65
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for b in boxes:
        x, y, w, h = b
        d.rectangle([x, y, x + w, y + h], outline=color, width=6)
    return im.crop((x1, y1, x2, y2)).resize((SW, SH))


def main():
    its = {i["image_id"]: i for i in E.items()}
    gv = ROOT / "projects/linevue/gold_linevue/v1"
    rows = json.loads((gv / "images.json").read_text(encoding="utf-8"))
    rows.sort(key=lambda r: r["code"])
    G = json.loads((gv / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    gb = {}
    for a in G:
        gb.setdefault(a["image_id"], []).append(a)
    g37 = A.gpt_rows()
    s2 = E._jl(E.RUNS / "gpt_crop.jsonl")
    table = []
    f1, f2 = font(15), font(13)
    per_fig = 10
    for k in range(0, len(rows), per_fig):
        chunk = rows[k:k + per_fig]
        bw = 3 * SW + 20
        canvas = Image.new("RGB", (5 * bw, 60 + 2 * (SH + CAP + 30)), "white")
        dc = ImageDraw.Draw(canvas)
        dc.text((10, 10), f"EXP-038 · ảnh {chunk[0]['code']}–{chunk[-1]['code']} theo thứ tự Gold LineVue · mỗi ảnh 3 dải cáp: "
                          "GOLD (Andy, màu theo lớp) | GPT LẦN 1 nguyên khung (vàng) | GPT LẦN 2 cắt cáp ×2 (xanh lơ)", fill="black", font=font(20))
        for n, r in enumerate(chunk):
            iid = r["image_id"]
            img = Image.open(its[iid]["path"]).convert("RGB")
            W, H = img.size
            gs = gb.get(iid, [])
            gboxes = [a["bbox"] for a in gs]
            gm = [(decode_rle(a["mask"]).astype(bool), COL.get(a["class_id"], (255, 255, 255))) for a in gs]
            l1 = [d["box"] for d in (A.parse(g37[f"L50|{iid}|A-box|"]["raw"], W, H) or []) if d.get("box")]
            l2 = s2[iid]["boxes_xywh"]
            h1, h2 = match(l1, gboxes), match(l2, gboxes)
            crop = its[iid]["crop"]
            x0, y0 = (n % 5) * bw + 5, 60 + (n // 5) * (SH + CAP + 30)
            canvas.paste(strip(img, crop, masks=gm), (x0, y0))
            canvas.paste(strip(img, crop, boxes=l1, color=GPT1), (x0 + SW, y0))
            canvas.paste(strip(img, crop, boxes=l2, color=GPT2), (x0 + 2 * SW, y0))
            for j, t in enumerate(("GOLD", "LẦN 1", "LẦN 2")):
                dc.text((x0 + j * SW + 4, y0 + 4), t, fill="white", font=f2, stroke_width=2, stroke_fill="black")
            cls = ", ".join(sorted({a["class_id"] for a in gs})) or "-"
            lines = [f"{r['code']}: khách {r['client_label']} → Andy {r['andy_label']}",
                     f"Gold {len(gs)} vết ({cls})"[:62],
                     f"L1: trúng {h1} thừa {len(l1) - h1} sót {len(gs) - h1} · {prf(h1, len(l1), len(gs))}",
                     f"L2: trúng {h2} thừa {len(l2) - h2} sót {len(gs) - h2} · {prf(h2, len(l2), len(gs))}"]
            for li, ln in enumerate(lines):
                dc.text((x0, y0 + SH + 4 + li * 17), ln, fill="red" if (li == 0 and r["client_label"] == "good" and r["andy_label"] != "Good") else "black", font=f1 if li == 0 else f2)
            table.append({"code": r["code"], "client": r["client_label"], "andy": r["andy_label"], "gold": len(gs),
                          "l1_box": len(l1), "l1_hit": h1, "l2_box": len(l2), "l2_hit": h2})
        out = HERE / "figs" / f"per_image_{chunk[0]['code']}_{chunk[-1]['code']}.jpg"
        canvas.save(out, quality=88)
        print("hinh:", out.name)
    (HERE / "results" / "per_image_l1_l2.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")
    t1 = sum(r["l1_hit"] for r in table)
    t2 = sum(r["l2_hit"] for r in table)
    print("tong trung L1", t1, "L2", t2, "/", sum(r["gold"] for r in table))


if __name__ == "__main__":
    main()
