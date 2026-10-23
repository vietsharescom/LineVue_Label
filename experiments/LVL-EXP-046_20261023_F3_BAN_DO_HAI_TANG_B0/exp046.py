"""LVL-EXP-046 — FID-017 v1.2 §3.3 F3 (luat o FID, khong chep lai): ban do bat thuong ngung hai tang tren kho B0,
dung ban do EXP-031 da luu (CPU, khong goi model).
  score : B0 x {cu (phan vi / anh), hai tang} x {loc dai tat / bat} x {S3 DINOv2, S4 PatchCore, hop S3+S4}
          -> results/f3.json + f3.md + runs/LVL-EXP-046/proposals_<cfg>.json (top 10 / anh, cho EXP-044 F8.1)
  python scripts/run_exp.py LVL-EXP-046 -- python experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/exp046.py score"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-046"
RES = HERE / "results"
SEED = 46
BRANCH = {"S3": "dinov2_full", "S4": "patchcore"}
HELD = ROOT / "experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/results/heldout_good.txt"
MAP_SRC = {"S3", "S4", "S5"}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _ci_by_run(vals_by_run, n=2000, seed=SEED):
    import numpy as np
    R = sorted(vals_by_run)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n):
        v = [x for r in rng.choice(R, len(R)) for x in vals_by_run[r]]
        bs.append(np.mean(v))
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def score():
    import numpy as np

    from lvl import anomaly_region as ar
    from lvl import region_score as rs
    mf = e41.manifest()
    ims, images, units, gold = e41._ladder_ctx()
    _, ann, _ = e41.gold_dev()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    nonmap = {}                                         # vet gold KHONG do ban do de xuat (S1 / S2 / nguoi)
    for a in ann:
        nonmap.setdefault(a["image_id"], []).append(not (set(a["provenance"].get("candidate_sources") or []) & MAP_SRC))
    maps = {}
    for s, br in BRANCH.items():
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
    ids = list(maps["S3"])
    held = HELD.read_text(encoding="utf-8").split()
    bank = [r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held]
    grp = {i: r["group_id"] for i, r in mf.items()}
    overlap = ar.group_overlap(held, bank, grp)
    calib = [i for i in held if i not in overlap]
    gset = set(ims)
    test_good = [i for i in ids if mf[i]["label"] == "good" and i not in gset and i not in held]
    if ar.group_overlap(test_good, bank, grp):
        raise SystemExit("tap anh lanh kiem rieng chung nhom voi kho")
    cab = {i: e41._cable_mask(i) for i in set(ims) | set(calib) | set(test_good)}
    cg = {i: ar.cable_grid(cab[i], maps["S3"][i].shape) for i in cab}
    cal = {s: ar.calibrate([(maps[s][i], cg[i]) for i in calib]) for s in BRANCH}

    def boxes(s, i, mode, lf, k):
        W, H = mf[i]["width"], mf[i]["height"]
        if mode == "old":
            b = ar.legacy_boxes(maps[s][i], cab[i], W, H, max_regions=k)
            if lf:
                b = [p for p in b if ar.length_ok(p["box"], cab[i])]
            return b
        return ar.propose(maps[s][i], cab[i], W, H, cal[s], top_k=k, length_filter=lf)["boxes"]

    def run_cfg(src, mode, lf, k, image_set):
        out = {}
        for s in (["S3", "S4"] if src == "S3+S4" else [src]):
            for i in image_set:
                out.setdefault(i, []).extend({**p, "src": s} for p in boxes(s, i, mode, lf, 10))
        # rank_pct trong tung nguon (gop thang diem khac nhau) -> NMS -> top k
        for s in {p["src"] for v in out.values() for p in v}:
            sc = sorted(p["score"] for v in out.values() for p in v if p["src"] == s)
            for v in out.values():
                for p in v:
                    if p["src"] == s:
                        p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
        return {i: e41._nms(out.get(i, []), key=lambda p: -p["rank_pct"])[:k] for i in image_set}

    def recall_sub(P, mask_fn):
        tp = n = 0
        for i in ims:
            G = gb.get(i, [])
            sel = [j for j in range(len(G)) if mask_fn(i, j)]
            m = {b for _, b, _ in rs._match(P.get(i, []), G, rs.IOU_MAIN)}
            tp += sum(1 for j in sel if j in m)
            n += len(sel)
        return round(tp / n, 4) if n else None, n

    def size_of(i, j):
        b = gb[i][j]["bbox"]
        ls = max(b[2], b[3])
        return "nho_<43" if ls < 43 else ("vua_43-180" if ls <= 180 else "lon_>180")
    res = {}
    for src in ("S3", "S4", "S3+S4"):
        for mode in ("old", "two_tier"):
            for lf in (False, True):
                name = f"{src}|{mode}|{'lf' if lf else 'nolf'}"
                P = run_cfg(src, mode, lf, 3, ims)
                c = rs._counts(P, gb, ims, rs.IOU_MAIN)
                tp, fp, fn = (sum(v[q] for v in c.values()) for q in range(3))
                Pp = tp / (tp + fp) if tp + fp else 0.0
                R = tp / (tp + fn) if tp + fn else 0.0
                Tg = run_cfg(src, mode, lf, 3, test_good)
                by_run = {}
                for i in test_good:
                    by_run.setdefault(mf[i]["run"], []).append(len(Tg[i]))
                fpr_by_run = {r: [int(x > 0) for x in v] for r, v in by_run.items()}
                Cg = run_cfg(src, mode, lf, 3, calib)
                rec_nonmap, n_nonmap = recall_sub(P, lambda i, j: nonmap[i][j])
                res[name] = {
                    "dev_gold_v1": {"tp": tp, "fp": fp, "fn": fn, "p": round(Pp, 4), "r_at3": round(R, 4),
                                    "f1": round(2 * Pp * R / (Pp + R), 4) if Pp + R else 0.0,
                                    "fp_on_5_good_images": sum(len(P[i]) for i in ims if str(images[i]).lower() == "good"),
                                    "recall_at3_nonmap_gold": rec_nonmap, "n_nonmap_gold": n_nonmap,
                                    "recall_by_size": {sz: recall_sub(P, lambda i, j, sz=sz: size_of(i, j) == sz)[0]
                                                       for sz in ("nho_<43", "vua_43-180", "lon_>180")}},
                    "test_good_114": {"fpr_image": round(float(np.mean([len(Tg[i]) > 0 for i in test_good])), 4),
                                      "fpr_image_ci_by_run": _ci_by_run(fpr_by_run),
                                      "fp_per_good_image": round(float(np.mean([len(Tg[i]) for i in test_good])), 4),
                                      "fp_per_good_ci_by_run": _ci_by_run(by_run),
                                      "fpr_by_run": {r: round(float(np.mean(v)), 3) for r, v in sorted(fpr_by_run.items())}},
                    "calib_fpr_image": round(float(np.mean([len(Cg[i]) > 0 for i in calib])), 4)}
    base = res["S3+S4|old|nolf"]
    for name, r in res.items():                         # luat dung FID §3.3 + T3 (so B0 + phan vi / anh cung nguon)
        b = res[name.split("|")[0] + "|old|nolf"]
        fp0, fp1 = b["test_good_114"]["fp_per_good_image"], r["test_good_114"]["fp_per_good_image"]
        rc0, rc1 = b["dev_gold_v1"]["recall_at3_nonmap_gold"], r["dev_gold_v1"]["recall_at3_nonmap_gold"]
        r["stop_rule"] = {"fp_good_reduction": round(1 - fp1 / fp0, 4) if fp0 else None,
                          "a_fp_good_minus_50pct": bool(fp0 and fp1 <= 0.5 * fp0),
                          "b_recall_nonmap_drop_le_0.05": bool(rc1 >= rc0 - 0.05),
                          "t3_fpr_test_le_0.30": r["test_good_114"]["fpr_image"] <= 0.30}
        r["stop_rule"]["pass_all"] = all(v for k, v in r["stop_rule"].items() if k != "fp_good_reduction")
    cands = [n for n, r in res.items() if "two_tier" in n and r["stop_rule"]["pass_all"]]
    order = {"S3": 0, "S4": 1, "S3+S4": 2}
    best = max(cands, key=lambda n: (res[n]["dev_gold_v1"]["f1"], -order[n.split("|")[0]], "nolf" in n)) if cands else None
    out = {"scored_at": _now(), "bank": {"name": "B0", "n_bank_good": len(bank)},
           "calibration": {"n": len(calib), "dropped_group_overlap_bank": len(overlap), "source": "58 good de rieng EXP-030",
                           "verified": False, "per_source": cal},
           "test_good": {"n": len(test_good), "runs": len({mf[i]['run'] for i in test_good}), "verified": False,
                         "note": "nhan khach good, CHUA Andy xac minh (B1 chua co)"},
           "configs": res, "chosen": best, "stop_branch": best is None,
           "note": "so tren gold v1 = xep hang dev, KHONG dung cho cong (K3); 126 / 188 vet gold do chinh ban do cu de xuat"}
    e41._write(RES / "f3.json", out)
    RUNS.mkdir(parents=True, exist_ok=True)
    for name in ([best] if best else []) + ["S3+S4|old|nolf"]:
        src, mode, lf = name.split("|")
        P = run_cfg(src, mode, lf == "lf", 10, ims)
        (RUNS / f"proposals_{name.replace('|', '_').replace('+', '')}.json").write_text(
            json.dumps({"config": name, "calibration": cal, "proposals": P}, ensure_ascii=False), encoding="utf-8")
    L = ["| Cấu hình | P | R@3 | F1 | R@3 vết không do bản đồ | nháp / 5 Good dev | FPR ảnh 114 Good [KTC run] | FP / ảnh Good 114 | giảm FP | qua luật dừng |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        d, t, s = r["dev_gold_v1"], r["test_good_114"], r["stop_rule"]
        L.append(f"| {n} | {d['p']} | {d['r_at3']} | {d['f1']} | {d['recall_at3_nonmap_gold']} | {d['fp_on_5_good_images']} | "
                 f"{t['fpr_image']} {t['fpr_image_ci_by_run']} | {t['fp_per_good_image']} | {s['fp_good_reduction']} | "
                 f"{'✅' if s['pass_all'] else '—'} |")
    L.append(f"\nChọn: **{best}**" if best else "\n**Không cấu hình hai tầng nào qua luật dừng → dừng tối ưu bản đồ (FID §3.3)**")
    (RES / "f3.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def sweep():
    """C2 (RPT-025 §2c, Andy #1488): quet nguong hai tang S4 — target_fpr x q_cell x K -> duong recall–FP (dev) + hieu qua khi
    gop voi S2 (K_add = 1, fuse.add_map). -> results/f3_sweep.json + f3_sweep.md"""
    import numpy as np

    from lvl import anomaly_region as ar
    from lvl import fuse
    from lvl import region_score as rs
    mf = e41.manifest()
    ims, images, units, gold = e41._ladder_ctx()
    _, ann, _ = e41.gold_dev()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    nonmap = {}
    for a in ann:
        nonmap.setdefault(a["image_id"], []).append(not (set(a["provenance"].get("candidate_sources") or []) & MAP_SRC))
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_patchcore.npz", allow_pickle=True)
    mp = dict(zip(list(z["ids"]), z["maps"]))
    held = HELD.read_text(encoding="utf-8").split()
    bank = [r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held]
    grp = {i: r["group_id"] for i, r in mf.items()}
    calib = [i for i in held if i not in set(ar.group_overlap(held, bank, grp))]
    test_good = [i for i in mp if mf[i]["label"] == "good" and i not in set(ims) and i not in held]
    cab = {i: e41._cable_mask(i) for i in set(ims) | set(calib) | set(test_good)}
    cg = {i: ar.cable_grid(cab[i], mp[i].shape) for i in cab}
    s2 = e41._s2_preds(ims)
    S2 = {i: [{"box": b["box"]} for b in s2.get(i, [])] for i in ims}
    rows = []
    for fpr in (0.20, 0.30, 0.40):
        for q in (95.0, 97.0, 98.0, 99.0, 99.5):                       # mo rong: thr_cell (q 99,5) > thr_img -> o la cho chan
            cal = ar.calibrate([(mp[i], cg[i]) for i in calib], q_cell=q, target_fpr=fpr)
            props = {i: ar.propose(mp[i], cab[i], mf[i]["width"], mf[i]["height"], cal, top_k=10)["boxes"] for i in ims}
            tg = [len(ar.propose(mp[i], cab[i], mf[i]["width"], mf[i]["height"], cal, top_k=10)["boxes"]) for i in test_good]
            for K in (3, 5):
                P = {i: props[i][:K] for i in ims}
                r = e41._prf(P, gb, ims)
                tp = n = 0
                for i in ims:
                    m = {b for _, b, _ in rs._match(P[i], gb.get(i, []), rs.IOU_MAIN)}
                    for j, nm in enumerate(nonmap.get(i, [])):
                        if nm:
                            n += 1
                            tp += j in m
                fused = {i: fuse.add_map(S2[i], props[i], 1)[0] for i in ims}
                fr = e41._prf(fused, gb, ims)
                d = e41._paired_delta(S2, fused, gb, ims, units)
                rows.append({"target_fpr": fpr, "q_cell": q, "K": K, "thr_img": round(cal["thr_img"], 5),
                             "thr_cell": round(cal["thr_cell"], 5), "images_with_props": sum(1 for i in ims if props[i]),
                             "p": r["p"], "r": r["r"], "f1": r["f1"], "r_nonmap": round(tp / n, 4) if n else None,
                             "fpr_image_114": round(float(np.mean([x > 0 for x in tg])), 4),
                             "fp_per_good_114": round(float(np.mean([min(x, K) for x in tg])), 4),
                             "s2_plus_k1": {"f1": fr["f1"], "tp": fr["tp"], "dF1": d["dF1"]}})
    out = {"scored_at": _now(), "source": "S4 PatchCore B0", "calib_n": len(calib), "test_good_n": len(test_good), "rows": rows,
           "note": "duong chon tren dev gold v1 (vong tron CA-044) — khong tuyen bo; R vet khong do ban do = thuoc it vong tron"}
    e41._write(RES / "f3_sweep.json", out)
    L = ["| FPR ảnh mục tiêu | q ô | K | ảnh có đề xuất / 50 | P | R | F1 | R vết không do bản đồ | FPR ảnh 114 Good | FP / ảnh Good | S2 + bản đồ K_add 1: F1 · ΔF1 [KTC] |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        s = r["s2_plus_k1"]
        L.append(f"| {r['target_fpr']} | {r['q_cell']} | {r['K']} | {r['images_with_props']} | {r['p']} | {r['r']} | {r['f1']} | "
                 f"{r['r_nonmap']} | {r['fpr_image_114']} | {r['fp_per_good_114']} | {s['f1']} · {s['dF1']['obs']} {s['dF1']['ci95']} |")
    (RES / "f3_sweep.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    {"score": score, "sweep": sweep}[sys.argv[1] if len(sys.argv) > 1 else "score"]()
