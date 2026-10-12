"""B0 LVL-EXP-002 (v0.2): danh sach khung tu GOLD DA DONG BANG hydro_sim + phep chia v3 (FID-009 §3.5) — chi doc.
  python make_frames.py projects/hydro_sim
Ghi: frames_gold_v1.txt (289 khung gold, ca 7 lop dung chung tap khung) · frames_dev20.txt (dev tu TRAIN v3: 15 khung co loi,
moi khung mot don vi khac nhau + 5 khung sach; seed 0) · frames_val579.txt (G-579 chi de hieu chuan B3 bang du doan DA LUU)."""
import csv
import json
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
proj = Path(sys.argv[1])
cand = json.loads((proj / "data" / "gold_candidate_split_v3.json").read_text(encoding="utf-8"))
gold = sorted(cand["frames"])
rows = list(csv.DictReader(open(proj / "split" / "v3" / "split_assignment.csv", encoding="utf-8")))
train = [r for r in rows if r["split"] == "train" and not r["excluded"]]
rng = random.Random(0)
defect = [r for r in train if r["units"] and not r["units"].startswith("vp:")]
clean = [r for r in train if r["units"].startswith("vp:")]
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
assert not set(dev) & set(gold), "dev giao gold"
(HERE / "frames_gold_v1.txt").write_text("\n".join(gold) + "\n", encoding="utf-8", newline="\n")
(HERE / "frames_dev20.txt").write_text("\n".join(sorted(dev)) + "\n", encoding="utf-8", newline="\n")
shutil.copyfile(HERE.parent / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "frames_val579.txt", HERE / "frames_val579.txt")
old = HERE / "frames_val_v03.txt"
print(f"gold {len(gold)} khung · dev {len(dev)} khung ({len(seen)} don vi) · G-579 chep de hieu chuan"
      + (" · CON tep cu frames_val_v03.txt (phep chia v1) — Andy cho xoa" if old.exists() else ""))
