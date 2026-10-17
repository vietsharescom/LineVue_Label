"""LVL-EXP-020 — Phuong an B (LVL-RPT-014 §5.1): DINOv2 + kNN tren o anh good (B2) va probe logistic (B3)
-> diem cap anh (AUROC, AIMS E10) + heatmap -> POINT + OBB moi vung.
  python scripts/run_exp.py LVL-EXP-020 -- python experiments/LVL-EXP-020_20261017_PHUONG_AN_B_AD_POINT_OBB/exp020.py
  --limit N (thu kho: N anh moi tap) · --score-only (dung dac trung da luu)
Dac trung + diem o luu runs/LVL-EXP-020/ (ngoai git). @req SRS-P1-002 SRS-CS-005 D-06 D-08"""
import argparse
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import geometry  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES, RUNS = HERE / "results", ROOT / "runs" / "LVL-EXP-020"
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])


def rows_of(role):
    return [r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8")) if r.get("role") == role]


def extract(rows, tag, limit):
    """-> patch [N, 2304, 384] fp16 (chuan hoa L2), glob [N, 768] (CLS + trung binh o). Luu .npz, chay lai thi doc."""
    out = RUNS / f"feat_{tag}.npz"
    if out.exists() and not limit:
        z = np.load(out, allow_pickle=True)
        if list(z["ids"]) == [r["image_id"] for r in rows]:
            return z["patch"], z["glob"]
    import torch
    from PIL import Image
    from transformers import AutoModel
    m = AutoModel.from_pretrained(C["features"]["model"], local_files_only=True, torch_dtype=torch.float16).cuda().eval()
    W, H = C["features"]["input_wh"]
    P, G = [], []
    torch.cuda.reset_peak_memory_stats()
    t = time.time()
    for i, r in enumerate(rows):
        im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB").resize((W, H), Image.BICUBIC)
        x = torch.from_numpy(((np.asarray(im, np.float32) / 255 - MEAN) / STD).transpose(2, 0, 1)).unsqueeze(0).half().cuda()
        with torch.inference_mode():
            h = m(pixel_values=x).last_hidden_state[0]          # [1 + 2304, 384]
        pt = torch.nn.functional.normalize(h[1:].float(), dim=-1)
        P.append(pt.half().cpu().numpy())
        G.append(torch.cat([h[0].float(), h[1:].float().mean(0)]).cpu().numpy())
        if i % 200 == 0 or i == len(rows) - 1:
            print(f"  dac trung {tag} ({i + 1}/{len(rows)}) {time.time() - t:.0f}s VRAM {torch.cuda.max_memory_allocated() / 2**20:.0f}MB", flush=True)
    vram = torch.cuda.max_memory_allocated() / 2**20
    del m
    torch.cuda.empty_cache()
    P, G = np.stack(P), np.stack(G)
    RUNS.mkdir(parents=True, exist_ok=True)
    if not limit:
        np.savez(out, patch=P, glob=G, ids=np.array([r["image_id"] for r in rows]))
    (RUNS / f"vram_{tag}.json").write_text(json.dumps({"vram_peak_mb": round(vram), "sec": round(time.time() - t, 1)}), encoding="utf-8")
    return P, G


def knn_scores(bank, patches):
    """Khoang cach cosin toi o gan nhat trong bo nho: 1 - max cos. -> [N, 2304]."""
    import torch
    B = torch.from_numpy(bank).cuda()
    out = np.zeros(patches.shape[:2], np.float32)
    ch = C["knn"]["chunk"]
    for i in range(len(patches)):
        q = torch.from_numpy(patches[i]).cuda()
        best = torch.cat([(q[j:j + ch] @ B.T).max(1).values for j in range(0, len(q), ch)])
        out[i] = (1 - best.float()).cpu().numpy()
    del B
    torch.cuda.empty_cache()
    return out


def image_score(ps):
    k = max(1, int(round(ps.shape[1] * 0.01)))
    return np.sort(ps, 1)[:, -k:].mean(1)


def auroc(y, s):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, s)) if len(set(y)) == 2 else None


def ap(y, s):
    from sklearn.metrics import average_precision_score
    return float(average_precision_score(y, s)) if len(set(y)) == 2 else None


def counts(y, pred):
    tp = int(sum(a and b for a, b in zip(y, pred))); fp = int(sum((not a) and b for a, b in zip(y, pred)))
    fn = int(sum(a and not b for a, b in zip(y, pred))); tn = int(sum((not a) and not b for a, b in zip(y, pred)))
    P = tp / (tp + fp) if tp + fp else 0.0; R = tp / (tp + fn) if tp + fn else 0.0
    fpr = fp / (fp + tn) if fp + tn else None
    return {"n": len(y), "tp": tp, "fn": fn, "fp": fp, "tn": tn, "precision": round(P, 4), "recall": round(R, 4),
            "f1": round(2 * P * R / (P + R), 4) if P + R else 0.0, "tpr": round(R, 4), "fpr": None if fpr is None else round(fpr, 4),
            "youden": None if fpr is None else round(R - fpr, 4)}


def best_thr(y, s):
    best, bt = -9, None
    for t in sorted(set(s)):
        c = counts(y, [v >= t for v in s])
        if c["youden"] is not None and c["youden"] > best:
            best, bt = c["youden"], t
    return bt


def evaluate(name, rows, s):
    y = [r["label"] == C["scoring"]["positive"] for r in rows]
    s = [float(v) for v in s]
    thr = best_thr(y, s)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r["physical_unit_id"]].append(i)
    keys = sorted(groups)
    rng = random.Random(C["scoring"]["bootstrap"]["seed"])
    shuf = keys[:]; rng.shuffle(shuf)
    half = [set(shuf[::2]), set(shuf[1::2])]                 # so cheo: nguong chon tren nua nay, cham nua kia
    cross = []
    for a, b in ((0, 1), (1, 0)):
        ia = [i for k in half[a] for i in groups[k]]; ib = [i for k in half[b] for i in groups[k]]
        t = best_thr([y[i] for i in ia], [s[i] for i in ia])
        cross += [(y[i], s[i] >= t) for i in ib]
    au, aps = [], []
    for _ in range(C["scoring"]["bootstrap"]["n"]):
        idx = [i for k in (rng.choice(keys) for _ in keys) for i in groups[k]]
        v = auroc([y[i] for i in idx], [s[i] for i in idx])
        if v is not None:
            au.append(v)

    def ci(v):
        v = sorted(v)
        return [round(v[int(0.025 * len(v))], 4), round(v[int(0.975 * len(v)) - 1], 4)] if v else None

    both = {r["run"] for r in rows if r["label"] == "anomaly"} & {r["run"] for r in rows if r["label"] == "good"}
    ib = [i for i, r in enumerate(rows) if r["run"] in both]
    by_run = {}
    for run in sorted({r["run"] for r in rows}):
        ii = [i for i, r in enumerate(rows) if r["run"] == run]
        by_run[run] = {"auroc": auroc([y[i] for i in ii], [s[i] for i in ii]), **counts([y[i] for i in ii], [s[i] >= thr for i in ii])}
    res = {"method": name, "n": len(rows), "auroc": round(auroc(y, s), 4), "auroc_ci95_group": ci(au), "ap": round(ap(y, s), 4),
           "threshold_youden_train_dev": thr, "at_threshold_optimistic": counts(y, [v >= thr for v in s]),
           "at_threshold_crossfit": counts([a for a, _ in cross], [b for _, b in cross]),
           "runs_with_both_labels": sorted(both),
           "auroc_runs_with_both_labels": round(auroc([y[i] for i in ib], [s[i] for i in ib]), 4) if ib else None,
           "by_run": by_run}
    o, cf = res["at_threshold_optimistic"], res["at_threshold_crossfit"]
    print(f"[{name}] AUROC {res['auroc']} KTC {res['auroc_ci95_group']} AP {res['ap']} · luot co 2 nhan AUROC {res['auroc_runs_with_both_labels']} · "
          f"nguong J: P {o['precision']} R {o['recall']} F1 {o['f1']} FPR {o['fpr']} · cheo: P {cf['precision']} R {cf['recall']} F1 {cf['f1']}", flush=True)
    return res


def regions(heat36x64, thr, img_wh):
    """heatmap o -> anh goc -> vung > nguong -> top-k: point (dinh) + OBB (geometry.mask_obb) + diem vung."""
    import cv2
    W, H = img_wh
    g = cv2.resize(heat36x64.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    g = cv2.GaussianBlur(g, (0, 0), C["regions"]["blur_sigma_px"])
    n, lab, stats, _ = cv2.connectedComponentsWithStats((g > thr).astype(np.uint8), 8)
    out = []
    for k in range(1, n):
        if stats[k, cv2.CC_STAT_AREA] < C["regions"]["min_area_px"]:
            continue
        m = lab == k
        peak = float(g[m].max())
        yy, xx = np.unravel_index(np.argmax(np.where(m, g, -1)), g.shape)
        o = geometry.mask_obb(m)
        out.append({"point": [int(xx), int(yy)], "score": round(peak, 5), "area_px": int(stats[k, cv2.CC_STAT_AREA]),
                    "obb": None if o is None else [[round(float(a), 1), round(float(b), 1)] for a, b in o["points"]]})
    return sorted(out, key=lambda d: -d["score"])[: C["regions"]["top_k"]]


def main(argv=None):
    ap_ = argparse.ArgumentParser()
    ap_.add_argument("--limit", type=int, default=0)
    a = ap_.parse_args(argv)
    fit, dev = rows_of(C["data"]["fit_role"]), rows_of(C["data"]["eval_role"])
    if a.limit:
        fit = [r for r in fit if r["label"] == "good"][: a.limit] + [r for r in fit if r["label"] == "anomaly"][: a.limit]
        dev = dev[: a.limit]
    print(f"train_fit {len(fit)} anh ({sum(r['label'] == 'good' for r in fit)} tot) · train_dev {len(dev)} anh", flush=True)
    Pf, Gf = extract(fit, "train_fit", a.limit)
    Pd, Gd = extract(dev, "train_dev", a.limit)
    # B2 kNN
    good = Pf[[r["label"] == "good" for r in fit]].reshape(-1, Pf.shape[-1])
    rng = np.random.default_rng(C["seed"])
    bank = good[rng.choice(len(good), max(1, int(len(good) * C["knn"]["bank_frac"])), replace=False)]
    print(f"bo nho kNN: {len(bank)} o (tu {len(good)} o anh tot)", flush=True)
    t = time.time()
    ps = knn_scores(bank, Pd)
    print(f"kNN {time.time() - t:.0f}s", flush=True)
    s_knn = image_score(ps)
    # B3 probe
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler().fit(Gf)
    clf = LogisticRegression(C=C["probe"]["C"], class_weight=C["probe"]["class_weight"], max_iter=C["probe"]["max_iter"])
    clf.fit(sc.transform(Gf), [r["label"] == "anomaly" for r in fit])
    s_probe = clf.predict_proba(sc.transform(Gd))[:, 1]
    if a.limit:
        print("thu kho xong (khong cham)", flush=True)
        return
    res = {"exp": "LVL-EXP-020", "set": "train_dev", "bank_patches": int(len(bank)),
           "vram": {t_: json.loads((RUNS / f"vram_{t_}.json").read_text()) for t_ in ("train_fit", "train_dev") if (RUNS / f"vram_{t_}.json").exists()},
           "B2_knn": evaluate("B2_knn", dev, s_knn), "B3_probe": evaluate("B3_probe", dev, s_probe)}
    # vung point + OBB tu heatmap kNN
    goodpix = ps[[r["label"] == "good" for r in dev]].ravel()
    thr_px = float(np.percentile(goodpix, C["regions"]["pixel_thr_pct_good"]))
    res["regions_pixel_thr"] = round(thr_px, 5)
    thr_img = res["B2_knn"]["threshold_youden_train_dev"]
    RES.mkdir(exist_ok=True)
    with (RES / "drafts_train_dev_knn.jsonl").open("w", encoding="utf-8") as fh:
        for r, h, si, sp in zip(dev, ps, s_knn, s_probe):
            reg = regions(h.reshape(36, 64), thr_px, (r["width"], r["height"]))
            fh.write(json.dumps({"image_id": r["image_id"], "path": r["path"], "label": r["label"], "run": r["run"], "frame": r["frame"],
                                 "score_knn": round(float(si), 5), "score_probe": round(float(sp), 5),
                                 "flag_knn": bool(si >= thr_img), "regions": reg}, ensure_ascii=False) + "\n")
    np.save(RUNS / "patch_scores_train_dev.npy", ps)
    n_reg = [len(regions(h.reshape(36, 64), thr_px, (r["width"], r["height"]))) for r, h in zip(dev, ps)]
    res["regions_per_image"] = {lab: round(float(np.mean([n for n, r in zip(n_reg, dev) if r["label"] == lab])), 3) for lab in ("anomaly", "good")}
    (RES / "metrics_train_dev.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"vung / anh: {res['regions_per_image']} · nguong o {thr_px:.4f}", flush=True)


if __name__ == "__main__":
    main()
