"""LVL-RPT-021 phan 2 (Andy #1250): (A) so Qwen 4B lan dau EXP-036 (nguyen khung, 1 cau hoi mo) voi EXP-040 (nguyen khung /
cat + phong, hoi tung lop) tren DUNG 20 anh chung, CUNG THUOC (khong xet lop, ghep 1-1, IoU 0,3 / 0,5; them 'tam box trong vet');
(B) dung lai anh Qwen THUC NHAN (nguyen khung -> 1344 x 736 · cat -> x2 -> 576 x 1728) quanh 1 vet gold de xem vo diem anh.
Chi DOC du doan da luu; khong goi model. Ghi results/phan_tich_2.json + figs/duong_di_anh.png."""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
GD = ROOT / "projects/linevue/gold_linevue/v1"
MAXPIX, PATCH = 1016064, 32                       # max_pixels EXP-036 / 040; Qwen3-VL patch 16 x merge 2 = boi so 32


def iou(a, b):
    ix = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u else 0.0


def nms(bs, t=0.5):
    out = []
    for b in sorted(bs, key=lambda b: b[2] * b[3]):
        if all(iou(b, o) < t for o in out):
            out.append(b)
    return out


def prf(P, G, imgs, thr):
    tp = fp = fn = cen = 0
    for i in imgs:
        p, g = P.get(i, []), G.get(i, [])
        h = 0
        if p and g:
            M = np.array([[iou(x, y) for y in g] for x in p])
            r, c = linear_sum_assignment(-M)
            h = int(sum(M[a, b] >= thr for a, b in zip(r, c)))
        cen += sum(1 for x in p if any(y[0] - 10 <= x[0] + x[2] / 2 <= y[0] + y[2] + 10 and
                                       y[1] - 10 <= x[1] + x[3] / 2 <= y[1] + y[3] + 10 for y in g))
        tp, fp, fn = tp + h, fp + len(p) - h, fn + len(g) - h
    P_ = tp / (tp + fp) if tp + fp else 0.0
    R_ = tp / (tp + fn) if tp + fn else 0.0
    return {"boxes": tp + fp, "tp": tp, "fp": fp, "fn": fn, "precision": round(P_, 3), "recall": round(R_, 3),
            "f1": round(2 * P_ * R_ / (P_ + R_), 3) if P_ + R_ else 0.0, "box_center_in_gold": cen}


def load_exp036(mf):
    rows = [json.loads(x) for x in (ROOT / "runs/LVL-EXP-036/qwen.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    out = defaultdict(list)
    for r in rows:
        if r.get("type") == "header" or "image_id" not in r:
            continue
        bx = r.get("boxes_xywh")
        if bx is None and r.get("raw") is not None:               # du phong: doc lai tu cau tra loi (thang 0-1000)
            from lvl import vlm_run
            bx = vlm_run.parse(r, "rel1000") or []
        for b in bx or []:
            out[r["image_id"]].append(list(b))
    return rows, out


def resized(w, h, max_pixels=MAXPIX, f=PATCH):
    """Cong thuc smart_resize Qwen (boi so 32, tong px <= max_pixels) — kiem lai bang resized_wh da luu."""
    import math
    hb, wb = max(f, round(h / f) * f), max(f, round(w / f) * f)
    if hb * wb > max_pixels:
        beta = math.sqrt(h * w / max_pixels)
        hb, wb = max(f, math.floor(h / beta / f) * f), max(f, math.floor(w / beta / f) * f)
    return wb, hb


def main():
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    mf = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))}
    ann = json.loads((GD / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    G = defaultdict(list)
    for a in ann:
        G[a["image_id"]].append(a["bbox"])
    rows36, P36 = load_exp036(mf)
    imgs20 = sorted({r["image_id"] for r in rows36 if "image_id" in r})
    res = {"n_images_common": len(imgs20), "n_gold_defects_on_common": sum(len(G.get(i, [])) for i in imgs20),
           "exp036_rows": len([r for r in rows36 if "image_id" in r]), "compare": {}}
    srcs = {"EXP-036 nguyen khung, 1 cau hoi mo": P36}
    for sfx, name in (("", "EXP-040 nguyen khung, hoi tung lop"), ("_crop", "EXP-040 cat + phong x2, hoi tung lop")):
        P = defaultdict(list)
        for x in (ROOT / f"runs/LVL-EXP-040/cold_qwen{sfx}.jsonl").read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                if r["image_id"] in imgs20:
                    P[r["image_id"]] += [list(b) for b in r.get("boxes_xywh") or []]
        srcs[name] = P
    for name, P in srcs.items():
        Pf = {k: nms([b for b in v if b[3] < 0.9 * mf[k]["height"]]) for k, v in P.items()}
        res["compare"][name] = {
            "whole_cable_boxes": sum(1 for k, v in P.items() for b in v if b[3] >= 0.9 * mf[k]["height"]),
            "raw": {str(t): prf(P, G, imgs20, t) for t in (0.3, 0.5)},
            "filter_whole_plus_nms": {str(t): prf(Pf, G, imgs20, t) for t in (0.3, 0.5)}}
    # (B) anh Qwen thuc nhan quanh 1 vet gold nho tren anh 1920 x 1080 co trong 20 anh
    cand = [a for a in ann if a["image_id"] in imgs20 and mf[a["image_id"]]["width"] == 1920 and 25 <= min(a["bbox"][2:]) <= 60
            and 100 <= a["bbox"][1] and a["bbox"][1] + a["bbox"][3] <= mf[a["image_id"]]["height"] - 100]       # vet giua khung
    a = sorted(cand, key=lambda a: min(a["bbox"][2:]))[len(cand) // 2]
    i = a["image_id"]
    crop_rec = next(json.loads(x) for x in (ROOT / "runs/LVL-EXP-040/cold_qwen_crop.jsonl").read_text(encoding="utf-8").splitlines()
                    if x.strip() and json.loads(x)["image_id"] == i)
    x0, x1 = crop_rec["crop"]["x0"], crop_rec["crop"]["x1"]
    im = Image.open(ROOT / "data/clean/LineVue_v1" / mf[i]["path"]).convert("RGB")
    W, H = im.size
    fw, fh = resized(W, H)
    full_seen = im.resize((fw, fh), Image.BICUBIC)                   # nguyen khung: ban Qwen thuc nhan
    up = im.crop((x0, 0, x1, H)).resize(((x1 - x0) * 2, H * 2))      # nhu exp040._ask (PIL mac dinh)
    cw, ch = resized(*up.size)
    crop_seen = up.resize((cw, ch), Image.BICUBIC)                   # roi bo xu ly Qwen thu lai
    direct = im.crop((x0, 0, x1, H)).resize((cw, ch), Image.BICUBIC)  # doi chung: phong 1 lan thang toi cung co
    bx, by, bw, bh = a["bbox"]
    cx, cy, r = bx + bw / 2, by + bh / 2, 80                          # o 160 x 160 px anh goc quanh vet
    s_full = fw / W
    s_crop = cw / (x1 - x0)
    tiles = [("Anh goc (1920x1080) — 160 px quanh vet", im.crop((cx - r, cy - r, cx + r, cy + r))),
             (f"Qwen nhan — nguyen khung {fw}x{fh} (x{s_full:.2f})",
              full_seen.crop((s_full * (cx - r), s_full * (cy - r), s_full * (cx + r), s_full * (cy + r)))),
             (f"Qwen nhan — cat, x2 roi thu ve {cw}x{ch} (x{s_crop:.2f})",
              crop_seen.crop((s_crop * (cx - x0 - r), s_crop * (cy - r), s_crop * (cx - x0 + r), s_crop * (cy + r)))),
             (f"Doi chung — cat, phong 1 lan x{s_crop:.2f}",
              direct.crop((s_crop * (cx - x0 - r), s_crop * (cy - r), s_crop * (cx - x0 + r), s_crop * (cy + r))))]
    diff = np.abs(np.asarray(crop_seen, float) - np.asarray(direct, float))
    res["pixel_check"] = {"image_id": i, "defect_bbox": a["bbox"], "defect_class": a["class_id"], "crop_x": [x0, x1],
                          "full_seen_wh": [fw, fh], "full_seen_wh_logged": next((json.loads(x)["resized_wh"] for x in
                              (ROOT / "runs/LVL-EXP-040/cold_qwen.jsonl").read_text(encoding="utf-8").splitlines()
                              if x.strip() and json.loads(x)["image_id"] == i), None),
                          "crop_seen_wh": [cw, ch], "crop_seen_wh_logged": crop_rec["resized_wh"],
                          "two_step_vs_one_step_mean_abs_diff_0_255": round(float(diff.mean()), 2),
                          "two_step_vs_one_step_p99_abs_diff": round(float(np.percentile(diff, 99)), 1),
                          "defect_px_in_full_seen": [round(bw * s_full, 1), round(bh * s_full, 1)],
                          "defect_px_in_crop_seen": [round(bw * s_crop, 1), round(bh * s_crop, 1)]}
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(16, 4.6))
    for k, (t, tile) in enumerate(tiles):
        ax[k].imshow(tile.resize((320, 320), Image.NEAREST))          # NEAREST: hien dung so diem anh model thay
        ax[k].set_title(t, fontsize=9)
        ax[k].axis("off")
    fig.suptitle(f"Duong di anh — vet gold {a['class_id']} {int(bw)}x{int(bh)} px · {i[-40:]} (phong hien thi NEAREST)", fontsize=10)
    (HERE / "figs").mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(HERE / "figs/duong_di_anh.png", dpi=110)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/phan_tich_2.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
