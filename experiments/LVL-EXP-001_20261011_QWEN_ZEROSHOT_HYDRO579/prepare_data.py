#!/usr/bin/env python3
"""LVL-EXP-001 B0 (Andy 2026-10-11 Q1 + Q2 "Cho chep ca hai"): chep CHI DOC tu D:\\Auto_Label sang LVL (ngoai git).
  python experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/prepare_data.py
- Anh: G579 (val) + phan test cua G-can (tu goi LVL-DS-001) + 20 khung dev (train: 15 co loi rai theo lop, 5 sach, seed 0)
  -> data/raw/cableinspect_ad/<Cable_N/images/..> ; nhan goc cable_*.json + license.txt + readme.txt.
- Du doan da luu (chi du lieu) -> runs/LVL-EXP-001/stored/<thu muc goc>/.
- Ghi frames_gold_bal.txt, frames_train20.txt (thu muc EXP) + data/raw/cableinspect_ad/COPY_MANIFEST.json (sha256 tung tep)."""
import csv
import hashlib
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
AL = Path(r"D:\Auto_Label")
RAW = AL / "data" / "raw" / "CableInspect-AD"
PKG = ROOT / "data" / "share" / "LVL-DS-001_hydro_split_v1"
DST = ROOT / "data" / "raw" / "cableinspect_ad"
STORED = ROOT / "runs" / "LVL-EXP-001" / "stored"
EXD = AL / "docs" / "records" / "exp_data"
STORED_SRC = {   # thu muc / tep goc -> giu ten (config.yaml stored_predictions)
    "CAL-EXP-016-gpt6astra-vs-others": ["gpt6astra_val60.json", "gpt6astra_valall_smoke20.json", "gpt6astra_valall_rest499.partial.json",
                                         "gpt6astra_valall_rest459.partial.json", "gpt6astra_valall_rest459.json",
                                         "gpt6astra_valall_rest179.json", "gpt6astra_valall_rest179.partial.json"],
    "CAL-EXP-051-gpt6-full-val": ["summary.json"],
    "CAL-EXP-053-gpt4o-val579": ["gpt4o_val579.partial.json", "gpt4o_val579_rest.json", "gpt4o_val579_rest.partial.json", "summary.json"],
    "CAL-EXP-054-local-vlm": ["raw_qwen3b_v2.json", "raw_internvl2b.json", "summary_qwen3b_v2.json", "summary_internvl2b.json"],
    "CAL-EXP-040-rfdetr-7cls": ["preds_val_7cls.json", "summary_val.json"],
    "CAL-EXP-057-yolo-7cls": ["preds_full.json", "preds_s0.json", "preds_s1.json", "preds_s2.json", "full.json", "summary.json"],
    "CAL-EXP-059-rfdetr-7cls-44": ["preds_s0.json", "preds_s1.json", "preds_s2.json", "summary.json"],
}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    split = {r["frame_id"]: r for r in csv.DictReader(open(PKG / "hydro_split_seed0.csv", encoding="utf-8"))}
    g579 = (EXP / "frames_val579.txt").read_text(encoding="utf-8").split()
    gbal = [r["frame_id"] for r in csv.DictReader(open(PKG / "lvl_gold_Gbal_val_test.csv", encoding="utf-8"))]
    # dev: 15 khung train co loi (lan luot tung lop, khung dau tien chua chon) + 5 khung sach, seed 0
    rng = random.Random(0)
    by_cls = defaultdict(list)
    for fid, r in sorted(split.items()):
        if r["split"] == "train" and r["classes"]:
            for c in r["classes"].split(";"):
                by_cls[c].append(fid)
    for c in by_cls:
        rng.shuffle(by_cls[c])
    dev, cls = [], sorted(by_cls)
    while len(dev) < 15:
        for c in cls:
            nxt = next((f for f in by_cls[c] if f not in dev), None)
            if nxt and len(dev) < 15:
                dev.append(nxt)
    clean = sorted(f for f, r in split.items() if r["split"] == "train" and not r["classes"])
    rng.shuffle(clean)
    dev += clean[:5]
    (EXP / "frames_gold_bal.txt").write_text("\n".join(sorted(gbal)) + "\n", encoding="utf-8", newline="\n")
    (EXP / "frames_train20.txt").write_text("\n".join(sorted(dev)) + "\n", encoding="utf-8", newline="\n")
    assert not set(dev) & (set(g579) | set(gbal))

    paths = {}
    for line in open(AL / "data" / "processed" / "manifest" / "frames.jsonl", encoding="utf-8"):
        f = json.loads(line)
        paths[f["frame_id"]] = AL / f["path"]
    need = sorted(set(g579) | set(gbal) | set(dev))
    man = {"source": str(AL), "frames": len(need), "files": {}}
    DST.mkdir(parents=True, exist_ok=True)
    for fid in need:
        src = paths[fid]
        rel = src.relative_to(RAW)
        dst = DST / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
        man["files"][str(rel).replace("\\", "/")] = dst.stat().st_size
    for n in ("cable_1.json", "cable_2.json", "cable_3.json", "license.txt", "readme.txt"):
        shutil.copy2(RAW / n, DST / n)
        man["files"][n] = sha(DST / n)
    (DST / "COPY_MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")

    sm = {}
    for d, names in STORED_SRC.items():
        (STORED / d).mkdir(parents=True, exist_ok=True)
        for n in names:
            if (EXD / d / n).exists():
                shutil.copy2(EXD / d / n, STORED / d / n)
                sm[f"{d}/{n}"] = sha(STORED / d / n)
    (STORED / "STORED_MANIFEST.json").write_text(json.dumps(sm, indent=1), encoding="utf-8")
    gb = sum(v for k, v in man["files"].items() if isinstance(v, int)) / 2**30
    print(f"anh {len(need)} khung ({gb:.2f} GB) · gold579 {len(g579)} · Gbal {len(gbal)} · dev {len(dev)} · stored {len(sm)} tep")


if __name__ == "__main__":
    main()
