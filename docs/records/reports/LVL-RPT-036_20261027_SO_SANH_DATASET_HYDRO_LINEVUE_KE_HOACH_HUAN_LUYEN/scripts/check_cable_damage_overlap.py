"""LVL-RPT-036 §10.7: kiem (a) bo cable-damage-algo co phai moi box bi nhan 3 lop (break / heat_damage / wear) cung toa do;
(b) trung anh goc giua cable damage | cable-damage-algo | fsod-clca. Chi doc zip.
  python -I .../scripts/check_cable_damage_overlap.py C:/Users/PC/Downloads/NewData"""
import collections
import json
import re
import sys
import zipfile
from pathlib import Path

RF = re.compile(r"_(jpg|jpeg|png)\.rf\.[0-9a-f]+", re.I)


def load(p):
    z = zipfile.ZipFile(p)
    out = []
    for n in z.namelist():
        if n.endswith("_annotations.coco.json"):
            j = json.loads(z.read(n))
            cid = {c["id"]: c["name"] for c in j["categories"]}
            im = {i["id"]: i["file_name"] for i in j["images"]}
            out += [(n.split("/")[0], RF.sub("", Path(im[a["image_id"]]).name), cid[a["category_id"]],
                     tuple(round(v) for v in a["bbox"])) for a in j["annotations"]]
            out += [(n.split("/")[0], RF.sub("", Path(f).name), None, None) for f in im.values()]
    return out


root = Path(sys.argv[1])
algo = load(root / "cable-damage-algo.v1i.coco.zip")
by_box = collections.defaultdict(set)
for split, img, c, b in algo:
    if c:
        by_box[(split, img, b)].add(c)
print("algo: so box rieng (anh, toa do):", len(by_box))
print("algo: so lop tren cung mot box:", collections.Counter(len(v) for v in by_box.values()))
print("algo: to hop lop:", collections.Counter(tuple(sorted(v)) for v in by_box.values()).most_common(5))
sets = {}
for name in ("cable damage.v1i.coco.zip", "cable-damage-algo.v1i.coco.zip", "cable-damage-fsod-clca.v1i.coco.zip"):
    sets[name] = {img for _, img, _, _ in load(root / name)}
names = list(sets)
for i in range(3):
    for k in range(i + 1, 3):
        print(f"anh goc chung {names[i]} & {names[k]}: {len(sets[names[i]] & sets[names[k]])} / {len(sets[names[i]])} | {len(sets[names[k]])}")
