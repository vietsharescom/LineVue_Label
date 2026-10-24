"""LVL-EXP-048 (Andy #1530 / #1531): recall theo lop GT1 cho cac cau hinh Qwen bo xac minh (Q3 ban do cu top 3 / 5 vs V1-rank)
— Qwen xep hang lai co lam mat spaced strand (loi cau truc chi ban do bat duoc) khong? CPU, dung lai ham qwen_gt2.
  python scripts/run_exp.py LVL-EXP-048 -- python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/spaced048.py"""
import json
import statistics
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp048 as e48  # noqa: E402

e41 = e48.e41


def main():
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    props = e41._q3_props(ims)
    S3 = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    vals = sorted(S3[f"map:{i}:{k}"] for i in ims for k in range(len(props["map"][i])) if f"map:{i}:{k}" in S3)

    def srank(s):
        return float(np.searchsorted(vals, s, side="right")) / len(vals)

    def lst(i):
        return [{**p, "v1": (p["rank_pct"] + srank(S3.get(f"map:{i}:{k}", 0.0))) / 2} for k, p in enumerate(props["map"][i])]
    sets = {}
    for K in (3, 5):
        sets[f"ban do cu top{K}"] = {i: lst(i)[:K] for i in ims}
        sets[f"ban do cu + Qwen V1-rank top{K}"] = {i: sorted(lst(i), key=lambda p: -p["v1"])[:K] for i in ims}
    sets["GPT S2"] = {i: props["gpt"][i] for i in ims}
    n = {}
    for i in ims:
        for g in gold.get(i, []):
            n[str(g["class_id"])] = n.get(str(g["class_id"]), 0) + 1
    out = {}
    for nm, P in sets.items():
        hit = {}
        for i in ims:
            Gi = gold.get(i, [])
            m = {b for _, b, _ in rs._match(P[i], [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN)}
            for j, g in enumerate(Gi):
                hit[str(g["class_id"])] = hit.get(str(g["class_id"]), 0) + int(j in m)
        out[nm] = {c: round(hit.get(c, 0) / v, 4) for c, v in n.items()}
    e41._write(HERE / "results" / "spaced_q3.json", {"n_by_class": n, "recall_by_class_GT1": out})
    cls = sorted(n, key=lambda c: -n[c])
    L = ["| Cấu hình | " + " | ".join(f"{c} ({n[c]})" for c in cls) + " |", "|---|" + "---|" * len(cls)]
    for nm, v in out.items():
        L.append(f"| {nm} | " + " | ".join(str(v[c]) for c in cls) + " |")
    (HERE / "results" / "spaced_q3.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main()
