"""LVL-EXP-013 v1.0 — duong hoc Stage 2 theo SO LOI doc lap (FID-007 §3.6, §3.7b buoc 9): train RF-DETR Small 7 lop tren
1 / 2 / 5 / 10 don vi (loi vat ly) / lop (long nhau, lay moi khung train cua don vi, 2 seed) tu tap train EXP-010;
cham F1 co xet lop tren TRAIN-VAL EXP-010. Khong gold, khong TEST.
Dung lai ham EXP-012 (cung cong thuc, cung cach cham, cung xuat COCO) — chi doi cach rut mau.
Chay tu goc repo:
  python experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/exp013.py --sample   (chi rut mau, CPU)
  python experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/exp013.py --dry
  python scripts/run_exp.py LVL-EXP-013 -- python experiments/LVL-EXP-013_20261013_STAGE2_LEARNING_CURVE_UNITS/exp013.py
@req SRS-ST1-005 SRS-ST2-004"""
import argparse
import json
import random
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E10 = ROOT / "experiments" / "LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE"
E12 = ROOT / "experiments" / "LVL-EXP-012_20261014_STAGE2_LEARNING_CURVE"
sys.path[:0] = [str(ROOT / "src"), str(E10), str(E12)]
import exp010  # noqa: E402
import exp012  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES = HERE / "results"
assert C["box"] == exp012.C["box"], "cong thuc train phai trung EXP-012 (train_level dung config EXP-012)"


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def unit_levels(ctx, train, levels, seed):
    """Moi lop: thu tu don vi ngau nhien (seed); muc u lay MOI khung train co nhan lop do thuoc u don vi dau.
    Cung thu tu cho moi u -> long nhau. Khung giu moi nhan cua no (khung nhieu lop dem du don vi that).
    Khung sach theo clean_ratio, cung thu tu ngau nhien."""
    rng = random.Random(seed)
    ann = ctx.ann
    units = {}
    for c in ctx.classes:
        us = sorted({a["unit"] for f in train for a in ann.get(f, []) if a["class_id"] == c})
        rng.shuffle(us)
        units[c] = us
    clean = sorted(f for f in train if not ann.get(f))
    rng.shuffle(clean)
    out = {}
    for u in levels:
        fr = set()
        for c in ctx.classes:
            pick = set(units[c][:u])
            fr |= {f for f in train for a in ann.get(f, []) if a["class_id"] == c and a["unit"] in pick}
        info = {c: {"units_target": min(u, len(units[c])), "capped": len(units[c]) < u,
                    "units": len({a["unit"] for f in fr for a in ann[f] if a["class_id"] == c}),
                    "frames": sum(1 for f in fr if any(a["class_id"] == c for a in ann[f]))} for c in ctx.classes}
        n_clean = min(round(len(fr) * C["clean_ratio"] / (1 - C["clean_ratio"])), len(clean))
        fr |= set(clean[:n_clean])
        out[u] = {"frames": sorted(fr), "per_class": info, "n_clean": n_clean}
    for a, b in zip(levels, levels[1:]):
        assert set(out[a]["frames"]) <= set(out[b]["frames"]), "muc khong long nhau"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--sample", action="store_true", help="chi rut mau + kiem C0, khong train (CPU)")
    a = ap.parse_args()
    ctx = exp010.Ctx(a.dry)
    data = json.loads((HERE / C["exp010_data"]).resolve().read_text(encoding="utf-8"))
    if a.dry:
        data = dict(data, trainval=data["trainval"][:12])
    levels = C["dry"]["levels"] if a.dry else C["levels"]
    seeds = C["dry"]["seeds"] if a.dry else C["seeds"]
    epochs = C["dry"]["epochs"] if a.dry else C["box"]["epochs"]
    tag = "sample" if a.sample else ("dry" if a.dry else "full")
    run = ROOT / "runs" / C["exp"] / tag
    cache = ctx.store.root / "cache" / C["exp"] / tag
    gold = set((E10 / exp010.C["gold_frames"]).resolve().read_text(encoding="utf-8").split())
    out = {"levels": {}, "c0": {}}
    for s in seeds:
        lv = unit_levels(ctx, data["train"], levels, s)
        allf = set().union(*(set(v["frames"]) for v in lv.values()))
        units_ok = all(v["per_class"][c]["units"] >= v["per_class"][c]["units_target"] for v in lv.values() for c in ctx.classes)
        out["c0"][s] = {"subset_of_exp010_train": allf <= set(data["train"]), "x_trainval": len(allf & set(data["trainval"])),
                        "x_gold": len(allf & gold), "nested": True, "units_reach_target": units_ok}
        if not out["c0"][s]["subset_of_exp010_train"] or out["c0"][s]["x_trainval"] or out["c0"][s]["x_gold"] or not units_ok:
            raise SystemExit(f"C0 HONG: {out['c0'][s]}")
        for u in levels:
            key = f"u{u}_s{s}"
            rec = {"u": u, "seed": s, "n_frames": len(lv[u]["frames"]), "n_clean": lv[u]["n_clean"],
                   "per_class_sample": lv[u]["per_class"]}
            if not a.sample:
                d = cache / key
                exp012.write_coco(ctx, lv[u]["frames"], d)
                rec["train"] = exp012.train_level(ctx, d, run / key, s, epochs)
                rec["trainval"] = exp012.eval_trainval(ctx, data, run / key / "checkpoint_best_total.pth")
            out["levels"][key] = rec
            _write(f"curve_{tag}.json", out)


if __name__ == "__main__":
    main()
