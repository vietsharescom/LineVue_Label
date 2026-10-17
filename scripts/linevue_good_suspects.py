"""Anh `good` nghi co loi (FID-011 §6: good chua chac sach) — ung vien, KHONG phai ket luan. Cho nguoi xem.
Tieu chi: (1) khung `good` cach anh loi gan nhat CUNG LUOT <= GAP khung; (2) dHash `good` cach anh loi bat ky <= BITS bit.
Moi hang anh ghep: [good nghi | anh loi gan nhat] o do phan giai du nhin vet tren cap.
Chay: python scripts/linevue_good_suspects.py [manifest]   (mac dinh split v2)
@req D-08"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "LineVue data"
OUT = ROOT / "docs" / "records" / "reports" / "LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT" / "figs"
GAP, BITS, TW, TH, PER_SHEET = 30, 2, 800, 450, 8


def main():
    man = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "projects/linevue/split/v2/manifest.json")
    rows = json.loads(man.read_text(encoding="utf-8"))
    main_rows = [r for r in rows if r["source"] == "new_inspection"]
    anom = [r for r in main_rows if r["label"] == "anomaly"]
    sus = []
    for g in (r for r in main_rows if r["label"] == "good"):
        same = [a for a in anom if a["run"] == g["run"]]
        near = min(same, key=lambda a: abs(a["frame"] - g["frame"]), default=None)
        gap = abs(near["frame"] - g["frame"]) if near else None
        hd = min(((bin(int(g["dhash"], 16) ^ int(a["dhash"], 16)).count("1"), a) for a in anom), key=lambda t: t[0])
        why = []
        if gap is not None and gap <= GAP:
            why.append(f"gap{gap}")
        if hd[0] <= BITS:
            why.append(f"dhash{hd[0]}")
        if why:
            ref = near if gap is not None and gap <= GAP else hd[1]
            sus.append({"good": g["image_id"], "good_path": g["path"], "split": g.get("split"), "run": g["run"],
                        "frame": g["frame"], "ref_anomaly": ref["image_id"], "ref_path": ref["path"],
                        "ref_frame": ref["frame"], "why": "+".join(why)})
    sus.sort(key=lambda s: (s["run"], s["frame"]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "linevue_good_suspects.json").write_text(json.dumps(sus, ensure_ascii=False, indent=1), encoding="utf-8")
    print("good nghi:", len(sus), "/", sum(1 for r in main_rows if r["label"] == "good"))
    for k in range(0, len(sus), PER_SHEET):
        chunk = sus[k:k + PER_SHEET]
        sheet = Image.new("RGB", (2 * TW, len(chunk) * (TH + 20)), "white")
        d = ImageDraw.Draw(sheet)
        for i, s in enumerate(chunk):
            y = i * (TH + 20)
            for j, (p, lab) in enumerate(((s["good_path"], f"GOOD {s['run']} f{s['frame']} [{s['split']}] {s['why']}"),
                                          (s["ref_path"], f"ANOMALY f{s['ref_frame']}"))):
                im = Image.open(SRC / p).convert("RGB")
                im.thumbnail((TW, TH))
                sheet.paste(im, (j * TW, y + 20))
                d.text((j * TW + 4, y + 4), lab, fill="red" if j == 0 else "black")
        p = OUT / f"linevue_good_suspects_{k // PER_SHEET + 1}.jpg"
        sheet.save(p, quality=85)
        print("  ->", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
