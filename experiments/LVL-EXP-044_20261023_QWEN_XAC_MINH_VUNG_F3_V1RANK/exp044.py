"""LVL-EXP-044 — FID-017 v1.2 §3.9 F8.1 (luat o FID): Qwen xac minh vung tren de xuat ban do F3 (EXP-046 cau hinh chon),
luat V1-rank ghi truoc. Lan nay CHI gold v1 dev (F8.5 chua co) -> "dev gold v1 lan N", khong ket luan.
  qwen_gpu : K-81b tai lap s tren 20 o Q0 -> Qwen NF4 1 forward / de xuat (top 10 / anh) -> runs/LVL-EXP-044/qwen.jsonl
  score    : map_top3 vs v1rank_top3 (chinh) + K = 5 + cong s >= t + chi s -> decide_cascade -> results/f81.json + f81.md
  python scripts/run_exp.py LVL-EXP-044 -- python experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/exp044.py <buoc>"""
import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-044"
RES = HERE / "results"
PROPS = ROOT / "runs" / "LVL-EXP-046" / "proposals_S4_two_tier_nolf.json"
OUT = RUNS / "qwen.jsonl"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _props():
    d = json.loads(PROPS.read_text(encoding="utf-8"))
    return d["config"], d["proposals"]


def qwen_gpu():
    from PIL import Image

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    cfg, P = _props()
    mf = e41.manifest()
    q0 = json.loads((e41.RUNS / e41.Q0_ITEMS).read_text(encoding="utf-8"))["items"][:20]
    old = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q0Q) if r["variant"] == "M" and e41._qnorm(r.get("quant")) == "nf4"}
    done = {r["key"] for r in e41._jl(OUT)}
    model, proc, load_s = vlm_run.load(e41.C, e41.C["models"][0]["key"])
    text = e41.Q0_PROMPTS["M"]

    def s_of(im, it):
        lp, _, sec = e41._yesno_fast(model, proc, e41._q0_image(im, it, "M"), text)
        ly = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["yes"]))
        ln = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["no"]))
        return qv.yes_no_score(ly, ln), sec
    try:
        rep = []
        for it in q0:                                                  # K-81b
            im = Image.open(ROOT / e41.C["data"]["root"] / mf[it["image_id"]]["path"]).convert("RGB")
            rep.append(abs(s_of(im, it)[0] - old[it["key"]]))
        k81b = {"n": len(rep), "max_abs": round(max(rep), 6), "pass": max(rep) <= 1e-3}
        print("K-81b", k81b, flush=True)
        RES.mkdir(exist_ok=True)
        (RES / "k81b.json").write_text(json.dumps(k81b) + "\n", encoding="utf-8", newline="\n")
        if not k81b["pass"]:
            raise SystemExit("K-81b FAIL: s khong tai lap — dung")
        RUNS.mkdir(parents=True, exist_ok=True)
        with OUT.open("a", encoding="utf-8") as fh:
            for i, L in P.items():
                im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")
                W, H = im.size
                for k, p in enumerate(L):
                    key = f"{i}:{k}"
                    if key in done or p["box"][2] <= 0 or p["box"][3] <= 0:
                        continue
                    it = {"box": p["box"], "crop": list(qv.square_crop(p["box"], W, H, mult=4.0, lo=128, hi=640))}
                    s, sec = s_of(im, it)
                    fh.write(json.dumps({"key": key, "image_id": i, "rank": k, "box": p["box"], "map_score": p["score"],
                                         "map_rank_pct": p["rank_pct"], "s": s, "sec": sec, "quant": "nf4",
                                         "model": e41.C["models"][0]["hf_id"], "prompt_sha256": e41._sha(text),
                                         "proposals": str(PROPS.relative_to(ROOT)), "map_config": cfg, "at": _now()},
                                        ensure_ascii=False) + "\n")
                    fh.flush()
    finally:
        del model, proc
        vlm_run.release()
    print("qwen_gpu xong", flush=True)


def score():
    import statistics

    import numpy as np

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    cfg_name, P = _props()
    ims, images, units, gold = e41._ladder_ctx()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    rows = {r["key"]: r for r in e41._jl(OUT)}
    need = [f"{i}:{k}" for i, L in P.items() for k, p in enumerate(L) if p["box"][2] > 0 and p["box"][3] > 0]
    if any(k not in rows for k in need):
        raise SystemExit(f"thieu {sum(k not in rows for k in need)} o — chay qwen_gpu")
    allr = [rows[k] for k in need]
    srt = sorted(r["s"] for r in allr)
    srank = {r["key"]: float(np.searchsorted(srt, r["s"], side="right")) / len(srt) for r in allr}
    t = statistics.median(srt) if srt else 0.0

    def lst(i):
        return [{**p, "class_id": "_region", "s": rows[f"{i}:{k}"]["s"], "s_rank": srank[f"{i}:{k}"],
                 "v1": (p["rank_pct"] + srank[f"{i}:{k}"]) / 2} for k, p in enumerate(P.get(i, []))
                if f"{i}:{k}" in rows]
    cfg = {}
    for K in (3, 5):
        cfg[f"map_top{K}"] = {i: lst(i)[:K] for i in ims}
        cfg[f"v1rank_top{K}"] = {i: sorted(lst(i), key=lambda p: -p["v1"])[:K] for i in ims}
    cfg["gate_s_t_top3"] = {i: sorted([p for p in lst(i) if p["s"] >= t], key=lambda p: -p["s"])[:3] for i in ims}
    cfg["s_only_top3"] = {i: sorted(lst(i), key=lambda p: -p["s"])[:3] for i in ims}
    good = [i for i in ims if str(images[i]).lower() == "good"]
    res = {}
    for n, Pc in cfg.items():
        r = e41._prf(Pc, gb, ims)
        r["fp_on_good_images"] = sum(len(Pc.get(i, [])) for i in good)
        res[n] = r
    pairs = {"K3 (CHINH)": ("map_top3", "v1rank_top3"), "K5": ("map_top5", "v1rank_top5"),
             "gate_s_t": ("map_top3", "gate_s_t_top3"), "s_only": ("map_top3", "s_only_top3")}
    dec = {}
    for nm, (a, b) in pairs.items():
        d = e41._paired_delta(cfg[a], cfg[b], gb, ims, units)
        dec[nm] = {**d, "decision": qv.decide_cascade(d["dP"]["obs"], d["dP"]["ci95"], d["dF1"]["ci95"])}
    items_u, items_map, items_v1 = [], [], []
    for i in ims:
        L = lst(i)
        m = {a for a, _, _ in rs._match(L, gb.get(i, []), rs.IOU_MAIN)}
        items_u += [(units[i], int(k in m), p["s"]) for k, p in enumerate(L)]
        items_map += [(units[i], int(k in m), p["rank_pct"]) for k, p in enumerate(L)]
        items_v1 += [(units[i], int(k in m), p["v1"]) for k, p in enumerate(L)]
    ranking = {"map_score": qv.auroc_ci(items_map, seed=44), "map_plus_qwen_v1": qv.auroc_ci(items_v1, seed=44),
               "delta_v1_minus_map": qv.auroc_delta_ci(dict(enumerate(items_map)), dict(enumerate(items_v1)), seed=44),
               "delta_qwen_minus_map": qv.auroc_delta_ci(dict(enumerate(items_map)), dict(enumerate(items_u)), seed=44)}
    lost = {}
    for i in ims:
        Gm = {j for _, j, _ in rs._match(cfg["map_top3"][i], gb.get(i, []), rs.IOU_MAIN)}
        Gq = {j for _, j, _ in rs._match(cfg["v1rank_top3"][i], gb.get(i, []), rs.IOU_MAIN)}
        for j in Gm - Gq:
            lost[gb[i][j]["class_id"]] = lost.get(gb[i][j]["class_id"], 0) + 1
    secs = sorted(r["sec"] for r in allr)
    out = {"scored_at": _now(), "map_config": cfg_name, "tap": "gold v1 dev (F8.5 CHUA CO) — KHONG ket luan (EXP-044 §0)",
           "n_proposals": len(allr), "images_with_proposals": sum(1 for i in ims if P.get(i)),
           "t_median_s": round(t, 6), "configs": res, "pairs": dec, "decision_main_dev": dec["K3 (CHINH)"]["decision"],
           "auroc_s_on_proposals": qv.auroc_ci(items_u, seed=44) if len({y for _, y, _ in items_u}) == 2 else None,
           "ranking_auroc_on_proposals": ranking, "gold_lost_v1rank_vs_map_K3": lost, "sec_per_crop_median": secs[len(secs) // 2] if secs else None}
    e41._write(RES / "f81.json", out)
    L = [f"Bản đồ: {cfg_name} · {len(allr)} đề xuất / {out['images_with_proposals']} ảnh · t = {out['t_median_s']}",
         "| Cấu hình | Nháp | TP | P | R | F1 | Nháp / 5 Good |", "|---|---|---|---|---|---|---|"]
    L += [f"| {n} | {r['n']} | {r['tp']} | {r['p']} | {r['r']} | {r['f1']} | {r['fp_on_good_images']} |" for n, r in res.items()]
    L += ["", "| Cặp | ΔP [KTC] | ΔR [KTC] | ΔF1 [KTC] | Quyết (dev) |", "|---|---|---|---|---|"]
    L += [f"| {n} | {d['dP']['obs']} {d['dP']['ci95']} | {d['dR']['obs']} {d['dR']['ci95']} | {d['dF1']['obs']} {d['dF1']['ci95']} | "
          f"{d['decision']} |" for n, d in dec.items()]
    L += ["", f"AUROC s trên đề xuất: {out['auroc_s_on_proposals']} · vết mất (V1-rank so bản đồ, K = 3): {lost}",
          f"AUROC xếp hạng trên {len(allr)} đề xuất: map {ranking['map_score']['auroc']} {ranking['map_score']['ci95']} · "
          f"map + Qwen (V1) {ranking['map_plus_qwen_v1']['auroc']} {ranking['map_plus_qwen_v1']['ci95']} · "
          f"Δ(V1 − map) {ranking['delta_v1_minus_map']} · Δ(Qwen − map) {ranking['delta_qwen_minus_map']}"]
    (RES / "f81.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["qwen_gpu", "score"])
    {"qwen_gpu": qwen_gpu, "score": score}[ap.parse_args().step]()
