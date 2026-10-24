"""Đo chuẩn vết của chuyên gia Hydro (CableInspect-AD) quy về đơn vị "bề rộng 1 sợi" — nguồn số cho LVL-DEC-001.

  python scripts/hydro_vet_chuan.py [--n 40] [--out projects/linevue/chuan_vet]

Đọc `data/raw/cableinspect_ad/` (ngoài git). Ghi `<out>/hydro_vet_chuan.json` + hình `<out>/fig_*.jpg` (ngoài git).
Cách đo (V0, xem DEC-001 §3):
- Bề rộng cáp: ảnh nền xanh → điểm không xanh (G > R + 15 và G > B + 15 là nền); đoạn liên tục dài nhất trên cột,
  mỗi 40 px, bỏ dải xanh đậm đáy ảnh (y >= 900).
- Bề rộng sợi: profile cường độ dọc trong dải cáp (bỏ 15 px mép), trừ trung bình trượt 31 px, đỉnh tự tương quan
  đầu tiên > 0,15 trong khoảng 6–79 px = chu kỳ rãnh giữa các sợi (≈ bề rộng sợi khi góc bện nhỏ).
- Box chuyên gia: mỗi (lỗi vật lý, lớp, cấp) lấy trung vị qua các khung rồi chia cho bề rộng sợi của cáp đó.
"""
import argparse, collections, json, random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/cableinspect_ad"
GRADES = ["light", "superficial", "partial", "important", "complete", "deep", "extracted"]


def load(c):
    d = json.loads((RAW / f"cable_{c}.json").read_text(encoding="utf-8"))
    return d, {x["id"]: x["name"] for x in d["categories"]}


def measure_frame(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)[:900]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    cable = ~((G > R + 15) & (G > B + 15))
    widths, periods = [], []
    for x in range(100, 1820, 40):
        ys = np.where(cable[:, x])[0]
        if len(ys) < 100:
            continue
        seg = max(np.split(ys, np.where(np.diff(ys) > 3)[0] + 1), key=len)
        widths.append(len(seg))
        g = a[seg[0] + 15:seg[-1] - 15, x - 2:x + 3].mean(axis=(1, 2))
        g = (g - np.convolve(g, np.ones(31) / 31, mode="same"))[15:-15]
        if len(g) < 80:
            continue
        ac = np.correlate(g, g, "full")[len(g) - 1:]
        ac = ac / (ac[0] + 1e-9)
        for k in range(6, 80):
            if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1] and ac[k] > 0.15:
                periods.append(k)
                break
    if not widths or not periods:
        return None
    return float(np.median(widths)), float(np.median(periods))


def q(x):
    return [round(float(np.percentile(x, p)), 2) for p in (25, 50, 75)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40, help="số khung ngẫu nhiên / cáp để đo bề rộng sợi")
    ap.add_argument("--out", default="projects/linevue/chuan_vet")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    random.seed(args.seed)

    res = {"seed": args.seed, "n_frames_per_cable": args.n, "cable": {}, "grade": {}, "short_side": {}}
    strand, data = {}, {}
    for c in (1, 2, 3):
        d, cats = load(c)
        data[c] = (d, cats)
        m = [r for r in (measure_frame(RAW / im["file_name"]) for im in random.sample(d["images"], args.n)) if r]
        w = np.array([r[0] for r in m]); p = np.array([r[1] for r in m])
        strand[c] = float(np.median(p))
        res["cable"][c] = {"n": len(m), "cable_px_q": q(w), "strand_px_q": q(p),
                           "strands_across": round(float(np.median(w) / np.median(p)), 1)}

    rows, short = collections.defaultdict(list), []
    for c, (d, cats) in data.items():
        per = collections.defaultdict(list)
        for a in d["annotations"]:
            w, h = a["bbox"][2:]
            at = a["attributes"]
            per[(cats[a["category_id"]], at["gradation"], at["anomaly_id"])].append((w / strand[c], h / strand[c]))
            short.append(min(w, h) / strand[c])
        for (k, g, _), v in per.items():
            v = np.array(v)
            rows[(k, g)].append((float(np.median(v[:, 0])), float(np.median(v[:, 1]))))
    for (k, g), v in sorted(rows.items()):
        v = np.array(v)
        res["grade"][f"{k}|{g}"] = {"n_defects": len(v), "W_along_q": q(v[:, 0]), "H_across_q": q(v[:, 1])}
    s = np.array(short)
    res["short_side"] = {"n_boxes": len(s), "min": round(float(s.min()), 2),
                         "p1_p5_p10_p50": [round(float(np.percentile(s, x)), 2) for x in (1, 5, 10, 50)],
                         "lt_1_strand": int((s < 1).sum())}
    (out / "hydro_vet_chuan.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    # hình: mỗi lớp × cấp 1 ví dụ (box gần trung vị), cắt quanh box + thước 1 sợi
    for (k, g) in sorted(rows):
        best = None
        for c, (d, cats) in data.items():
            ims = {i["id"]: i for i in d["images"]}
            for a in d["annotations"]:
                if cats[a["category_id"]] != k or a["attributes"]["gradation"] != g or a["attributes"].get("rotation", 0):
                    continue
                med = res["grade"][f"{k}|{g}"]["H_across_q"][1]
                bx, by, bw, bh = a["bbox"]
                m = 2 * strand[c]
                inside = bx >= m and by >= m and bx + bw <= 1920 - m and by + bh <= 900 - m
                # ưu tiên box nằm trọn trong khung (cách mép >= 2 sợi), sau đó chiều cao gần trung vị
                score = (0 if inside else 1000) + abs(bh / strand[c] - med)
                if best is None or score < best[0]:
                    best = (score, c, ims[a["image_id"]]["file_name"], a["bbox"])
        if not best:
            continue
        _, c, fn, (x, y, w, h) = best
        im = Image.open(RAW / fn).convert("RGB")
        pad = int(2 * strand[c])
        x0, y0 = max(0, int(x) - pad), max(0, int(y) - pad)
        x1, y1 = min(1920, int(x + w) + pad), min(1080, int(y + h) + pad)
        cr = im.crop((x0, y0, x1, y1))
        dr = ImageDraw.Draw(cr)
        dr.rectangle([x - x0, y - y0, x + w - x0, y + h - y0], outline=(255, 0, 0), width=2)
        sx, sy = 5, cr.height - 8
        dr.line([sx, sy, sx + strand[c], sy], fill=(255, 255, 0), width=4)
        sc = max(1.0, 240 / cr.height)
        cr = cr.resize((int(cr.width * sc), int(cr.height * sc)))
        cr.save(out / f"fig_{k.replace(' ', '_')}_{g}.jpg", quality=88)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
