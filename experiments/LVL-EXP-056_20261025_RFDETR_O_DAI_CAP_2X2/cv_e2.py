"""E2 (QD 156 + Andy #1960 "a"; luat GHI TRUOC: RPT-033 §I) — kiem cheo 5 phan theo video tren TRAIN + VALID (100 anh):
  train  [GPU, nen ~2 gio] moi phan: train R1-tile + R0-full (cong thuc EXP-056, checkpoint cuoi) tren 4 phan -> du doan tho phan de ra
  cham   [CPU] du doan ngoai-phan 100 anh -> 4 nhanh @ K 10: R1-tile (moc) · R0-full · gop · R1-tile han muc theo o
         -> luat cham + IoU 0,3 + dien tich + luat 2b theo 15 video
Khong dung GT3 / I-gold. Chay lai duoc (bo qua phan / nhanh da xong).
  python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/cv_e2.py train|cham --run chinh_thuc"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp056 as E  # noqa: E402  (--run chinh_thuc -> crops co khung cap 6 anh moi)
import report_figs as F  # noqa: E402
import e1_diag as D1  # noqa: E402

from lvl import stage0_e2e as s0  # noqa: E402

CV = E.ROOT / "runs" / "LVL-EXP-056" / "cv_e2"
RES_CV = HERE / "results" / "cv_e2"
SEED, N_FOLD = 20261027, 5
ARMS = ["R1-tile", "R0-full"]
BASE_RUNS, BASE_RES = E.RUNS, E.RES
CROPS = E.crops()                          # chot khung cap (gom ca RUNS/chinh_thuc/cable) truoc khi doi RUNS theo phan


def split():
    """-> folds [[image_id]], units {image_id: video}, lab — gan video tham lam can so vet (seed ghi truoc)."""
    v = E.valid()
    ids = sorted(set(v["train"]) | set(v["valid"]))
    units = {i: v["units"][i] for i in ids}
    lab = E.labels()
    gt = E.gt_of(ids, lab)
    n_vet = Counter()
    for i in ids:
        n_vet[units[i]] += sum(b["kind"] == "defect" for b in gt["boxes"][i])
    vids = sorted(n_vet)
    random.Random(SEED).shuffle(vids)
    vids.sort(key=lambda u: -n_vet[u])
    folds, load = [[] for _ in range(N_FOLD)], [0] * N_FOLD
    for u in vids:
        k = min(range(N_FOLD), key=lambda j: (load[j], j))
        folds[k].append(u)
        load[k] += n_vet[u]
    return [[i for i in ids if units[i] in set(f)] for f in folds], units, {"videos": folds, "vet": load}, gt


def train():
    folds, units, info, _ = split()
    CV.mkdir(parents=True, exist_ok=True)
    E._write(CV / "split.json", {"seed": SEED, "n_fold": N_FOLD, "folds": folds, **info})
    print("chia:", json.dumps(info, ensure_ascii=False), flush=True)
    E.crops = lambda: CROPS
    for k, test in enumerate(folds):
        tr = sorted(i for f in folds for i in f if i not in set(test))
        E.valid = lambda tr=tr, test=test: {"train": tr, "valid": list(test), "units": units, "valid_videos": sorted({units[i] for i in test})}
        E.RUNS, E.RES = CV / f"fold{k}", RES_CV / f"fold{k}"
        for a in ARMS:
            rp = E.RUNS / f"raw_{a}.json"
            if rp.exists():
                print(f"fold{k} {a}: da co — bo qua", flush=True)
                continue
            if not (E.RUNS / "models" / a / "train_info.json").exists():
                E.data(a)
                E.train(a)
            E._write(rp, {"at": E._now(), "arm": a, "fold": k, "ckpt": "last", "preds": D1.raw_predict(a, test)})
            print(f"fold{k} {a}: xong {len(test)} anh", flush=True)


# ----------------------------------------------------------------------------- cham [CPU]
def _tile_quota(nms, tiles, k=10):
    """xoay vong cac o (thu tu doc dai), moi luot lay nhap diem cao nhat con lai cua o (o chua tam box; ngoai -> o gan nhat)."""
    def tile_of(b):
        cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
        best = min(range(len(tiles)), key=lambda t: ((tiles[t][0] + tiles[t][2]) / 2 - cx) ** 2 + ((tiles[t][1] + tiles[t][3]) / 2 - cy) ** 2)
        for t, (x0, y0, x1, y1) in enumerate(tiles):
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                return t
        return best
    q = {t: [] for t in range(len(tiles))}
    for p in nms:                                   # nms da xep diem giam dan
        q[tile_of(p["box"])].append(p)
    out = []
    while len(out) < k and any(q.values()):
        for t in range(len(tiles)):
            if q[t] and len(out) < k:
                out.append(q[t].pop(0))
    return out


def cham():
    folds, units, info, gt = split()
    raw = {a: {} for a in ARMS}
    for k in range(N_FOLD):
        for a in ARMS:
            raw[a].update(E._read(CV / f"fold{k}" / f"raw_{a}.json")["preds"])
    ids = gt["images"]
    assert all(i in raw[a] for a in ARMS for i in ids), "thieu du doan ngoai-phan"
    mf = E.manifest()
    var = {"R1-tile": {i: raw["R1-tile"][i]["nms"] for i in ids},
           "R0-full": {i: raw["R0-full"][i]["nms"] for i in ids},
           "gop": {i: s0.rank_by_score(E.nms_keep(raw["R1-tile"][i]["nms"] + raw["R0-full"][i]["nms"], E.C["predict"]["nms_iou"])) for i in ids},
           "R1-tile_han_muc_o": {i: _tile_quota(raw["R1-tile"][i]["nms"],
                                                E.square_tiles(CROPS[i], mf[i]["width"], mf[i]["height"], E.C["tile"]["size"], E.C["tile"]["overlap"]))
                                 for i in ids}}
    var = {n: {i: v[i][:10] for i in ids} for n, v in var.items()}
    rule = E.C["cham"]["rule_2b"]
    sc = {n: s0.score_at_k(v, gt, units, n_boot=E.C["cham"]["n_boot"], seed=E.C["seed"]) for n, v in var.items()}
    out = {}
    for n, r in sc.items():
        io = F.iou_score(var[n], gt, 0.3)
        out[n] = {"main": r["main"], "R_iou03": io["r"], "P_iou03": io["p"], "dien_tich_trung_vi": r["area_ratio_median"],
                  "recall_by_class": r["recall_by_class"]}
        if n != "R1-tile":
            rb = s0.rule_2b(r, sc["R1-tile"], units, rule=rule, n_boot=E.C["cham"]["n_boot"], seed=E.C["seed"])
            thang = (rb["label"] == "PROVISIONAL_WINNER" and io["r"] >= F.iou_score(var["R1-tile"], gt, 0.3)["r"] - 0.02
                     and (r["area_ratio_median"] or 99) <= 2.0)
            out[n]["rule_2b_vs_R1tile"] = {"label": rb["label"], "checks": rb["checks"], "d_recall": rb["d_recall"],
                                           "units_better": rb["units_better"]}
            out[n]["THANG_theo_luat_ghi_truoc"] = thang
    E._write(RES_CV / "cham.json", {"at": E._now(), "luat": "RPT-033 §I E2 (ghi truoc)", "chia": info, "n_anh": len(ids),
                                    "n_vet": sum(1 for i in ids for b in gt["boxes"][i] if b["kind"] == "defect"),
                                    "n_video": len(set(units[i] for i in ids)), "ket_qua": out})
    for n, r in out.items():
        m = r["main"]
        print(f"{n:18s} R {m['r']:.3f} {m['r_ci95']} P {m['p']:.3f} F1 {m['f1']:.3f} FP/anh {m['fp_per_image']:.2f} | IoU0,3 R {r['R_iou03']:.3f}"
              f" P {r['P_iou03']:.3f} | dien tich x{r['dien_tich_trung_vi']}", r.get("rule_2b_vs_R1tile", ""), "THANG" if r.get("THANG_theo_luat_ghi_truoc") else "")


if __name__ == "__main__":
    {"train": train, "cham": cham}[sys.argv[1]]()
