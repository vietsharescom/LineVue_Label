"""LVL-EXP-032 — FID-012 v1.1 P1: Qwen3-VL 2B "mat" + kNN, ablation hinh hoc / ti le B1 / B1-sat / C1 / C2 (A = EXP-030, khong chay lai).
  python scripts/run_exp.py LVL-EXP-032 -- python experiments/LVL-EXP-032_20261017_FID012_P1_QWEN_KNN_HINH_HOC/exp032.py
  --variants B1 C1 ... · --part maps|metrics · --limit N (thu kho -> runs/LVL-EXP-032/dry/)
@req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import stage0 as s0  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES, RUNS = HERE / "results", ROOT / "runs" / "LVL-EXP-032"
CABLE = ROOT / C["data"]["cable_root"]
B030 = ROOT / C["baseline"]["exp030_dir"]
GRID = tuple(C["grid"])


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_sets():
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    b = C["baseline"]
    held = (B030 / b["heldout"]).read_text(encoding="utf-8").split()
    if hashlib.sha256("\n".join(held).encode()).hexdigest() != b["heldout_sha256_list"]:
        raise SystemExit("DUNG: sha256 danh sach 58 good de rieng lech")
    if sha256(B030 / b["drafts"]) != b["drafts_sha256"]:
        raise SystemExit("DUNG: sha256 moc A lech")
    ok = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"] and not cmap[r["image_id"]]["flags"]   # noqa: E731
    good = [r for r in rows if r["role"] == C["data"]["fit_role"] and r["label"] == "good" and ok(r)]
    hs = set(held)
    bank = [r for r in good if r["image_id"] not in hs]
    held_rows = [r for r in good if r["image_id"] in hs]
    dev = [r for r in rows if r["role"] == C["data"]["eval_role"] and r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]]
    if (len(bank), len(held_rows), len(dev)) != (b["n_bank_images"], b["n_heldout"], b["n_dev"]):
        raise SystemExit("DUNG: so anh khac EXP-030")
    return rows, cmap, bank, held_rows, dev


def png(r):
    return str(Path(r["path"]).with_suffix(".png"))


def load_mask(r):
    from PIL import Image
    return np.asarray(Image.open(CABLE / "mask" / png(r))) > 0


def inputs(r, cm, v):
    """-> (anh dua vao Qwen list, o [x, y, w, h] trong khung dai, Frame dai). FID-012 §3.6 bang P1."""
    import cv2
    from PIL import Image
    img = np.asarray(Image.open(CABLE / "bgfill" / png(r)).convert("RGB"))
    if v["strip"] == "tight":
        e = C["tight_erode_px"]
        m = cv2.erode(load_mask(r).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1))) > 0
        img = img.copy()
        img[~m] = 128
        ys, xs = np.nonzero(m)
        crop = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else json.loads(cm["crop_xyxy"])
    else:
        crop = json.loads(cm["crop_xyxy"])
    strip, fr = s0.cable_strip(img, crop, cm["rot90"] == "True")
    h, w = strip.shape[:2]
    tiles = s0.tile_boxes(w, h, min(w, h), C["tiles"]["overlap"]) if v["tiles"] else [[0, 0, w, h]]
    ims = [strip[int(ty):int(ty + th), int(tx):int(tx + tw)] for tx, ty, tw, th in tiles]
    if v["zoom"] != 1:
        ims = [cv2.resize(i, (i.shape[1] * v["zoom"], i.shape[0] * v["zoom"]), interpolation=cv2.INTER_CUBIC) for i in ims]
    return ims, tiles, fr


def features(model, proc, images, sample_frac=None, rng=None):
    """'Mat' Qwen nhu EXP-030: token sau gop 2 x 2, L2 -> [gh, gw, D] fp16; sample_frac -> [k, D]."""
    import torch
    from PIL import Image
    vis = model.model.visual
    merge = vis.spatial_merge_size
    x = proc.image_processor(images=[Image.fromarray(np.ascontiguousarray(i)) for i in images], return_tensors="pt")
    thw = x["image_grid_thw"].to(model.device)
    with torch.inference_mode():
        o = vis(x["pixel_values"].to(model.device, model.dtype), grid_thw=thw)
    out, off = [], 0
    for t in thw:
        _, gh, gw = (int(v) for v in t)
        n = (gh // merge) * (gw // merge)
        f = torch.nn.functional.normalize(o.pooler_output[off:off + n].float(), dim=-1).half()
        off += n
        f = f.reshape(gh // merge, gw // merge, -1)
        if sample_frac:
            flat = f.reshape(-1, f.shape[-1])
            f = flat[torch.from_numpy(rng.choice(len(flat), max(1, int(round(len(flat) * sample_frac))), replace=False)).to(flat.device)]
        out.append(f)
    return out


def knn_map(bank, f, chunk):
    import torch
    q = f.reshape(-1, f.shape[-1])
    best = torch.cat([(q[j:j + chunk] @ bank.T).max(1).values for j in range(0, len(q), chunk)])
    return (1 - best.float()).cpu().numpy().reshape(f.shape[:2])


def run_maps(names, bank_rows, ev, cmap, out_dir):
    import torch
    from lvl import vlm_run
    model, proc, _ = vlm_run.load(C, "qwen3vl_2b")
    try:
        for name in names:
            v = C["variants"][name]
            torch.cuda.reset_peak_memory_stats()
            rng, t0, parts = np.random.default_rng(C["seed"]), time.time(), []
            for i, r in enumerate(bank_rows):
                ims, _, _ = inputs(r, cmap[r["image_id"]], v)
                fs = features(model, proc, ims)
                flat = torch.cat([f.reshape(-1, f.shape[-1]) for f in fs])
                k = max(1, int(round(len(flat) * C["knn"]["bank_frac"])))
                parts.append(flat[torch.from_numpy(rng.choice(len(flat), k, replace=False)).to(flat.device)])
                if i % 100 == 0:
                    print(f"  [{name}] bo nho {i}/{len(bank_rows)} · {time.time() - t0:.0f}s", flush=True)
            bank = torch.cat(parts)
            t_bank, maps = time.time() - t0, []
            for i, r in enumerate(ev):
                ims, tiles, fr = inputs(r, cmap[r["image_id"]], v)
                tm = [knn_map(bank, f, C["knn"]["chunk"]) for f in features(model, proc, ims)]
                maps.append(s0.pixel_to_grid(s0.tiles_to_pixel_map(tm, tiles, fr), GRID))
                if i % 100 == 0:
                    print(f"  [{name}] cham {i}/{len(ev)} · {time.time() - t0:.0f}s", flush=True)
            info = {"variant": name, **v, "n_bank_tokens": int(len(bank)), "t_bank_s": t_bank, "t_total_s": time.time() - t0,
                    "vram_peak_mb": torch.cuda.max_memory_allocated() / 2**20, "model": vlm_run.model_info(C, "qwen3vl_2b")
                    if hasattr(vlm_run, "model_info") else C["models"][0]}
            np.savez_compressed(out_dir / f"maps_{name}.npz", ids=np.array([r["image_id"] for r in ev]), maps=np.stack(maps).astype(np.float32))
            (out_dir / f"resources_{name}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
            print(f"xong [{name}] VRAM dinh {info['vram_peak_mb']:.0f} MB · {info['t_total_s']:.0f}s", flush=True)
            del bank, parts
            torch.cuda.empty_cache()
    finally:
        del model, proc
        vlm_run.release()


def macro(per_run):
    v = [x for x in per_run.values() if x != "undefined"]
    return float(np.mean(v)) if v else None


def metrics(dev, held_rows, dry):
    base = {d["image_id"]: d for d in map(json.loads, (B030 / C["baseline"]["drafts"]).read_text(encoding="utf-8").splitlines())}
    y = [r["label"] == "anomaly" for r in dev]
    runs, groups = [r["run"] for r in dev], [r["physical_unit_id"] for r in dev]
    sA = [base[r["image_id"]]["image_score_A"] for r in dev]
    wa = s0.auroc_within_runs(y, sA, runs, groups, n=C["bootstrap"]["n"], seed=C["bootstrap"]["seed"])
    fpA = s0.fp_good([base[r["image_id"]] for r in dev])
    out = {"exp": "LVL-EXP-032", "n_dev": len(dev), "grid": GRID,
           "A": {"source": "EXP-030", "auroc_within": wa["auroc_within"], "ci95": wa["ci95"], "macro": macro(wa["per_run"]),
                 "per_run": wa["per_run"], "auroc_pooled": s0.auroc(y, sA), "fp_good": fpA}, "variants": {}}
    src = RUNS / ("dry" if dry else "")
    RES.mkdir(exist_ok=True)
    ct ={r["image_id"]: s0.mask_on_grid(load_mask(r), GRID) for r in dev + held_rows}
    sel = C["selection"]
    for name in C["variants"]:
        p = src / f"maps_{name}.npz"
        if not p.exists():
            out["variants"][name] = {"status": "khong co ban do"}
            continue
        z = np.load(p)
        mp = dict(zip(list(z["ids"]), z["maps"]))
        ss, st = zip(*[s0.image_score(mp[r["image_id"]], ct[r["image_id"]], C["score"]["frac"], C["score"]["min_k"]) for r in dev])
        w = s0.auroc_within_runs(y, list(ss), runs, groups, s2=sA, n=C["bootstrap"]["n"], seed=C["bootstrap"]["seed"])
        rg = C["regions"]
        thr = s0.region_threshold([(mp[r["image_id"]], ct[r["image_id"]]) for r in held_rows], rg["q"], rg["sigma_tokens"])
        recs = []
        for r, sc_, stt in zip(dev, ss, st):
            regs = s0.regions(mp[r["image_id"]], ct[r["image_id"]], thr, s0.Frame((r["width"], r["height"])), rg["sigma_tokens"],
                              rg["top_k"], rg["min_tokens"]) if stt == "scored" else []
            recs.append({"image_id": r["image_id"], "label": r["label"], "run": r["run"], "group": r["physical_unit_id"], "status": stt,
                         "image_score": sc_, "n_regions": len(regs), "regions": regs})
        fp = s0.fp_good(recs)
        res = json.loads((src / f"resources_{name}.json").read_text(encoding="utf-8")) if (src / f"resources_{name}.json").exists() else {}
        crit1 = fp.get("fp_rate") if isinstance(fp, dict) else None
        out["variants"][name] = {
            "auroc_within": w["auroc_within"], "ci95": w["ci95"], "macro": macro(w["per_run"]), "per_run": w["per_run"],
            "delta_vs_A": w["delta"], "delta_ci95": w["delta_ci95"], "auroc_pooled": s0.auroc(y, list(ss)),
            "status": {k: list(st).count(k) for k in s0.STATUS}, "region_threshold": thr, "fp_good": fp,
            "rule_1_fp_ok": None if crit1 is None else crit1 <= fpA["fp_rate"] + sel["fp_margin"],
            "rule_2_auroc_ok": None if w["auroc_within"] is None else w["auroc_within"] >= wa["auroc_within"] - sel["auroc_within_margin"],
            "rule_3_pointing": "CHO P0b (Andy khoanh) — chua chon bien the", "maps_sha256": sha256(p), "resources": res}
        if not dry:
            with (RES / f"drafts_{name}_train_dev.jsonl").open("w", encoding="utf-8") as fh:
                for d in recs:
                    fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=list(C["variants"]))
    ap.add_argument("--part", choices=["maps", "metrics"], default="maps")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    rows, cmap, bank, held_rows, dev = load_sets()
    if a.limit:
        bank, held_rows = bank[:a.limit], held_rows[:max(2, a.limit // 2)]
        dev = [r for r in dev if r["label"] == "anomaly"][:a.limit // 2] + [r for r in dev if r["label"] == "good"][:a.limit - a.limit // 2]
    out_dir = RUNS / "dry" if a.limit else RUNS
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.part == "metrics":
        res = metrics(dev, held_rows, bool(a.limit))
        if not a.limit:
            RES.mkdir(exist_ok=True)
            (RES / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
        print("xong metrics:", json.dumps({k: (round(v["auroc_within"], 3) if v.get("auroc_within") is not None else v.get("status"))
                                           for k, v in res["variants"].items()}), flush=True)
        return
    print(f"P1 {a.variants} · bo nho {len(bank)} · de rieng {len(held_rows)} · dev {len(dev)}", flush=True)
    run_maps(a.variants, bank, held_rows + dev, cmap, out_dir)


if __name__ == "__main__":
    main()
