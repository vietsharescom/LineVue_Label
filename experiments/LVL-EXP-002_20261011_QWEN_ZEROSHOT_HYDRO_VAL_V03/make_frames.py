"""B0 LVL-EXP-002: lay danh sach khung tu phep chia hydro_sim v0.3-LVL (FID-009 v1.0, CT-014) — chi doc, khong doi phep chia.
  python make_frames.py <projects>/hydro_sim/split/v1/split_assignment.csv
Ghi: frames_val_v03.txt (VAL = gold, khong bi loai) · frames_dev20.txt (dev tu TRAIN: 15 khung co loi, moi khung mot don vi
khac nhau + 5 khung sach; seed 0) · frames_val579.txt (G-579 chi de hieu chuan B3 bang du doan DA LUU, khong chay model)."""
import csv
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
live = [r for r in rows if not r["excluded"]]
val = sorted(r["image_id"] for r in live if r["split"] == "val")
train = [r for r in live if r["split"] == "train"]
rng = random.Random(0)
defect = [r for r in train if r["units"] and not r["units"].startswith("vp:")]
clean = [r for r in train if not r["units"] or r["units"].startswith("vp:")]
rng.shuffle(defect)
rng.shuffle(clean)
dev, seen = [], set()
for r in defect:
    us = set(r["units"].split(";"))
    if us & seen:
        continue
    dev.append(r["image_id"])
    seen |= us
    if len(dev) == 15:
        break
dev += [r["image_id"] for r in clean[:5]]
(HERE / "frames_val_v03.txt").write_text("\n".join(val) + "\n", encoding="utf-8", newline="\n")
(HERE / "frames_dev20.txt").write_text("\n".join(sorted(dev)) + "\n", encoding="utf-8", newline="\n")
shutil.copyfile(HERE.parent / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "frames_val579.txt", HERE / "frames_val579.txt")
assert not set(dev) & set(val), "dev giao gold"
print(f"VAL {len(val)} khung · dev {len(dev)} khung ({len(seen)} don vi) · G-579 chep de hieu chuan")
