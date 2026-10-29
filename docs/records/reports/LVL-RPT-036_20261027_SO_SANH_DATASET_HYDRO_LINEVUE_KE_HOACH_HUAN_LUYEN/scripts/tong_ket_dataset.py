"""LVL-RPT-036 §10.8: bang tong ket dataset theo lop v1.6 (V0, chi doc). Gop: Hydro DS-001 · LineVue DS-002 (counts.json §3.2)
· DS-003 rf100 · DS-004 algo (CHI phan anh goc khong co trong DS-003 — tranh dem trung) · DS-005 / 006 / 007 (chua quy doi).
  python -I .../scripts/tong_ket_dataset.py"""
import collections
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw"
RF = re.compile(r"_(jpg|jpeg|png)\.rf\.[0-9a-f]+", re.I)


def src(fn):
    return RF.sub("", Path(fn).name)


def coco_rows(d):
    rows = []
    for js in sorted(d.rglob("_annotations.coco.json")):
        j = json.load(open(js, encoding="utf-8"))
        cid = {c["id"]: c["name"] for c in j["categories"]}
        im = {i["id"]: i["file_name"] for i in j["images"]}
        rows += [(src(im[a["image_id"]]), cid[a["category_id"]]) for a in j["annotations"]]
    return rows


def tally(rows, mapping):
    box, img = collections.Counter(), collections.defaultdict(set)
    for s, c in rows:
        k = mapping.get(c)
        if k:
            box[k] += 1
            img[k].add(s)
    return {k: {"box": box[k], "anh": len(img[k])} for k in box}


out = {}
# Hydro
hm = lambda l, g: ("bird_caging" if g == "extracted" else "damage") if l == "broken strand" else \
    {"crushed": "damage", "bent strand": "damage", "long scratch": "wear", "spaced strand": "bird_caging",
     "welded strand": "overheating", "deposit": "phu"}[l]
u, fr, bx = collections.defaultdict(set), collections.defaultdict(set), collections.Counter()
for c in (1, 2, 3):
    d = json.load(open(RAW / "cableinspect_ad" / f"cable_{c}.json", encoding="utf-8"))
    cat = {k["id"]: k["name"] for k in d["categories"]}
    for a in d["annotations"]:
        at = a["attributes"]
        k = hm(cat[a["category_id"]], at["gradation"])
        u[k].add((c, at["anomaly_id"])); fr[k].add((c, a["image_id"])); bx[k] += 1
out["DS-001 Hydro"] = {k: {"loi_vat_ly": len(u[k]), "anh": len(fr[k]), "box": bx[k]} for k in bx}
# LineVue (§3.2)
lv = json.load(open(HERE / "results" / "counts.json", encoding="utf-8"))["linevue"]
out["DS-002 LineVue (v1.5 -> v1.6 bang)"] = lv["v16"]
out["DS-002 LineVue v1.5 chi tiet"] = {k: {"box": lv["class_v15"][k], "anh": lv["img_per_class"][k]} for k in lv["class_v15"]}
# DS-003 / DS-004
r3 = coco_rows(RAW / "rf100_cable_damage")
out["DS-003 rf100"] = tally(r3, {"thunderbolt": "overheating", "break": "damage/bird_caging (cho xem)"})
s3 = {s for s, _ in r3} | {src(p.name) for p in (RAW / "rf100_cable_damage").rglob("*.jpg")}
r4 = [(s, c) for s, c in coco_rows(RAW / "cable_damage_algo") if s not in s3]
out["DS-004 algo (phan ngoai DS-003)"] = tally(r4, {"heat_damage": "overheating", "break": "damage/bird_caging (cho xem)",
                                                    "wear": "wear (NGHI — khong dung)"})
out["DS-005 transmission-line"] = tally(coco_rows(RAW / "transmission_line_v3i"), {"Defect": "chua quy doi (ve lai)"})
out["DS-006 hv-lines"] = tally(coco_rows(RAW / "hv_transmission_lines_v1i"),
                               {"Out_of_use_Cracks": "damage/bird_caging (cap anh, ve lai)",
                                "Moderate_condition_Stains": "discolouration?/surface_dirt (cap anh, ve lai)"})
n_mp = sum(1 for t in (RAW / "mpcd_multicable" / "detection_brokencable" / "labels").rglob("*.txt")
           for ln in t.read_text(errors="ignore").splitlines() if ln.strip())
out["DS-007 MPCD (drone, rieng)"] = {"broken strand": {"box": n_mp, "anh": 1871}}
(HERE / "results" / "dataset_tong_ket.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
