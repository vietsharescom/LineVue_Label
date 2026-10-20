"""LVL-EXP-039 (README v1.0 APPROVED, QD 75) — phan KHONG ghi so pipeline:
  select : chon 40 khung lo do tu TRAIN-VAL EXP-010 (§3.3 buoc 7-8), kiem gan trung dHash voi khung TRAIN da train cung video,
           ghep cap + chia M / D (pipeline.split_md, seed 39) -> results/manifest_md.json (DONG BANG truoc suy luan).
  infer  : suy luan model EXP-010 seed 0 (RF-DETR Small box + Mask2Former, nguong 0,35 chon tren train-val) tren 40 khung
           (M dung lam nhap; D chi luu de mo ta muc C) -> runs/LVL-EXP-039/preds_stage2_s0.jsonl (dinh dang StoredStage2Source).
  python scripts/run_exp.py LVL-EXP-039 -- python experiments/LVL-EXP-039_20261020_P12_STAGE2_PIPELINE_HYDRO/exp039.py select
  python scripts/run_exp.py LVL-EXP-039 -- python experiments/LVL-EXP-039_20261020_P12_STAGE2_PIPELINE_HYDRO/exp039.py infer"""
import argparse
import hashlib
import importlib.util
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl.pipeline import split_md  # noqa: E402
from lvl.store import sha256_file  # noqa: E402

E10 = ROOT / "experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE"
RUN = ROOT / "runs/LVL-EXP-039"
RES = HERE / "results"
SEED, N_POS, N_NEG = 39, 20, 20
NEAR_DUP = 2                       # dHash 64 bit: khoang cach <= 2 voi khung da train cung video -> coi la gan trung, bo
BOX_CKPT = ROOT / "runs/LVL-EXP-010/full/box_s0/checkpoint_best_total.pth"
M2F_DIR = ROOT / "runs/LVL-EXP-010/full/m2f_s0/best"
THR = 0.35                         # EXP-010 results/eval_full.json seeds.0.threshold (chon tren train-val)
ADJUDICATE = {"C02_A02_frame_000354"}   # QD 73: cho Andy phan xu


def _exp010():
    s = importlib.util.spec_from_file_location("exp010", E10 / "exp010.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", p, flush=True)


def dhash(path):
    from PIL import Image
    im = Image.open(path).convert("L").resize((9, 8))
    px = list(im.getdata())
    return sum(1 << i for i, (a, b) in enumerate((px[r * 9 + c], px[r * 9 + c + 1]) for r in range(8) for c in range(8)) if a > b)


def _used_frames():
    rev = ROOT / "projects/hydro_sim/data/labels/reviewed"
    out = set()
    for p in sorted(rev.glob("*.json")) if rev.exists() else []:
        out |= set(json.loads(p.read_text(encoding="utf-8"))["batch_manifest"]["images"])
    return out


def select():
    X = _exp010()
    ctx = X.Ctx(False)
    data = json.loads((E10 / "results/data_full.json").read_text(encoding="utf-8"))
    used = _used_frames()
    pool = [f for f in data["trainval"] if f not in used and f not in ADJUDICATE]
    vid = lambda f: X._vid(f)[0]                                                      # noqa: E731
    vids = {vid(f) for f in pool}
    t0 = time.time()
    train_h = defaultdict(list)
    for f in data["train"]:
        if vid(f) in vids:
            train_h[vid(f)].append(dhash(ctx.meta[f][2]))
    dist = {}
    for f in pool:
        h = dhash(ctx.meta[f][2])
        dist[f] = min((bin(h ^ t).count("1") for t in train_h[vid(f)]), default=64)
    print(f"dHash {len(pool)} ung vien vs {sum(map(len, train_h.values()))} khung train cung video: {time.time() - t0:.0f}s", flush=True)
    ok = [f for f in pool if dist[f] > NEAR_DUP]
    rng = random.Random(SEED)
    ann = ctx.ann
    main = lambda f: Counter(a["class_id"] for a in ann[f]).most_common(1)[0][0]       # noqa: E731
    # duong: moi don vi loi toi da 1 khung; xoay vong theo lop chinh de trai lop
    by_cls = defaultdict(list)
    seen_u = set()
    pos = [f for f in ok if ann.get(f)]
    rng.shuffle(pos)
    for f in pos:
        u = ann[f][0]["unit"]
        if u not in seen_u:
            seen_u.add(u)
            by_cls[main(f)].append(f)
    P = []
    while len(P) < N_POS and any(by_cls.values()):
        for c in sorted(by_cls):
            if by_cls[c] and len(P) < N_POS:
                P.append(by_cls[c].pop(0))
    # am: khung sach, xoay vong theo video
    by_v = defaultdict(list)
    neg = [f for f in ok if not ann.get(f)]
    rng.shuffle(neg)
    for f in neg:
        by_v[vid(f)].append(f)
    N = []
    while len(N) < N_NEG and any(by_v.values()):
        for v in sorted(by_v):
            if by_v[v] and len(N) < N_NEG:
                N.append(by_v[v].pop(0))
    fr = {f: {"positive": bool(ann.get(f)), "main_class": main(f) if ann.get(f) else None,
              "n_defects": len(ann.get(f, [])), "video": vid(f)} for f in P + N}
    md = split_md(fr, SEED)
    frames = {f: {**fr[f], "path": str(Path(ctx.meta[f][2]).relative_to(ROOT)).replace("\\", "/"), "size": list(ctx.meta[f][:2]),
                  "sha256": sha256_file(ctx.meta[f][2]), "units": sorted({a["unit"] for a in ann.get(f, [])}),
                  "classes": dict(Counter(a["class_id"] for a in ann.get(f, []))), "dhash_min_dist_train_same_video": dist[f],
                  "arm": "M" if f in md["M"] else "D"} for f in sorted(fr)}
    per = {arm: {"frames": len(md[arm]), "positive": sum(frames[f]["positive"] for f in md[arm]),
                 "units": len({u for f in md[arm] for u in frames[f]["units"]}),
                 "boxes_per_class": dict(sum((Counter(frames[f]["classes"]) for f in md[arm]), Counter()))} for arm in ("M", "D")}
    body = {"exp": "LVL-EXP-039", "source": "TRAIN-VAL EXP-010 (results/data_full.json) — Operational Validation Dataset (QD 75)",
            "seed": SEED, "near_dup_rule": f"bo ung vien co dHash <= {NEAR_DUP} voi khung da train cung video",
            "pool": {"trainval": len(data["trainval"]), "minus_used_and_adjudicate": len(pool), "after_near_dup": len(ok),
                     "near_dup_dropped": len(pool) - len(ok), "positive_units_available": len(seen_u)},
            "excluded": {"used_batches": sorted(used & set(data["trainval"])), "adjudicate": sorted(ADJUDICATE)},
            "frames": frames, "M": md["M"], "D": md["D"], "pairs": md["pairs"], "per_arm": per}
    body["manifest_hash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
    out = RES / "manifest_md.json"
    if out.exists():
        old = json.loads(out.read_text(encoding="utf-8"))
        if old["manifest_hash"] != body["manifest_hash"]:
            raise SystemExit("manifest_md.json DA DONG BANG voi noi dung khac — khong ghi de (doi seed = ma EXP moi)")
        print("manifest trung — giu nguyen", flush=True)
        return old
    _write(out, body)
    print(json.dumps({"pool": body["pool"], "per_arm": per}, ensure_ascii=False, indent=1), flush=True)
    return body


def infer():
    import torch
    X = _exp010()
    ctx = X.Ctx(False)
    man = json.loads((RES / "manifest_md.json").read_text(encoding="utf-8"))
    frames = sorted(man["frames"])
    for f in frames:                                                                     # anh khong doi tu luc dong bang
        if sha256_file(ctx.meta[f][2]) != man["frames"][f]["sha256"]:
            raise SystemExit(f"{f}: sha256 khac manifest")
    names = X._names(BOX_CKPT)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    drafts = X.make_drafts(ctx, frames, BOX_CKPT, THR, M2F_DIR, None, names)
    sec = time.time() - t0
    rows = [{"type": "header", "model_id": "EXP-010 s0 (rfdetr_small box + mask2former, thr 0.35)", "box_ckpt_sha256": sha256_file(BOX_CKPT),
             "m2f_sha256": sha256_file(M2F_DIR / "model.safetensors"), "manifest_hash": man["manifest_hash"], "threshold": THR}]
    for d in drafts:
        f = d["frame_id"]
        rows.append({"image_id": f, "image_sha256": man["frames"][f]["sha256"], "arm": man["frames"][f]["arm"], "class_id": d["class_id"],
                     "box": [float(v) for v in d["box"]], "mask_rle": d.get("mask_rle"), "score": d.get("box_score"),
                     "draft_mask_status": d.get("draft_mask_status")})
    RUN.mkdir(parents=True, exist_ok=True)
    p = RUN / "preds_stage2_s0.jsonl"
    p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8", newline="\n")
    summ = {"n_frames": len(frames), "n_drafts": len(drafts), "seconds": round(sec, 1), "s_per_frame": round(sec / len(frames), 2),
            "vram_reserved_mb": round(torch.cuda.max_memory_reserved() / 2**20), "preds": str(p.relative_to(ROOT)).replace("\\", "/"),
            "preds_sha256": sha256_file(p), "per_arm": {a: sum(1 for r in rows[1:] if r["arm"] == a) for a in ("M", "D")},
            "per_class": dict(Counter(r["class_id"] for r in rows[1:])),
            "with_mask": sum(1 for r in rows[1:] if r["mask_rle"])}
    _write(RES / "infer_s0.json", summ)
    print(json.dumps(summ, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["select", "infer"])
    a = ap.parse_args()
    {"select": select, "infer": infer}[a.step]()
