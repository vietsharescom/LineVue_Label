"""Kiem them S0-A LineVue (FID-011): anh trung tuyet doi + cap dHash gan trung theo cap tap. Doc projects/linevue/manifest.json.
Chay: python scripts/linevue_s0a_check.py [projects/linevue/split/v2/manifest.json]   (mac dinh: manifest v1)
@req D-08"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import manifest as mf  # noqa: E402

rows = json.loads((ROOT / (sys.argv[1] if len(sys.argv) > 1 else "projects/linevue/manifest.json")).read_text(encoding="utf-8"))
by_sha = defaultdict(list)
for r in rows:
    by_sha[r["sha256"]].append(r)
dups = [[(r["image_id"], r["split"], r["group_id"]) for r in v] for v in by_sha.values() if len(v) > 1]
print("exact duplicate sets:", len(dups))
for d in dups:
    same_group = len({x[2] for x in d}) == 1
    print("  ", "same_group" if same_group else "DIFF_GROUP", d)

split = {r["image_id"]: r["split"] for r in rows}
info = {r["image_id"]: r for r in rows}
pairs0 = [p for p in mf.near_duplicates(rows, 0) if {split[p[0]], split[p[1]]} == {"hold", "train"}]
kind = Counter((("same_run" if info[a]["run"] == info[b]["run"] else "diff_run"),
                f"{info[a]['label']}-{info[b]['label']}") for a, b, _ in pairs0)
gapf = [abs(info[a]["frame"] - info[b]["frame"]) for a, b, _ in pairs0 if info[a]["run"] == info[b]["run"]]
print("hold-train dHash 0 bit:", dict(kind), "khoang cach khung (cung luot) min / median:",
      (min(gapf), sorted(gapf)[len(gapf) // 2]) if gapf else None)
for bits in (0, 2, 4):
    pairs = mf.near_duplicates(rows, bits)
    c = Counter(tuple(sorted((split[a], split[b]))) for a, b, _ in pairs)
    print(f"dHash <= {bits} bit, cap khac nhom: {len(pairs)}", dict(c))
