"""LVL-EXP-037 — phan sau GPT: SAM 3 (box / point GPT -> mask -> OBB) · cham diem L50 + H20 · hinh · task CVAT.
  python scripts/run_exp.py LVL-EXP-037 -- python experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/analyze037.py --step sam|summary|figs|cvat|all
Doc runs/LVL-EXP-037/gpt.jsonl (exp037.py --step gpt). Ghi runs/LVL-EXP-037/sam.jsonl, sam_ceiling.jsonl; results/summary.json; figs/.
H20: nhan chuyen gia Hydro (hydro_gold._labels qua exp003.Ctx) — box xywh pixel, mask RLE; doi chung Qwen = nhap luu EXP-005 (box)
/ EXP-008 (point) trong projects/hydro_sim/preds/<lop>/. Tran SAM 3 = box chuyen gia -> SAM 3 tren cung khung.
@req SRS-P1-001 SRS-P1-004"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
sys.path[:0] = [str(ROOT / "src"), str(E3), str(HERE)]
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-037"
RES, FIGS = HERE / "results", HERE / "figs"
THR = 0.3                                      # IoU box (bo cham RPT-002 / EXP-005)
QWEN = {"qwen2b_box": "sam3_exp005_qwen3vl_2b.jsonl", "qwen4b_box": "sam3_exp005_qwen3vl_4b.jsonl",
        "qwen2b_point": "sam3_exp008_qwen3vl_2b.jsonl", "qwen4b_point": "sam3_exp008_qwen3vl_4b.jsonl"}


# ----------------------------------------------------------------------------- doc / parse
def gpt_rows():
    out = {}
    for x in (RUNS / "gpt.jsonl").read_text(encoding="utf-8").splitlines():
        if x.strip():
            r = json.loads(x)
            if not r.get("error") or r["key"] not in out:
                out[r["key"]] = r
    return out


def parse(raw, W, H):
    """JSON list GPT -> [{label, box (xywh px) | None, point (xy px) | None}]; khong doc duoc -> None."""
    if raw is None:
        return None
    s, e = raw.find("["), raw.rfind("]") + 1
    try:
        its = json.loads(raw[s:e]) if 0 <= s < e else None
    except Exception:
        return None
    if not isinstance(its, list):
        return None
    out = []
    for it in its:
        if not isinstance(it, dict):
            continue
        d = {"label": str(it.get("label", "")).strip(), "box": None, "point": None}
        b, p = it.get("bbox_2d"), it.get("point_2d")
        if isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) for v in b):
            x1, y1, x2, y2 = b[0] * W / 1000, b[1] * H / 1000, b[2] * W / 1000, b[3] * H / 1000
            x1, x2 = sorted((max(0, x1), min(W, x2)))
            y1, y2 = sorted((max(0, y1), min(H, y2)))
            if x2 - x1 >= 1 and y2 - y1 >= 1:
                d["box"] = [x1, y1, x2 - x1, y2 - y1]
        if isinstance(p, list) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p):
            d["point"] = [min(W - 1, max(0, p[0] * W / 1000)), min(H - 1, max(0, p[1] * H / 1000))]
        if d["box"] or d["point"]:
            out.append(d)
    return out


def iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw, ih = min(ax2, bx2) - max(a[0], b[0]), min(ay2, by2) - max(a[1], b[1])
    return 0.0 if iw <= 0 or ih <= 0 else iw * ih / (a[2] * a[3] + b[2] * b[3] - iw * ih)


def miou(a, b):
    i = np.logical_and(a, b).sum()
    u = np.logical_or(a, b).sum()
    return float(i / u) if u else 0.0


_CTX = None


def ctx():
    global _CTX
    if _CTX is None:
        import exp003
        _CTX = exp003.Ctx(exp003.cfg_load())
    return _CTX


def img_size(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def linevue_paths():
    import exp037
    return {r["image_id"]: (str(ROOT / C["data"]["linevue"]["root"] / r["path"]), r["label"]) for r in exp037.l50()}


def path_of(ds, image_id, _lv={}):
    if ds == "L50":
        if not _lv:
            _lv.update(linevue_paths())
        return _lv[image_id][0]
    return ctx().path(image_id)


# ----------------------------------------------------------------------------- SAM 3
def step_sam():
    from PIL import Image

    from lvl import sam3_run
    from lvl.geometry import encode_rle, mask_obb
    G = gpt_rows()
    out, done = RUNS / "sam.jsonl", set()
    if out.exists():
        done = {json.loads(x)["key"] for x in out.read_text(encoding="utf-8").splitlines() if x.strip()}
    todo = [r for k, r in G.items() if k not in done and not r.get("error") and r["arm"] != "R"]
    cz = RUNS / "sam_ceiling.jsonl"
    print(f"SAM: {len(todo)} ban ghi GPT can mask; tran {'co roi' if cz.exists() else 'chua'}", flush=True)
    seg = sam3_run.build(C["segmenter"])
    seg.load()

    def run(img, kind, coords):
        o = seg.segment(img, [{"type": "box", "xyxy": coords} if kind == "box" else {"type": "point", "xy": coords}])[0]
        m = np.asarray(o["mask"], bool)
        ob = mask_obb(m) if m.any() else None
        return {"mask_rle": encode_rle(m) if m.any() else None, "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4),
                "mask_frac": round(float(m.mean()), 5), "obb": None if ob is None else [list(map(float, p)) for p in ob["points"]]}

    with out.open("a", encoding="utf-8") as fh:
        for k, r in enumerate(todo):
            img = Image.open(path_of(r["ds"], r["image_id"])).convert("RGB")
            W, H = img.size
            dets = parse(r.get("raw"), W, H) or []
            res = []
            for d in dets:
                kind = "box" if r["arm"].endswith("box") else "point"
                if kind == "box" and d["box"]:
                    x, y, w, h = d["box"]
                    res.append({**d, **run(img, "box", [x, y, x + w, y + h])})
                elif kind == "point" and d["point"]:
                    res.append({**d, **run(img, "point", d["point"])})
            fh.write(json.dumps({"key": r["key"], "size": [W, H], "dets": res}, ensure_ascii=False) + "\n")
            fh.flush()
            if (k + 1) % 50 == 0:
                print(f"  SAM {k + 1} / {len(todo)}", flush=True)
    if not cz.exists():
        c = ctx()
        frames = [x.strip() for x in (ROOT / C["data"]["hydro"]["frames"]).read_text(encoding="utf-8").splitlines() if x.strip()]
        with cz.open("w", encoding="utf-8") as fh:
            for f in frames:
                img = Image.open(c.path(f)).convert("RGB")
                for j, a in enumerate(c.ann.get(f, [])):
                    x, y, w, h = a["bbox"]
                    fh.write(json.dumps({"image_id": f, "gold_index": j, "class_id": a["class_id"],
                                         **run(img, "box", [x, y, x + w, y + h])}, ensure_ascii=False) + "\n")
    seg.unload()
    print("SAM: xong", flush=True)


# ----------------------------------------------------------------------------- cham
def wilson(k, n, z=1.96):
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return [round(c - h, 3), round(c + h, 3)]


def image_level(rows):
    tp = sum(r["flag"] and r["label"] == "anomaly" for r in rows)
    fp = sum(r["flag"] and r["label"] == "good" for r in rows)
    fn = sum((not r["flag"]) and r["label"] == "anomaly" for r in rows)
    tn = sum((not r["flag"]) and r["label"] == "good" for r in rows)
    return {"n": len(rows), "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "P": round(tp / (tp + fp), 3) if tp + fp else None, "R": round(tp / (tp + fn), 3) if tp + fn else None,
            "R_ci": wilson(tp, tp + fn), "FPR": round(fp / (fp + tn), 3) if fp + tn else None, "FPR_ci": wilson(fp, fp + tn)}


def golds_of(f):
    from lvl import masks
    out = []
    for a in ctx().ann.get(f, []):
        out.append({"class_id": a["class_id"], "bbox": list(a["bbox"]),
                    "mask": masks.decode(a["mask"], *a["mask"]["size"]).astype(bool) if a["mask"] else None})
    return out


def match_boxes(pb, gb, thr=THR):
    """Hungarian 1-1 theo IoU >= thr. Tra ve [(i_pred, j_gold, iou)]."""
    if not pb or not gb:
        return []
    M = np.array([[iou(p, g) for g in gb] for p in pb])
    r, c = linear_sum_assignment(-M)
    return [(int(i), int(j), float(M[i, j])) for i, j in zip(r, c) if M[i, j] >= thr]


def score_h20(preds_by_frame, frames, class_aware):
    """preds_by_frame: {f: [{class_id|None, box xywh, mask bool|None, point|None}]}. Box cua point = box bao mask SAM 3.
    Tra ve F1 @ IoU 0,3 (box), diem trong box gold, mask mIoU tren gold co mask (pred khop tot nhat, 0 neu khong co), sai lop."""
    from lvl.masks import bbox_from_mask
    tp = fp = fn = 0
    wrong_cls = 0
    per_cls = defaultdict(Counter)
    m_ious, pt_hit, pt_n = [], 0, 0
    for f in frames:
        P, Gs = preds_by_frame.get(f, []), golds_of(f)
        for p in P:
            if p.get("box") is None and p.get("mask") is not None:
                b = bbox_from_mask(p["mask"])
                p["box"] = list(b) if b else None
        P = [p for p in P if p.get("box")]
        groups = sorted({p.get("class_id") for p in P} | {g["class_id"] for g in Gs}) if class_aware else [None]
        for c in groups:
            pp = [p for p in P if not class_aware or p.get("class_id") == c]
            gg = [g for g in Gs if not class_aware or g["class_id"] == c]
            mt = match_boxes([p["box"] for p in pp], [g["bbox"] for g in gg])
            tp += len(mt)
            fp += len(pp) - len(mt)
            fn += len(gg) - len(mt)
            if class_aware:
                per_cls[c].update(TP=len(mt), FP=len(pp) - len(mt), FN=len(gg) - len(mt))
                hit = {i for i, _, _ in mt}
                others = [g for g in Gs if g["class_id"] != c]
                for i, p in enumerate(pp):
                    if i not in hit and any(iou(p["box"], g["bbox"]) >= THR for g in others):
                        wrong_cls += 1
        for g in Gs:
            cand = [p for p in P if (not class_aware or p.get("class_id") == g["class_id"])]
            if g["mask"] is not None:
                m_ious.append(max([miou(p["mask"], g["mask"]) for p in cand if p.get("mask") is not None] or [0.0]))
        for p in P:
            if p.get("point") is not None:
                pt_n += 1
                x, y = p["point"]
                pt_hit += any(g["bbox"][0] <= x <= g["bbox"][0] + g["bbox"][2] and g["bbox"][1] <= y <= g["bbox"][1] + g["bbox"][3]
                              for g in Gs if not class_aware or g["class_id"] == p.get("class_id"))
    P_ = tp / (tp + fp) if tp + fp else 0.0
    R_ = tp / (tp + fn) if tp + fn else 0.0
    out = {"TP": tp, "FP": fp, "FN": fn, "P": round(P_, 3), "R": round(R_, 3),
           "F1": round(2 * P_ * R_ / (P_ + R_), 3) if P_ + R_ else 0.0,
           "mask_mIoU_gold": round(float(np.mean(m_ious)), 3) if m_ious else None, "n_gold_mask": len(m_ious),
           "mask_ious": [round(v, 3) for v in m_ious],
           "point_in_gold_box": f"{pt_hit}/{pt_n}" if pt_n else None, "n_pred": tp + fp}
    if class_aware:
        out["wrong_class_boxes"] = wrong_cls
        out["wrong_class_rate"] = round(wrong_cls / (tp + fp), 3) if tp + fp else None
        out["per_class"] = {c: dict(v) for c, v in per_cls.items()}
    return out


def h20_frames():
    return [x.strip() for x in (ROOT / C["data"]["hydro"]["frames"]).read_text(encoding="utf-8").splitlines() if x.strip()]


def gpt_preds(G, S, arm, ds="H20"):
    from lvl.geometry import decode_rle
    cmap = ctx().class_map if ds == "H20" else {}
    out = defaultdict(list)
    for k, r in G.items():
        if r["ds"] != ds or r["arm"] != arm or r.get("error"):
            continue
        for d in (S.get(k) or {}).get("dets", []):
            out[r["image_id"]].append({"class_id": cmap.get(r["cls"]) if r["cls"] else None, "label": d["label"],
                                       "box": d["box"] if arm.endswith("box") else None, "point": d["point"],
                                       "mask": decode_rle(d["mask_rle"]).astype(bool) if d.get("mask_rle") else None,
                                       "sam3_score": d.get("sam3_score"), "mask_frac": d.get("mask_frac")})
    return out


def qwen_preds(fname, frames):
    from lvl.geometry import decode_rle
    out = defaultdict(list)
    fs = set(frames)
    for cid in ctx().class_map.values():
        p = ROOT / "projects/hydro_sim/preds" / cid / fname
        if not p.exists():
            continue
        for x in p.read_text(encoding="utf-8").splitlines()[1:-1]:
            r = json.loads(x)
            if r["image_id"] not in fs:
                continue
            m = decode_rle(r["mask_rle"]).astype(bool) if r.get("mask_status") == "valid" and r.get("mask_rle") else None
            out[r["image_id"]].append({"class_id": cid, "box": list(r["prompt_box_original"]) if r.get("prompt_box_original") else None,
                                       "point": r.get("prompt_point"), "mask": m})
    return out


def step_summary():
    G = gpt_rows()
    S = {}
    if (RUNS / "sam.jsonl").exists():
        S = {json.loads(x)["key"]: json.loads(x) for x in (RUNS / "sam.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    lv = linevue_paths()
    res = {"model": C["api"]["model"], "calls": {}, "L50": {}, "H20": {}}
    ok = [r for r in G.values() if not r.get("error")]
    res["calls"] = {"total": len(G), "ok": len(ok), "errors": len(G) - len(ok),
                    "tokens_in": sum(r.get("tokens_in") or 0 for r in ok), "tokens_out": sum(r.get("tokens_out") or 0 for r in ok),
                    "sec_median": float(np.median([r["s"] for r in ok])) if ok else None,
                    "by_arm": dict(Counter(f"{r['ds']}|{r['arm']}" for r in ok))}
    # --- L50
    per = {}
    for arm in ("A-box", "A-point", "R"):
        rows = []
        for i, (path, label) in lv.items():
            r = G.get(f"L50|{i}|{arm}|")
            W, H = img_size(path)
            d = parse(r.get("raw"), W, H) if r and not r.get("error") else None
            rows.append({"image_id": i, "label": label, "unreadable": d is None, "flag": bool(d), "n": len(d or []),
                         "names": [x["label"].lower() for x in d or []],
                         "boxes": [x["box"] for x in d or [] if x["box"]]})
        per[arm] = rows
        res["L50"][arm] = {**image_level(rows), "unreadable": sum(r["unreadable"] for r in rows),
                           "boxes_per_flagged_image": round(float(np.mean([r["n"] for r in rows if r["flag"]])), 2) if any(r["flag"] for r in rows) else 0,
                           "names_top": Counter(n for r in rows for n in r["names"]).most_common(15),
                           "names_anomaly_top": Counter(n for r in rows if r["label"] == "anomaly" for n in r["names"]).most_common(8),
                           "names_good_top": Counter(n for r in rows if r["label"] == "good" for n in r["names"]).most_common(8)}
    a, b = {r["image_id"]: r for r in per["A-box"]}, {r["image_id"]: r for r in per["R"]}
    same_flag = sum(a[i]["flag"] == b[i]["flag"] for i in a)
    name_j, box_best = [], []
    for i in a:
        na, nb = set(a[i]["names"]), set(b[i]["names"])
        if na or nb:
            name_j.append(len(na & nb) / len(na | nb))
        if a[i]["boxes"] and b[i]["boxes"]:
            box_best.append(float(np.mean([max(iou(x, y) for y in b[i]["boxes"]) for x in a[i]["boxes"]])))
    res["L50"]["stability_A_vs_R"] = {"same_flag": f"{same_flag}/{len(a)}", "name_jaccard_mean": round(float(np.mean(name_j)), 3) if name_j else None,
                                      "box_best_iou_mean": round(float(np.mean(box_best)), 3) if box_best else None,
                                      "n_images_both_boxes": len(box_best)}
    q36 = HERE.parent / "LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN" / "results" / "summary.json"
    if q36.exists():
        qr = json.loads(q36.read_text(encoding="utf-8"))["rows"]
        common = {r["image_id"] for r in qr} & set(a)
        res["L50"]["vs_qwen4b_exp036_20"] = {
            "n": len(common),
            "qwen4b": image_level([{"flag": r["n_boxes"] > 0, "label": r["label_khach"]} for r in qr if r["image_id"] in common]),
            "gpt_A_box": image_level([a[i] for i in common]),
            "qwen_mask_frac_median": float(np.median([m for r in qr if r["image_id"] in common for m in r["mask_frac"]] or [0]))}
    mf = [d["mask_frac"] for k, s in S.items() if k.startswith("L50|") and "|A-box|" in k for d in s["dets"]]
    res["L50"]["A_box_mask_frac_median"] = float(np.median(mf)) if mf else None
    # --- H20
    frames = h20_frames()
    res["H20"]["n_frames"], res["H20"]["n_gold"] = len(frames), sum(len(golds_of(f)) for f in frames)
    res["H20"]["n_gold_mask"] = sum(1 for f in frames for g in golds_of(f) if g["mask"] is not None)
    for arm in ("A-box", "A-point"):
        res["H20"][f"GPT {arm} (khong lop)"] = score_h20(gpt_preds(G, S, arm), frames, class_aware=False)
    for arm in ("J-box", "J-point", "Jd-box", "Jd-point"):
        res["H20"][f"GPT {arm} (theo lop)"] = score_h20(gpt_preds(G, S, arm), frames, class_aware=True)
    for name, fn in QWEN.items():
        res["H20"][f"Qwen {name} (theo lop, luu EXP-005 / 008)"] = score_h20(qwen_preds(fn, frames), frames, class_aware=True)
    cz = RUNS / "sam_ceiling.jsonl"
    if cz.exists():
        from lvl.geometry import decode_rle
        vals = []
        for x in cz.read_text(encoding="utf-8").splitlines():
            r = json.loads(x)
            g = golds_of(r["image_id"])[r["gold_index"]]
            if g["mask"] is not None and r["mask_rle"]:
                vals.append(miou(decode_rle(r["mask_rle"]).astype(bool), g["mask"]))
        res["H20"]["Tran SAM 3 (box chuyen gia)"] = {"mask_mIoU_gold": round(float(np.mean(vals)), 3) if vals else None,
                                                     "n_gold_mask": len(vals), "mask_ious": [round(v, 3) for v in vals]}
    # J: so luot tra box cho lop KHONG co trong khung (bao nham theo lop)
    for arm in ("J-box", "Jd-box", "J-point", "Jd-point"):
        n_abs, n_abs_flag = 0, 0
        for k, r in G.items():
            if r["ds"] == "H20" and r["arm"] == arm and not r.get("error"):
                present = {g["class_id"] for g in golds_of(r["image_id"])}
                if ctx().class_map[r["cls"]] not in present:
                    n_abs += 1
                    n_abs_flag += bool((S.get(k) or {}).get("dets"))
        res["H20"][f"GPT {arm} (theo lop)"]["absent_class_calls_flagged"] = f"{n_abs_flag}/{n_abs}"
    RES.mkdir(exist_ok=True)
    (RES / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"calls": res["calls"], "L50": {k: {kk: vv for kk, vv in v.items() if not kk.startswith("names")} if isinstance(v, dict) else v
                                                     for k, v in res["L50"].items()}}, ensure_ascii=False, indent=1))
    for k, v in res["H20"].items():
        print(k, {kk: vv for kk, vv in v.items() if kk not in ("per_class", "mask_ious")} if isinstance(v, dict) else v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", required=True, choices=["sam", "summary", "figs", "cvat", "all"])
    a = ap.parse_args()
    if a.step in ("sam", "all"):
        step_sam()
    if a.step in ("summary", "all"):
        step_summary()
    if a.step in ("figs", "all"):
        import fig037
        fig037.main()
    if a.step in ("cvat", "all"):
        import fig037
        fig037.cvat()


if __name__ == "__main__":
    main()
