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


if __name__ == "__main__":
    main()
