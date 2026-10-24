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


# ----------------------------------------------------------------------------- C5 ban do min (RPT-025 §2c, QD 102; Andy #1527)
FINE_NPZ = RUNS / "maps_dinov2_full_fine.npz"


def _e31():
    import importlib.util
    p = ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/exp031.py"
    sp = importlib.util.spec_from_file_location("exp031", p)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def fine_gpu():
    """[GPU ~2–3 phut] S3 DINOv2 ca khung (EXP-031 dinov2_full: 1344 x 756, kho B0 526 anh, 10 % patch, seed 0) nhung GIU
    luoi token goc 54 x 96 (o ~20 px) thay vi gop ve 23 x 42 (o ~46 px). Kiem tai lap: gop ban min ve 23 x 42 nhu EXP-031
    -> so ban da luu (max |lech|, tuong quan)."""
    import os
    import time

    import cv2
    import numpy as np
    import torch
    e31 = _e31()
    os.environ.setdefault("HF_HUB_CACHE", str(e31.HF_CACHE))
    rows, cmap, bank_rows, held_rows, dev = e31.load_sets()
    ev = held_rows + dev
    cfg = e31.C["branches"]["dinov2_full"]
    size = tuple(cfg["input_wh"])
    rng = np.random.default_rng(e31.C["seed"])
    torch.cuda.reset_peak_memory_stats()
    net = e31.Dinov2(cfg)
    t0, parts = time.time(), []
    for r in bank_rows:
        f = net.feats([e31.load_img(r)], size).reshape(-1, net.m.config.hidden_size)
        k = max(1, int(round(len(f) * e31.C["knn"]["bank_frac"])))
        parts.append(f[torch.from_numpy(rng.choice(len(f), k, replace=False)).cuda()])
    bank = torch.cat(parts)
    fine, coarse = [], []
    for r in ev:
        img = e31.load_img(r)
        m = e31.knn_map(bank, net.feats([img], size)[0], e31.C["knn"]["chunk"])
        fine.append(m.astype(np.float32))
        pm = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
        coarse.append(e31.s0.pixel_to_grid(pm, e31.GRID))
    ids = [r["image_id"] for r in ev]
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_dinov2_full.npz", allow_pickle=True)
    old = dict(zip(list(z["ids"]), z["maps"]))
    a = np.stack([coarse[k] for k, i in enumerate(ids)]).ravel()
    b = np.stack([old[i] for i in ids]).ravel()
    chk = {"n": len(ids), "max_abs": float(np.abs(a - b).max()), "corr": float(np.corrcoef(a, b)[0, 1]),
           "pass": bool(np.corrcoef(a, b)[0, 1] >= 0.999)}
    RUNS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(FINE_NPZ, ids=np.array(ids), maps=np.stack(fine))
    info = {"at": _now(), "grid": list(fine[0].shape), "input_wh": list(size), "n_bank_patches": int(len(bank)),
            "n_eval": len(ids), "t_total_s": round(time.time() - t0, 1),
            "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1), "reproduce_23x42_vs_exp031": chk, **net.info()}
    e41._write(RES / "fine_gpu.json", info)
    if not chk["pass"]:
        raise SystemExit(f"tai lap 23 x 42 lech EXP-031 (corr {chk['corr']:.4f}) — dung, bao Andy")


def fine_score():
    """[CPU] F3 tren ban do min S3f (54 x 96) vs S3 / S4 luoi 23 x 42: cu (phan vi / anh) va hai tang, K = 3, khong loc dai.
    Cham GT1 + GT2 (QD 105) tren 50 anh gold_dev + FP tren 114 anh good kiem rieng + FPR hieu chinh (luat dung FID §3.3).
    Luu de xuat top 10 / anh cua S3f (ca hai che do) cho Qwen (EXP-044 qwen_gpu --props)."""
    import numpy as np

    from lvl import anomaly_region as ar
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    mf = e41.manifest()
    ims, images, units, gold = e41._ladder_ctx()
    R, _ = e48.rulers(ims, gold)
    maps = {}
    for s, br in BRANCH.items():
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
    z = np.load(FINE_NPZ, allow_pickle=True)
    maps["S3f"] = dict(zip(list(z["ids"]), z["maps"]))
    ids = list(maps["S3f"])
    held = HELD.read_text(encoding="utf-8").split()
    bank = [r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held]
    grp = {i: r["group_id"] for i, r in mf.items()}
    calib = [i for i in held if i not in ar.group_overlap(held, bank, grp)]
    gset = set(ims)
    test_good = [i for i in ids if mf[i]["label"] == "good" and i not in gset and i not in held]
    cab = {i: e41._cable_mask(i) for i in set(ims) | set(calib) | set(test_good)}
    cal = {s: ar.calibrate([(maps[s][i], ar.cable_grid(cab[i], maps[s][i].shape)) for i in calib]) for s in maps}

    def props(s, mode, image_set, k):
        out = {}
        for i in image_set:
            W, H = mf[i]["width"], mf[i]["height"]
            b = (ar.legacy_boxes(maps[s][i], cab[i], W, H, max_regions=k) if mode == "old"
                 else ar.propose(maps[s][i], cab[i], W, H, cal[s], top_k=k)["boxes"])
            out[i] = [{**p, "src": s} for p in b]
        sc = sorted(p["score"] for v in out.values() for p in v)
        for v in out.values():
            for p in v:
                p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc) if sc else 0.0
        return {i: e41._nms(out.get(i, []), key=lambda p: -p["rank_pct"])[:k] for i in image_set}
    res = {}
    for s in ("S3", "S3f", "S4"):
        for mode in ("old", "two_tier"):
            P = props(s, mode, ims, 10)
            P3 = {i: v[:3] for i, v in P.items()}
            r = {ru: e48.prf(P3, G, IG, ims) for ru, (G, IG) in R.items() if ru in ("gold_v1", "A", "A_strict")}
            Tg = props(s, mode, test_good, 3)
            Cg = props(s, mode, calib, 3)
            res[f"{s}|{mode}"] = {**r, "n_props_top10": sum(len(v) for v in P.values()), "images_with_props": sum(1 for v in P.values() if v),
                                  "fp_per_good_image_114": round(float(np.mean([len(Tg[i]) for i in test_good])), 4),
                                  "fpr_image_114": round(float(np.mean([len(Tg[i]) > 0 for i in test_good])), 4),
                                  "calib_fpr_image": round(float(np.mean([len(Cg[i]) > 0 for i in calib])), 4)}
            if s == "S3f":
                (RUNS / f"proposals_S3f_{mode}.json").write_text(json.dumps({"config": f"S3f|{mode}", "calibration": cal[s], "proposals": P},
                                                                            ensure_ascii=False), encoding="utf-8")
    out = {"scored_at": _now(), "grid_fine": list(next(iter(maps["S3f"].values())).shape), "calib_n": len(calib),
           "test_good_n": len(test_good), "configs": res,
           "note": "C5 ban do min (dev, QD 105: GT2 = thuoc nhanh Qwen); 114 good kiem rieng = nhan khach, chua Andy xac minh"}
    e41._write(RES / "fine_score.json", out)
    L = ["| Bản đồ · chế độ | đề xuất top 10 (ảnh có) | F1 GT1 | **F1 GT2** | P · R GT2 | F1 A_strict | FP / ảnh Good 114 | FPR ảnh 114 |",
         "|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        L.append(f"| {n} | {r['n_props_top10']} ({r['images_with_props']}) | {r['gold_v1']['f1']} | **{r['A']['f1']}** | "
                 f"{r['A']['p']} · {r['A']['r']} | {r['A_strict']['f1']} | {r['fp_per_good_image_114']} | {r['fpr_image_114']} |")
    (RES / "fine_score.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


# ----------------------------------------------------------------------------- T10 dung FID §3.3 (Andy #1529)
T10_IDS = RUNS / "t10_ids.json"
PIX_PC = RUNS / "pix_patchcore.npz"            # S4 ban do pixel 1/4 (270 x 480, nan = khong phu) — t10_patchcore_gpu.py (.venv-ad)
T10_PAD = 0.5                                  # box o luoi nua o: no 1/2 o nho moi phia = dau chan cua so 1 o goc


def _sets_t10():
    from lvl import anomaly_region as ar
    mf = e41.manifest()
    ims, images, units, gold = e41._ladder_ctx()
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_dinov2_full.npz", allow_pickle=True)
    ids = list(z["ids"])
    held = HELD.read_text(encoding="utf-8").split()
    bank = [r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held]
    grp = {i: r["group_id"] for i, r in mf.items()}
    calib = [i for i in held if i not in ar.group_overlap(held, bank, grp)]
    test_good = [i for i in ids if mf[i]["label"] == "good" and i not in set(ims) and i not in held]
    return mf, ims, images, units, gold, calib, test_good


def t10_ids():
    """[CPU] Danh sach anh can ban do pixel cho T10: 50 gold_dev + hieu chinh + 114 good kiem rieng."""
    _, ims, _, _, _, calib, test_good = _sets_t10()
    allids = sorted(set(ims) | set(calib) | set(test_good))
    RUNS.mkdir(parents=True, exist_ok=True)
    T10_IDS.write_text(json.dumps({"ids": allids, "n_dev": len(ims), "n_calib": len(calib), "n_test_good": len(test_good)}), encoding="utf-8")
    print(len(allids), "anh", flush=True)


def _variants(pix):
    """Ban do pixel (nan = khong phu) -> {ten: luoi}. base = 23 x 42 (EXP-031) · G2 = o nua (46 x 84) · half = cua so 1 o goc
    (2 x 2 o nua, buoc nua o) · ms_mean / ms_max = hop cua so 1 o + 2 o goc (4 x 4 o nua) — FID §3.3 T10."""
    from scipy.ndimage import uniform_filter

    from lvl import stage0 as s0
    base = s0.pixel_to_grid(pix, (23, 42))
    g2 = s0.pixel_to_grid(pix, (46, 84))
    h1 = uniform_filter(g2, size=2, mode="nearest", origin=(-1, -1))
    h2 = uniform_filter(g2, size=4, mode="nearest", origin=(-1, -1))
    return {"base": base, "half": h1, "ms_mean": (h1 + h2) / 2, "ms_max": np.maximum(h1, h2)}


def _pad_boxes(B, shape, W, H, pad=T10_PAD):
    gh, gw = shape
    cw, chh = W / gw, H / gh
    out = []
    for p in B:
        x, y, w, h = p["box"]
        x0, y0 = max(0.0, x - pad * cw), max(0.0, y - pad * chh)
        x1, y1 = min(float(W), x + w + pad * cw), min(float(H), y + h + pad * chh)
        out.append({**p, "box": [round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)]})
    return out


def t10_score():
    """[CPU] T10: S3 DINOv2 (tu ban do token 54 x 96 da luu, C5) + S4 PatchCore (pix_patchcore.npz) x 4 bien the x {cu · hai
    tang} — nguong hieu chinh rieng tung (nguon, bien the) tren anh hieu chinh; cham GT1 / GT2 / A_strict + recall theo co vet
    (GT2) + FP / anh Good 114. Kiem tai lap: base tu ban do pixel vs maps EXP-031 da luu (tuong quan)."""
    import cv2

    from lvl import anomaly_region as ar
    from lvl import region_score as rs
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    mf, ims, images, units, gold, calib, test_good = _sets_t10()
    R, _ = e48.rulers(ims, gold)
    need = sorted(set(ims) | set(calib) | set(test_good))
    zf = np.load(FINE_NPZ, allow_pickle=True)
    tok = dict(zip(list(zf["ids"]), zf["maps"]))
    zp = np.load(PIX_PC, allow_pickle=True)
    pc = dict(zip(list(zp["ids"]), zp["maps"]))
    saved = {}
    for s, br in BRANCH.items():
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        saved[s] = dict(zip(list(z["ids"]), z["maps"]))
    V = {"S3": {}, "S4": {}}
    for i in need:
        W, H = mf[i]["width"], mf[i]["height"]
        V["S3"][i] = _variants(cv2.resize(tok[i], (W, H), interpolation=cv2.INTER_LINEAR))
        V["S4"][i] = _variants(cv2.resize(pc[i].astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST))
    repro = {}
    for s in V:
        a = np.stack([V[s][i]["base"] for i in need]).ravel()
        b = np.stack([saved[s][i] for i in need]).ravel()
        repro[s] = {"corr_base_vs_exp031": round(float(np.corrcoef(a, b)[0, 1]), 6), "max_abs": round(float(np.abs(a - b).max()), 6)}
    cab = {i: e41._cable_mask(i) for i in need}

    def size_of(b):
        ls = max(b[2], b[3])
        return "nho_<43" if ls < 43 else ("vua_43-180" if ls <= 180 else "lon_>180")
    res, store = {}, {}
    for s in ("S3", "S4"):
        for v in ("base", "half", "ms_mean", "ms_max"):
            mp = {i: V[s][i][v] for i in need}
            cal = ar.calibrate([(mp[i], ar.cable_grid(cab[i], mp[i].shape)) for i in calib])
            for mode in ("old", "two_tier"):
                def props(image_set, k):
                    out = {}
                    for i in image_set:
                        W, H = mf[i]["width"], mf[i]["height"]
                        b = (ar.legacy_boxes(mp[i], cab[i], W, H, max_regions=k) if mode == "old"
                             else ar.propose(mp[i], cab[i], W, H, cal, top_k=k)["boxes"])
                        out[i] = _pad_boxes(b, mp[i].shape, W, H) if v != "base" else b
                    sc = sorted(p["score"] for x in out.values() for p in x)
                    for x in out.values():
                        for p in x:
                            p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc) if sc else 0.0
                    return {i: e41._nms(out.get(i, []), key=lambda p: -p["rank_pct"])[:k] for i in image_set}
                P = props(ims, 10)
                P3 = {i: x[:3] for i, x in P.items()}
                r = {ru: e48.prf(P3, G, IG, ims) for ru, (G, IG) in R.items() if ru in ("gold_v1", "A", "A_strict")}
                G2 = R["A"][0]
                rec = {}
                for sz in ("nho_<43", "vua_43-180", "lon_>180"):
                    tp = n = 0
                    for i in ims:
                        Gi = [{"bbox": g["bbox"]} for g in G2[i]]
                        m = {b for _, b, _ in rs._match(P3.get(i, []), Gi, rs.IOU_MAIN)}
                        sel = [j for j, g in enumerate(Gi) if size_of(g["bbox"]) == sz]
                        tp += sum(1 for j in sel if j in m)
                        n += len(sel)
                    rec[sz] = (round(tp / n, 4) if n else None, n)
                cls = {}                                       # recall theo lop tren GT1 (vet them GT2 khong co lop) — Andy #1530
                for i in ims:
                    Gi = gold.get(i, [])
                    m = {b for _, b, _ in rs._match(P3.get(i, []), [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN)}
                    for j, g in enumerate(Gi):
                        c = cls.setdefault(str(g["class_id"]), [0, 0])
                        c[0] += int(j in m)
                        c[1] += 1
                Tg = props(test_good, 3)
                name = f"{s}|{v}|{mode}"
                res[name] = {**r, "recall_by_size_GT2": rec, "recall_by_class_GT1": {k: [round(a / b, 4), b] for k, (a, b) in cls.items()},
                             "images_with_props": sum(1 for x in P.values() if x),
                             "fp_per_good_image_114": round(float(np.mean([len(Tg[i]) for i in test_good])), 4),
                             "fpr_image_114": round(float(np.mean([len(Tg[i]) > 0 for i in test_good])), 4)}
                store[name] = P
    best = max(res, key=lambda n: res[n]["A"]["f1"])
    for name in {best, "S4|base|old", "S4|base|two_tier"} | {max((n for n in res if n.endswith(m)), key=lambda n: res[n]["A"]["f1"])
                                                              for m in ("|old", "|two_tier")}:
        (RUNS / f"proposals_t10_{name.replace('|', '_')}.json").write_text(json.dumps({"config": name, "proposals": store[name]},
                                                                                     ensure_ascii=False), encoding="utf-8")
    out = {"scored_at": _now(), "reproduce": repro, "pad_half_lattice": T10_PAD, "n_dev": len(ims), "n_calib": len(calib),
           "n_test_good": len(test_good), "configs": res, "best_GT2": best,
           "note": "FID-017 §3.3 T10 (buoc nua o + da ti le) cho S3 + S4; dev, QD 105 (GT2); good 114 = nhan khach chua xac minh"}
    e41._write(RES / "t10.json", out)
    L = [f"Tái lập lưới gốc: {repro}", "",
         "| Bản đồ · biến thể · chế độ | ảnh có đề xuất | F1 GT1 | **F1 GT2** | P · R GT2 | F1 A_strict | R GT2 nhỏ / vừa / lớn | "
         "**R spaced strand (GT1)** | FP / ảnh Good 114 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        rb = r["recall_by_size_GT2"]
        sp = next((v for k, v in r["recall_by_class_GT1"].items() if "spaced" in k), [None, 0])
        L.append(f"| {n} | {r['images_with_props']} | {r['gold_v1']['f1']} | **{r['A']['f1']}** | {r['A']['p']} · {r['A']['r']} | "
                 f"{r['A_strict']['f1']} | {rb['nho_<43'][0]} / {rb['vua_43-180'][0]} / {rb['lon_>180'][0]} | **{sp[0]}** ({sp[1]}) | "
                 f"{r['fp_per_good_image_114']} |")
    L.append(f"\nTốt nhất GT2: **{best}**")
    (RES / "t10.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def s5_score():
    """[CPU] Andy #1534: S5 AnomalyCLIP (doi chung FID §3.3, ban do EXP-031 23 x 42 da luu) — F3 cu / hai tang, va hop nguon
    (S3 + S4 vs S3 + S4 + S5, phan vi / anh, top 3 / 5): F1 GT1 / GT2 / A_strict + recall theo lop GT1 (spaced strand) + FP / anh Good 114."""
    from lvl import anomaly_region as ar
    from lvl import region_score as rs
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    mf, ims, images, units, gold, calib, test_good = _sets_t10()
    R, _ = e48.rulers(ims, gold)
    maps = {}
    for s, br in {"S3": "dinov2_full", "S4": "patchcore", "S5": "anomalyclip"}.items():
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
    need = sorted(set(ims) | set(calib) | set(test_good))
    miss = [i for i in need if i not in maps["S5"]]
    if miss:
        raise SystemExit(f"S5 thieu {len(miss)} anh")
    cab = {i: e41._cable_mask(i) for i in need}
    cal = {s: ar.calibrate([(maps[s][i], ar.cable_grid(cab[i], maps[s][i].shape)) for i in calib]) for s in maps}

    def props(srcs, mode, image_set, k):
        out = {}
        for s in srcs:
            for i in image_set:
                W, H = mf[i]["width"], mf[i]["height"]
                b = (ar.legacy_boxes(maps[s][i], cab[i], W, H, max_regions=10) if mode == "old"
                     else ar.propose(maps[s][i], cab[i], W, H, cal[s], top_k=10)["boxes"])
                out.setdefault(i, []).extend({**p, "src": s} for p in b)
        for s in srcs:
            sc = sorted(p["score"] for v in out.values() for p in v if p["src"] == s)
            for v in out.values():
                for p in v:
                    if p["src"] == s:
                        p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
        return {i: e41._nms(out.get(i, []), key=lambda p: -p["rank_pct"])[:k] for i in image_set}
    res = {}
    for name, srcs, mode, k in (("S5|old|top3", ["S5"], "old", 3), ("S5|two_tier|top3", ["S5"], "two_tier", 3),
                                ("S3+S4|old|top3", ["S3", "S4"], "old", 3), ("S3+S4+S5|old|top3", ["S3", "S4", "S5"], "old", 3),
                                ("S3+S4|old|top5", ["S3", "S4"], "old", 5), ("S3+S4+S5|old|top5", ["S3", "S4", "S5"], "old", 5)):
        P = props(srcs, mode, ims, k)
        r = {ru: e48.prf(P, G, IG, ims) for ru, (G, IG) in R.items() if ru in ("gold_v1", "A", "A_strict")}
        cls = {}
        for i in ims:
            Gi = gold.get(i, [])
            m = {b for _, b, _ in rs._match(P.get(i, []), [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN)}
            for j, g in enumerate(Gi):
                c = cls.setdefault(str(g["class_id"]), [0, 0])
                c[0] += int(j in m)
                c[1] += 1
        Tg = props(srcs, mode, test_good, k)
        res[name] = {**r, "recall_by_class_GT1": {c: [round(a / b, 4), b] for c, (a, b) in cls.items()},
                     "fp_per_good_image_114": round(float(np.mean([len(Tg[i]) for i in test_good])), 4)}
    e41._write(RES / "s5.json", {"scored_at": _now(), "configs": res,
                                 "note": "S5 AnomalyCLIP = doi chung FID §3.3 (zero-shot, checkpoint _visa CHUA XAC NHAN — EXP-031); dev, QD 105"})
    cl = ["spaced_strand", "crushed", "long_scratch"]
    L = ["| Cấu hình | F1 GT1 | **F1 GT2** | P · R GT2 | F1 A_strict | R spaced strand | R crushed | R long scratch | FP / ảnh Good 114 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for n, r in res.items():
        rc = r["recall_by_class_GT1"]
        L.append(f"| {n} | {r['gold_v1']['f1']} | **{r['A']['f1']}** | {r['A']['p']} · {r['A']['r']} | {r['A_strict']['f1']} | "
                 + " | ".join(str(rc.get(c, [None])[0]) for c in cl) + f" | {r['fp_per_good_image_114']} |")
    (RES / "s5.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


# ----------------------------------------------------------------------------- B1 kho anh lanh sach (FID §3.3; QD 107 uu tien 1, Andy #1535)
B1_N = 100                                      # FID: muc tieu 100 / 526 (toi thieu 60)
B1_SEED = 20261024
B1_SEL = RUNS / "b1_select.json"
B1_TASK = RUNS / "b1_cvat_task.json"
B1_CLASSES = ["bent strand", "broken strand", "crushed", "deposit", "long scratch", "spaced strand", "welded strand", "other"]


def b1_select():
    """[CPU] Mau audit B1: ~100 anh tu kho B0 (526 good `train_fit`, nhan khach) phan tang theo `run` (ti le theo co run, toi thieu
    1 / run) + 41 anh hieu chinh hien dung (58 good de rieng EXP-030 tru 17 chung nhom kho) — ca hai can Andy xac minh (FID §3.3:
    B1 = anh Andy xac minh lanh; normal_calibration = anh lanh DA XAC MINH khac nhom kho). Khong lay anh gold / test / hold / task 38."""
    import random
    if B1_SEL.exists():
        raise SystemExit("da chon B1 — khong chon lai")
    mf = e41.manifest()
    held = HELD.read_text(encoding="utf-8").split()
    bank = sorted(r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held)
    _, ims, _, _, _, calib, _ = _sets_t10()
    by = {}
    for i in bank:
        by.setdefault(mf[i]["run"], []).append(i)
    rng = random.Random(B1_SEED)
    quota = {r: max(1, round(B1_N * len(v) / len(bank))) for r, v in by.items()}
    while sum(quota.values()) > B1_N:
        r = max(quota, key=lambda k: quota[k])
        quota[r] -= 1
    pick = []
    for r in sorted(by):
        v = sorted(by[r])
        rng.shuffle(v)
        pick += v[:quota[r]]
    bad = set(pick + calib) & set(ims)
    if bad:
        raise SystemExit(f"mau B1 chung gold_dev: {sorted(bad)[:3]}")
    out = {"at": _now(), "seed": B1_SEED, "bank_B0": len(bank), "b1_sample": sorted(pick), "calib": sorted(calib),
           "quota_by_run": quota, "n_images": len(pick) + len(calib)}
    RUNS.mkdir(parents=True, exist_ok=True)
    B1_SEL.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "b1_select.json", {k: v for k, v in out.items() if k not in ("b1_sample", "calib")})
    print(json.dumps({k: v for k, v in out.items() if k not in ("b1_sample", "calib")}, ensure_ascii=False), flush=True)


def b1_push():
    """Task CVAT local audit B1: anh tron thu tu, KHONG box nao. Andy: anh lanh -> gan tag `lanh`; co vet -> ve box `vet` (lop + chac);
    khong chac -> tag `khong_chac`. Chuan ve = LVL-DEC-001. Pull: verified_good = co tag `lanh` va 0 box."""
    import random
    import time

    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if B1_TASK.exists():
        raise SystemExit(f"da co task {json.loads(B1_TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    sel = json.loads(B1_SEL.read_text(encoding="utf-8"))
    mf = e41.manifest()
    order = sel["b1_sample"] + sel["calib"]
    random.Random(B1_SEED).shuffle(order)
    client, org, ver = connect()
    labels = [models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
                  models.AttributeRequest(name="lop", mutable=True, input_type="select", default_value=B1_CLASSES[-1], values=B1_CLASSES),
                  models.AttributeRequest(name="chac", mutable=True, input_type="select", default_value="sure", values=["sure", "unsure"])]),
              models.PatchedLabelRequest(name="lanh", type="tag", attributes=[]),
              models.PatchedLabelRequest(name="khong_chac", type="tag", attributes=[])]
    name = f"linevue-exp046-b1-audit-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=labels), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    ann = task.get_annotations()
    if len(ann.shapes) or len(ann.tags):
        raise SystemExit("task co nhan ban dau — dung")
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(order), "frame_images": order,
           "frame_names": [f.name for f in task.get_frames_info()], "rubric": "LVL-DEC-001 + bang_chuan_vet.png", "at": _now()}
    B1_TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "b1_cvat_task.json", {k: rec[k] for k in ("task_id", "task", "org", "cvat_server", "n_frames", "rubric", "at")})
    print(json.dumps({k: rec[k] for k in ("task_id", "task", "n_frames")}), flush=True)


B1_RESULT = RUNS / "b1_result.json"


def b1_pull():
    """[CPU] Doc audit task 39 -> trang thai moi anh (anomaly_region.b1_verdicts) -> B1 = mau B0 `verified_good` ·
    normal_calibration = anh hieu chinh `verified_good` (khac nhom kho — kiem lai) · danh sach anh khach "good" Andy thay co vet.
    Tu choi khi con anh `unreviewed` / `conflict` (them --partial de chi bao cao tam). Khong sua nhan khach."""
    from lvl import anomaly_region as ar
    from lvl import stage1
    from lvl.cvat_client import connect
    t = json.loads(B1_TASK.read_text(encoding="utf-8"))
    sel = json.loads(B1_SEL.read_text(encoding="utf-8"))
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    v = ar.b1_verdicts(t["frame_images"], got)
    cnt = lambda ids: {s: sum(1 for i in ids if v[i] == s) for s in ar.B1_STATES}       # noqa: E731
    out = {"pulled_at": _now(), "task_id": t["task_id"], "n": len(v), "by_state": cnt(list(v)),
           "b1_sample": cnt(sel["b1_sample"]), "calib": cnt(sel["calib"]),
           "B1": sorted(i for i in sel["b1_sample"] if v[i] == "verified_good"),
           "normal_calibration": sorted(i for i in sel["calib"] if v[i] == "verified_good"),
           "customer_good_with_defect": sorted(i for i in v if v[i] == "has_defect"),
           "boxes": {t["frame_images"][s["frame"]]: [] for s in got["shapes"]}, "verdicts": v}
    for s in got["shapes"]:
        if s["label"] == "vet":
            out["boxes"][t["frame_images"][s["frame"]]].append({"xyxy": s["points"], **s["attributes"]})
    mf = e41.manifest()
    grp = {i: r["group_id"] for i, r in mf.items()}
    out["calib_group_overlap_B1"] = ar.group_overlap(out["normal_calibration"], out["B1"], grp)
    pending = out["by_state"]["unreviewed"] + out["by_state"]["conflict"]
    out["partial"] = bool(pending)
    RUNS.mkdir(parents=True, exist_ok=True)
    B1_RESULT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    summ = {k: out[k] for k in ("pulled_at", "task_id", "partial", "n", "by_state", "b1_sample", "calib", "calib_group_overlap_B1")}
    summ.update(n_B1=len(out["B1"]), n_normal_calibration=len(out["normal_calibration"]),
                n_customer_good_with_defect=len(out["customer_good_with_defect"]))
    e41._write(RES / "b1_result.json", summ)
    print(json.dumps(summ, ensure_ascii=False), flush=True)
    if pending and "--partial" not in sys.argv:
        raise SystemExit(f"con {pending} anh chua xet / mau thuan — Andy xet het roi pull lai (hoac --partial de xem tam)")


# ----------------------------------------------------------------------------- F3 chay lai tren kho B1 / B2 (QD 108 buoc 3)
B2_Q = 99.5                                    # FID-017 v1.4 §3.3 (nguong ghi truoc)


def _b1_lists(dry):
    """-> (bank_ids, eval_ids, out_dir). dry: 6 anh mau B1 + 4 anh danh gia, ghi vao runs/LVL-EXP-046/dry/."""
    ev = json.loads(T10_IDS.read_text(encoding="utf-8"))["ids"]
    if dry:
        sel = json.loads(B1_SEL.read_text(encoding="utf-8"))
        return sel["b1_sample"][:6], ev[:4], RUNS / "dry"
    r = json.loads(B1_RESULT.read_text(encoding="utf-8"))
    if r["by_state"]["unreviewed"] or r["by_state"]["conflict"]:
        raise SystemExit("B1 chua xet het — chay b1_pull truoc")
    ev = sorted(set(ev) | set(r["normal_calibration"]))
    return r["B1"], ev, RUNS


def b1_s3_gpu():
    """[GPU ~2–3 phut] S3 DINOv2 ca khung (cau hinh EXP-031: 1344 x 756, 10 % patch / anh, seed 0) voi kho = B1 (va B2 = B1 bo patch
    ngoai lai, `anomaly_region.b2_keep`, phan vi 99,5, khoang cach toi anh khac) -> ban do luoi 23 x 42 cho anh danh gia.
    --dry: thu tren 6 + 4 anh."""
    import os
    import time

    import cv2
    import torch

    from lvl import anomaly_region as ar
    dry = "--dry" in sys.argv
    bank_ids, ev_ids, out = _b1_lists(dry)
    e31 = _e31()
    os.environ.setdefault("HF_HUB_CACHE", str(e31.HF_CACHE))
    rows = {r["image_id"]: r for r in e31.load_sets()[0]}
    cfg = e31.C["branches"]["dinov2_full"]
    size = tuple(cfg["input_wh"])
    rng = np.random.default_rng(e31.C["seed"])
    torch.cuda.reset_peak_memory_stats()
    net = e31.Dinov2(cfg)
    t0, parts, owner = time.time(), [], []
    for i in bank_ids:
        f = net.feats([e31.load_img(rows[i])], size).reshape(-1, net.m.config.hidden_size)
        k = max(1, int(round(len(f) * e31.C["knn"]["bank_frac"])))
        parts.append(f[torch.from_numpy(rng.choice(len(f), k, replace=False)).cuda()])
        owner += [i] * k
    bank = torch.cat(parts)
    keep, thr, _ = ar.b2_keep(bank.float().cpu().numpy(), owner, q=B2_Q, device="cuda")
    banks = {"B1": bank, "B2": bank[torch.from_numpy(keep).cuda()]}
    res = {}
    for name, bk in banks.items():
        maps = []
        for i in ev_ids:
            img = e31.load_img(rows[i])
            m = e31.knn_map(bk, net.feats([img], size)[0], e31.C["knn"]["chunk"])
            pm = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
            maps.append(e31.s0.pixel_to_grid(pm, e31.GRID))
        out.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / f"maps_S3_{name}.npz", ids=np.array(ev_ids), maps=np.stack(maps).astype(np.float32))
        res[name] = {"n_bank_patches": int(len(bk))}
    info = {"at": _now(), "dry": dry, "n_bank_images": len(bank_ids), "n_eval": len(ev_ids), "b2_q": B2_Q, "b2_thr": round(thr, 6),
            "b2_dropped": int((~keep).sum()), "banks": res, "t_total_s": round(time.time() - t0, 1),
            "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1), **net.info()}
    (out / "b1_s3_gpu.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    if not dry:
        e41._write(RES / "b1_s3_gpu.json", info)
    print(json.dumps(info, ensure_ascii=False), flush=True)


def b1_score():
    """[CPU] So kho B0 / B1 / B2: nguon S3 · S4 · S5 (zero-shot — ban do khong doi, chi hieu chinh) · ensemble S3 + S4 + S5 (QD 108)
    x {cu top 3 / top 5, hai tang top 3}. Hieu chinh: B0 = 41 anh cu (nhan khach) · B1 / B2 = `normal_calibration` da xac minh.
    Cham GT1 / GT2 / A_strict + recall theo lop GT1 (spaced strand) + FP / anh Good 114. Luu de xuat ensemble top 10 (cho Qwen).
    --dry: chay tren ban do dry (it anh) chi de kiem code."""
    from lvl import anomaly_region as ar
    from lvl import region_score as rs
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    dry = "--dry" in sys.argv
    src_dir = RUNS / "dry" if dry else RUNS
    mf, ims, images, units, gold, calib0, test_good = _sets_t10()
    R, _ = e48.rulers(ims, gold)
    old = {}
    for s, br in {"S3": "dinov2_full", "S4": "patchcore", "S5": "anomalyclip"}.items():
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        old[s] = dict(zip(list(z["ids"]), z["maps"]))
    maps = {"B0": old}
    b1_final = B1_RESULT.exists() and not json.loads(B1_RESULT.read_text(encoding="utf-8")).get("partial", True)
    for bk in ("B1", "B2", "Hc", "Hs"):                 # Hc / Hs = kho Hydro chuan hoa (QD 110, noi bo)
        if bk in ("B1", "B2") and not (dry or b1_final):
            continue
        if not all((src_dir / f"maps_{s}_{bk}.npz").exists() for s in ("S3", "S4")):
            continue
        maps[bk] = {"S5": old["S5"]}
        for s in ("S3", "S4"):
            z = np.load(src_dir / f"maps_{s}_{bk}.npz", allow_pickle=True)
            maps[bk][s] = dict(zip(list(z["ids"]), z["maps"]))
    if dry:
        have = set(maps["B1"]["S3"]) & set(maps["B1"]["S4"])
        calib1 = [i for i in calib0 if i in have] or sorted(have)[:1]
        ims, test_good = [i for i in ims if i in have] or sorted(have)[:2], [i for i in test_good if i in have]
    else:
        calib1 = json.loads(B1_RESULT.read_text(encoding="utf-8"))["normal_calibration"] if b1_final else calib0
    cal_ids = {"B0": calib0, "B1": calib1, "B2": calib1, "Hc": calib0, "Hs": calib0}
    need = sorted(set(ims) | set(calib0) | set(calib1) | set(test_good))
    cab = {i: e41._cable_mask(i) for i in need}

    def cal_of(bk, s):
        ids = [i for i in cal_ids[bk] if i in maps[bk][s]]
        return ar.calibrate([(maps[bk][s][i], ar.cable_grid(cab[i], maps[bk][s][i].shape)) for i in ids])

    def props(bk, srcs, mode, image_set, k):
        out = {}
        for s in srcs:
            cal = cal_of(bk, s) if mode == "two_tier" else None
            for i in image_set:
                W, H = mf[i]["width"], mf[i]["height"]
                m = maps[bk][s][i]
                b = (ar.legacy_boxes(m, cab[i], W, H, max_regions=10) if mode == "old"
                     else ar.propose(m, cab[i], W, H, cal, top_k=10)["boxes"])
                out.setdefault(i, []).extend({**p, "src": s} for p in b)
        for s in srcs:
            sc = sorted(p["score"] for v in out.values() for p in v if p["src"] == s)
            for v in out.values():
                for p in v:
                    if p["src"] == s:
                        p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
        return {i: e41._nms(out.get(i, []), key=lambda p: -p["rank_pct"])[:k] for i in image_set}
    res = {}
    for bk in maps:
        for srcs in (["S3"], ["S4"], ["S5"], ["S3", "S4", "S5"]):
            if bk != "B0" and srcs == ["S5"]:
                continue                                 # S5 zero-shot: ban do = B0
            for mode, k in (("old", 3), ("old", 5)) + ((("two_tier", 3),) if not dry else ()):   # dry: <10 anh hieu chinh
                P = props(bk, srcs, mode, ims, k)
                r = {ru: e48.prf(P, G, IG, ims) for ru, (G, IG) in R.items() if ru in ("gold_v1", "A", "A_strict")}
                hit = n = 0
                for i in ims:
                    Gi = [g for g in gold.get(i, []) if "spaced" in str(g["class_id"])]
                    hit += len(rs._match(P.get(i, []), [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN))
                    n += len(Gi)
                Tg = props(bk, srcs, mode, test_good, k) if test_good else {}
                res[f"{bk}|{'+'.join(srcs)}|{mode}|top{k}"] = {
                    **r, "spaced_recall_GT1": round(hit / n, 4) if n else None,
                    "fp_per_good_image_114": round(float(np.mean([len(Tg[i]) for i in test_good])), 4) if test_good else None,
                    "fpr_image_114": round(float(np.mean([len(Tg[i]) > 0 for i in test_good])), 4) if test_good else None}
        if not dry:
            P10 = props(bk, ["S3", "S4", "S5"], "old", ims, 10)
            (RUNS / f"proposals_ens_{bk}_old.json").write_text(json.dumps({"config": f"{bk}|S3+S4+S5|old", "proposals": P10},
                                                                          ensure_ascii=False), encoding="utf-8")
    out = {"scored_at": _now(), "dry": dry, "n_dev": len(ims), "calib": {k: len(v) for k, v in cal_ids.items()},
           "n_test_good": len(test_good), "configs": res,
           "note": "QD 108 buoc 3: kho B1 / B2 cho S3 / S4; S5 zero-shot chi doi hieu chinh; dev GT2 (QD 105)"}
    if dry:
        print(json.dumps({"dry_ok": True, "n_configs": len(res), "n_dev": len(ims)}), flush=True)
        return
    e41._write(RES / "b1_score.json", out)
    L = ["| Kho · nguồn · chế độ | F1 GT1 | **F1 GT2** | P · R GT2 | F1 A_strict | R spaced (GT1) | FP / ảnh Good 114 | FPR ảnh 114 |",
         "|---|---|---|---|---|---|---|---|"]
    for n_, r in res.items():
        L.append(f"| {n_} | {r['gold_v1']['f1']} | **{r['A']['f1']}** | {r['A']['p']} · {r['A']['r']} | {r['A_strict']['f1']} | "
                 f"{r['spaced_recall_GT1']} | {r['fp_per_good_image_114']} | {r['fpr_image_114']} |")
    (RES / "b1_score.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


# ----------------------------------------------------------------------------- kho H = anh lanh Hydro chuan hoa (QD 110, noi bo)
HY_RAW = ROOT / "data/raw/cableinspect_ad"
HY_DIR = RUNS / "hydro_bank"                    # ngoai git; licence CC BY-NC-SA — chi thi nghiem noi bo
HY_N_PER_CABLE = 100
LV_STRIP_W = 348                                # trung vi canh ngan dai cap LineVue (cable_map_full.csv, 879 anh, V0 #1553)
MARGIN = 12                                     # LineVue: mask cap noi 12 px


def _lv_light_stats(n=60, seed=110):
    """Thong ke mau pixel CAP LineVue (anh good train_fit, trong mask) — dich chuan hoa anh sang cho Hydro."""
    import random

    from PIL import Image
    mf = e41.manifest()
    held = set(HELD.read_text(encoding="utf-8").split())
    cab = ROOT / "data/clean/LineVue_v1_cable"
    ids = sorted(r["image_id"] for r in mf.values() if r["role"] == "train_fit" and r["label"] == "good" and r["image_id"] not in held)
    random.Random(seed).shuffle(ids)
    px = []
    for i in ids:
        p = Path(mf[i]["path"]).with_suffix(".png")
        if not (cab / "bgfill" / p).exists() or not (cab / "mask" / p).exists():
            continue
        im = np.asarray(Image.open(cab / "bgfill" / p).convert("RGB"), np.float32)
        mk = np.asarray(Image.open(cab / "mask" / p)) > 0
        px.append(im[mk][::50])
        if len(px) >= n:
            break
    a = np.concatenate(px)
    return a.mean(0), a.std(0), len(px)


def _hydro_norm(img, mu_t, sd_t):
    """Anh Hydro RGB -> (dai ngang chuan hoa, khung S3 1920 x 1080, thong tin). Nen xanh -> mask cap (thanh phan lon nhat,
    y < 900) -> nan thang (goc duong tam cap) -> xam 128 ngoai mask noi 12 px -> anh sang: mean / std tung kenh pixel cap ->
    dich LineVue -> cat dai (hang co cap + 12 px; cot cap phu du) -> khung S3: xoay doc, canh ngan = 348 px, giua khung xam."""
    import cv2
    a = np.asarray(img).astype(np.int16)[:900]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    cab = (~((G > R + 15) & (G > B + 15))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cab, 8)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = (lab == k).astype(np.uint8)
    xs, cs = [], []
    for x in range(0, m.shape[1], 20):
        ys = np.where(m[:, x])[0]
        if len(ys) > 100:
            xs.append(x)
            cs.append((ys[0] + ys[-1]) / 2)
    if len(xs) < 20:
        return None
    slope = np.polyfit(xs, cs, 1)[0]
    ang = float(np.degrees(np.arctan(slope)))
    im = np.asarray(img)[:900].copy()
    M = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), ang, 1.0)
    im = cv2.warpAffine(im, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(128, 128, 128))
    m = cv2.warpAffine(m, M, (m.shape[1], m.shape[0]), flags=cv2.INTER_NEAREST, borderValue=0)
    md = cv2.dilate(m, np.ones((2 * MARGIN + 1, 2 * MARGIN + 1), np.uint8))
    f = im.astype(np.float32)
    inside = m > 0
    mu, sd = f[inside].mean(0), f[inside].std(0) + 1e-6
    f[inside] = (f[inside] - mu) / sd * sd_t + mu_t
    f = np.clip(f, 0, 255)
    f[md == 0] = 128
    hcol = m.sum(0)
    good = np.where(hcol >= 0.8 * np.median(hcol[hcol > 0]))[0]
    rows = np.where(md.any(1))[0]
    strip = f[rows[0]:rows[-1] + 1, good[0]:good[-1] + 1].astype(np.uint8)
    # do lech goc con lai sau khi nan (kiem)
    ys_t = [np.where(m[:, x])[0] for x in range(good[0], good[-1], 40)]
    cen = [(y[0] + y[-1]) / 2 for y in ys_t if len(y)]
    resid = float(np.degrees(np.arctan(np.polyfit(range(len(cen)), cen, 1)[0] / 40))) if len(cen) > 2 else None
    v = np.rot90(strip, 1)                                     # doc: canh ngan = chieu rong
    sc = LV_STRIP_W / v.shape[1]
    v = cv2.resize(v, (LV_STRIP_W, int(round(v.shape[0] * sc))), interpolation=cv2.INTER_AREA)
    canvas = np.full((1080, 1920, 3), 128, np.uint8)
    h = min(1080, v.shape[0])
    y0 = (v.shape[0] - h) // 2
    x0 = (1920 - LV_STRIP_W) // 2
    canvas[(1080 - h) // 2:(1080 - h) // 2 + h, x0:x0 + LV_STRIP_W] = v[y0:y0 + h]
    return strip, canvas, {"angle_deg": round(ang, 3), "resid_deg": round(resid, 3) if resid is not None else None,
                           "strip_hw": list(strip.shape[:2]), "cable_px": int(np.median(hcol[good]))}


LV_STRAND_PX = 73.5                             # chu ky soi LineVue tren dai (36 anh B0, tu tuong quan — V0 #1555)
LV_STRIP_H = 353                                # trung vi chieu cao dai LineVue (cung lan do)
HY_STRAND_PX = {"Cable_1": 31.0, "Cable_2": 36.0, "Cable_3": 35.5}   # hydro_vet_chuan.py (V0)


def hydro_prep_strand():
    """[CPU] Bien the H-soi (Andy #1555 "cung size"): tu dai Hydro da nan + chuan hoa anh sang (hydro_bank/strip/) -> phong
    f = 73,5 / chu ky soi Hydro cua cap do (~2,1) de be rong SOI = LineVue -> cat 3 dai con cao 353 px (= dai LineVue) o mep tren /
    giua / mep duoi -> hydro_bank/strip_s/ + canvas_s/ (khung S3: dai con xoay doc, giua khung xam 1920 x 1080)."""
    import cv2
    from PIL import Image
    info = json.loads((HY_DIR / "hydro_bank.json").read_text(encoding="utf-8"))["items"]
    (HY_DIR / "strip_s").mkdir(parents=True, exist_ok=True)
    (HY_DIR / "canvas_s").mkdir(parents=True, exist_ok=True)
    n = 0
    for key, m in info.items():
        cab = m["src"].split("/")[0]
        f = LV_STRAND_PX / HY_STRAND_PX[cab]
        s = np.asarray(Image.open(HY_DIR / "strip" / f"{key}.png"))
        s = cv2.resize(s, (int(round(s.shape[1] * f)), int(round(s.shape[0] * f))), interpolation=cv2.INTER_CUBIC)
        H = s.shape[0]
        for tag, y0 in (("top", 0), ("mid", (H - LV_STRIP_H) // 2), ("bot", H - LV_STRIP_H)):
            sub = s[max(0, y0):max(0, y0) + LV_STRIP_H]
            Image.fromarray(sub).save(HY_DIR / "strip_s" / f"{key}__{tag}.png")
            v = np.rot90(sub, 1)
            canvas = np.full((1080, 1920, 3), 128, np.uint8)
            h = min(1080, v.shape[0])
            yy = (v.shape[0] - h) // 2
            x0 = (1920 - v.shape[1]) // 2
            canvas[(1080 - h) // 2:(1080 - h) // 2 + h, x0:x0 + v.shape[1]] = v[yy:yy + h]
            Image.fromarray(canvas).save(HY_DIR / "canvas_s" / f"{key}__{tag}.png")
            n += 1
    e41._write(RES / "hydro_prep_strand.json", {"at": _now(), "n_substrips": n, "lv_strand_px": LV_STRAND_PX, "lv_strip_h": LV_STRIP_H,
                                                "hy_strand_px": HY_STRAND_PX, "scale_by_cable": {k: round(LV_STRAND_PX / v, 3)
                                                                                                  for k, v in HY_STRAND_PX.items()}})
    print(n, "dai con", flush=True)


def hydro_s3_gpu():
    """[GPU] S3 DINOv2 (cau hinh EXP-031) voi kho H-cap (hydro_bank/canvas, 299) va H-soi (canvas_s, 897) -> ban do 23 x 42 cho 205
    anh danh gia (t10_ids). Kho = 10 % token / anh, seed 0 (nhu EXP-031)."""
    import os
    import time

    import cv2
    import torch
    from PIL import Image
    e31 = _e31()
    os.environ.setdefault("HF_HUB_CACHE", str(e31.HF_CACHE))
    rows = {r["image_id"]: r for r in e31.load_sets()[0]}
    ev = json.loads(T10_IDS.read_text(encoding="utf-8"))["ids"]
    cfg = e31.C["branches"]["dinov2_full"]
    size = tuple(cfg["input_wh"])
    net = e31.Dinov2(cfg)
    info = {}
    for name, sub in (("Hc", "canvas"), ("Hs", "canvas_s")):
        rng = np.random.default_rng(e31.C["seed"])
        t0, parts = time.time(), []
        files = sorted((HY_DIR / sub).glob("*.png"))
        for p in files:
            f = net.feats([np.asarray(Image.open(p).convert("RGB"))], size).reshape(-1, net.m.config.hidden_size)
            k = max(1, int(round(len(f) * e31.C["knn"]["bank_frac"])))
            parts.append(f[torch.from_numpy(rng.choice(len(f), k, replace=False)).cuda()])
        bank = torch.cat(parts)
        maps = []
        for i in ev:
            img = e31.load_img(rows[i])
            m = e31.knn_map(bank, net.feats([img], size)[0], e31.C["knn"]["chunk"])
            maps.append(e31.s0.pixel_to_grid(cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR), e31.GRID))
        np.savez_compressed(RUNS / f"maps_S3_{name}.npz", ids=np.array(ev), maps=np.stack(maps).astype(np.float32))
        info[name] = {"n_bank_images": len(files), "n_bank_patches": int(len(bank)), "t_s": round(time.time() - t0, 1)}
        del bank, parts
        torch.cuda.empty_cache()
    e41._write(RES / "hydro_s3_gpu.json", {"at": _now(), "n_eval": len(ev), "banks": info, **net.info()})


def hydro_prep():
    """[CPU] QD 110: chon 100 khung Hydro KHONG co box / cap (3 cap = 300), rai deu theo video (cach deu trong video) -> chuan
    hoa (`_hydro_norm`, anh sang theo thong ke cap LineVue) -> runs/LVL-EXP-046/hydro_bank/{strip,canvas}/ + hydro_bank.json
    + hinh so sanh Hydro chuan hoa vs LineVue."""
    from PIL import Image
    mu_t, sd_t, n_lv = _lv_light_stats()
    pick = []
    for c in (1, 2, 3):
        d = json.loads((HY_RAW / f"cable_{c}.json").read_text(encoding="utf-8"))
        an = {a["image_id"] for a in d["annotations"]}
        by = {}
        for im in d["images"]:
            if im["id"] not in an:
                by.setdefault(im["file_name"].split("/")[2], []).append(im["file_name"])
        per = {v: max(1, round(HY_N_PER_CABLE * len(L) / sum(map(len, by.values())))) for v, L in by.items()}
        for v, L in sorted(by.items()):
            L = sorted(L)
            step = len(L) / per[v]
            pick += [L[int(k * step)] for k in range(per[v])]
    (HY_DIR / "strip").mkdir(parents=True, exist_ok=True)
    (HY_DIR / "canvas").mkdir(parents=True, exist_ok=True)
    info, skipped = {}, []
    for fn in pick:
        r = _hydro_norm(Image.open(HY_RAW / fn).convert("RGB"), mu_t, sd_t)
        if r is None:
            skipped.append(fn)
            continue
        strip, canvas, meta = r
        key = fn.replace("/", "__").replace(".png", "")
        Image.fromarray(strip).save(HY_DIR / "strip" / f"{key}.png")
        Image.fromarray(canvas).save(HY_DIR / "canvas" / f"{key}.png")
        info[key] = {"src": fn, **meta}
    res = [m["resid_deg"] for m in info.values() if m["resid_deg"] is not None]
    out = {"at": _now(), "n_picked": len(pick), "n_ok": len(info), "skipped": skipped, "lv_light_mu": [round(float(x), 2) for x in mu_t],
           "lv_light_sd": [round(float(x), 2) for x in sd_t], "lv_light_n_images": n_lv, "lv_strip_w": LV_STRIP_W,
           "angle_abs_median": round(float(np.median([abs(m["angle_deg"]) for m in info.values()])), 3),
           "resid_abs_max": round(float(np.max(np.abs(res))), 3) if res else None,
           "cable_px_median": int(np.median([m["cable_px"] for m in info.values()])), "items": info,
           "licence": "Hydro CC BY-NC-SA 4.0 — chi thi nghiem noi bo (QD 110), khong vao nhap / model giao khach"}
    (HY_DIR / "hydro_bank.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "hydro_prep.json", {k: v for k, v in out.items() if k != "items"})
    # hinh so sanh: 3 dai Hydro chuan hoa vs 3 dai LineVue (bgfill crop + rot90) · 2 khung S3
    mf = e41.manifest()
    e31 = _e31()
    rows = {r["image_id"]: r for r in e31.load_sets()[0]}
    cmap = e31.load_sets()[1]
    lv = [i for i in sorted(rows) if rows[i]["role"] == "train_fit" and rows[i]["label"] == "good" and i in cmap
          and cmap[i]["crop_sha256"] and not cmap[i]["flags"]][::97][:3]
    keys = list(info)[::max(1, len(info) // 3)][:3]
    tiles = []
    for k_ in keys:
        tiles.append(("Hydro chuan hoa", np.asarray(Image.open(HY_DIR / "strip" / f"{k_}.png"))))
    for i in lv:
        s_, _ = e31.s0.cable_strip(e31.load_img(rows[i]), json.loads(cmap[i]["crop_xyxy"]), cmap[i]["rot90"] == "True")
        tiles.append(("LineVue", s_))
    Wt = 900
    ims = []
    for lab, t in tiles:
        im = Image.fromarray(np.ascontiguousarray(t)).convert("RGB")
        im = im.resize((Wt, max(1, int(im.height * Wt / im.width))))
        ims.append(im)
    canv = [Image.open(HY_DIR / "canvas" / f"{keys[0]}.png").convert("RGB").resize((480, 270)),
            Image.fromarray(e31.load_img(rows[lv[0]])).convert("RGB").resize((480, 270))]
    Hs = sum(i.height + 6 for i in ims) + 290
    sheet = Image.new("RGB", (Wt, Hs), "white")
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height + 6
    sheet.paste(canv[0], (0, y + 10))
    sheet.paste(canv[1], (Wt - 480 + 60, y + 10) if Wt >= 960 else (420, y + 10))
    FIGS = HERE / "figs"
    FIGS.mkdir(exist_ok=True)
    sheet.save(FIGS / "hydro_norm.jpg", quality=88)
    print(json.dumps({k: v for k, v in out.items() if k not in ("items", "skipped")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    import numpy as np
    {"score": score, "sweep": sweep, "fine_gpu": fine_gpu, "fine_score": fine_score, "t10_ids": t10_ids,
     "t10_score": t10_score, "s5_score": s5_score, "b1_select": b1_select, "b1_push": b1_push, "b1_pull": b1_pull, "b1_s3_gpu": b1_s3_gpu, "b1_score": b1_score, "hydro_prep": hydro_prep, "hydro_prep_strand": hydro_prep_strand, "hydro_s3_gpu": hydro_s3_gpu}[sys.argv[1] if len(sys.argv) > 1 else "score"]()
