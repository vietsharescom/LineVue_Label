#!/usr/bin/env python3
"""Sinh tep tham so JSON cho `python -m lvl.pipeline hydro_sim <buoc> --args ...` (FID-008 §3.8, pilot Hydro — Q1 = A).
Chi DOC: danh sach 20 khung DEV (TRAIN v3, EXP-002 frames_dev20.txt) · data/raw/cableinspect_ad (duong dan + kich thuoc anh,
sha256 tep — cung cach sam3_run) · projects/hydro_sim/split/v3/split_assignment.csv (vai tro + don vi) · gold moi lop phien ban
moi nhat qua gold.hashes_for_training (chi hash + don vi). Ghi: runs/pipeline_hydro/<batch>_{batch,draft,push,pull}.json (ngoai git).
Chay tu goc repo: $env:PYTHONPATH='src'; python scripts/pipeline_hydro_args.py --batch b001 [--n 3] [--classes welded_strand]"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import gold  # noqa: E402
from lvl.pipeline import open_project  # noqa: E402
from lvl.store import sha256_file  # noqa: E402

DEV20 = ROOT / "experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/frames_dev20.txt"
DATA = ROOT / "data/raw/cableinspect_ad"
SPLIT = ROOT / "projects/hydro_sim/split/v3/split_assignment.csv"
PREDS = ROOT / "projects/hydro_sim/preds"
OUT = ROOT / "runs/pipeline_hydro"


def frames_index():
    idx = {}
    for n in (1, 2, 3):
        d = json.loads((DATA / f"cable_{n}.json").read_text(encoding="utf-8"))
        for im in d["images"]:
            idx[Path(im["file_name"]).stem] = {"path": str(DATA / im["file_name"]), "size": [im["width"], im["height"]]}
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", required=True)
    ap.add_argument("--n", type=int, default=20, help="so khung DEV (P10c thu: 3)")
    ap.add_argument("--classes", nargs="*", default=["welded_strand"], help="pham vi lop lo (Q1 = A: welded_strand)")
    ap.add_argument("--preds", default="sam3_exp008_qwen3vl_4b.jsonl", help="tep du doan luu (EXP-008 point 4B, chay tren DEV20)")
    ap.add_argument("--inject", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    pl = open_project("hydro_sim")
    frames = [x.strip() for x in DEV20.read_text(encoding="utf-8").splitlines() if x.strip()]
    rev = ROOT / "projects/hydro_sim/data/labels/reviewed"          # bo khung da duyet o lo truoc (khong nhan trung)
    done = set()
    for p in sorted(rev.glob("*.json")) if rev.exists() else []:
        done |= set(json.loads(p.read_text(encoding="utf-8"))["batch_manifest"]["images"])
    frames = [f for f in frames if f not in done]
    if a.n < len(frames):                          # lo thu: uu tien khung co nhap cua lop pham vi (de Andy thay nhap that)
        have = set()
        for c in a.classes:
            p = PREDS / c / a.preds
            if p.exists():
                have |= {json.loads(x).get("image_id") for x in p.read_text(encoding="utf-8").splitlines()[1:]}
        frames = [f for f in frames if f in have][:a.n] + [f for f in frames if f not in have][:max(0, a.n - len(have))]
        frames = frames[:a.n]
    idx = frames_index()
    split = {r["image_id"]: r for r in csv.DictReader(SPLIT.open(encoding="utf-8"))}
    images, paths, sizes = {}, {}, {}
    for f in frames:
        r = split[f]
        images[f] = {"sha256": sha256_file(idx[f]["path"]), "split": r["split"],
                     "units": [u for u in r["units"].split(";") if u], "excluded": r.get("excluded") or ""}
        paths[f], sizes[f] = idx[f]["path"], idx[f]["size"]
    prot = {"image_sha256": set(), "units": set()}
    for c in pl.cfg["classes"]:
        vs = sorted(int(p.name[1:]) for p in (ROOT / "projects/hydro_sim/gold" / c["class_id"]).glob("v*") if p.name[1:].isdigit())
        if vs:
            h = gold.hashes_for_training(pl.store, c["class_id"], vs[-1])
            prot["image_sha256"] |= set(h["image_sha256"])
            prot["units"] |= set(h["units"])
    files = {c: str(PREDS / c / a.preds) for c in a.classes if (PREDS / c / a.preds).exists()}
    head = json.loads(Path(next(iter(files.values()))).read_text(encoding="utf-8").splitlines()[0]) if files else {}
    meta = {"model": f"qwen3vl-4b point (EXP-008) + {head.get('model_id', 'sam3')}", "revision": head.get("model_revision"),
            "prompt_version": "EXP-008 point prompt (hydro_sim.project.yaml dv 1)", "config_hash": head.get("postprocess_hash"),
            "sam_version": head.get("model_revision")}
    OUT.mkdir(parents=True, exist_ok=True)
    w = lambda k, o: (OUT / f"{a.batch}_{k}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")  # noqa: E731
    w("batch", {"batch_id": a.batch, "images": images, "protected": {k: sorted(v) for k, v in prot.items()}})
    w("draft", {"batch_id": a.batch, "source": {"type": "stored_sam3", "files": files, "meta": meta},
                "inject_rate": a.inject, "seed": a.seed, "sizes": sizes})
    w("push", {"batch_id": a.batch, "image_paths": paths, "classes": a.classes})
    w("pull", {"batch_id": a.batch, "sizes": sizes})
    print(json.dumps({"batch": a.batch, "frames": frames, "splits": sorted({v["split"] for v in images.values()}),
                      "protected_images": len(prot["image_sha256"]), "pred_files": files, "out": str(OUT)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
