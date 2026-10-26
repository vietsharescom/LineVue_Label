"""RPT-031 §18 (CONS-043 GPT — "ghep 1-1 lam so chinh"): cham lai du doan EXP-053 da luu bang ghep tam 1-1
(max matching hai phia, canh = touch CA-051) canh ghep tam mot-nhieu. CPU, 0 USD, khong chay lai model.
  python docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/match11.py"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
import exp053 as X  # noqa: E402

s0 = X.s0


def one_to_one(preds, gts):
    """so cap toi da (moi nhap <= 1 vet, moi vet <= 1 nhap) theo touch."""
    if not preds or not gts:
        return 0
    A = np.array([[1.0 if s0.touch(p["box"], g["bbox"]) else 0.0 for g in gts] for p in preds])
    r, c = linear_sum_assignment(-A)
    return int(A[r, c].sum())


def main():
    mf = X.manifest()
    g = X.thuoc("chinh")
    ids = g["images"]
    units = {i: mf[i]["group_id"] for i in ids}
    rng_seed, nb = X.C["seed"], X.C["cham"]["n_boot"]
    out = {}
    for s in X.SOURCES:
        P = X.load_source(s)
        if P is None:
            continue
        per = {}
        for i in ids:
            D = [b for b in g["boxes"][i] if b["kind"] == "defect"]
            cnt = s0.image_counts(P.get(i, []), g["boxes"][i])            # p_n da bo nhap chi cham ignore
            per[i] = {"tp11": one_to_one(s0._valid(P.get(i, [])), D), "p_n": cnt["p_n"], "g_n": cnt["g_n"],
                      "p_hit": cnt["p_hit"], "g_hit": cnt["g_hit"]}
        tot = {k: sum(v[k] for v in per.values()) for k in ("tp11", "p_n", "g_n", "p_hit", "g_hit")}
        us = sorted(set(units.values()))
        by_u = {u: [i for i in ids if units[i] == u] for u in us}
        rng = np.random.default_rng(rng_seed)
        bs = []
        for _ in range(nb):
            rows = [per[i] for u in rng.choice(us, size=len(us), replace=True) for i in by_u[u]]
            t = {k: sum(r[k] for r in rows) for k in ("tp11", "p_n", "g_n")}
            bs.append((t["tp11"] / t["p_n"] if t["p_n"] else 0.0, t["tp11"] / t["g_n"] if t["g_n"] else 0.0))
        bs = np.array(bs)
        ci = lambda k: [round(float(np.percentile(bs[:, k], 2.5)), 3), round(float(np.percentile(bs[:, k], 97.5)), 3)]  # noqa: E731
        p11, r11 = tot["tp11"] / tot["p_n"], tot["tp11"] / tot["g_n"]
        out[s] = {"mot_nhieu": {"p": round(tot["p_hit"] / tot["p_n"], 3), "r": round(tot["g_hit"] / tot["g_n"], 3)},
                  "mot_mot": {"p": round(p11, 3), "r": round(r11, 3), "f1": round(2 * p11 * r11 / (p11 + r11), 3) if p11 + r11 else 0.0,
                              "p_ci95": ci(0), "r_ci95": ci(1)},
                  "tp11": tot["tp11"], "p_n": tot["p_n"], "g_n": tot["g_n"], "vet_cham_mot_nhieu": tot["g_hit"]}
    (HERE / "match11.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for s, v in out.items():
        print(s, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
