"""LVL-EXP-012 v1.0 — duong hoc Stage 2 (FID-007 §3.6, §3.7b buoc 9): train RF-DETR Small 7 lop tren 10 / 20 / 50 / 100 / 200
anh / lop (long nhau, rut theo don vi, 2 seed) tu tap train EXP-010; cham F1 co xet lop tren TRAIN-VAL EXP-010. Khong gold, khong TEST.
Dung lai ham EXP-010 (cung cong thuc, cung cach cham) — chi them rut mau long nhau.
Chay tu goc repo:
  python experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/exp012.py --dry
  python scripts/run_exp.py LVL-EXP-012 -- python experiments/LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE/exp012.py
@req SRS-ST1-005 SRS-ST2-004"""
import argparse
import json
import os
import random
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E10 = ROOT / "experiments" / "LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE"
sys.path[:0] = [str(ROOT / "src"), str(E10)]
import exp010  # noqa: E402
from lvl import stage2  # noqa: E402
from lvl.data import Gt  # noqa: E402
from lvl import score  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES = HERE / "results"
DROPPED = {"n": 0}


def _box_preds_guarded(ctx, ckpt, frames, thr, names):
    """Nhu exp010._box_preds, nhung bo du doan co chi so lop >= so lop (o "khong co vat" cua dau phan lop 7 + 1) — model gan nhu
    chua hoc tra ve chi so 7 -> IndexError (v1.2, 15/10). Dem so bi bo vao DROPPED. EXP-010 khong gap (model da hoc)."""
    det = exp010.sm.RFDetrBox(ckpt, threshold=thr)
    out = []
    for f in frames:
        dets = det(exp010.sm.load_rgb(ctx.meta[f][2]))
        ok = [d for d in dets if d[2] < len(names)]
        DROPPED["n"] += len(dets) - len(ok)
        for c in set(d[2] for d in ok):
            for b, s, k in exp010.sm.nms_boxes([d for d in ok if d[2] == c], exp010.C["box"]["nms_iou"]):
                out.append({"frame_id": f, "class_id": names[k], "box": list(b), "score": s})
    return out


exp010._box_preds = _box_preds_guarded                       # choose_threshold cua exp010 goi qua ten module -> dung ban co chan


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def nested_levels(ctx, train, levels, seed):
    """Moi lop: thu tu don vi ngau nhien (seed) -> khung xep theo thu tu don vi; muc k lay khung dau tien toi khi >= k khung co lop.
    Cung thu tu cho moi k -> long nhau. Khung sach theo clean_ratio, cung thu tu ngau nhien."""
    rng = random.Random(seed)
    ann = ctx.ann
    order = {}
    for c in ctx.classes:
        units = sorted({a["unit"] for f in train for a in ann.get(f, []) if a["class_id"] == c})
        rng.shuffle(units)
        rank = {u: i for i, u in enumerate(units)}
        fs = sorted({f for f in train for a in ann.get(f, []) if a["class_id"] == c},
                    key=lambda f: (min(rank[a["unit"]] for a in ann[f] if a["class_id"] == c), f))
        order[c] = fs
    clean = sorted(f for f in train if not ann.get(f))
    rng.shuffle(clean)
    out = {}
    for k in levels:
        fr, info = set(), {}
        for c in ctx.classes:
            take = order[c][:k]
            fr |= set(take)
            info[c] = {"frames": len(take), "capped": len(order[c]) < k,
                       "units": len({a["unit"] for f in take for a in ann[f] if a["class_id"] == c})}
        n_clean = round(len(fr) * C["clean_ratio"] / (1 - C["clean_ratio"]))
        fr |= set(clean[:n_clean])
        out[k] = {"frames": sorted(fr), "per_class": info, "n_clean": min(n_clean, len(clean))}
    for a, b in zip(levels, levels[1:]):
        assert set(out[a]["frames"]) <= set(out[b]["frames"]), "muc khong long nhau"
    return out


def write_coco(ctx, frames, out):
    """Thu muc kieu Roboflow (train = muc k, valid = train-val EXP-010) — cung danh muc 7 lop nhu EXP-010."""
    cats = [{"id": i + 1, "name": c, "supercategory": "defect"} for i, c in enumerate(ctx.classes)]
    cid = {c: i + 1 for i, c in enumerate(ctx.classes)}
    for split, fs in (("train", frames), ("valid", None)):
        d = out / split
        if split == "valid":
            src = ctx.cache / "box" / "valid"                       # train-val EXP-010 (da dung) — chep json, lien ket anh
            d.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / "_annotations.coco.json", d / "_annotations.coco.json")
            for p in src.glob("*.png"):
                if not (d / p.name).exists():
                    os.link(p, d / p.name)
            continue
        d.mkdir(parents=True, exist_ok=True)
        imgs, anns = [], []
        for k, f in enumerate(sorted(fs), 1):
            w, h, p = ctx.meta[f]
            name = f + Path(p).suffix
            if not (d / name).exists():
                try:
                    os.link(p, d / name)
                except OSError:
                    shutil.copyfile(p, d / name)
            imgs.append({"id": k, "file_name": name, "width": w, "height": h})
            for a in ctx.ann.get(f, []):
                x, y, bw, bh = a["bbox"]
                anns.append({"id": len(anns) + 1, "image_id": k, "category_id": cid[a["class_id"]], "bbox": [x, y, bw, bh],
                             "area": bw * bh, "iscrowd": 0})
        (d / "_annotations.coco.json").write_text(json.dumps({"images": imgs, "annotations": anns, "categories": cats}), encoding="utf-8")


def train_level(ctx, data_dir, out_dir, seed, epochs):
    import rfdetr
    import torch
    if (out_dir / "checkpoint_best_total.pth").exists():
        return {"skipped": "da co"}
    blk = exp010._pretrain(exp010.C["box"]["weights_key"])
    stage2.check_pretrain(ctx.store, blk, client_project=False)
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    B = C["box"]
    m = rfdetr.RFDETRSmall(pretrain_weights=str(ROOT / blk["weights"]))
    m.train(dataset_dir=str(data_dir), output_dir=str(out_dir), epochs=epochs, batch_size=B["batch_size"],
            grad_accum_steps=B["grad_accum_steps"], lr=B["lr"], num_workers=B["num_workers"], tensorboard=False, seed=seed)
    out = {"seconds": round(time.time() - t0, 1), "vram_reserved_mb": round(torch.cuda.max_memory_reserved() / 2**20)}
    free_vram()
    return out


def free_vram():
    """Tra VRAM giua cac lan train / cham trong cung tien trinh (bai hoc EXP-010 14/10: VRAM tran sang shared -> cham ~6x; Andy #425)."""
    import gc
    import torch
    gc.collect()
    torch.cuda.empty_cache()


def eval_trainval(ctx, data, ckpt):
    """v1.2: cham CA HAI checkpoint_best_regular + checkpoint_best_ema tren train-val, chon ban F1 cao hon (van chon tren train-val,
    khong gold). Ly do (V0 15/10): o muc nho rfdetr luu checkpoint_best_total = EMA epoch 0 (gan nhu chua train) -> k10 = k20 y het."""
    choice = {}
    for kind in ("regular", "ema"):
        p = Path(ckpt).parent / f"checkpoint_best_{kind}.pth"
        if p.exists():
            r = _eval_one(ctx, data, p)
            choice[kind] = r
    best = max(choice, key=lambda k: (choice[k]["aggregate"]["f1"] or 0, k == "regular"))
    out = dict(choice[best])
    out["checkpoint_choice"] = {"chosen": best, **{k: {"f1": v["aggregate"]["f1"], "threshold": v["threshold"]} for k, v in choice.items()}}
    return out


def _eval_one(ctx, data, ckpt):
    """Nguong chon tren train-val (nhu EXP-010) -> F1 co xet lop, gop + theo lop, tai nguong do."""
    DROPPED["n"] = 0
    names = exp010._names(ckpt)
    t, sweep = exp010.choose_threshold(ctx, data, ckpt, names)
    fr = {f: f for f in data["trainval"]}
    gts = [Gt(f, tuple(a["bbox"]), a["class_id"], a["unit"]) for f in fr for a in ctx.ann.get(f, [])]
    P = [score.Pred(d["frame_id"], tuple(d["box"]), d["class_id"], d["score"])
         for d in exp010._box_preds(ctx, ckpt, list(fr), t, names)]
    per = {}
    for c in ctx.classes:
        g_c = [g for g in gts if g.label == c]
        per[c] = exp010._f1_of(exp010._class_aware_counts(fr, [p for p in P if p.label == c], g_c, [c], exp010.C["score"]["iou"]))
        per[c]["n_gold_trainval"] = len(g_c)
    agg = exp010._f1_of(exp010._class_aware_counts(fr, P, gts, ctx.classes, exp010.C["score"]["iou"]))
    free_vram()
    return {"threshold": t, "aggregate": agg, "per_class": per, "dropped_no_object_preds": DROPPED["n"],
            "note": "nguong chon tren chinh train-val (lac quan nhu nhau o moi muc — so sanh giua cac muc, khong phai so tuyet doi)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    ctx = exp010.Ctx(a.dry)
    data = json.loads((HERE / C["exp010_data"]).resolve().read_text(encoding="utf-8"))
    if a.dry:
        data = dict(data, trainval=data["trainval"][:12])
    levels = C["dry"]["levels"] if a.dry else C["levels"]
    seeds = C["dry"]["seeds"] if a.dry else C["seeds"]
    epochs = C["dry"]["epochs"] if a.dry else C["box"]["epochs"]
    tag = "dry" if a.dry else "full"
    run = ROOT / "runs" / C["exp"] / tag
    cache = ctx.store.root / "cache" / C["exp"] / tag
    gold = set((E10 / exp010.C["gold_frames"]).resolve().read_text(encoding="utf-8").split())
    out = {"levels": {}, "c0": {}}
    for s in seeds:
        lv = nested_levels(ctx, data["train"], levels, s)
        allf = set().union(*(set(v["frames"]) for v in lv.values()))
        out["c0"][s] = {"subset_of_exp010_train": allf <= set(data["train"]), "x_trainval": len(allf & set(data["trainval"])),
                        "x_gold": len(allf & gold), "nested": True}
        if not out["c0"][s]["subset_of_exp010_train"] or out["c0"][s]["x_trainval"] or out["c0"][s]["x_gold"]:
            raise SystemExit(f"C0 HONG: {out['c0'][s]}")
        for k in levels:
            key = f"k{k}_s{s}"
            d = cache / key
            write_coco(ctx, lv[k]["frames"], d)
            tr = train_level(ctx, d, run / key, s, epochs)
            ev = eval_trainval(ctx, data, run / key / "checkpoint_best_total.pth")
            out["levels"][key] = {"k": k, "seed": s, "n_frames": len(lv[k]["frames"]), "n_clean": lv[k]["n_clean"],
                                  "per_class_sample": lv[k]["per_class"], "train": tr, "trainval": ev}
            _write(f"curve_{tag}.json", out)


if __name__ == "__main__":
    main()
