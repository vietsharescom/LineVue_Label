"""LVL-RPT-021 — phan tich lai du doan Qwen3-VL-4B EXP-040 (nguyen khung vs cat dai cap + phong x2) tren Gold LineVue v1.
Chi DOC tep (khong goi model): runs/LVL-EXP-040/cold_qwen{,_crop}.jsonl + projects/linevue/gold_linevue/v1 + manifest v4.
Ghi results/phan_tich.json. Chay: python docs/records/reports/LVL-RPT-021_20261020_VI_SAO_QWEN_SAM3_GHEP_KHONG_DETECT/phan_tich.py
  (1) box ca cao (>= 90 % chieu cao khung) vs cuc bo · do phan giai hieu dung (px anh goc / token 32 px)
  (2) box cuc bo: tam roi trong vet gold (+-10 px) · dung lop · IoU tot nhat · vet gold duoc cham
  (3) cham lai bang THUOC EXP-038 (khong xet lop, box IoU >= 0,3, ghep 1-1) tho / gop trung (NMS 0,5) / loc ca cao + gop trung"""
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNS = ROOT / "runs/LVL-EXP-040"
GD = ROOT / "projects/linevue/gold_linevue/v1"
WHOLE = 0.9                     # box cao >= 90 % khung = "ca cap" (cap LineVue nam doc)
TOKEN_PX = 32                   # Qwen3-VL: patch 16 x merge 2


def iou(a, b):
    ix = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u else 0.0


def inside(p, b, m=10):
    return b[0] - m <= p[0] <= b[0] + b[2] + m and b[1] - m <= p[1] <= b[1] + b[3] + m


def nms(bs, t=0.5):
    out = []
    for b in sorted(bs, key=lambda b: b[2] * b[3]):
        if all(iou(b, o) < t for o in out):
            out.append(b)
    return out


def prf(P, G, imgs, thr):
    tp = fp = fn = 0
    for i in imgs:
        p, g = P.get(i, []), G.get(i, [])
        h = 0
        if p and g:
            M = np.array([[iou(x, y) for y in g] for x in p])
            r, c = linear_sum_assignment(-M)
            h = int(sum(M[a, b] >= thr for a, b in zip(r, c)))
        tp, fp, fn = tp + h, fp + len(p) - h, fn + len(g) - h
    P_ = tp / (tp + fp) if tp + fp else 0.0
    R_ = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(P_, 3), "recall": round(R_, 3),
            "f1": round(2 * P_ * R_ / (P_ + R_), 3) if P_ + R_ else 0.0}


def main():
    ann = json.loads((GD / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    gman = json.loads((GD / "gold_manifest.json").read_text(encoding="utf-8"))
    imgs = sorted(set(gman["images"]) | {a["image_id"] for a in ann})
    gi = json.loads((GD / "images.json").read_text(encoding="utf-8"))
    gi = gi if isinstance(gi, dict) else {x["image_id"]: x for x in gi}
    good = {k for k, v in gi.items() if str(v.get("andy_label", v.get("label", ""))).lower() == "good"}
    mf = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))}
    G = defaultdict(list)
    for a in ann:
        G[a["image_id"]].append(a)
    Gb = {k: [a["bbox"] for a in v] for k, v in G.items()}
    res = {"gold_hash": gman["annotation_hash"], "n_images": len(imgs), "n_good_andy": len(good), "n_defects": len(ann),
           "defect_short_side_median_px": float(np.median([min(a["bbox"][2], a["bbox"][3]) for a in ann])),
           "defect_long_side_median_px": float(np.median([max(a["bbox"][2], a["bbox"][3]) for a in ann])), "inputs": {}}
    for sfx, name in (("", "nguyen_khung"), ("_crop", "cat_dai_cap_phong_x2")):
        p = RUNS / f"cold_qwen{sfx}.jsonl"
        rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
        r_ = {"file": str(p.relative_to(ROOT)), "calls": len(rows), "empty_answers": sum(1 for r in rows if r.get("boxes_xywh") == [])}
        rz = [(r["resized_wh"], r["img_wh"], (r.get("crop") or {}).get("zoom", 1)) for r in rows]
        sc = float(np.median([z[0][1] / z[1][1] * zm for z, _, zm in [(x, None, x[2]) for x in rz]]))
        r_["effective_scale_vs_original"] = round(sc, 2)
        r_["px_original_per_token"] = round(TOKEN_PX / sc, 1)
        r_["qwen_input_wh_median"] = [float(np.median([x[0][0] for x in rz])), float(np.median([x[0][1] for x in rz]))]
        if sfx:
            r_["crop_width_median_px"] = float(np.median([r["crop"]["x1"] - r["crop"]["x0"] for r in rows if r.get("crop")]))
        raw, loc, local = defaultdict(list), defaultdict(list), []
        for r in rows:
            for b in r.get("boxes_xywh") or []:
                raw[r["image_id"]].append(b)
                if b[3] < WHOLE * mf[r["image_id"]]["height"]:
                    loc[r["image_id"]].append(b)
                    local.append((r["image_id"], r["class_id"], b))
        nbox = sum(len(v) for v in raw.values())
        r_.update(boxes=nbox, whole_cable_boxes=nbox - len(local), local_boxes=len(local),
                  local_by_class=dict(Counter(c for _, c, _ in local)),
                  local_on_good_images=sum(1 for i, _, _ in local if i in good))
        hit = cls_ok = 0
        best = []
        for i, c, b in local:
            gg = G.get(i, [])
            best.append(max([iou(b, a["bbox"]) for a in gg] or [0.0]))
            h = [a for a in gg if inside((b[0] + b[2] / 2, b[1] + b[3] / 2), a["bbox"])]
            hit += bool(h)
            cls_ok += any(a["class_id"] == c for a in h)
        best = np.array(best) if best else np.zeros(0)
        r_["local_center_in_gold_defect"] = hit
        r_["local_center_in_gold_defect_same_class"] = cls_ok
        r_["local_best_iou_bins"] = {">=0.5": int((best >= 0.5).sum()), "0.3-0.5": int(((best >= 0.3) & (best < 0.5)).sum()),
                                     "0.1-0.3": int(((best >= 0.1) & (best < 0.3)).sum()), "0-0.1": int(((best > 0) & (best < 0.1)).sum()),
                                     "0": int((best == 0).sum())}
        r_["local_short_side_median_px"] = float(np.median([min(b[2], b[3]) for _, _, b in local])) if local else None
        r_["gold_defects_touched_by_local_box"] = sum(
            1 for a in ann if any(inside((b[0] + b[2] / 2, b[1] + b[3] / 2), a["bbox"]) or iou(b, a["bbox"]) >= 0.1
                                  for b in loc.get(a["image_id"], [])))
        r_["ruler_exp038_class_agnostic"] = {
            v: {str(t): prf(P, Gb, imgs, t) for t in (0.3, 0.5)}
            for v, P in (("raw", raw), ("nms", {k: nms(x) for k, x in raw.items()}),
                         ("filter_whole_plus_nms", {k: nms(x) for k, x in loc.items()}))}
        res["inputs"][name] = r_
    res["reference_exp038_iou03_class_agnostic"] = {
        "source": "experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/README.md §4 (results/score_gold_v1.json)",
        "gpt_crop_x2": {"precision": 0.77, "recall": 0.31, "f1": 0.44}, "gpt_full_frame": {"precision": 0.74, "recall": 0.15, "f1": 0.26},
        "qwen4b_exp036_20_images": {"precision": 0.12, "recall": 0.05, "f1": 0.07}}
    (HERE / "results").mkdir(exist_ok=True)
    out = HERE / "results/phan_tich.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
