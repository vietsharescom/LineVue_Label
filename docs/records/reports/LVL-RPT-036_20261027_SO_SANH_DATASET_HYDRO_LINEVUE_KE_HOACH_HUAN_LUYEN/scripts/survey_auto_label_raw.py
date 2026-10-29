"""LVL-RPT-036 §10.6: khao sat CHI DOC cac bo goc trong D:\\Auto_Label\\data\\raw (L3) — lop, so nhan, anh goc (bo tang mau Roboflow),
co anh, co box, licence (README). Ghi results/auto_label_raw_survey.json.
  python docs/records/reports/LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/scripts/survey_auto_label_raw.py D:/Auto_Label/data/raw"""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RF = re.compile(r"_(jpg|jpeg|png)\.rf\.[0-9a-f]+", re.I)


def src_name(fn):
    """Ten anh goc truoc khi Roboflow tang mau (bo hau to .rf.<hash>)."""
    return RF.sub("", Path(fn).name)


def licence(d):
    for name in ("README.roboflow.txt", "README.dataset.txt", "README.md", "license.txt", "readme.txt"):
        p = d / name
        if p.exists():
            for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if re.search(r"licen[cs]e|CC BY|MIT|Public Domain", ln, re.I):
                    return ln.strip()[:160]
    return None


def coco(d):
    cats, per_cat, per_cat_img, src, sizes, rel = {}, collections.Counter(), collections.defaultdict(set), set(), collections.Counter(), collections.defaultdict(list)
    n_img = 0
    for js in sorted(d.rglob("_annotations.coco.json")):
        j = json.load(open(js, encoding="utf-8"))
        cid = {c["id"]: c["name"] for c in j["categories"]}
        cats.update({v: 1 for v in cid.values()})
        imgs = {i["id"]: i for i in j["images"]}
        n_img += len(imgs)
        for i in imgs.values():
            src.add(src_name(i["file_name"]))
            sizes[f'{i["width"]}x{i["height"]}'] += 1
        for a in j["annotations"]:
            c = cid[a["category_id"]]
            per_cat[c] += 1
            per_cat_img[c].add(src_name(imgs[a["image_id"]]["file_name"]))
            im = imgs[a["image_id"]]
            rel[c].append((a["bbox"][2] * a["bbox"][3]) / (im["width"] * im["height"]))
    med = {c: round(sorted(v)[len(v) // 2], 3) for c, v in rel.items()}
    return {"format": "coco", "n_img_export": n_img, "n_img_goc": len(src), "sizes": dict(sizes.most_common(3)),
            "box": dict(per_cat), "anh_goc_co_lop": {c: len(v) for c, v in per_cat_img.items()}, "box_chiem_anh_trung_vi": med}


def yolo(d):
    names = []
    y = d / "data.yaml"
    if y.exists():
        m = re.search(r"names:\s*\[(.*?)\]", y.read_text(encoding="utf-8", errors="ignore"), re.S)
        if m:
            names = [s.strip().strip("'\"") for s in m.group(1).split(",")]
    per_cat, src, n_img = collections.Counter(), set(), 0
    for t in d.rglob("labels/*.txt"):
        n_img += 1
        src.add(src_name(t.stem + ".jpg"))
        for ln in t.read_text(errors="ignore").splitlines():
            if ln.strip():
                k = int(ln.split()[0])
                per_cat[names[k] if k < len(names) else k] += 1
    return {"format": "yolo", "n_img_export": n_img, "n_img_goc": len(src), "box": dict(per_cat)}


def main(root):
    root = Path(root)
    out = {}
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_") and p.name != "CableInspect-AD"):
        subs = [d] if (any(d.rglob("_annotations.coco.json")) is False or d.name != "kinectrics_general_sector2") else \
            [s for s in d.iterdir() if s.is_dir()]
        for s in subs:
            key = s.name if s == d else f"{d.name}/{s.name}"
            if any(s.rglob("_annotations.coco.json")):
                r = coco(s)
            elif (s / "data.yaml").exists():
                r = yolo(s)
            else:
                r = {"format": "khac", "files": sum(1 for _ in s.rglob("*") if _.is_file())}
            r["licence_dong"] = licence(s) or licence(d)
            out[key] = r
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "auto_label_raw_survey.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
