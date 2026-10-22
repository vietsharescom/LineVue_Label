"""Chỉ đọc. Đối chiếu 976 mask Hydro (E1 / E1b của Tomi: train = mask cáp 1+2, test = mask cáp 3) với bảng chia LVL
hydro_split_seed0.csv (đơn vị khung + lỗi vật lý) và manifest_v3 của Tomi."""
import csv
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

RAW = Path(r"D:\LineVue_Label\data\raw\cableinspect_ad")
SPLIT = Path(r"D:\LineVue_Label\data\share\LVL-DS-001_hydro_split_v1\hydro_split_seed0.csv")

rows = {r["frame_id"]: r for r in csv.DictReader(SPLIT.open(encoding="utf-8"))}
print("bảng chia LVL (khung):", dict(Counter(r["split"] for r in rows.values())))
# lỗi vật lý theo split
pd_split = defaultdict(set)
for r in rows.values():
    for d in filter(None, r["physical_defect_ids"].split(";")):
        pd_split[d].add(r["split"])
print("lỗi vật lý theo split (LVL):", dict(Counter("/".join(sorted(s - {"excluded"})) or "excluded" for s in pd_split.values())))

ann_tab = Counter()
ann_by = defaultdict(Counter)
for cab in (1, 2, 3):
    seg = json.loads((RAW / f"cable_{cab}_seg.json").read_text(encoding="utf-8"))
    imgs = {i["id"]: Path(i["file_name"]).stem for i in seg["images"]}
    n = 0
    for a in seg["annotations"]:
        if not a.get("segmentation"):
            continue
        n += 1
        fid = imgs[a["image_id"]]
        sp = rows[fid]["split"] if fid in rows else "KHÔNG_CÓ_TRONG_BẢNG"
        role = "E1b_test" if cab == 3 else "E1b_train"
        ann_tab[(role, sp)] += 1
        ann_by[cab][sp] += 1
    print(f"cáp {cab}: {n} mask · theo split LVL: {dict(ann_by[cab])}")
print("\n976 mask × vai trò E1b × split LVL:")
for k, v in sorted(ann_tab.items()):
    print(f"  {k[0]:10s} {k[1]:22s} {v}")

man = json.loads(subprocess.run(["git", "-C", r"D:\cv-auto-labeling-tool-26f", "show",
                                 "origin/tomi/box-to-mask:tomi_box_to_mask/splits/manifest_v3.json"],
                                capture_output=True, check=True).stdout.decode("utf-8"))
print("\nmanifest_v3 keys:", list(man.keys()))
for k in ("folds", "defects", "fold_defects", "groups"):
    if k in man:
        print(k, {f: len(v) for f, v in man[k].items()} if isinstance(man[k], dict) else type(man[k]))
