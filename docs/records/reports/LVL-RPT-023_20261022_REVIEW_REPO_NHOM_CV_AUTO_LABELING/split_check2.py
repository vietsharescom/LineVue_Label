"""Chỉ đọc. (1) anomaly_id có trùng giữa các cáp không · (2) manifest_v3 fold_defect_ids có tiền tố cáp không ·
(3) code make_team_splits.py tạo khoá nhóm thế nào · (4) mask cáp 3 rơi vào fold nào của v3."""
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

RAW = Path(r"D:\LineVue_Label\data\raw\cableinspect_ad")
REPO = r"D:\cv-auto-labeling-tool-26f"
git = lambda spec: subprocess.run(["git", "-C", REPO, "show", spec], capture_output=True, check=True).stdout.decode("utf-8")

ids = {}
for cab in (1, 2, 3):
    d = json.loads((RAW / f"cable_{cab}.json").read_text(encoding="utf-8"))
    ids[cab] = {str(a.get("attributes", {}).get("anomaly_id")) for a in d["annotations"]}
    print(f"cáp {cab}: {len(ids[cab])} anomaly_id, ví dụ {sorted(ids[cab])[:4]}")
print("trùng 1∩2:", len(ids[1] & ids[2]), "· 1∩3:", len(ids[1] & ids[3]), "· 2∩3:", len(ids[2] & ids[3]),
      "· tổng khác nhau (không tiền tố):", len(ids[1] | ids[2] | ids[3]), "· tổng có tiền tố:", sum(len(v) for v in ids.values()))

man = json.loads(git("origin/tomi/box-to-mask:tomi_box_to_mask/splits/manifest_v3.json"))
fd = man["fold_defect_ids"]
print("\nmanifest_v3 fold_defect_ids:", {k: len(v) for k, v in fd.items()}, "· ví dụ:", {k: v[:3] for k, v in fd.items()})

src = git("origin/tomi/box-to-mask:tomi_box_to_mask/scripts/make_team_splits.py")
print("\nmake_team_splits.py — dòng tạo khoá nhóm / anomaly_id:")
for i, ln in enumerate(src.splitlines(), 1):
    if re.search(r"anomaly_id|group|key\s*=|f\"\{cab|cable", ln) and not ln.strip().startswith("#"):
        print(f"  {i}: {ln.rstrip()[:150]}")

# mask cáp 3 theo fold v3
key_has_prefix = any(":" in str(x) or str(x).startswith(("C0", "c")) for v in fd.values() for x in v)
fold_of = {str(x): f for f, v in fd.items() for x in v}
seg = json.loads((RAW / "cable_3_seg.json").read_text(encoding="utf-8"))
c = Counter()
for a in seg["annotations"]:
    if not a.get("segmentation"):
        continue
    aid = str(a.get("attributes", {}).get("anomaly_id"))
    k = next((kk for kk in (aid, f"C03:{aid}", f"3:{aid}", f"cable_3:{aid}", f"3_{aid}") if kk in fold_of), None)
    c[fold_of[k] if k else "không_có_trong_v3"] += 1
print("\n360 mask cáp 3 (test E1b) nằm ở fold v3:", dict(c), "· khoá có tiền tố cáp:", key_has_prefix)
