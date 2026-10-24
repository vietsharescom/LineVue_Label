"""LVL-EXP-048 — RPT-025 C7 (Andy #1493): cham lai MOI nguon da do tren "gold v1 + vet Andy xac nhan" (EXP-045 F8.4).
Do nhay dev — KHONG sua gold v1 (QD 86). CPU, khong goi model / API.
  Thuoc: gold_v1 (goc) · A = gold_v1 + muc real_defect / loi_chua_ghi (box cua muc audit) · A_sens = A bo 19 muc loi_chua_ghi
         nam trong box gold (IoA >= 0,5) · B = A + muc gold_co_box_lech / uncertain la VUNG BO QUA (du doan IoA >= 0,5 voi
         vung bo qua, chua ghep -> khong TP, khong FP)
  python scripts/run_exp.py LVL-EXP-048 -- python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/exp048.py"""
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
E45 = ROOT / "runs" / "LVL-EXP-045"
F45 = ROOT / "experiments" / "LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1" / "results" / "f84.json"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rulers(ims, gold):
    items = {t["audit_id"]: t for t in json.loads((E45 / "audit_items.json").read_text(encoding="utf-8"))["items"]}
    res = json.loads((E45 / "audit_result.json").read_text(encoding="utf-8"))["items"]
    incons = set(json.loads(F45.read_text(encoding="utf-8"))["consistency"]["loi_chua_ghi_inside_gold_box_ioa_0.5"])
    g0 = {i: [{"bbox": g["bbox"]} for g in gold.get(i, [])] for i in ims}
    add = [(k, t) for k, t in items.items() if res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi"]
    ign = [(k, t) for k, t in items.items() if res[k]["real_kind"] == "gold_co_box_lech" or res[k]["verdict"] == "uncertain"]

    def plus(sel):
        out = {i: list(v) for i, v in g0.items()}
        for _, t in sel:
            out[t["image_id"]].append({"bbox": t["box"], "audit": True})
        return out
    R = {"gold_v1": (g0, {}), "A": (plus(add), {}), "A_sens": (plus([x for x in add if x[0] not in incons]), {}),
         # A_strict (Andy #1498, chon SAU khi xem so — chi do nhay): A_sens bo vet them co dien tich < 1.500 px²
         "A_strict": (plus([x for x in add if x[0] not in incons and x[1]["box"][2] * x[1]["box"][3] >= 1500]), {})}
    igb = {}
    for _, t in ign:
        igb.setdefault(t["image_id"], []).append(t["box"])
    R["B"] = (R["A"][0], igb)
    meta = {"n_gold_v1": sum(len(v) for v in g0.values()), "n_added_A": len(add), "n_added_A_sens": len(add) - len(incons & {k for k, _ in add}),
            "n_added_A_strict": sum(1 for k, t in add if k not in incons and t["box"][2] * t["box"][3] >= 1500),
            "n_ignore_B": len(ign)}
    return R, meta


def prf(P, G, IG, ims):
    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    tp = fp = fn = 0
    for i in ims:
        Pi = [p for p in P.get(i, []) if p["box"][2] > 0 and p["box"][3] > 0]
        m = rs._match(Pi, G.get(i, []), rs.IOU_MAIN)
        mp = {a for a, _, _ in m}
        tp += len(m)
        fn += len(G.get(i, [])) - len(m)
        fp += sum(1 for k, p in enumerate(Pi) if k not in mp and not any(qv.ioa(p["box"], b) >= 0.5 for b in IG.get(i, [])))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "p": round(p, 4), "r": round(r, 4), "f1": round(2 * p * r / (p + r), 4) if p + r else 0.0}


def sources(ims, images):
    import numpy as np

    from lvl import fuse
    out = {}
    for b, v in e41._ladder_bacs(ims, images).items():
        out[f"Qwen {b}"] = v["preds"]
    for b in sorted({r["bac"] for r in e41._jl(e41.RUNS / e41.QS2Q)}):
        pp = e41._pp_qs2(b, ims)
        if pp:
            out[f"Qwen {b}"] = {i: pp[i]["boxes"] for i in ims}
    out["GPT S2"] = {i: [{"box": p["box"]} for p in v] for i, v in e41._s2_preds(ims).items()}
    heat = e41._heat_preds(ims)
    out["Ban do cu top3"] = {i: e41._nms([p for s in e41.HEAT for p in heat[s][i]], key=lambda p: -p["rank_pct"])[:3] for i in ims}
    f3 = json.loads((ROOT / "runs/LVL-EXP-046/proposals_S4_two_tier_nolf.json").read_text(encoding="utf-8"))["proposals"]
    out["Ban do F3 top3"] = {i: f3.get(i, [])[:3] for i in ims}
    out["S2 + F3 K_add1"] = {i: fuse.add_map(out["GPT S2"][i], f3.get(i, []), 1)[0] for i in ims}
    rows = {r["key"]: r for r in e41._jl(ROOT / "runs/LVL-EXP-044/qwen.jsonl")}
    if rows:
        srt = sorted(r["s"] for r in rows.values())
        v1 = {}
        for i in ims:
            L = [(p, (p["rank_pct"] + float(np.searchsorted(srt, rows[f"{i}:{k}"]["s"], side="right")) / len(srt)) / 2)
                 for k, p in enumerate(f3.get(i, [])) if f"{i}:{k}" in rows]
            v1[i] = [p for p, _ in sorted(L, key=lambda x: -x[1])[:3]]
        out["V1-rank top3 (F3 + Qwen)"] = v1
    return out


def main():
    ims, images, units, gold = e41._ladder_ctx()
    R, meta = rulers(ims, gold)
    S = sources(ims, images)
    table = {s: {r: prf(P, G, IG, ims) for r, (G, IG) in R.items()} for s, P in S.items()}
    pairs = {}
    for a, b in (("GPT S2", "Qwen A11_vote2"), ("GPT S2", "Qwen A3"), ("Ban do F3 top3", "V1-rank top3 (F3 + Qwen)"),
                 ("GPT S2", "S2 + F3 K_add1")):
        if a in S and b in S:
            pairs[f"{b} − {a}"] = {r: e41._paired_delta(S[a], S[b], {i: [{"bbox": g["bbox"], "class_id": "_"} for g in G[i]]
                                                                        for i in ims}, ims, units)["dF1"]
                                   for r, (G, _) in R.items() if r != "B"}
    q1 = {s: {r: v["f1"] for r, v in t.items()} for s, t in table.items() if s.startswith("Qwen QS2")}
    out = {"scored_at": _now(), "rulers": meta, "table": table, "pairs_dF1": pairs, "q1_f1_qs2": q1,
           "bias_note": "chi box cua Qwen A11_vote2 (82 / 82), GPT S2 (17 / 17), ban do cu top 3 (30 / 80) duoc audit -> nguon "
                        "khac chi duoc loi khi box trung vet da xac nhan; thuoc A / B nghieng ve 3 nguon do",
           "note": "do nhay dev gold v1 — khong sua gold v1 (QD 86), khong dung cho cong / so sanh chinh"}
    RES.mkdir(exist_ok=True)
    e41._write(RES / "c7.json", out)
    L = [f"Thước: gold v1 {meta['n_gold_v1']} vết · A +{meta['n_added_A']} · A_sens +{meta['n_added_A_sens']} · "
         f"B = A + {meta['n_ignore_B']} vùng bỏ qua", "",
         "| Nguồn | F1 gold v1 | P · R gold v1 | **F1 A** | P · R A | F1 A_sens | F1 A_strict | F1 B | P B |", "|---|---|---|---|---|---|---|---|---|"]
    for s, t in sorted(table.items(), key=lambda x: -x[1]["A"]["f1"]):
        L.append(f"| {s} | {t['gold_v1']['f1']} | {t['gold_v1']['p']} · {t['gold_v1']['r']} | **{t['A']['f1']}** | "
                 f"{t['A']['p']} · {t['A']['r']} | {t['A_sens']['f1']} | {t['A_strict']['f1']} | {t['B']['f1']} | {t['B']['p']} |")
    L += ["", "| Cặp | ΔF1 gold v1 [KTC] | ΔF1 A [KTC] | ΔF1 A_sens [KTC] | ΔF1 A_strict [KTC] |", "|---|---|---|---|---|"]
    for n, d in pairs.items():
        L.append(f"| {n} | {d['gold_v1']['obs']} {d['gold_v1']['ci95']} | {d['A']['obs']} {d['A']['ci95']} | "
                 f"{d['A_sens']['obs']} {d['A_sens']['ci95']} | {d['A_strict']['obs']} {d['A_strict']['ci95']} |")
    (RES / "c7.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def qwen_gt2():
    """Andy #1525 (QD 105: GT2 = thuoc nhanh Qwen): cham lai MOI cach dung Qwen lam bo xac minh tren gold_v1 / A (= GT2) /
    A_strict — Q3 (ban do cu top 10 + GPT S2, s Qwen da luu EXP-041) va F8.1 (ban do F3, s Qwen da luu EXP-044).
    Luat V1-rank / cong s >= t / chi s nhu FID-017 §3.9 + Q3; luat ba trang thai qv.decide_cascade. CPU, khong goi model."""
    import statistics

    import numpy as np

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    R, meta = rulers(ims, gold)
    R = {k: R[k] for k in ("gold_v1", "A", "A_strict")}
    good = [i for i in ims if str(images[i]).lower() == "good"]

    def srank_of(vals):
        srt = sorted(vals)
        return lambda s: float(np.searchsorted(srt, s, side="right")) / len(srt)

    sets = {}
    # Q3 — ban do cu top 10 (S3-S5 hop + NMS) + GPT S2, s Qwen NF4 (EXP-041 q3_qwen.jsonl)
    props = e41._q3_props(ims)
    S3 = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    t3 = statistics.median(S3[f"map:{i}:{k}"] for i in ims for k in range(len(props["map"][i])) if f"map:{i}:{k}" in S3)
    sr3 = srank_of([S3[f"map:{i}:{k}"] for i in ims for k in range(len(props["map"][i])) if f"map:{i}:{k}" in S3])

    def q3l(i):
        return [{**p, "class_id": "_region", "s": S3.get(f"map:{i}:{k}", 0.0),
                 "v1": (p["rank_pct"] + sr3(S3.get(f"map:{i}:{k}", 0.0))) / 2} for k, p in enumerate(props["map"][i])]
    for K in (3, 5):
        sets[f"Q3 ban do cu top{K}"] = {i: q3l(i)[:K] for i in ims}
        sets[f"Q3 V1-rank top{K}"] = {i: sorted(q3l(i), key=lambda p: -p["v1"])[:K] for i in ims}
    sets["Q3 cong s>=t top3"] = {i: sorted([p for p in q3l(i) if p["s"] >= t3], key=lambda p: -p["s"])[:3] for i in ims}
    sets["Q3 chi s top3"] = {i: sorted(q3l(i), key=lambda p: -p["s"])[:3] for i in ims}
    sets["GPT S2"] = {i: [{**p, "s": S3.get(f"gpt:{i}:{k}", 0.0)} for k, p in enumerate(props["gpt"][i])] for i in ims}
    sets["GPT S2 loc Qwen s>=t"] = {i: [p for p in sets["GPT S2"][i] if p["s"] >= t3] for i in ims}
    # F8.1 — ban do F3 B0 (EXP-046), s Qwen NF4 (EXP-044 qwen.jsonl)
    f3 = json.loads((ROOT / "runs/LVL-EXP-046/proposals_S4_two_tier_nolf.json").read_text(encoding="utf-8"))["proposals"]
    rows = {r["key"]: r["s"] for r in e41._jl(ROOT / "runs/LVL-EXP-044/qwen.jsonl")}
    sr8 = srank_of(list(rows.values()))
    t8 = statistics.median(rows.values())

    def f8l(i):
        return [{**p, "class_id": "_region", "s": rows[f"{i}:{k}"], "v1": (p["rank_pct"] + sr8(rows[f"{i}:{k}"])) / 2}
                for k, p in enumerate(f3.get(i, [])) if f"{i}:{k}" in rows]
    sets["F8.1 ban do F3 top3"] = {i: f8l(i)[:3] for i in ims}
    sets["F8.1 V1-rank top3"] = {i: sorted(f8l(i), key=lambda p: -p["v1"])[:3] for i in ims}
    sets["F8.1 cong s>=t top3"] = {i: sorted([p for p in f8l(i) if p["s"] >= t8], key=lambda p: -p["s"])[:3] for i in ims}
    # QD 112 (Andy #1563 / #1564): de xuat S4 + S5 (EXP-046 §4k), s Qwen NF4 (EXP-044 qwen_s45.jsonl) — co tep moi cham
    S45_P, S45_Q = ROOT / "runs/LVL-EXP-046/proposals_s45_B0_old.json", ROOT / "runs/LVL-EXP-044/qwen_s45.jsonl"
    has45 = S45_Q.exists()
    if has45:
        p45 = json.loads(S45_P.read_text(encoding="utf-8"))["proposals"]
        r45 = {r["key"]: r["s"] for r in e41._jl(S45_Q)}
        sr45 = srank_of(list(r45.values()))
        t45 = statistics.median(r45.values())

        def s45l(i):
            return [{**p, "class_id": "_region", "s": r45[f"{i}:{k}"], "v1": (p["rank_pct"] + sr45(r45[f"{i}:{k}"])) / 2}
                    for k, p in enumerate(p45.get(i, [])) if f"{i}:{k}" in r45]
        for K in (3, 5):
            sets[f"S4+S5 ban do top{K}"] = {i: s45l(i)[:K] for i in ims}
            sets[f"S4+S5 V1-rank top{K}"] = {i: sorted(s45l(i), key=lambda p: -p["v1"])[:K] for i in ims}
        sets["S4+S5 cong s>=t top3"] = {i: sorted([p for p in s45l(i) if p["s"] >= t45], key=lambda p: -p["s"])[:3] for i in ims}
    # Andy #1565: S4 + S5 giu 3 vung / nguon nhu EXP-038 / Q3 (EXP-046 §4l) — s Qwen lay lai theo toa do box tu qwen_s45.jsonl
    S45Q3_P = ROOT / "runs/LVL-EXP-046/proposals_s45q3_B0.json"
    has45q3 = has45 and S45Q3_P.exists()
    if has45q3:
        pq = json.loads(S45Q3_P.read_text(encoding="utf-8"))["proposals"]
        bk = lambda b: tuple(round(x, 2) for x in b)                                  # noqa: E731
        sb = {bk(r["box"]): r["s"] for r in e41._jl(S45_Q)}
        srq = srank_of([sb[bk(p["box"])] for i in ims for p in pq.get(i, [])])

        def s45q(i):
            return [{**p, "class_id": "_region", "s": sb[bk(p["box"])], "v1": (p["rank_pct"] + srq(sb[bk(p["box"])])) / 2}
                    for p in pq.get(i, [])]
        for K in (3, 5):
            sets[f"S4+S5 3vung ban do top{K}"] = {i: s45q(i)[:K] for i in ims}
            sets[f"S4+S5 3vung V1-rank top{K}"] = {i: sorted(s45q(i), key=lambda p: -p["v1"])[:K] for i in ims}
        tq = statistics.median(sb[bk(p["box"])] for i in ims for p in pq.get(i, []))
        sets["S4+S5 3vung cong s>=t top3"] = {i: sorted([p for p in s45q(i) if p["s"] >= tq], key=lambda p: -p["s"])[:3] for i in ims}

    table = {n: {r: {**prf(P, G, IG, ims), "nhap_tren_anh_good": sum(len(P.get(i, [])) for i in good)}
                 for r, (G, IG) in R.items()} for n, P in sets.items()}
    pairs_def = {"Q3 V1-rank K3 (giong luat F8.1)": ("Q3 ban do cu top3", "Q3 V1-rank top3"),
                 "Q3 V1-rank K5": ("Q3 ban do cu top5", "Q3 V1-rank top5"),
                 "Q3 cong s>=t": ("Q3 ban do cu top3", "Q3 cong s>=t top3"),
                 "Q3 chi s": ("Q3 ban do cu top3", "Q3 chi s top3"),
                 "GPT S2 loc Qwen": ("GPT S2", "GPT S2 loc Qwen s>=t"),
                 "F8.1 V1-rank K3 (CHINH FID)": ("F8.1 ban do F3 top3", "F8.1 V1-rank top3"),
                 "F8.1 cong s>=t": ("F8.1 ban do F3 top3", "F8.1 cong s>=t top3"),
                 # muc tieu B (local vs GPT) — chon SAU khi xem so (#1525): chi la do nhay dev, khong phai so sanh chinh
                 "LOCAL Q3 V1-rank top5 − GPT S2": ("GPT S2", "Q3 V1-rank top5"),
                 "LOCAL Q3 V1-rank top3 − GPT S2": ("GPT S2", "Q3 V1-rank top3")}
    if has45:
        pairs_def.update({"S4+S5 V1-rank K3": ("S4+S5 ban do top3", "S4+S5 V1-rank top3"),
                          "S4+S5 V1-rank K5": ("S4+S5 ban do top5", "S4+S5 V1-rank top5"),
                          "S4+S5 cong s>=t": ("S4+S5 ban do top3", "S4+S5 cong s>=t top3")})
    if has45q3:
        pairs_def.update({"S4+S5 3vung V1-rank K3": ("S4+S5 3vung ban do top3", "S4+S5 3vung V1-rank top3"),
                          "S4+S5 3vung V1-rank K5": ("S4+S5 3vung ban do top5", "S4+S5 3vung V1-rank top5"),
                          "S4+S5 3vung cong s>=t": ("S4+S5 3vung ban do top3", "S4+S5 3vung cong s>=t top3")})
    pairs = {}
    for nm, (a, b) in pairs_def.items():
        pairs[nm] = {}
        for r, (G, _) in R.items():
            gb = {i: [{"bbox": g["bbox"], "class_id": "_"} for g in G[i]] for i in ims}
            d = e41._paired_delta(sets[a], sets[b], gb, ims, units)
            pairs[nm][r] = {"dP": d["dP"], "dF1": d["dF1"], "decision": qv.decide_cascade(d["dP"]["obs"], d["dP"]["ci95"], d["dF1"]["ci95"])}
    auc = {}
    for nm, fn in ((("Q3 ban do cu", q3l), ("F8.1 ban do F3", f8l)) + ((("S4+S5 ban do", s45l),) if has45 else ())
                   + ((("S4+S5 3vung", s45q),) if has45q3 else ())):
        auc[nm] = {}
        for r, (G, _) in R.items():
            gb = {i: [{"bbox": g["bbox"]} for g in G[i]] for i in ims}
            it_s, it_m, it_v = [], [], []
            for i in ims:
                L = fn(i)
                m = {a for a, _, _ in rs._match(L, gb.get(i, []), rs.IOU_MAIN)}
                it_s += [(units[i], int(k in m), p["s"]) for k, p in enumerate(L)]
                it_m += [(units[i], int(k in m), p["rank_pct"]) for k, p in enumerate(L)]
                it_v += [(units[i], int(k in m), p["v1"]) for k, p in enumerate(L)]
            ok = len({y for _, y, _ in it_s}) == 2
            auc[nm][r] = {"n": len(it_s), "n_hit": sum(y for _, y, _ in it_s),
                          "qwen_s": qv.auroc_ci(it_s, seed=48) if ok else None,
                          "map": qv.auroc_ci(it_m, seed=48) if ok else None,
                          "map_plus_qwen_v1": qv.auroc_ci(it_v, seed=48) if ok else None,
                          "delta_v1_minus_map": qv.auroc_delta_ci(dict(enumerate(it_m)), dict(enumerate(it_v)), seed=48) if ok else None}
    # QD 106 (Andy #1532): tach F8.1 -> F8.1a Gate (loc s >= t, qv.decide_cascade) · F8.1b Ranking (V1-rank, qv.decide_ranking)
    def spaced_recall(P):
        hit = n = 0
        for i in ims:
            Gi = [g for g in gold.get(i, []) if "spaced" in str(g["class_id"])]
            m = {b for _, b, _ in rs._match(P.get(i, []), [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN)}
            hit += len(m)
            n += len(Gi)
        return hit / n if n else 0.0
    f81 = {}
    srcs81 = [("ban do cu (Q3)", "Q3 ban do cu top3", "Q3 V1-rank top3", "Q3 cong s>=t", "Q3 ban do cu", "Q3 V1-rank K3 (giong luat F8.1)"),
              ("ban do F3 B0", "F8.1 ban do F3 top3", "F8.1 V1-rank top3", "F8.1 cong s>=t", "F8.1 ban do F3", "F8.1 V1-rank K3 (CHINH FID)")]
    if has45:
        srcs81.append(("ban do S4+S5 (QD 112)", "S4+S5 ban do top3", "S4+S5 V1-rank top3", "S4+S5 cong s>=t", "S4+S5 ban do", "S4+S5 V1-rank K3"))
    if has45q3:
        srcs81.append(("ban do S4+S5 3 vung (Q3-style)", "S4+S5 3vung ban do top3", "S4+S5 3vung V1-rank top3", "S4+S5 3vung cong s>=t",
                       "S4+S5 3vung", "S4+S5 3vung V1-rank K3"))
    for src, base_k3, v1_k3, gate, aname, rkname in srcs81:
        for ru in ("A", "gold_v1", "A_strict"):
            ds = round(spaced_recall(sets[v1_k3]) - spaced_recall(sets[base_k3]), 4)
            rk = pairs[rkname][ru]
            f81[f"{src}|{ru}"] = {
                "F8.1a_gate": {"dP": pairs[gate][ru]["dP"], "dF1": pairs[gate][ru]["dF1"], "decision": pairs[gate][ru]["decision"]},
                "F8.1b_ranking": {"dAUROC": auc[aname][ru]["delta_v1_minus_map"], "dF1_K3": rk["dF1"], "d_spaced_recall_GT1": ds,
                                  "decision": qv.decide_ranking(auc[aname][ru]["delta_v1_minus_map"]["ci95"], rk["dF1"]["ci95"], ds)}}
    out = {"scored_at": _now(), "rulers": {k: v for k, v in meta.items() if k != "n_ignore_B"}, "t_q3": round(t3, 6),
           "t_f81": round(t8, 6), "t_s45": round(t45, 6) if has45 else None, "table": table, "pairs": pairs, "auroc": auc, "f81_split": f81,
           "note": "QD 105: A = GT2 la thuoc nhanh Qwen (dev, SPLIT_UNVERIFIED); A_strict = do nhay (bo vet them < 1.500 px²)"}
    e41._write(RES / "qwen_gt2.json", out)
    L = [f"Thước: GT1 = gold v1 {meta['n_gold_v1']} · **GT2 = A** (+{meta['n_added_A']}) · A_strict (+{meta['n_added_A_strict']})", "",
         "| Cấu hình | F1 GT1 | **F1 GT2** | P · R GT2 | F1 A_strict | nháp / ảnh Good (GT2) |", "|---|---|---|---|---|---|"]
    for n, t in table.items():
        L.append(f"| {n} | {t['gold_v1']['f1']} | **{t['A']['f1']}** | {t['A']['p']} · {t['A']['r']} | {t['A_strict']['f1']} | "
                 f"{t['A']['nhap_tren_anh_good']} |")
    L += ["", "| Cặp (Qwen − không Qwen) | ΔF1 GT1 | **ΔF1 GT2 [KTC]** | ΔP GT2 [KTC] | Quyết GT2 | ΔF1 A_strict | Quyết A_strict |",
          "|---|---|---|---|---|---|---|"]
    for n, d in pairs.items():
        L.append(f"| {n} | {d['gold_v1']['dF1']['obs']} | **{d['A']['dF1']['obs']} {d['A']['dF1']['ci95']}** | "
                 f"{d['A']['dP']['obs']} {d['A']['dP']['ci95']} | {d['A']['decision']} | {d['A_strict']['dF1']['obs']} | "
                 f"{d['A_strict']['decision']} |")
    L += ["", "| Đề xuất | Thước | n (trúng) | AUROC Qwen s | AUROC map | AUROC map + Qwen | Δ(V1 − map) |", "|---|---|---|---|---|---|---|"]
    for nm, v in auc.items():
        for r, a in v.items():
            if a["qwen_s"]:
                L.append(f"| {nm} | {r} | {a['n']} ({a['n_hit']}) | {a['qwen_s']['auroc']} {a['qwen_s']['ci95']} | {a['map']['auroc']} | "
                         f"{a['map_plus_qwen_v1']['auroc']} | {a['delta_v1_minus_map']} |")
    L += ["", "**F8.1 tách đôi (QĐ 106):** F8.1a Gate = lọc `s ≥ t` (luật `decide_cascade`) · F8.1b Ranking = V1-rank K = 3 "
          "(luật `decide_ranking`: cận dưới ΔAUROC > 0 · cận trên ΔF1 ≥ 0 · Δ recall spaced strand ≥ −0,05)", "",
          "| Đề xuất · thước | F8.1a ΔP [KTC] | F8.1a ΔF1 [KTC] | **F8.1a** | F8.1b ΔAUROC [KTC] | F8.1b ΔF1 K3 [KTC] | Δ spaced | **F8.1b** |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in f81.items():
        a, b = v["F8.1a_gate"], v["F8.1b_ranking"]
        L.append(f"| {k} | {a['dP']['obs']} {a['dP']['ci95']} | {a['dF1']['obs']} {a['dF1']['ci95']} | **{a['decision']}** | "
                 f"{b['dAUROC']['obs']} {b['dAUROC']['ci95']} | {b['dF1_K3']['obs']} {b['dF1_K3']['ci95']} | {b['d_spaced_recall_GT1']} | "
                 f"**{b['decision']}** |")
    (RES / "qwen_gt2.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def by_class():
    """Andy #1530 / #1531: recall theo lop (GT1 — chi GT1 co lop; vet them GT2 = missed_defect) cho MOI nguon da luu, nhan manh
    spaced strand (loi cau truc). Box du doan khong doi; ghep 1-1 @ IoU 0,3. CPU."""
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    S = sources(ims, images)
    n_cls = {}
    for i in ims:
        for g in gold.get(i, []):
            n_cls[str(g["class_id"])] = n_cls.get(str(g["class_id"]), 0) + 1
    out = {}
    for s, P in S.items():
        hit = {}
        for i in ims:
            Gi = gold.get(i, [])
            Pi = [p for p in P.get(i, []) if p["box"][2] > 0 and p["box"][3] > 0]
            m = {b for _, b, _ in rs._match(Pi, [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN)}
            for j, g in enumerate(Gi):
                hit[str(g["class_id"])] = hit.get(str(g["class_id"]), 0) + int(j in m)
        out[s] = {c: round(hit.get(c, 0) / n, 4) for c, n in n_cls.items()}
    res = {"scored_at": _now(), "ruler": "gold v1 (GT1) — co lop", "n_by_class": n_cls, "recall_by_class": out}
    e41._write(RES / "by_class.json", res)
    cls = sorted(n_cls, key=lambda c: -n_cls[c])
    L = ["| Nguồn | " + " | ".join(f"{c} ({n_cls[c]})" for c in cls) + " |", "|---|" + "---|" * len(cls)]
    sp = next(c for c in cls if "spaced" in c)
    for s, v in sorted(out.items(), key=lambda x: -x[1][sp]):
        L.append(f"| {s} | " + " | ".join(f"**{v[c]}**" if c == sp else str(v[c]) for c in cls) + " |")
    (RES / "by_class.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "qwen_gt2":
        qwen_gt2()
    elif len(sys.argv) > 1 and sys.argv[1] == "by_class":
        by_class()
    else:
        main()
