"""LVL-EXP-035 v1.0 — phan tich CPU tren du lieu EXP-034 (Hydro TRAIN, noi bo), README §2 (QD 55):
  P1 tinh thong nhat ma lop theo loi vat ly + bo phieu khung (mode vs nguong) + on dinh qua lan rut anchors
  P2 anchors lop x gradation + can bang khung / loi (K = tat ca, E-crop0)
  P3 gom cum vung loi (HDBSCAN / phan cap) cham bang 7 lop chuyen gia
Dung lai exp034.py (load_split, load_embeddings, defect_index, per_defect, macro_w, boot_weights, fold_roles, gold_guard...).
Chay tu goc repo:
  python scripts/run_exp.py LVL-EXP-035 -- python experiments/LVL-EXP-035_20261018_NHAT_QUAN_GRADATION_GOM_CUM_HYDRO/exp035.py
@req SRS-CS-001"""
import importlib.util
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import anchors as A  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
SEED = C["seed"]
RES, FIGS = HERE / "results", HERE / "figs"
E34 = ROOT / "experiments" / "LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1"
_spec = importlib.util.spec_from_file_location("exp034", E34 / "exp034.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)
EMB, MET = C["embedding"], C["method"]
EI = A.EMBEDDINGS.index(EMB)


def _write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float), encoding="utf-8")


def _r(x, n=4):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), n)


def _ci(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    return [_r(np.percentile(v, 2.5)), _r(np.percentile(v, 97.5))] if len(v) else [None, None]


# ----------------------------------------------------------------------------- du lieu + C0
def gradation_of(regions):
    """Noi attributes.gradation theo (frame, k) — cung thu tu hydro_gold._labels; kiem lop + unit khop tung vung."""
    pc = yaml.safe_load((ROOT / C["data"]["hydro_project"]).read_text(encoding="utf-8"))
    cmap = {x["name"]: x["class_id"] for x in pc["classes"]}
    root = ROOT / C["data"]["hydro_root"]
    per = defaultdict(list)
    for n in (1, 2, 3):
        d = json.loads((root / f"cable_{n}.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        ids = {im["id"]: Path(im["file_name"]).stem for im in d["images"]}
        boxes = defaultdict(list)
        for a in d["annotations"]:
            at = a.get("attributes") or {}
            boxes[(ids[a["image_id"]], at.get("anomaly_id", ""), cat[a["category_id"]])].append(a)
        for (f, aid, name), al in boxes.items():
            for a in al:
                per[f].append((cmap[name], f"C{n:02d}:{aid}", (a.get("attributes") or {}).get("gradation")))
    out, bad = [], 0
    for r in regions:
        c, u, g = per[r["frame"]][r["k"]]
        bad += (c, u) != (r["cls"], r["unit"])
        out.append(g)
    return out, bad


def load():
    ctx = X.load_ctx()
    guard = X.gold_guard(ctx)
    F, regions = X.load_split()
    E, info = X.load_embeddings(X.RUNS)
    byid = {r["region_id"]: r for r in regions}
    sub = [byid[i] for i in info["region_ids"]]
    X.assert_no_gold(sub, guard)
    z = np.load(X.RUNS / "oof_predictions.npz")
    grad, bad = gradation_of(sub)
    c0 = {"regions_sha256_ok": True, "embeddings_sha256_ok": True, "n_regions": len(sub), "gold_or_non_train": 0,
          "gradation_join_mismatch": int(bad), "gradation_missing": int(sum(g is None for g in grad))}
    if bad or c0["gradation_missing"]:
        raise SystemExit(f"DUNG C0: noi gradation lech {bad}, thieu {c0['gradation_missing']}")
    return F, sub, E, z, grad, guard, c0


def main_score(correct, rdef, rmode, dcls, nC, W=None):
    """Diem chinh EXP-034: top-1 macro 7 lop cap loi vat ly, trung binh 2 che do. W (B, n_def) -> (B,); None -> so."""
    pd = X.per_defect(correct, rdef, rmode, len(dcls))
    Wm = np.ones((1, len(dcls))) if W is None else W
    s = np.nanmean(np.array([X.macro_w(pd[m], Wm, dcls, nC) for m in range(len(X.MODES))]), 0)
    return float(s[0]) if W is None else s


# ----------------------------------------------------------------------------- P1
def vote(labels, s1, w, rule, t):
    cnt = defaultdict(float)
    for l, ww in zip(labels, w):
        cnt[l] += ww
    tot = sum(cnt.values())
    best = max(cnt.values())
    tied = [l for l, v in cnt.items() if v == best]
    if rule == "mode":
        if len(tied) == 1:
            return tied[0]
        ms = {l: np.mean([s for ll, s in zip(labels, s1) if ll == l]) for l in tied}
        return max(sorted(tied), key=lambda l: ms[l])
    return tied[0] if (len(tied) == 1 and best / tot >= t - 1e-12) else None


def p1_one(top1, s1, true, rdef, rmode, dcls, nC, area, W):
    nD = len(dcls)
    groups = defaultdict(list)
    for p, d in enumerate(rdef):
        groups[d].append(p)
    multi = [d for d in range(nD) if len(groups[d]) >= 2]
    ncodes = np.array([len(set(top1[groups[d]])) for d in range(nD)])
    ent = []
    for d in range(nD):
        c = Counter(top1[groups[d]].tolist())
        n = sum(c.values())
        ent.append(-sum(v / n * math.log2(v / n) for v in c.values()))
    ent = np.array(ent)
    correct = top1 == true
    frame_def = np.array([correct[groups[d]].mean() for d in range(nD)])
    out = {"frame_level_main_score": _r(main_score(correct, rdef, rmode, dcls, nC)),
           "frame_level_defect_macro": _r(X.macro_w(frame_def, np.ones((1, nD)), dcls, nC)[0]),
           "n_defects": nD, "n_defects_multi_frame": len(multi),
           "consistent_rate_multi": _r(np.mean(ncodes[multi] == 1)),
           "mean_codes_per_defect_multi": _r(np.mean(ncodes[multi])),
           "codes_hist_multi": dict(Counter(ncodes[multi].tolist())),
           "mean_entropy_bits_multi": _r(np.mean(ent[multi])),
           "per_class_consistent_multi": {}, "votes": {}}
    out["_frame_def"] = frame_def
    rules = [("mode", None, False), ("thr", C["p1"]["vote_threshold_main"], False), ("thr", C["p1"]["vote_threshold_main"], True)]
    rules += [("thr", t, False) for t in C["p1"]["vote_thresholds_sens"]]
    for rule, t, wtd in rules:
        name = rule if rule == "mode" else f"thr{t}" + ("_w" if wtd else "")
        lab = np.full(nD, -1)
        for d in range(nD):
            ps = groups[d]
            w = np.sqrt(area[ps]) if wtd else np.ones(len(ps))
            v = vote(top1[ps].tolist(), s1[ps].tolist(), w.tolist(), rule, t)
            lab[d] = -1 if v is None else v
        cov = lab >= 0
        acc_cov = np.where(cov, (lab == dcls).astype(float), np.nan)
        acc_all = (lab == dcls).astype(float)
        out["votes"][name] = {"coverage": _r(cov.mean()),
                              "acc_on_assigned_macro": _r(X.macro_w(acc_cov, np.ones((1, nD)), dcls, nC)[0]),
                              "acc_uncertain_as_wrong_macro": _r(X.macro_w(acc_all, np.ones((1, nD)), dcls, nC)[0]),
                              "n_uncertain": int((~cov).sum())}
        out["_lab_" + name] = lab
    for c in range(nC):
        j = [d for d in multi if dcls[d] == c]
        out["per_class_consistent_multi"][c] = {"n": len(j), "consistent": _r(np.mean(ncodes[j] == 1)) if j else None,
                                               "mean_codes": _r(np.mean(ncodes[j])) if j else None}
    # bootstrap ghep cap (W chung): khung vs bo phieu
    fb = X.macro_w(frame_def, W, dcls, nC)
    for name in ("mode", f"thr{C['p1']['vote_threshold_main']}"):
        lab = out["_lab_" + name]
        a_cov = np.where(lab >= 0, (lab == dcls).astype(float), np.nan)
        a_all = (lab == dcls).astype(float)
        vb, vab = X.macro_w(a_cov, W, dcls, nC), X.macro_w(a_all, W, dcls, nC)
        out["votes"][name]["ci95_acc_on_assigned"] = _ci(vb)
        out["votes"][name]["ci95_diff_vs_frame_on_assigned"] = _ci(vb - fb)
        out["votes"][name]["ci95_diff_vs_frame_uncertain_as_wrong"] = _ci(vab - fb)
        out["votes"][name]["diff_vs_frame_on_assigned"] = _r(out["votes"][name]["acc_on_assigned_macro"] - out["frame_level_defect_macro"])
    cm = np.array([[1.0 if ncodes[d] == 1 else 0.0 for d in range(nD)]])
    mm = np.array([d in set(multi) for d in range(nD)])
    out["ci95_consistent_rate_multi"] = _ci([np.average(cm[0][mm], weights=W[b][mm]) if W[b][mm].sum() else np.nan for b in range(len(W))])
    out["ci95_frame_level_defect_macro"] = _ci(fb)
    return out


def run_p1(sub, z, classes, rdef, rmode, dcls, true, W):
    nC = len(classes)
    oof = z["oof"]
    area = np.array([sub[i]["box"][2] * sub[i]["box"][3] for i in oof], float)
    res = {"config": f"{EMB}|{MET}", "settings": {}}
    for K, draws in C["p1"]["k_settings"]:
        runs = []
        for d in draws:
            key = f"{EMB}|{MET}|{K}|{d}"
            runs.append(p1_one(z[key + "|top3"][:, 0], z[key + "|s1"], true, rdef, rmode, dcls, nC, area, W))
        agg = {}
        for k in ("frame_level_main_score", "frame_level_defect_macro", "consistent_rate_multi", "mean_codes_per_defect_multi",
                  "mean_entropy_bits_multi"):
            v = [r[k] for r in runs]
            agg[k] = {"mean": _r(np.mean(v)), "std": _r(np.std(v)) if len(v) > 1 else 0.0}
        agg["votes"] = {}
        for name in runs[0]["votes"]:
            agg["votes"][name] = {k: {"mean": _r(np.mean([r["votes"][name][k] for r in runs])),
                                      "std": _r(np.std([r["votes"][name][k] for r in runs])) if len(runs) > 1 else 0.0}
                                  for k in ("coverage", "acc_on_assigned_macro", "acc_uncertain_as_wrong_macro")}
        clean = [{k: v for k, v in r.items() if not k.startswith("_")} for r in runs]
        res["settings"][str(K)] = {"draws": draws, "aggregate": agg, "per_draw": clean,
                                   "n_defects": runs[0]["n_defects"], "n_defects_multi_frame": runs[0]["n_defects_multi_frame"]}
    # on dinh qua 5 lan rut
    res["cross_draw"] = {}
    for K in C["p1"]["cross_draw_k"]:
        T = np.stack([z[f"{EMB}|{MET}|{K}|{d}|top3"][:, 0] for d in range(5)])
        all_same = (T == T[0]).all(0)
        pairs = [np.mean(T[a] == T[b]) for a in range(5) for b in range(a + 1, 5)]
        res["cross_draw"][str(K)] = {"regions_same_top1_all_5_draws": _r(all_same.mean()), "mean_pairwise_agreement": _r(np.mean(pairs))}
    return res


# ----------------------------------------------------------------------------- P2
def run_p2(F, sub, E, z, grad, guard, classes, rdef, rmode, dcls, true, W):
    nC = len(classes)
    roles = X.fold_roles(F)
    uf = {u: int(f) for u, f in F["unit_fold"].items()}
    dev = X.oof_index(sub, roles, uf)
    oof = [i for f in sorted(dev) for i in dev[f]]
    if list(oof) != z["oof"].tolist():
        raise SystemExit("DUNG C0: thu tu OOF lech EXP-034")
    pos = {i: p for p, i in enumerate(oof)}
    Q = E[:, EI].astype(np.float32)
    names = ["B0", "B1", "G1", "G2"] + [f"G3_d{d}" for d in range(C["p2"]["n_draws"])] + [f"G4_d{d}" for d in range(C["p2"]["n_draws"])]
    pred = {n: np.full((len(oof), 3), -1, int) for n in names}
    n_anchor = defaultdict(list)
    for f in sorted(dev):
        ro = roles[f]
        anc = [i for i, r in enumerate(sub) if ro[r["unit"]] == "A-anchor"]
        dev_units = {sub[i]["unit"] for i in dev[f]}
        if dev_units & {sub[i]["unit"] for i in anc}:
            raise SystemExit("DUNG C0: anchors giao A-dev")
        A.check_disjoint([{"anchor_id": sub[i]["region_id"], "unit": sub[i]["unit"], "sha256": sub[i].get("sha256", "")} for i in anc],
                         gold_shas=guard["gold_shas"], gold_units=guard["gold_units"], dev_units=dev_units)
        q = dev[f]
        P = [pos[i] for i in q]

        def item(i):
            return {"anchor_id": sub[i]["region_id"], "unit": sub[i]["unit"], "emb": Q[i]}

        by_c = defaultdict(list)
        for i in anc:
            by_c[sub[i]["cls"]].append(i)
        bank = A.build_bank({c: [item(i) for i in v] for c, v in by_c.items()}, seed=SEED)
        pred["B0"][P] = X.rank_top(X.score_matrix(Q[q], bank, "S-knn", classes))[0]
        pred["B1"][P] = X.rank_top(X.score_matrix(Q[q], bank, "S-proto", classes))[0]
        # G1: prototype lop x gradation, diem lop = max
        sub_keys = sorted({f"{sub[i]['cls']}||{grad[i]}" for i in anc})
        sb = A.build_bank({k: [item(i) for i in anc if f"{sub[i]['cls']}||{grad[i]}" == k] for k in sub_keys}, seed=SEED)
        S = X.score_matrix(Q[q], sb, "S-proto", sub_keys)
        Sc = np.full((len(q), nC), -np.inf)
        for j, k in enumerate(sub_keys):
            c = classes.index(k.split("||")[0])
            Sc[:, c] = np.maximum(Sc[:, c], S[:, j])
        pred["G1"][P] = X.rank_top(Sc)[0]
        # G2: can bang loi — trung binh moi loi, roi prototype lop
        g2 = {}
        for c, v in by_c.items():
            du = defaultdict(list)
            for i in v:
                du[sub[i]["defect"]].append(i)
            g2[c] = [{"anchor_id": dk, "unit": sub[ii[0]]["unit"], "emb": A.l2n(A.l2n(Q[ii]).mean(0))} for dk, ii in sorted(du.items())]
        b2 = A.build_bank(g2, seed=SEED)
        pred["G2"][P] = X.rank_top(X.score_matrix(Q[q], b2, "S-proto", classes))[0]
        # G3 / G4: S-knn <= cap khung / loi
        for cap, tag in zip(C["p2"]["cap_per_defect"], ("G3", "G4")):
            for d in range(C["p2"]["n_draws"]):
                rng = random.Random(f"{SEED}:{f}:{cap}:{d}")
                sel = defaultdict(list)
                du = defaultdict(list)
                for i in anc:
                    du[(sub[i]["cls"], sub[i]["defect"])].append(i)
                for (c, _), ii in sorted(du.items()):
                    ii = sorted(ii, key=lambda i: sub[i]["region_id"])
                    sel[c] += rng.sample(ii, min(cap, len(ii)))
                bk = A.build_bank({c: [item(i) for i in v] for c, v in sel.items()}, seed=SEED)
                pred[f"{tag}_d{d}"][P] = X.rank_top(X.score_matrix(Q[q], bk, "S-knn", classes))[0]
                n_anchor[tag].append(sum(len(v) for v in sel.values()))
        n_anchor["all"].append(len(anc))
    ref = z[f"{EMB}|S-knn|all|0|top3"][:, 0]
    b0_match = float(np.mean(pred["B0"][:, 0] == ref))
    if b0_match < 1.0:
        raise SystemExit(f"DUNG C0: B0 khong tai lap EXP-034 ({b0_match:.4f})")

    def score(t3, Wb=None):
        return main_score(t3[:, 0] == true, rdef, rmode, dcls, nC, Wb)

    def top3(t3):
        return main_score((t3 == true[:, None]).any(1), rdef, rmode, dcls, nC)

    def recall(t3):
        c = t3[:, 0] == true
        return {classes[j]: _r(c[true == j].mean()) for j in range(nC)}

    res = {"c0_b0_reproduces_exp034_top1": b0_match, "anchors_per_fold_mean": {k: _r(np.mean(v), 1) for k, v in n_anchor.items()},
           "configs": {}, "paired_diffs": {}}
    boot = {}
    for n in ("B0", "B1", "G1", "G2"):
        boot[n] = score(pred[n], W)
        res["configs"][n] = {"top1_main": _r(score(pred[n])), "top3_main": _r(top3(pred[n])), "ci95": _ci(boot[n]),
                             "recall_frame": recall(pred[n])}
    for tag in ("G3", "G4"):
        ks = [f"{tag}_d{d}" for d in range(C["p2"]["n_draws"])]
        v = [score(pred[k]) for k in ks]
        boot[tag] = np.mean([score(pred[k], W) for k in ks], 0)
        res["configs"][tag] = {"top1_main": {"mean": _r(np.mean(v)), "std": _r(np.std(v))},
                               "top3_main": {"mean": _r(np.mean([top3(pred[k]) for k in ks]))}, "ci95_mean_draws": _ci(boot[tag])}
    for a, b in (("G1", "B1"), ("G2", "B1"), ("G1", "B0"), ("G3", "B0"), ("G4", "B0"), ("B1", "B0")):
        dlt = boot[a] - boot[b]
        res["paired_diffs"][f"{a}-{b}"] = {"mean": _r(np.nanmean(dlt)), "ci95": _ci(dlt), "better": bool(_ci(dlt)[0] is not None and _ci(dlt)[0] > 0)}
    return res, pred


# ----------------------------------------------------------------------------- P3
def cluster_metrics(labels, y, yg, mixed_thr):
    from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
    labels, y = np.asarray(labels), np.asarray(y)
    keep = labels >= 0
    out = {"n_points": int(len(y)), "noise_frac": _r(1 - keep.mean()), "n_clusters": int(len(set(labels[keep])))}
    if keep.sum() == 0:
        return out
    L, Y = labels[keep], y[keep]
    pur, mixed = 0, 0
    for c in set(L):
        m = Counter(Y[L == c].tolist()).most_common(1)[0][1]
        pur += m
        mixed += m / (L == c).sum() < mixed_thr
    out.update({"purity": _r(pur / keep.sum()), "ARI": _r(adjusted_rand_score(Y, L)), "NMI": _r(normalized_mutual_info_score(Y, L)),
                "mixed_clusters": int(mixed), "mixed_frac": _r(mixed / max(1, out["n_clusters"])),
                "NMI_class_x_gradation": _r(normalized_mutual_info_score(np.asarray(yg)[keep], L)),
                "classes_split": {}, "review_images_approx": 5 * out["n_clusters"]})
    for k in sorted(set(Y.tolist())):
        cnt = Counter(L[Y == k].tolist())
        tot = sum(cnt.values())
        out["classes_split"][int(k)] = int(sum(v / tot >= 0.10 for v in cnt.values()))
    return out


def fit(alg, p, Xn):
    from sklearn.cluster import HDBSCAN, AgglomerativeClustering
    if alg == "hdbscan":
        return HDBSCAN(min_cluster_size=p, metric="euclidean").fit_predict(Xn)
    return AgglomerativeClustering(n_clusters=p, metric="cosine", linkage="average").fit_predict(Xn)


def run_p3(sub, E, grad, classes):
    from sklearn.metrics import adjusted_rand_score
    Q = A.l2n(E[:, EI].astype(np.float32))
    cfg = C["p3"]
    du = defaultdict(list)
    for i, r in enumerate(sub):
        du[r["defect"]].append(i)
    dk = sorted(du)
    pts = {"defect_mean": (A.l2n(np.stack([Q[du[k]].mean(0) for k in dk])),
                           [classes.index(k.split("|", 1)[1]) for k in dk],
                           [f"{k.split('|', 1)[1]}||{Counter(grad[i] for i in du[k]).most_common(1)[0][0]}" for k in dk], dk)}
    rng = random.Random(SEED)
    fi = [i for k in dk for i in rng.sample(sorted(du[k]), min(cfg["frames_cap"], len(du[k])))]
    pts[f"frames_cap{cfg['frames_cap']}"] = (Q[fi], [classes.index(sub[i]["cls"]) for i in fi],
                                             [f"{sub[i]['cls']}||{grad[i]}" for i in fi], [sub[i]["defect"] for i in fi])
    res = {"classes": classes, "points": {}, "note": "diem = vung TRAIN Hydro; 7 lop chuyen gia chi dung de CHAM (khong vao gom cum)"}
    for pname, (Xn, y, yg, grp) in pts.items():
        res["points"][pname] = {"n": len(y), "runs": {}}
        for alg, ps in (("hdbscan", cfg["hdbscan_min_cluster_size"]), ("agglo", cfg["agglo_n_clusters"])):
            for p in ps:
                full = fit(alg, p, Xn)
                m = cluster_metrics(full, y, yg, cfg["mixed_majority"])
                # on dinh: lay mau 80 % theo loi vat ly
                groups = sorted(set(grp))
                aris = []
                for s in range(cfg["stability_subsamples"]):
                    r2 = random.Random(f"{SEED}:stab:{s}")
                    keepg = set(r2.sample(groups, int(round(cfg["stability_frac"] * len(groups)))))
                    idx = [i for i, g in enumerate(grp) if g in keepg]
                    lab = fit(alg, p, Xn[idx])
                    aris.append(adjusted_rand_score(np.asarray(full)[idx], lab))
                m["stability_ARI_mean"] = _r(np.mean(aris))
                m["stability_ARI_min"] = _r(np.min(aris))
                res["points"][pname]["runs"][f"{alg}_{p}"] = m
    return res


# ----------------------------------------------------------------------------- hinh
def figs(p1, p2, p3, classes):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIGS.mkdir(parents=True, exist_ok=True)
    # Hinh 1: so ma / loi (K = tat ca)
    h = p1["settings"]["all"]["per_draw"][0]["codes_hist_multi"]
    ks = sorted(int(k) for k in h)
    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    ax.bar([str(k) for k in ks], [h[k] if k in h else h[str(k)] for k in ks], color="#4C78A8")
    ax.set_xlabel("Số mã lớp top-1 khác nhau trong một lỗi vật lý")
    ax.set_ylabel("Số lỗi vật lý (≥ 2 khung)")
    ax.set_title("P1 — Tính thống nhất (E-crop0 | S-knn, K = tất cả)")
    fig.tight_layout()
    fig.savefig(FIGS / "p1_codes_per_defect.png", dpi=150)
    plt.close(fig)
    # Hinh 2: bo phieu — do phu vs do dung
    v = p1["settings"]["all"]["per_draw"][0]["votes"]
    fr = p1["settings"]["all"]["per_draw"][0]["frame_level_defect_macro"]
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    for n, d in v.items():
        ax.scatter(d["coverage"], d["acc_on_assigned_macro"], s=40)
        ax.annotate(n, (d["coverage"], d["acc_on_assigned_macro"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.axhline(fr, ls="--", c="gray", lw=1)
    ax.text(0.02, fr + 0.005, f"cấp khung {fr:.3f}", fontsize=7, color="gray", transform=ax.get_yaxis_transform())
    ax.set_xlabel("Độ phủ (lỗi được gán / mọi lỗi)")
    ax.set_ylabel("Độ đúng trên phần được gán (macro 7 lớp)")
    ax.set_title("P1 — Bỏ phiếu khung (K = tất cả)")
    fig.tight_layout()
    fig.savefig(FIGS / "p1_vote_coverage_accuracy.png", dpi=150)
    plt.close(fig)
    # Hinh 3: P2
    names = ["B0", "B1", "G1", "G2", "G3", "G4"]
    vals, lo, hi = [], [], []
    for n in names:
        c = p2["configs"][n]
        t = c["top1_main"]["mean"] if isinstance(c["top1_main"], dict) else c["top1_main"]
        ci = c.get("ci95") or c.get("ci95_mean_draws")
        vals.append(t)
        lo.append(t - ci[0])
        hi.append(ci[1] - t)
    lab = ["B0 S-knn\nmọi khung", "B1 S-proto\nlớp", "G1 S-proto\nlớp×gradation", "G2 S-proto\ncân bằng lỗi",
           "G3 S-knn\n≤1 khung/lỗi", "G4 S-knn\n≤3 khung/lỗi"]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.bar(lab, vals, yerr=[lo, hi], capsize=3, color=["#4C78A8", "#72B7B2", "#F58518", "#E45756", "#54A24B", "#B279A2"])
    ax.set_ylabel("Top-1 macro 7 lớp cấp lỗi vật lý")
    ax.set_title("P2 — Anchors lớp × gradation + cân bằng khung (K = tất cả, KTC 95 %)")
    ax.tick_params(axis="x", labelsize=7)
    fig.tight_layout()
    fig.savefig(FIGS / "p2_configs.png", dpi=150)
    plt.close(fig)
    # Hinh 4: P3 do thuan vs nhieu
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    for pname, mk in zip(p3["points"], ("o", "^")):
        for rn, m in p3["points"][pname]["runs"].items():
            if m.get("purity") is None:
                continue
            ax.scatter(m["noise_frac"], m["purity"], marker=mk, s=40)
            ax.annotate(f"{rn} ({m['n_clusters']})", (m["noise_frac"], m["purity"]), fontsize=6, xytext=(3, 2), textcoords="offset points")
    ax.set_xlabel("Tỉ lệ nhiễu (không vào cụm)")
    ax.set_ylabel("Độ thuần (so 7 lớp)")
    ax.set_title("P3 — Gom cụm vùng lỗi (o = 1 điểm / lỗi, ^ = ≤3 khung / lỗi)")
    fig.tight_layout()
    fig.savefig(FIGS / "p3_purity_noise.png", dpi=150)
    plt.close(fig)


def main():
    F, sub, E, z, grad, guard, c0 = load()
    classes = sorted({r["cls"] for r in sub})
    rdef, rmode, dcls, defects, true = X.defect_index(sub, z["oof"].tolist(), classes)
    W = X.boot_weights(dcls, C["bootstrap"]["n"], C["bootstrap"]["seed"])
    p1 = run_p1(sub, z, classes, rdef, rmode, dcls, true, W)
    p1.update({"exp": C["exp"], "classes": classes, "c0": c0})
    _write(RES / "p1_consistency.json", p1)
    print("P1 xong", json.dumps(p1["settings"]["all"]["aggregate"], ensure_ascii=False)[:600], flush=True)
    p2, _ = run_p2(F, sub, E, z, grad, guard, classes, rdef, rmode, dcls, true, W)
    p2.update({"exp": C["exp"], "classes": classes, "gradation_counts": dict(Counter(grad))})
    _write(RES / "p2_gradation.json", p2)
    print("P2 xong", json.dumps({k: v["top1_main"] for k, v in p2["configs"].items()}, ensure_ascii=False), flush=True)
    p3 = run_p3(sub, E, grad, classes)
    p3["exp"] = C["exp"]
    _write(RES / "p3_cluster.json", p3)
    print("P3 xong", flush=True)
    figs(p1, p2, p3, classes)
    print("hinh xong", flush=True)


if __name__ == "__main__":
    main()
