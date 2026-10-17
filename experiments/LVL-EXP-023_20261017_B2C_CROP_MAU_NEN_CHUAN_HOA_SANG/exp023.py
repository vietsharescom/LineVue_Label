"""LVL-EXP-023 (ban sao exp022.py — chi doi bien the + duong dan) buoc S1 — Phuong an B (nhu EXP-021) tren bo CHI DAY CAP: data/clean/LineVue_v1_cable/{crop | bgfill}.
"Mat" Qwen 2B + kNN tren o anh tot train_fit (anh co co -> KHONG vao bo nho) -> diem anh (AUROC) + heatmap -> vung point + OBB
(quy ve toa do anh goc 1920 x 1080) -> Qwen dat ten vung manh nhat. Mask SAM 3 da dung o buoc tao bo (cap), khong chay lai.
  python scripts/run_exp.py LVL-EXP-023 -- python experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/exp023.py --variant crop_gray
  --variant crop_gray|crop_green|crop_green_clahe · --limit N
Dung lai: exp021.qwen_features / knn / crop_box, exp020.evaluate / regions / image_score. @req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import csv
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

from lvl import vlm_run  # noqa: E402

E21_DIR = ROOT / "experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB"
C = yaml.safe_load((E21_DIR / "config.yaml").read_text(encoding="utf-8"))      # cung tham so S1 / S2 voi EXP-021
CABLE = ROOT / "data/clean/LineVue_v1_cable"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E21 = _load("exp021", E21_DIR / "exp021.py")
E20 = E21.E20
E20.C = E21.C = C                      # ham cua EXP-020 / 021 doc C cua module -> tro ve cung mot cau hinh (root doi theo bien the)


def to_orig(x, y, m):
    """Toa do tren anh bo cap -> anh goc. crop: bo khung + xoay np.rot90(k=1) (cot moi = hang cu; hang moi = w-1-cot cu)."""
    if m["variant"] == "bgfill":
        return x, y
    x1, y1, x2, _ = m["crop_xyxy"]
    if m["rot90"]:
        return x1 + (x2 - x1 - 1 - y), y1 + x
    return x1 + x, y1 + y


def main(argv=None):
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["crop_gray", "crop_green", "crop_green_clahe"], required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    res_dir, runs = HERE / "results" / a.variant, ROOT / "runs" / "LVL-EXP-023" / a.variant
    res_dir.mkdir(parents=True, exist_ok=True); runs.mkdir(parents=True, exist_ok=True)
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    for r in cmap.values():
        r["crop_xyxy"] = json.loads(r["crop_xyxy"]) if r["crop_xyxy"] else None
        r["rot90"] = r["rot90"] == "True"
        r["variant"] = a.variant
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    ok = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"] and not cmap[r["image_id"]]["flags"]   # noqa: E731
    has = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]                                          # noqa: E731
    good = [dict(r, path=str(Path(r["path"]).with_suffix(".png"))) for r in rows if r["role"] == "train_fit" and r["label"] == "good" and ok(r)]
    dev_all = [r for r in rows if r["role"] == "train_dev"]
    dev = [dict(r, path=str(Path(r["path"]).with_suffix(".png"))) for r in dev_all if has(r)]
    n_skip_bank = sum(1 for r in rows if r["role"] == "train_fit" and r["label"] == "good" and not ok(r))
    n_nofile_dev = len(dev_all) - len(dev)
    if a.limit:
        good, dev = good[: a.limit], dev[: a.limit]
    C["data"]["root"] = str((CABLE / a.variant).relative_to(ROOT))
    print(f"[{a.variant}] bo nho {len(good)} anh tot (bo {n_skip_bank} anh co / khong mask) · cham {len(dev)} anh train_dev (khong tep: {n_nofile_dev})", flush=True)
    model, proc, _ = vlm_run.load(C, "qwen3vl_2b")
    try:
        Fg, Gg = E21.qwen_features(model, proc, good, "good", a.limit, sample_frac=C["knn"]["bank_frac"], seed=C["seed"])
        Fd, Gd = E21.qwen_features(model, proc, dev, "dev", a.limit)
        bank = np.concatenate(Fg)
        del Fg
        print(f"bo nho kNN: {len(bank)} o", flush=True)
        heat = E21.knn(bank, Fd)
        s = np.array([E20.image_score(h.reshape(1, -1))[0] for h in heat])
        flagged = [bool(cmap[r["image_id"]]["flags"]) for r in dev]
        res = {"exp": "LVL-EXP-023", "variant": a.variant, "bank_patches": int(len(bank)), "bank_images": len(good),
               "bank_skipped_flagged_or_nomask": n_skip_bank, "dev_scored": len(dev), "dev_no_file": n_nofile_dev,
               "dev_flagged": int(sum(flagged))}
        if not a.limit:
            res["S1_all"] = E20.evaluate(f"S1_{a.variant}_all", dev, s)
            keep = [i for i, f in enumerate(flagged) if not f]
            res["S1_no_flag"] = E20.evaluate(f"S1_{a.variant}_no_flag", [dev[i] for i in keep], s[keep])
        goodpix = np.concatenate([h.ravel() for h, r in zip(heat, dev) if r["label"] == "good"] or [h.ravel() for h in heat])
        thr_px = float(np.percentile(goodpix, C["regions"]["pixel_thr_pct_good"]))
        thr_img = res["S1_all"]["threshold_youden_train_dev"] if "S1_all" in res else float(np.median(s))
        drafts = []
        for r, h, si in zip(dev, heat, s):
            im = Image.open(ROOT / C["data"]["root"] / r["path"])
            m = cmap[r["image_id"]]
            regs = E20.regions(h, thr_px, im.size)
            for g in regs:
                g["point_cable_img"], g["point"] = g["point"], [int(v) for v in to_orig(*g["point"], m)]
                if g["obb"]:
                    g["obb_cable_img"], g["obb"] = g["obb"], [[round(float(v), 1) for v in to_orig(px, py, m)] for px, py in g["obb"]]
            drafts.append({"image_id": r["image_id"], "path": r["path"], "label": r["label"], "run": r["run"], "frame": r["frame"],
                           "flags": m["flags"], "score_knn": round(float(si), 5), "flag_knn": bool(si >= thr_img), "regions": regs})
        nc, text, t = C["naming"], " ".join(C["naming"]["prompt"].split()), time.time()
        for i, d in enumerate(drafts):                                   # S2: Qwen dat ten vung manh nhat (crop tren anh bo cap)
            if not d["regions"] or not d["regions"][0].get("obb_cable_img"):
                continue
            img = Image.open(ROOT / C["data"]["root"] / d["path"]).convert("RGB")
            g = dict(d["regions"][0], obb=d["regions"][0]["obb_cable_img"])
            bx = E21.crop_box(g, img.width, img.height, nc["crop_margin_frac"], nc["crop_min_px"])
            tmp = runs / "_crop.png"
            img.crop(tuple(int(v) for v in bx)).save(tmp)
            d["regions"][0]["qwen_name"] = vlm_run.ask(model, proc, tmp, text, C["generation"])["raw"].strip().strip(".").lower()[:60]
            if i % 50 == 0:
                print(f"  dat ten ({i + 1}/{len(drafts)}) {time.time() - t:.0f}s :: {d['regions'][0]['qwen_name']!r}", flush=True)
    finally:
        del model, proc
        vlm_run.release()
    if a.limit:
        print("thu kho xong:", json.dumps(drafts[0], ensure_ascii=False)[:500], flush=True)
        return
    from collections import Counter
    res["names_top"] = {lab: Counter(d["regions"][0].get("qwen_name") for d in drafts if d["label"] == lab and d["regions"]
                                     and d["regions"][0].get("qwen_name")).most_common(15) for lab in ("anomaly", "good")}
    res["regions_pixel_thr"] = round(thr_px, 5)
    res["images_with_region"] = {lab: sum(1 for d in drafts if d["label"] == lab and d["regions"]) for lab in ("anomaly", "good")}
    with (res_dir / "drafts_train_dev.jsonl").open("w", encoding="utf-8") as fh:
        for d in drafts:
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    (res_dir / "metrics_train_dev.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"xong [{a.variant}]: vung {res['images_with_region']} · ten {res['names_top']['anomaly'][:5]}", flush=True)
    np.savez_compressed(runs / "heat_train_dev.npz", **{d["image_id"]: h for d, h in zip(drafts, heat)})


if __name__ == "__main__":
    main()
