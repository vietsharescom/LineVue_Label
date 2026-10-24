"""LVL-EXP-051 — pilot RF-DETR Stage 2 mot lop tren nhan nguoi hien co (task 39 + s1b002), duong hoc L50 / L100 (README §2).
  data    [CPU] gom nhan -> kiem vai tro / gop anh trung / chia valid theo group_id -> COCO runs/LVL-EXP-051/dataset_{L50,L100}
          dieu kien (a) QD 113: --andy-confirmed (Andy xac nhan 26 anh co vet task 39 da ve het) HOAC --ve-het (chi anh co tag ve_het)
  train   [GPU] RF-DETR Small tung muc (--level L50|L100; --dry: 1 epoch, ra runs/LVL-EXP-051/dry/)
  predict [GPU] valid + GT3 (24) + gold_dev (50) -> preds_<muc>.jsonl
  score   [CPU] can GT3 (runs/LVL-EXP-044/f85_gt3.json) -> results/score.json + score.md
  python scripts/run_exp.py LVL-EXP-051 -- python experiments/LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/exp051.py <buoc>"""
import argparse
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO")]
import exp041 as e41  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-051"
RES = HERE / "results"
SRC = {k: ROOT / v for k, v in C["sources"].items()}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _base():
    return RUNS / "dry" if A.dry else RUNS


def _img_path(mf, i):
    return ROOT / e41.C["data"]["root"] / mf[i]["path"]


# ----------------------------------------------------------------------------- data
def _task39_ve_het():
    """Pull task 39 truc tiep -> tap anh co tag ve_het."""
    from lvl import stage1
    from lvl.cvat_client import connect
    t = json.loads((ROOT / "runs/LVL-EXP-046/b1_cvat_task.json").read_text(encoding="utf-8"))
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    return {t["frame_images"][g["frame"]] for g in got.get("tags", []) if g["label"] == "ve_het"}


def data():
    mf = e41.manifest()
    if not (A.andy_confirmed or A.ve_het or A.dry):
        raise SystemExit("DUNG: dieu kien (a) QD 113 chua co — can --andy-confirmed hoac --ve-het")
    r = json.loads(SRC["task39"].read_text(encoding="utf-8"))
    sel = json.loads(SRC["task39_select"].read_text(encoding="utf-8"))
    bs, calib = set(sel["b1_sample"]), set(sel["calib"])
    pos = {i: [{"bbox": [min(b["xyxy"][0], b["xyxy"][2]), min(b["xyxy"][1], b["xyxy"][3]),
                         abs(b["xyxy"][2] - b["xyxy"][0]), abs(b["xyxy"][3] - b["xyxy"][1])], "lop": b.get("lop", "other"), "src": "task39"}
               for b in r["boxes"][i]] for i in bs if r["verdicts"][i] == "has_defect" and r["boxes"].get(i)}
    if A.ve_het:
        ok = _task39_ve_het()
        pos = {i: v for i, v in pos.items() if i in ok}
    neg = {i for i in bs if r["verdicts"][i] == "verified_good"}
    s1 = json.loads(SRC["s1b002"].read_text(encoding="utf-8"))
    t39_ids, dup = set(pos), set()
    for l in s1["labels"]:
        i = l["image_id"]
        if i in t39_ids:                                            # anh trung: giu box task 39 (README §1)
            dup.add(i)
            continue
        pos.setdefault(i, []).append({"bbox": list(l["bbox"]), "lop": l["class_id"].replace("_", " "), "src": "s1b002"})
    dup = sorted(dup)
    neg |= {i for i in s1.get("no_object_confirmed_images", []) if i not in pos}
    neg -= set(pos)
    # (b) vai tro + loai calib / gold / hold / F8.5
    g3 = set(json.loads(SRC["gt3_task"].read_text(encoding="utf-8"))["frame_images"])
    dev = set(e41._ladder_ctx()[0])
    allimg = set(pos) | neg
    bad = sorted(i for i in allimg if mf[i]["role"] != "train_fit" or i in calib or i in g3 or i in dev)
    if bad:
        raise SystemExit(f"DUNG: {len(bad)} anh sai vai tro: {bad[:3]}")
    grp = {i: mf[i]["group_id"] for i in allimg}
    groups = sorted({grp[i] for i in allimg})
    rng = random.Random(C["seed"])
    rng.shuffle(groups)
    nv = max(1, round(C["valid_frac"] * len(groups)))
    vg = set(groups[:nv])
    if not any(grp[i] in vg for i in pos):                          # valid phai co anh duong
        g0 = next(grp[i] for i in sorted(pos))
        vg = (vg - {groups[nv - 1]}) | {g0}
    valid = sorted(i for i in allimg if grp[i] in vg)
    train_all = sorted(i for i in allimg if grp[i] not in vg)
    from lvl.stage2_rfdetr import coco_dataset
    sizes = {i: (mf[i]["width"], mf[i]["height"]) for i in allimg}
    paths = {i: str(_img_path(mf, i)) for i in allimg}
    lab = {i: [{"bbox": b["bbox"], "class_id": "defect"} for b in v] for i, v in pos.items()}
    out = {"at": _now(), "condition_a": "ve_het" if A.ve_het else ("andy_confirmed" if A.andy_confirmed else "DRY_chua_co"), "task39_pulled_at": r["pulled_at"],
           "n_pos": len(pos), "n_neg": len(neg), "n_boxes": sum(len(v) for v in pos.values()), "dup_image_kept_task39": dup,
           "n_groups": len(groups), "valid": valid, "levels": {}}
    tr_pos_groups = sorted({grp[i] for i in train_all if i in pos})
    for lv, frac in C["levels"].items():
        rng = random.Random(C["seed"])
        keep_g = set(rng.sample(tr_pos_groups, max(1, round(frac * len(tr_pos_groups)))))
        tr = sorted(i for i in train_all if i in neg or grp[i] in keep_g)
        ds = _base() / f"dataset_{lv}"
        cnt = {"train": coco_dataset(ds / "train", tr, lab, paths, sizes, C["classes"]),
               "valid": coco_dataset(ds / "valid", valid, lab, paths, sizes, C["classes"])}
        cls = {}
        for i in tr:
            for b in pos.get(i, []):
                cls[b["lop"]] = cls.get(b["lop"], 0) + 1
        out["levels"][lv] = {"train_images": len(tr), "train_pos": sum(i in pos for i in tr), "counts": cnt, "train_class_counts": cls,
                             "train_runs": len({mf[i]["run"] for i in tr})}
    _base().mkdir(parents=True, exist_ok=True)
    (_base() / "labels.json").write_text(json.dumps({"pos": pos, "neg": sorted(neg), "valid": valid}, ensure_ascii=False), encoding="utf-8")
    if not A.dry:
        e41._write(RES / "data.json", {k: v for k, v in out.items() if k != "valid"} | {"n_valid": len(valid)})
    print(json.dumps({k: v for k, v in out.items() if k not in ("valid",)}, ensure_ascii=False), flush=True)


# ----------------------------------------------------------------------------- train
def train():
    import rfdetr
    import torch
    lv = A.level
    out = _base() / "models" / lv
    out.mkdir(parents=True, exist_ok=True)
    b = C["box"]
    ep = C["dry"]["epochs"] if A.dry else b["epochs"]
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    m = getattr(rfdetr, C["model"]["cls"])(pretrain_weights=str(ROOT / C["model"]["pretrain_weights"]))
    m.train(dataset_dir=str(_base() / f"dataset_{lv}"), output_dir=str(out), epochs=ep, batch_size=b["batch_size"],
            grad_accum_steps=b["grad_accum_steps"], lr=b["lr"], num_workers=b["num_workers"], tensorboard=False, seed=C["seed"])
    best = out / "checkpoint_best_total.pth"
    if not best.exists():
        best = sorted(out.glob("checkpoint*.pth"))[-1]
    info = {"at": _now(), "level": lv, "dry": A.dry, "epochs": ep, "weights": str(best.relative_to(ROOT)), "seconds": round(time.time() - t0, 1),
            "vram_peak_mb": round(torch.cuda.max_memory_reserved() / 2 ** 20), "rfdetr": getattr(rfdetr, "__version__", "?"),
            "torch": torch.__version__}
    (out / "train_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    if not A.dry:
        e41._write(RES / f"train_{lv}.json", info)
    print(json.dumps(info), flush=True)


# ----------------------------------------------------------------------------- predict
def predict():
    from lvl.stage2_models import RFDetrBox, load_rgb
    mf = e41.manifest()
    lv = A.level
    info = json.loads((_base() / "models" / lv / "train_info.json").read_text(encoding="utf-8"))
    det = RFDetrBox(ROOT / info["weights"], threshold=C["predict_min_score"])
    L = json.loads((_base() / "labels.json").read_text(encoding="utf-8"))
    sets = {"valid": L["valid"], "gt3": json.loads(SRC["gt3_task"].read_text(encoding="utf-8"))["frame_images"],
            "gold_dev": e41._ladder_ctx()[0]}
    out = _base() / f"preds_{lv}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for s, ids in sets.items():
            for i in (ids[:3] if A.dry else ids):
                boxes = det(load_rgb(_img_path(mf, i)))
                fh.write(json.dumps({"set": s, "image_id": i, "boxes": [{"box": list(b), "score": sc} for b, sc, _ in boxes]}) + "\n")
    print("predict ->", out, flush=True)


# ----------------------------------------------------------------------------- score
def score():
    import numpy as np

    from lvl import region_score as rs
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    if not SRC["gt3"].exists():
        raise SystemExit("DUNG: GT3 chua co (task 38 chua pull) — README §2")
    mf = e41.manifest()
    L = json.loads((RUNS / "labels.json").read_text(encoding="utf-8"))
    ims, images, units, gold = e41._ladder_ctx()
    R, _ = e48.rulers(ims, gold)
    G3 = {i: [{"bbox": g["bbox"], "class_id": g.get("lop", "_")} for g in v]
          for i, v in json.loads(SRC["gt3"].read_text(encoding="utf-8"))["gt3"].items()}
    GV = {i: [{"bbox": b["bbox"], "class_id": b["lop"]} for b in L["pos"].get(i, [])] for i in L["valid"]}
    GD = R["A"][0]
    near = _near_dup_dev(mf, ims)
    ruler = {"gt3": (G3, list(G3)), "gold_dev": (GD, ims), "gold_dev_clean": (GD, [i for i in ims if i not in near])}
    res = {"near_dup_dev_excluded": sorted(near)}
    preds = {}
    for lv in C["levels"]:
        P = {}
        for row in map(json.loads, (RUNS / f"preds_{lv}.jsonl").open(encoding="utf-8")):
            P.setdefault(row["set"], {})[row["image_id"]] = row["boxes"]
        preds[lv] = P
        best = max(np.arange(0.05, 0.95, 0.05), key=lambda t: e48.prf({i: [b for b in v if b["score"] >= t] for i, v in P["valid"].items()},
                                                                       GV, {}, L["valid"])["f1"])
        res[lv] = {"thr_valid": round(float(best), 2)}
        for name, (G, ids) in ruler.items():
            src = "gt3" if name == "gt3" else "gold_dev"
            Pt = {i: [b for b in P[src].get(i, []) if b["score"] >= best] for i in ids}
            res[lv][name] = {**e48.prf(Pt, G, {}, ids), "recall_by_class": _rec_cls(Pt, G, ids, rs)}
    for name, path in (("gt3", SRC["map_gt3"]), ("gold_dev", SRC["map_dev"])):
        Pm = json.loads(path.read_text(encoding="utf-8"))["proposals"]
        G, ids = ruler[name]
        Pm3 = {i: Pm.get(i, [])[:3] for i in ids}
        res.setdefault("map_s45_top3", {})[name] = {**e48.prf(Pm3, G, {}, ids), "recall_by_class": _rec_cls(Pm3, G, ids, rs)}
    u3 = {i: mf[i]["group_id"] for i in G3}
    t50, t100 = res["L50"]["thr_valid"], res["L100"]["thr_valid"]
    gb = {i: [{"bbox": g["bbox"], "class_id": "_"} for g in G3[i]] for i in G3}
    d = e41._paired_delta({i: [b for b in preds["L50"]["gt3"].get(i, []) if b["score"] >= t50] for i in G3},
                          {i: [b for b in preds["L100"]["gt3"].get(i, []) if b["score"] >= t100] for i in G3}, gb, list(G3), u3)
    dm = d["dF1"]["obs"]
    q2 = "THEM_NHAN" if dm >= C["decision"]["more_labels_min_df1"] else ("KHONG_THEM" if dm < C["decision"]["no_more_max_df1"] else "INCONCLUSIVE")
    res["Q2_learning_curve_gt3"] = {"dF1_L100_minus_L50": d["dF1"], "decision": q2}
    res["scored_at"] = _now()
    e41._write(RES / "score.json", res)
    md = ["| Cấu hình | Thước | P | R | **F1** | R crushed | R long scratch | R spaced |", "|---|---|---|---|---|---|---|---|"]
    for k in ("L50", "L100", "map_s45_top3"):
        for name in ("gt3", "gold_dev", "gold_dev_clean"):
            v = res[k].get(name)
            if v:
                rc = v["recall_by_class"]
                md.append(f"| {k} | {name} | {v['p']} | {v['r']} | **{v['f1']}** | {rc.get('crushed')} | {rc.get('long scratch')} | {rc.get('spaced strand')} |")
    md += ["", f"**Q2 (GT3):** ΔF1 L100 − L50 = {d['dF1']['obs']} {d['dF1']['ci95']} → **{q2}**"]
    (RES / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md), flush=True)


def _rec_cls(P, G, ids, rs):
    hit, n = {}, {}
    for i in ids:
        gs = G.get(i, [])
        m = {b for _, b, _ in rs._match(P.get(i, []), [{"bbox": g["bbox"]} for g in gs], rs.IOU_MAIN)}
        for k, g in enumerate(gs):
            c = str(g.get("class_id", "_")).replace("_", " ")
            n[c] = n.get(c, 0) + 1
            hit[c] = hit.get(c, 0) + (k in m)
    return {c: round(hit[c] / n[c], 3) for c in n}


def _near_dup_dev(mf, ims, thr=6):
    import numpy as np
    from PIL import Image
    L = json.loads((RUNS / "labels.json").read_text(encoding="utf-8"))
    tr = sorted(set(L["pos"]) | set(L["neg"]))

    def dh(i):
        a = np.asarray(Image.open(_img_path(mf, i)).convert("L").resize((9, 8)), np.int16)
        return (a[:, 1:] > a[:, :-1]).ravel()
    Ht = [dh(i) for i in tr]
    return {i for i in ims if min(int((dh(i) != h).sum()) for h in Ht) <= thr}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["data", "train", "predict", "score"])
    ap.add_argument("--level", default="L100", choices=list(C["levels"]))
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--andy-confirmed", action="store_true")
    ap.add_argument("--ve-het", action="store_true")
    A = ap.parse_args()
    {"data": data, "train": train, "predict": predict, "score": score}[A.step]()
