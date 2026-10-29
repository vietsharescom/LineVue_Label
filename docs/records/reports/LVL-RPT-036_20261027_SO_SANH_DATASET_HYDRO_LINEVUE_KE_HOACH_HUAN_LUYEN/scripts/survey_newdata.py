"""LVL-RPT-036 §10.7: khao sat CHI DOC C:\\Users\\PC\\Downloads\\NewData (du lieu tai ve — khong tin cay: khong giai nen,
khong chay .py / .ipynb, khong nap .cache pickle). Doc zip bang zipfile, COCO json, YOLO .txt, csv Furnas.
So ten anh voi ban trong D:\\Auto_Label\\data\\raw (neu co) de biet trung.
  python -I .../scripts/survey_newdata.py C:/Users/PC/Downloads/NewData D:/Auto_Label/data/raw"""
import collections
import csv
import io
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RF = re.compile(r"_(jpg|jpeg|png)\.rf\.[0-9a-f]+", re.I)
IMG = (".jpg", ".jpeg", ".png")


def src(fn):
    return RF.sub("", Path(fn).name)


def lic(text):
    for ln in text.splitlines():
        if re.search(r"licen[cs]e|CC BY|MIT|Public Domain", ln, re.I):
            return ln.strip()[:160]
    return None


def coco_stats(objs):
    """objs: list of (name, dict COCO)."""
    per, per_img, imgs_all, src_all, sizes = collections.Counter(), collections.defaultdict(set), 0, set(), collections.Counter()
    cats = set()
    for _, j in objs:
        cid = {c["id"]: c["name"] for c in j["categories"]}
        cats |= set(cid.values())
        im = {i["id"]: i for i in j["images"]}
        imgs_all += len(im)
        for i in im.values():
            src_all.add(src(i["file_name"]))
            sizes[f'{i["width"]}x{i["height"]}'] += 1
        for a in j["annotations"]:
            c = cid[a["category_id"]]
            per[c] += 1
            per_img[c].add(src(im[a["image_id"]]["file_name"]))
    return {"n_img_export": imgs_all, "n_img_goc": len(src_all), "categories": sorted(cats), "box": dict(per),
            "anh_goc_co_lop": {c: len(v) for c, v in per_img.items()}, "sizes": dict(sizes.most_common(3))}, src_all


def zip_ds(p):
    z = zipfile.ZipFile(p)
    names = z.namelist()
    js = [(n, json.loads(z.read(n))) for n in names if n.endswith("_annotations.coco.json")]
    readme = "\n".join(z.read(n).decode("utf-8", "ignore") for n in names if Path(n).name.startswith("README"))
    if js:
        r, s = coco_stats(js)
        r["format"] = "coco (zip)"
    else:
        yaml = [z.read(n).decode("utf-8", "ignore") for n in names if n.endswith("data.yaml")]
        cls = re.search(r"names:\s*\[(.*?)\]", yaml[0], re.S).group(1) if yaml else ""
        cnt, s = collections.Counter(), set()
        for n in names:
            if n.endswith(".txt") and "/labels/" in n:
                s.add(src(Path(n).stem + ".jpg"))
                for ln in z.read(n).decode("utf-8", "ignore").splitlines():
                    if ln.strip():
                        cnt[ln.split()[0]] += 1
        r = {"format": "yolo (zip)", "names": cls, "box_theo_id": dict(cnt), "n_img_goc": len(s),
             "n_img_export": sum(1 for n in names if n.lower().endswith(IMG))}
    r["licence_dong"] = lic(readme)
    return r, s


def auto_label_src(root, name_hint):
    """Ten anh goc cua bo cung ten trong Auto_Label (neu co) — de do trung."""
    for d in Path(root).iterdir():
        if d.is_dir() and d.name.lower().replace(" ", "-")[:12] == name_hint.lower().replace(" ", "-")[:12]:
            return d.name, {src(p.name) for p in d.rglob("*") if p.suffix.lower() in IMG}
    return None, set()


def main(root, al_root):
    root = Path(root)
    out = {}
    for p in sorted(root.glob("*.zip")):
        r, s = zip_ds(p)
        al_name, al = auto_label_src(al_root, p.stem)
        if al_name:
            r["trung_auto_label"] = {"bo": al_name, "anh_goc_chung": len(s & al), "anh_goc_moi": len(s - al)}
        out[p.name] = r
    # Furnas (PTL-AI): csv nhan + label_map
    fu = root / "furnas_dataset_v0.07"
    if fu.exists():
        cnt, imgs = collections.Counter(), set()
        with open(fu / "data" / "csv" / "all.csv", encoding="utf-8", errors="ignore") as f:
            for row in csv.reader(f):
                if len(row) >= 6:
                    cnt[row[0]] += 1
                    imgs.add(row[5])
        out["furnas_dataset_v0.07"] = {"format": "csv / xml / yolo / coco", "n_img_co_nhan": len(imgs), "box": dict(cnt),
                                       "n_img_thu_muc": sum(1 for q in (fu / "imgs").rglob("*") if q.suffix.lower() in IMG)}
    # MPCD (MulticableData): YOLO txt, khong doc .cache
    mp = root / "MulticableData"
    if mp.exists():
        for task in ("detection_brokencable", "seg_cable"):
            cnt, n_lbl, n_pos = collections.Counter(), 0, 0
            for t in (mp / task / "labels").rglob("*.txt"):
                n_lbl += 1
                rows = [ln for ln in t.read_text(errors="ignore").splitlines() if ln.strip()]
                n_pos += bool(rows)
                for ln in rows:
                    cnt[ln.split()[0]] += 1
            out[f"MulticableData/{task}"] = {"format": "yolo txt", "n_label_file": n_lbl, "anh_co_doi_tuong": n_pos,
                                             "doi_tuong_theo_id": dict(cnt)}
        out["MulticableData/images"] = {"n_img": sum(1 for q in (mp / "images").rglob("*") if q.suffix.lower() in IMG)}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "newdata_survey.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
