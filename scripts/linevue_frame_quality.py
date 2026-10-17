"""Khung chong lap / khung trong tren LineVue (Andy #602): so voi hien tuong da thay o Hydro goc.
(1) Chong lap: trong cung luot + nhan, khoang cach so khung giua 2 anh ke nhau + dHash Hamming giua 2 anh ke nhau.
(2) Khung trong / toi / mo: do sang TB, do tuong phan (std), do net (phuong sai Laplacian) tren anh xam 480 x 270.
Ghi projects/linevue/frame_quality.csv (ngoai git) + 2 anh ghep vao figs/ cua LVL-RPT-014.
Chay: python scripts/linevue_frame_quality.py
@req D-08"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "clean" / "LineVue_v1"
MAN = ROOT / "projects" / "linevue" / "split" / "v4" / "manifest.json"
OUT = ROOT / "projects" / "linevue" / "frame_quality.csv"
FIGS = ROOT / "docs" / "records" / "reports" / "LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI" / "figs"


def stats(p):
    g = np.asarray(Image.open(p).convert("L").resize((480, 270)), dtype=np.float32)
    lap = g[1:-1, :-2] + g[1:-1, 2:] + g[:-2, 1:-1] + g[2:, 1:-1] - 4 * g[1:-1, 1:-1]
    return float(g.mean()), float(g.std()), float(lap.var())


def sheet(rows, title, path, key):
    rows = rows[:24]
    tw, th = 320, 180
    img = Image.new("RGB", (6 * tw, ((len(rows) + 5) // 6) * (th + 28) + 30), "white")
    d = ImageDraw.Draw(img)
    d.text((6, 6), title, fill="black")
    for i, r in enumerate(rows):
        im = Image.open(SRC / r["path"]).convert("RGB")
        im.thumbnail((tw, th))
        x, y = (i % 6) * tw, 30 + (i // 6) * (th + 28)
        img.paste(im, (x, y + 28))
        d.text((x + 2, y + 2), f"{r['label']} {r['run'][-13:]} f{r['frame']}", fill="black")
        d.text((x + 2, y + 14), f"{key}={r[key]:.1f}", fill="red")
    img.save(path, quality=85)


def main():
    rows = json.loads(MAN.read_text(encoding="utf-8"))
    for r in rows:
        r["mean"], r["std"], r["sharp"] = stats(SRC / r["path"])
    seq = defaultdict(list)
    for r in rows:
        if r["frame"] is not None:
            seq[(r["run"], r["label"])].append(r)
    pairs = []
    for rs in seq.values():
        rs.sort(key=lambda r: r["frame"])
        for a, b in zip(rs, rs[1:]):
            gap = b["frame"] - a["frame"]
            ham = bin(int(a["dhash"], 16) ^ int(b["dhash"], 16)).count("1")
            pairs.append((gap, ham))
            b["gap_prev"], b["ham_prev"] = gap, ham
    with OUT.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["image_id", "label", "run", "frame", "mean", "std", "sharp", "gap_prev", "ham_prev"])
        for r in rows:
            w.writerow([r["image_id"], r["label"], r["run"], r["frame"], round(r["mean"], 1), round(r["std"], 1),
                        round(r["sharp"], 1), r.get("gap_prev", ""), r.get("ham_prev", "")])
    gaps = np.array([g for g, _ in pairs])
    hams = np.array([h for _, h in pairs])
    print("cap khung ke nhau (cung luot + nhan):", len(pairs))
    for lim in (1, 5, 12, 30):
        print(f"  khoang cach <= {lim} khung: {int((gaps <= lim).sum())} ({(gaps <= lim).mean():.1%})")
    for b in (0, 2, 4):
        print(f"  dHash ke nhau <= {b} bit: {int((hams <= b).sum())} ({(hams <= b).mean():.1%})")
    print("  khoang cach khung trung vi:", int(np.median(gaps)))
    m = np.array([r["mean"] for r in rows]); s = np.array([r["std"] for r in rows]); sh = np.array([r["sharp"] for r in rows])
    print(f"do sang TB min / p1 / median: {m.min():.1f} / {np.percentile(m, 1):.1f} / {np.median(m):.1f}")
    print(f"do tuong phan min / p1 / median: {s.min():.1f} / {np.percentile(s, 1):.1f} / {np.median(s):.1f}")
    print(f"do net min / p1 / median: {sh.min():.1f} / {np.percentile(sh, 1):.1f} / {np.median(sh):.1f}")
    print("anh rat toi (TB < 30):", int((m < 30).sum()), "· rat sang (> 225):", int((m > 225).sum()),
          "· tuong phan rat thap (std < 15):", int((s < 15).sum()))
    FIGS.mkdir(parents=True, exist_ok=True)
    sheet(sorted(rows, key=lambda r: r["sharp"]), "24 anh MO nhat (do net thap nhat) — LineVue bo sach v1",
          FIGS / "linevue_blurriest_24.jpg", "sharp")
    sheet(sorted(rows, key=lambda r: r["std"]), "24 anh tuong phan THAP nhat (nghi khung trong) — LineVue bo sach v1",
          FIGS / "linevue_lowcontrast_24.jpg", "std")
    near = [r for r in rows if r.get("ham_prev") is not None and r["ham_prev"] <= 2 and r.get("gap_prev", 99) <= 30]
    near.sort(key=lambda r: (r["run"], r["frame"]))
    print("anh gan trung khung lien truoc (dHash <= 2, cach <= 30 khung):", len(near))


if __name__ == "__main__":
    sys.exit(main())
