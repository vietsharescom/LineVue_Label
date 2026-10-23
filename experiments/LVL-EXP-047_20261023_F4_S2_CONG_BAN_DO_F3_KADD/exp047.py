"""LVL-EXP-047 — FID-017 v1.2 §3.4 F4 + §3.8 "F4 K_add tren dev" (luat o FID): GPT S2 (cache EXP-038, 0 USD) + ban do
F3 S4 hai tang (EXP-046) gop bang src/lvl/fuse.py, K_add ∈ {0, 1, 2, 3}; doi chieu gop voi ban do cu (Q3 "E1 hop").
CPU, khong goi model / API.
  python scripts/run_exp.py LVL-EXP-047 -- python experiments/LVL-EXP-047_20261023_F4_S2_CONG_BAN_DO_F3_KADD/exp047.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

RES = HERE / "results"
F3 = ROOT / "runs" / "LVL-EXP-046" / "proposals_S4_two_tier_nolf.json"
F3_RES = ROOT / "experiments" / "LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0" / "results" / "f3.json"
MAP_SRC, S2_SRC = {"S3", "S4", "S5"}, {"S1", "S2"}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main():
    import numpy as np

    from lvl import anomaly_region as ar
    from lvl import fuse
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    _, ann, _ = e41.gold_dev()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    srcs = {}
    for a in ann:
        srcs.setdefault(a["image_id"], []).append(set(a["provenance"].get("candidate_sources") or []))
    s2 = e41._s2_preds(ims)
    f3 = json.loads(F3.read_text(encoding="utf-8"))["proposals"]
    old = e41._q3_props(ims)["map"]                                    # ban do cu: S3–S5 hop + NMS theo rank_pct, top 10
    good = [i for i in ims if str(images[i]).lower() == "good"]

    def recall_sub(P, pred):
        tp = n = 0
        for i in ims:
            G = gb.get(i, [])
            m = {b for _, b, _ in rs._match(P.get(i, []), G, rs.IOU_MAIN)}
            for j in range(len(G)):
                if pred(srcs[i][j]):
                    n += 1
                    tp += j in m
        return round(tp / n, 4) if n else None, n
    cfgs, logs = {"S2": {i: [{"box": b["box"]} for b in s2.get(i, [])] for i in ims}}, {}
    for name, M in (("F3", f3), ("old_map", old)):
        for k in (0, 1, 2, 3):
            key = f"S2+{name}_K{k}"
            cfgs[key], L = {}, []
            for i in ims:
                fused, log = fuse.add_map([{"box": b["box"]} for b in s2.get(i, [])],
                                          [{"box": p["box"], "score": p.get("score")} for p in M.get(i, [])], k)
                cfgs[key][i] = fused
                L.append(log)
            logs[key] = {f: int(sum(x[f] for x in L)) for f in L[0]}
    res = {}
    for n, P in cfgs.items():
        r = e41._prf(P, gb, ims)
        r["fp_on_5_good"] = sum(len(P[i]) for i in good)
        r["recall_gold_not_from_S1S2"], r["n_gold_not_from_S1S2"] = recall_sub(P, lambda s: not (s & S2_SRC))
        r["recall_gold_not_from_map"], r["n_gold_not_from_map"] = recall_sub(P, lambda s: not (s & MAP_SRC))
        if n in logs:
            r["fuse_log"] = logs[n]
        res[n] = r
    pairs = {k: e41._paired_delta(cfgs["S2"], cfgs[k], gb, ims, units) for k in cfgs if k != "S2"}
    # FP them tren 114 anh Good kiem rieng (S2 khong co tren tap nay -> chi phan ban do them, can tren)
    f3r = json.loads(F3_RES.read_text(encoding="utf-8"))
    cal = f3r["calibration"]["per_source"]["S4"]
    mf = e41.manifest()
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_patchcore.npz", allow_pickle=True)
    mp = dict(zip(list(z["ids"]), z["maps"]))
    held = set((ROOT / "experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/results/heldout_good.txt")
               .read_text(encoding="utf-8").split())
    tg = [i for i in mp if mf[i]["label"] == "good" and i not in set(ims) and i not in held]
    nb = []
    for i in tg:
        nb.append(len(ar.propose(mp[i], e41._cable_mask(i), mf[i]["width"], mf[i]["height"], cal, top_k=10)["boxes"]))
    nb = np.array(nb)
    fp_good = {f"K{k}": round(float(np.mean(np.minimum(nb, k))), 4) for k in (0, 1, 2, 3)}
    out = {"scored_at": _now(), "n_images": len(ims), "configs": res, "pairs_vs_S2": pairs,
           "map_added_fp_per_good_image_114": fp_good, "n_test_good": len(tg),
           "note": "dev gold v1 (vet gold sinh tu S1 / S2 / ban do cu — vong tron CA-044); chon K_add tren dev, khong tuyen bo thang"}
    RES.mkdir(exist_ok=True)
    e41._write(RES / "f4.json", out)
    L = ["| Cấu hình | Nháp | TP | P | R | F1 | ΔF1 so S2 [KTC] | R vết không từ S1/S2 | R vết không từ bản đồ | Nháp / 5 Good |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        d = pairs.get(n)
        L.append(f"| {n} | {r['n']} | {r['tp']} | {r['p']} | {r['r']} | {r['f1']} | "
                 f"{(str(d['dF1']['obs']) + ' ' + str(d['dF1']['ci95'])) if d else '(mốc)'} | {r['recall_gold_not_from_S1S2']} "
                 f"(n {r['n_gold_not_from_S1S2']}) | {r['recall_gold_not_from_map']} (n {r['n_gold_not_from_map']}) | "
                 f"{r['fp_on_5_good']} |")
    L.append(f"\nBản đồ F3 thêm FP / ảnh Good trên {len(tg)} ảnh good kiểm riêng (cận trên, chỉ phần bản đồ): {fp_good}")
    (RES / "f4.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    main()
