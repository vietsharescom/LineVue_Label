"""Kiem ke tung anh LineVue (Andy #573): dinh dang that / mode / kich thuoc / doc hong / trung / nguon / luot / khung / nhan / vai tro.
Ghi projects/linevue/inventory.csv (ngoai git) + in bang tong theo nhom va danh sach van de.
Chay: python scripts/linevue_inventory.py
@req D-07 D-08"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "LineVue data"
MAN = ROOT / "projects" / "linevue" / "split" / "v3" / "manifest.json"
OUT = ROOT / "projects" / "linevue" / "inventory.csv"
STD = ("JPEG", "RGB", (1920, 1080))           # chuan cua da so anh (khung video)


def main():
    man = {r["image_id"]: r for r in json.loads(MAN.read_text(encoding="utf-8"))}
    dup = defaultdict(list)
    for r in man.values():
        dup[r["sha256"]].append(r["image_id"])
    rows = []
    for f in sorted(SRC.rglob("*")):
        if not f.is_file():
            continue
        m = man.get(f.stem, {})
        rec = {"file": f.relative_to(SRC).as_posix(), "folder": f.parent.name, "ext": f.suffix.lower(), "bytes": f.stat().st_size,
               "label": m.get("label", ""), "source": m.get("source", ""), "run": m.get("run", ""), "frame": m.get("frame"),
               "defect_type_in_name": m.get("defect_type", ""), "role_split_v3": m.get("role", m.get("split", "")),
               "group": m.get("physical_unit_id", "")}
        try:
            with Image.open(f) as im:
                rec["format"], rec["mode"], rec["width"], rec["height"] = im.format, im.mode, im.size[0], im.size[1]
                im.verify()
            rec["read_ok"] = True
        except Exception as e:                                   # anh hong / khong doc duoc
            rec.update(format="", mode="", width=0, height=0, read_ok=False, error=str(e)[:80])
        same = dup.get(m.get("sha256"), [])
        rec["exact_duplicate_of"] = ";".join(i for i in same if i != f.stem)
        issues = []
        if not rec["read_ok"]:
            issues.append("doc_hong")
        if rec.get("format") and rec["format"] != STD[0]:
            issues.append(f"dinh_dang_{rec['format']}_duoi_{rec['ext']}")
        if rec.get("mode") and rec["mode"] != STD[1]:
            issues.append(f"mode_{rec['mode']}")
        if rec.get("width") and (rec["width"], rec["height"]) != STD[2]:
            issues.append(f"co_{rec['width']}x{rec['height']}")
        if rec["frame"] is None:
            issues.append("khong_so_khung_luot")
        if rec["exact_duplicate_of"]:
            issues.append("trung_tuyet_doi")
        if not m:
            issues.append("khong_co_trong_manifest")
        rec["issues"] = "|".join(issues)
        rows.append(rec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with OUT.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

    print("TONG:", len(rows), "tep")
    grp = defaultdict(list)
    for r in rows:
        key = r["source"] if r["source"] != "new_inspection" else "new_inspection"
        grp[(key, r["label"])].append(r)
    print("\n== THEO NGUON x NHAN ==")
    for (src, lab), rs in sorted(grp.items()):
        fmt = Counter(f"{r['format']}/{r['mode']}" for r in rs)
        size = Counter(f"{r['width']}x{r['height']}" for r in rs)
        print(f"{src:18s} {lab:8s} n={len(rs):4d} runs={len({r['run'] for r in rs}):2d} "
              f"fmt={dict(fmt)} sizes={len(size)} ({size.most_common(2)}) frame={'co' if rs[0]['frame'] is not None else 'khong'}")
    print("\n== VAN DE ==")
    iss = Counter(i for r in rows for i in r["issues"].split("|") if i)
    for k, v in sorted(iss.items(), key=lambda x: (x[0].split("_")[0], -x[1])):
        print(f"{v:5d}  {k}")
    print("\nanh co van de:", sum(1 for r in rows if r["issues"]), "/", len(rows))
    print("ghi:", OUT.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
