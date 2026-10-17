"""LVL-EXP-023 — so AUROC 3 nhanh B2c voi B2a / B2b (EXP-022) bang bootstrap GHEP CAP theo physical_unit_id (2.000 lan, seed 0).
Ghi results/compare_bootstrap.json. Chay: python experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/compare.py"""
import json
import random
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E22 = ROOT / "experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/results"
ARMS = {"B2a crop": E22 / "crop", "B2b bgfill": E22 / "bgfill", "B2c-1 crop_gray": HERE / "results/crop_gray",
        "B2c-2 crop_green": HERE / "results/crop_green", "B2c-3 crop_green_clahe": HERE / "results/crop_green_clahe"}


def load(p):
    return {json.loads(l)["image_id"]: json.loads(l) for l in (p / "drafts_train_dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}


def main():
    man = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))}
    D = {k: load(p) for k, p in ARMS.items()}
    ids = sorted(set.intersection(*[set(v) for v in D.values()]))
    y = np.array([man[i]["label"] == "anomaly" for i in ids])
    S = {k: np.array([D[k][i]["score_knn"] for i in ids]) for k in D}
    groups = {}
    for n, i in enumerate(ids):
        groups.setdefault(man[i]["physical_unit_id"], []).append(n)
    keys = list(groups)
    rng = random.Random(0)
    boots = []
    for _ in range(2000):
        idx = [n for u in (rng.choice(keys) for _ in keys) for n in groups[u]]
        if len(set(y[idx])) == 2:
            boots.append({k: roc_auc_score(y[idx], s[idx]) for k, s in S.items()})
    res = {"n_images": len(ids), "auroc": {k: round(float(roc_auc_score(y, s)), 4) for k, s in S.items()}, "paired_diff": {}}
    for k in [a for a in ARMS if a.startswith("B2c")]:
        for base in ("B2a crop", "B2b bgfill"):
            d = np.sort([b[k] - b[base] for b in boots])
            res["paired_diff"][f"{k} - {base}"] = {"mean": round(float(d.mean()), 4), "ci95": [round(float(d[int(0.025 * len(d))]), 4),
                                                   round(float(d[int(0.975 * len(d)) - 1]), 4)], "p_gt0": round(float((d > 0).mean()), 3)}
    for a, b in (("B2c-2 crop_green", "B2c-1 crop_gray"), ("B2c-3 crop_green_clahe", "B2c-2 crop_green")):
        d = np.sort([x[a] - x[b] for x in boots])
        res["paired_diff"][f"{a} - {b}"] = {"mean": round(float(d.mean()), 4), "ci95": [round(float(d[int(0.025 * len(d))]), 4),
                                            round(float(d[int(0.975 * len(d)) - 1]), 4)], "p_gt0": round(float((d > 0).mean()), 3)}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/compare_bootstrap.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
