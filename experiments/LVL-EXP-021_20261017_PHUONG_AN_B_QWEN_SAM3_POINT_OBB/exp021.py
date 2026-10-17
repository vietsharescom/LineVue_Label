"""LVL-EXP-021 — Phuong an B chi voi model Stage 0 (Andy tin #634): Qwen3-VL "mat" (vision encoder) + kNN tren anh good tim loi,
Qwen dat ten vung, SAM 3 nhan box vung -> mask -> POINT + OBB. Thay LVL-EXP-020 (DINOv2, chua chay).
  python scripts/run_exp.py LVL-EXP-021 -- python experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/exp021.py
  --limit N (thu kho) · --skip-sam3 · --skip-naming
Dung lai: lvl.vlm_run.load / ask / release, lvl.sam3_run.build, lvl.geometry.mask_obb, ham evaluate / regions / knn cua exp020.py.
@req SRS-P1-002 SRS-CS-005 SRS-CS-007 D-06 D-08"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import geometry, sam3_run, vlm_run  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES, RUNS = HERE / "results", ROOT / "runs" / "LVL-EXP-021"
_spec = importlib.util.spec_from_file_location("exp020", ROOT / C["uses_code"])
E20 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E20)
E20.C = C                                   # ham cham / vung cua EXP-020 doc tham so tu config EXP-021


def qwen_features(model, proc, rows, tag, limit, sample_frac=None, seed=0):
    """-> list [gh, gw, 2048] fp16 chuan hoa L2 (token sau gop 2 x 2 cua vision encoder Qwen).
    sample_frac: chi giu ngau nhien ti le o moi anh (bo nho kNN) -> list [k, 2048]; KHONG luu dac trung tho ra dia
    (v1.1: ban v1.0 luu 586 anh x 966 o x 2048 ~2,3 GB -> MemoryError)."""
    import torch
    from PIL import Image
    rng = np.random.default_rng(seed)
    vis = model.model.visual
    merge = vis.spatial_merge_size
    F, G = [], []
    t = time.time()
    for i, r in enumerate(rows):
        img = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
        x = proc.image_processor(images=[img], return_tensors="pt")
        thw = x["image_grid_thw"].to(model.device)
        with torch.inference_mode():
            o = vis(x["pixel_values"].to(model.device, model.dtype), grid_thw=thw)
        _, gh, gw = (int(v) for v in thw[0])
        f = torch.nn.functional.normalize(o.pooler_output.float(), dim=-1).reshape(gh // merge, gw // merge, -1)
        f = f.half().cpu().numpy()
        if sample_frac:
            flat = f.reshape(-1, f.shape[-1])
            f = flat[rng.choice(len(flat), max(1, int(round(len(flat) * sample_frac))), replace=False)]
        F.append(f); G.append((gh // merge, gw // merge))
        if i % 200 == 0 or i == len(rows) - 1:
            print(f"  dac trung Qwen {tag} ({i + 1}/{len(rows)}) {time.time() - t:.0f}s luoi {G[-1]} VRAM {torch.cuda.max_memory_allocated() / 2**20:.0f}MB", flush=True)
    return F, G


def knn(bank, feats):
    import torch
    B = torch.from_numpy(bank).cuda()
    out = []
    for f in feats:
        q = torch.from_numpy(f.reshape(-1, f.shape[-1])).cuda()
        best = torch.cat([(q[j:j + C["knn"]["chunk"]] @ B.T).max(1).values for j in range(0, len(q), C["knn"]["chunk"])])
        out.append((1 - best.float()).cpu().numpy().reshape(f.shape[:2]))
    del B
    torch.cuda.empty_cache()
    return out


def crop_box(reg, W, H, margin, min_px):
    xs = [p[0] for p in reg["obb"]]; ys = [p[1] for p in reg["obb"]]
    x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
    w, h = max(x2 - x1, min_px / (1 + 2 * margin)), max(y2 - y1, min_px / (1 + 2 * margin))
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    hw, hh = w * (0.5 + margin), h * (0.5 + margin)
    return [max(0, cx - hw), max(0, cy - hh), min(W, cx + hw), min(H, cy + hh)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-sam3", action="store_true")
    ap.add_argument("--skip-naming", action="store_true")
    a = ap.parse_args(argv)
    good = [r for r in E20.rows_of(C["data"]["fit_role"]) if r["label"] == "good"]
    dev = E20.rows_of(C["data"]["eval_role"])
    if a.limit:
        good, dev = good[: a.limit], dev[: a.limit]
    print(f"bo nho tu {len(good)} anh tot train_fit · cham {len(dev)} anh train_dev", flush=True)
    from PIL import Image
    model, proc, load_s = vlm_run.load(C, "qwen3vl_2b")
    try:
        Fg, Gg = qwen_features(model, proc, good, "train_fit_good", a.limit, sample_frac=C["knn"]["bank_frac"], seed=C["seed"])
        Fd, Gd = qwen_features(model, proc, dev, "train_dev", a.limit)
        bank = np.concatenate(Fg)
        del Fg
        print(f"bo nho kNN: {len(bank)} o (10 % moi anh, tu {sum(h * w for h, w in Gg)} o anh tot)", flush=True)
        heat = knn(bank, Fd)
        s = np.array([E20.image_score(h.reshape(1, -1))[0] for h in heat])
        res = {"exp": "LVL-EXP-021", "set": "train_dev", "bank_patches": int(len(bank)), "grid": list(Gd[0]),
               "S1_qwen_knn": E20.evaluate("S1_qwen_knn", dev, s) if not a.limit else None}
        goodpix = np.concatenate([h.ravel() for h, r in zip(heat, dev) if r["label"] == "good"]) if any(r["label"] == "good" for r in dev) else np.concatenate([h.ravel() for h in heat])
        thr_px = float(np.percentile(goodpix, C["regions"]["pixel_thr_pct_good"]))
        thr_img = res["S1_qwen_knn"]["threshold_youden_train_dev"] if res["S1_qwen_knn"] else float(np.median(s))
        drafts = []
        for r, h, si in zip(dev, heat, s):
            drafts.append({"image_id": r["image_id"], "path": r["path"], "label": r["label"], "run": r["run"], "frame": r["frame"],
                           "score_knn": round(float(si), 5), "flag_knn": bool(si >= thr_img),
                           "regions": E20.regions(h, thr_px, (r["width"], r["height"]))})
        # S2 Qwen dat ten vung manh nhat moi anh (crop quanh vung)
        if not a.skip_naming:
            nc = C["naming"]
            text = " ".join(nc["prompt"].split())
            t = time.time()
            for i, d in enumerate(drafts):
                if not d["regions"] or not d["regions"][0]["obb"]:
                    continue
                img = Image.open(ROOT / C["data"]["root"] / d["path"]).convert("RGB")
                bx = crop_box(d["regions"][0], img.width, img.height, nc["crop_margin_frac"], nc["crop_min_px"])
                tmp = RUNS / "_crop.jpg"
                img.crop(tuple(int(v) for v in bx)).save(tmp, quality=95)
                rec = vlm_run.ask(model, proc, tmp, text, C["generation"])
                d["regions"][0]["qwen_name"] = rec["raw"].strip().strip(".").lower()[:60]
                d["regions"][0]["crop_xyxy"] = [round(v, 1) for v in bx]
                if i % 50 == 0:
                    print(f"  dat ten ({i + 1}/{len(drafts)}) {time.time() - t:.0f}s :: {d['regions'][0]['qwen_name']!r}", flush=True)
    finally:
        del model, proc
        vlm_run.release()
    # S3 SAM 3: box vung (noi them le) -> mask -> point + OBB
    if not a.skip_sam3:
        seg = sam3_run.build(C["segmenter"])
        seg.load()
        seg.reset_peak()
        t = time.time()
        m = C["segmenter"]["box_margin_frac"]
        for i, d in enumerate(drafts):
            regs = [g for g in d["regions"] if g["obb"]]
            if not regs:
                continue
            img = Image.open(ROOT / C["data"]["root"] / d["path"]).convert("RGB")
            prompts = []
            for g in regs:
                xs = [p[0] for p in g["obb"]]; ys = [p[1] for p in g["obb"]]
                w, h = max(xs) - min(xs), max(ys) - min(ys)
                prompts.append({"type": "box", "xyxy": [max(0, min(xs) - m * w), max(0, min(ys) - m * h),
                                                         min(img.width, max(xs) + m * w), min(img.height, max(ys) + m * h)]})
            outs = seg.segment(img, prompts)
            for g, p, o in zip(regs, prompts, outs):
                mk = o["mask"]
                ob = geometry.mask_obb(mk)
                g["sam3"] = {"box_xyxy": [round(v, 1) for v in p["xyxy"]], "iou_score": round(o["scores"][o["chosen_index"]], 4),
                             "mask_area_px": int(mk.sum()), "mask_area_frac_image": round(float(mk.mean()), 5),
                             "point": [int(v) for v in np.argwhere(mk).mean(0)[::-1]] if mk.any() else None,
                             "obb": None if ob is None else [[round(float(x), 1), round(float(y), 1)] for x, y in ob["points"]]}
            if i % 50 == 0:
                print(f"  SAM 3 ({i + 1}/{len(drafts)}) {time.time() - t:.0f}s VRAM {seg.vram_mb()}MB", flush=True)
        res["sam3_vram_peak_mb"] = seg.vram_mb()
        seg.unload()
    RES.mkdir(exist_ok=True)
    if a.limit:
        print("thu kho xong:", json.dumps(drafts[0], ensure_ascii=False)[:600], flush=True)
        return
    with (RES / "drafts_train_dev.jsonl").open("w", encoding="utf-8") as fh:
        for d in drafts:
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    from collections import Counter
    for lab in ("anomaly", "good"):
        names = Counter(d["regions"][0].get("qwen_name") for d in drafts if d["label"] == lab and d["regions"] and d["regions"][0].get("qwen_name"))
        res.setdefault("names_top", {})[lab] = names.most_common(15)
    big = [g["sam3"]["mask_area_frac_image"] for d in drafts for g in d["regions"] if g.get("sam3")]
    res["sam3_masks"] = {"n": len(big), "frac_ge_0_05_image": round(sum(v >= 0.05 for v in big) / len(big), 4) if big else None,
                         "median_area_frac": round(float(np.median(big)), 5) if big else None}
    res["regions_pixel_thr"] = round(thr_px, 5)
    res["regions_per_image"] = {lab: round(float(np.mean([len(d["regions"]) for d in drafts if d["label"] == lab])), 3) for lab in ("anomaly", "good")}
    (RES / "metrics_train_dev.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"xong: vung / anh {res['regions_per_image']} · ten {res['names_top']['anomaly'][:5]} · SAM 3 {res['sam3_masks']}", flush=True)
    # heatmap luu SAU ket qua (v1.3): luoi khac nhau theo co anh (anh old_defect_folder) -> moi anh mot khoa trong .npz
    np.savez_compressed(RUNS / "heat_train_dev.npz", **{d["image_id"]: h for d, h in zip(drafts, heat)})


if __name__ == "__main__":
    main()
