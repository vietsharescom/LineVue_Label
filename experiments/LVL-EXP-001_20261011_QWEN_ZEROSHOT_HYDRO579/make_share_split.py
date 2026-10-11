#!/usr/bin/env python3
"""LVL-EXP-001 B0 / LVL-DS-001: goi chia du lieu Hydro DUNG CHUNG cho nhom (Andy #64), khong co anh.
  python experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/make_share_split.py
Nguon (chi doc): bang chia chung cua Auto_Label (CAL-FID-102, seed 0, chia theo loi vat ly) - chep NGUYEN VAN, kiem sha256.
Them cua LVL:
  - train K-shot can bang: moi lop >= K khung co lop do (K = 10, 25, 40), rai deu theo loi vat ly, LONG NHAU (10 c 25 c 40),
    + K khung sach; 3 seed. Chi lay tu split 'train'.
  - gold: G579 (val nhu Auto_Label) va G_bal (val + test, <= 60 khung / lop rai theo loi + 60 khung sach tu val, seed 0).
Ra: data/share/LVL-DS-001_hydro_split_v1/ + .zip (ngoai git)."""
import csv
import hashlib
import json
import random
import shutil
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(r"D:\Auto_Label\docs\records\exp_data\CAL-FID-102-shared-split\hydro_split_seed0.csv")
ANN = Path(r"D:\Auto_Label\data\processed\manifest\annotations.jsonl")   # nhan goc (FID-101), chi doc
OUT = ROOT / "data" / "share" / "LVL-DS-001_hydro_split_v1"
KS, SEEDS, GOLD_K, GOLD_CLEAN = (10, 25, 40), (0, 1, 2), 60, 60
FIELDS = ["image_file", "frame_id", "cable", "video", "frame_index", "split", "physical_defect_ids", "classes"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def spread_pick(pools: dict, k: int, rng: random.Random) -> list:
    """Lan luot tung loi vat ly, moi luot 1 khung -> toi da k khung, thu tu co dinh theo seed (de lay tien to long nhau)."""
    pools = {d: sorted(f) for d, f in pools.items()}
    for d in sorted(pools):
        rng.shuffle(pools[d])
    order, ds = [], sorted(pools)
    rng.shuffle(ds)
    seen = set()                     # 1 khung co the chua 2 loi cung lop -> khong dem trung
    while len(order) < k and any(pools[d] for d in ds):
        for d in ds:
            while pools[d] and len(order) < k:
                f = pools[d].pop()
                if f not in seen:
                    seen.add(f)
                    order.append(f)
                    break
    return order


def by_class(rows, splits):
    """lop -> loi vat ly -> khung, lay TU TUNG BOX cua nhan goc: cot `classes` / `physical_defect_ids` cua bang chia
    khong cung thu tu, va 37 / 193 loi vat ly mang nhieu lop."""
    keep = {r["frame_id"] for r in rows if r["split"] in splits}
    pools = defaultdict(lambda: defaultdict(set))
    for line in open(ANN, encoding="utf-8"):
        a = json.loads(line)
        if a["frame_id"] in keep:
            pools[a["category"]][a["defect_id"]].add(a["frame_id"])
    return pools


def write(name, rows, extra=None):
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS + (extra or []))
        w.writeheader()
        w.writerows(rows)


def stats(sel_rows):
    box = defaultdict(int)
    for r in sel_rows:
        for c in set(r["classes"].split(";")) if r["classes"] else ():
            box[c] += 1
    return {"frames": len(sel_rows), "clean_frames": sum(1 for r in sel_rows if not r["classes"]),
            "frames_per_class": dict(sorted(box.items()))}


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    assert len(rows) == 4798, len(rows)
    idx = {r["frame_id"]: r for r in rows}
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy2(SRC, OUT / SRC.name)
    report = {"source": str(SRC), "source_sha256": sha(SRC), "files": {}}

    # train K-shot, long nhau
    tr_pools = by_class(rows, {"train"})
    tr_clean = sorted(r["frame_id"] for r in rows if r["split"] == "train" and not r["classes"])
    for s in SEEDS:
        rng = random.Random(s)
        order = {c: spread_pick(tr_pools[c], max(KS), rng) for c in sorted(tr_pools)}
        clean = tr_clean[:]
        rng.shuffle(clean)
        for k in KS:
            sel = set()
            for c in order:
                sel |= set(order[c][:k])
            sel |= set(clean[:k])
            name = f"lvl_train_K{k:02d}_per_class_s{s}.csv"
            sr = [idx[f] for f in sorted(sel)]
            write(name, sr)
            report["files"][name] = stats(sr)

    # gold
    g579 = [r for r in rows if r["split"] == "val"]
    write("lvl_gold_G579_val.csv", g579)
    report["files"]["lvl_gold_G579_val.csv"] = stats(g579)
    rng = random.Random(0)
    gp = by_class(rows, {"val", "test"})
    sel = set()
    for c in sorted(gp):
        sel |= set(spread_pick(gp[c], GOLD_K, rng))
    vclean = sorted(r["frame_id"] for r in g579 if not r["classes"])
    rng.shuffle(vclean)
    sel |= set(vclean[:GOLD_CLEAN])
    gb = [idx[f] for f in sorted(sel)]
    write("lvl_gold_Gbal_val_test.csv", gb)
    report["files"]["lvl_gold_Gbal_val_test.csv"] = stats(gb)

    for p in sorted(OUT.glob("*.csv")):
        report["files"].setdefault(p.name, {})["sha256"] = sha(p)
    (OUT / "package_stats.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.copy2(Path(__file__).with_name("SHARE_README_EN.md"), OUT / "README.md")
    z = OUT.with_suffix(".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(OUT.iterdir()):
            zf.write(p, f"{OUT.name}/{p.name}")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "sha256"} for k, v in report["files"].items()}, indent=1))
    print(z, z.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
