"""Hinh vi du tren khung GOLD v1 (Andy #281 "them hinh"): box gold vs box 2B / 4B, to mau dung / thua / sot theo dung luat cham GOP
(NMS 0,5 khong theo lop -> ghep 1-1 Hungarian, dung khi IoU >= 0,3 — nhu vlm_run.score). Chon khung theo LUAT CO DINH (khong chon tay):
moi lop trong EX_CLS lay khung gold co nhieu box gold lop do nhat (hoa -> frame_id nho). Chay: python experiments/LVL-EXP-002_.../fig_examples.py"""
import json
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np
from scipy.optimize import linear_sum_assignment

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402
from lvl.bench import cfg_load  # noqa: E402
from lvl.data import load_cableinspect, read_ids  # noqa: E402
from lvl.score import iou, nms  # noqa: E402

KEYS = {"qwen3vl_2b": "Qwen3-VL 2B", "qwen3vl_4b": "Qwen3-VL 4B"}
EX_CLS = ("broken strand", "deposit", "long scratch", "spaced strand")
COL = {"tp": (40, 110, 255), "fp": (230, 40, 40), "gold_hit": (40, 190, 60), "gold_miss": (255, 200, 0)}
IOU_THR, NMS_THR = 0.3, 0.5


def assign(preds, gts):
    """Nhu score.match nhung tra ve cap: uu tien so cap IoU >= nguong, roi tong IoU."""
    if not preds or not gts:
        return set(), set()
    m = np.array([[iou(p.box, g.box) for g in gts] for p in preds])
    w = np.where(m >= IOU_THR, min(len(preds), len(gts)) + 1 + m, 0.0)
    r, c = linear_sum_assignment(-w)
    ok = [(i, j) for i, j in zip(r, c) if m[i, j] >= IOU_THR]
    return {i for i, _ in ok}, {j for _, j in ok}


def main():
    c = cfg_load(HERE / "config.yaml")
    ids = read_ids(HERE / c["gold"]["gold_v1"]["frames"])
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(ids)
    gts_f = {}
    for g in ds.gts:
        gts_f.setdefault(g.frame_id, []).append(g)
    frames = []
    for cl in EX_CLS:
        cand = sorted(gts_f, key=lambda f: (-sum(g.label == cl for g in gts_f[f]), f))
        frames.append(next(f for f in cand if f not in frames))
    recs = {k: vlm_run._jsonl(ROOT / "runs" / "LVL-EXP-002" / f"pred_{k}.jsonl") for k in KEYS}
    fig, ax = plt.subplots(len(frames), 2, figsize=(15, 2.9 * len(frames)))
    info = []
    for row, f in enumerate(frames):
        gts = gts_f[f]
        for col, (k, name) in enumerate(KEYS.items()):
            preds = []
            for cl in sorted(c["class_prompts"]):
                r = recs[k].get((f, cl))
                preds += [vlm_run.Pred(f, b, cl, 0.5) for b in (vlm_run.parse(r, "rel1000") or [] if r else [])]
            agg = nms([vlm_run.Pred(p.frame_id, p.box, "defect", p.score) for p in preds], NMS_THR)
            tp_p, tp_g = assign(agg, gts)
            img = cv2.cvtColor(cv2.imread(ds.frames[f].path), cv2.COLOR_BGR2RGB)
            ys = []
            for j, g in enumerate(gts):
                x, y, w, h = map(int, g.box)
                cv2.rectangle(img, (x, y), (x + w, y + h), COL["gold_hit" if j in tp_g else "gold_miss"], 7)
                ys += [y, y + h]
            for i, p in enumerate(agg):
                x, y, w, h = map(int, p.box)
                cv2.rectangle(img, (x, y), (x + w, y + h), COL["tp" if i in tp_p else "fp"], 4)
                ys += [y, y + h]
            y0, y1 = max(0, min(ys) - 50), min(img.shape[0], max(ys) + 50)
            a = ax[row, col]
            a.imshow(img[y0:y1])
            a.axis("off")
            n = (len(tp_p), len(agg) - len(tp_p), len(gts) - len(tp_g))
            lab = ", ".join(sorted({g.label for g in gts}))
            a.set_title(f"{name} — đúng {n[0]} · thừa {n[1]} · sót {n[2]}\n{f} · lỗi thật: {lab}", fontsize=9.5, loc="left")
            info.append({"frame": f, "model": k, "tp": n[0], "fp": n[1], "fn": n[2]})


    fig.suptitle("Ví dụ trên khung GOLD v1 (gộp, IoU ≥ 0,3) — xanh lá = box gold được tìm thấy · vàng = box gold bị SÓT · "
                 "xanh dương = box model ĐÚNG · đỏ = box model THỪA", fontsize=11)
    plt.tight_layout(rect=(0, 0, 1, 0.96))
    out = HERE / "figs" / "fig8_gold_examples.png"
    plt.savefig(out, dpi=120)
    (HERE / "results" / "fig8_info.json").write_text(json.dumps({"rule": f"moi lop {list(EX_CLS)}: khung gold nhieu box lop do nhat",
                                                                 "panels": info}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("->", out)
    print(json.dumps(info, ensure_ascii=False))


def fp_breakdown():
    """Dem tren TOAN BO gold v1 (gop, NMS 0,5, IoU >= 0,3): box thua (FP) co phai box 'bao ca soi cap' (rong >= 80 % anh) khong.
    Ghi results/fp_breakdown.json — so lieu cho ket luan 'box thua chu yeu la box bao ca soi cap'."""
    c = cfg_load(HERE / "config.yaml")
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(read_ids(HERE / c["gold"]["gold_v1"]["frames"]))
    gts_f = {}
    for g in ds.gts:
        gts_f.setdefault(g.frame_id, []).append(g)
    out = {}
    for k in KEYS:
        recs = vlm_run._jsonl(ROOT / "runs" / "LVL-EXP-002" / f"pred_{k}.jsonl")
        tp = fp = fp_wide = tp_wide = 0
        for f in ds.frames:
            preds = []
            for cl in sorted(c["class_prompts"]):
                r = recs.get((f, cl))
                preds += [vlm_run.Pred(f, b, "defect", 0.5) for b in (vlm_run.parse(r, "rel1000") or [] if r else [])]
            agg = nms(preds, NMS_THR)
            hit, _ = assign(agg, gts_f.get(f, []))
            W = ds.frames[f].width
            for i, p in enumerate(agg):
                wide = p.box[2] >= 0.8 * W
                if i in hit:
                    tp, tp_wide = tp + 1, tp_wide + wide
                else:
                    fp, fp_wide = fp + 1, fp_wide + wide
        out[k] = {"tp": tp, "fp": fp, "fp_wide_cable": fp_wide, "fp_wide_frac": fp_wide / fp if fp else None, "tp_wide_cable": tp_wide}
    (HERE / "results" / "fp_breakdown.json").write_text(json.dumps({"rule": "box rong >= 80 % chieu rong anh = 'bao ca soi cap'",
                                                                     **out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
    fp_breakdown()
