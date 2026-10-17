"""LVL-EXP-024 — Phuong an B tren bo cap: (1) LAM SACH BO NHO anh tot — bo r % o "hiem" (khoang cach toi o giong nhat cua
CAC ANH TOT KHAC lon nhat; kieu SoftPatch) voi r = 0 / 2 / 5 / 10; (2) GOM VUNG — lam muot heatmap (sigma 1 o), bo o sat vien mask,
vung = thanh phan lien thong tren nguong, point = dinh vung da lam muot, OBB = geometry.mask_obb.
  python scripts/run_exp.py LVL-EXP-024 -- python experiments/LVL-EXP-024_20261017_LAM_SACH_BO_NHO_GOM_VUNG/exp024.py --variant bgfill
  --variant bgfill|crop · --limit N
Dung lai exp021.qwen_features, exp020.evaluate / image_score. Khong goi lai Qwen dat ten (EXP-021 / 022 / 023: 'normal' 100 %).
@req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import geometry, vlm_run  # noqa: E402

E21_DIR = ROOT / "experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB"
C = yaml.safe_load((E21_DIR / "config.yaml").read_text(encoding="utf-8"))
CFG24 = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
CABLE = ROOT / "data/clean/LineVue_v1_cable"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E21 = _load("exp021", E21_DIR / "exp021.py")
E20 = E21.E20
E20.C = E21.C = C


def rare_scores(bank, owner, chunk=1024):
    """Moi o bo nho: 1 - cos toi o giong nhat thuoc ANH TOT KHAC (bo o cung anh)."""
    import torch
    B = torch.from_numpy(bank).cuda()
    own = torch.from_numpy(owner).cuda()
    out = np.zeros(len(bank), np.float32)
    for j in range(0, len(bank), chunk):
        s = B[j:j + chunk] @ B.T
        s[own[j:j + chunk, None] == own[None, :]] = -2
        out[j:j + chunk] = (1 - s.max(1).values.float()).cpu().numpy()
    del B, own
    torch.cuda.empty_cache()
    return out


def regions_smooth(h, mask_cells, thr, img_wh, sigma_cells, top_k):
    """Gom vung: lam muot heatmap, bo o ngoai / sat vien mask, vung lien thong > nguong -> point + OBB (toa do anh bo cap)."""
    import cv2
    from scipy.ndimage import gaussian_filter
    hs = gaussian_filter(h.astype(np.float32), sigma_cells)
    inner = cv2.erode(mask_cells.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0     # bo o sat vien mask (nhieu vien EXP-023)
    hs = np.where(inner, hs, 0)
    n, lab = cv2.connectedComponents((hs > thr).astype(np.uint8), 8)
    W, H = img_wh
    gh, gw = h.shape
    out = []
    for k in range(1, n):
        cells = lab == k
        yy, xx = np.unravel_index(np.argmax(np.where(cells, hs, -1)), hs.shape)
        big = cv2.resize(cells.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
        o = geometry.mask_obb(big)
        out.append({"point": [int((xx + 0.5) * W / gw), int((yy + 0.5) * H / gh)], "score_sum": round(float(hs[cells].sum()), 4),
                    "score_peak": round(float(hs[yy, xx]), 4), "n_cells": int(cells.sum()),
                    "obb": None if o is None else [[round(float(a), 1), round(float(b), 1)] for a, b in o["points"]]})
    return sorted(out, key=lambda g: -g["score_sum"])[:top_k]


def main(argv=None):
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["bgfill", "crop"], required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    res_dir, runs = HERE / "results" / a.variant, ROOT / "runs/LVL-EXP-024" / a.variant
    res_dir.mkdir(parents=True, exist_ok=True); runs.mkdir(parents=True, exist_ok=True)
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    ok = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"] and not cmap[r["image_id"]]["flags"]   # noqa: E731
    png = lambda r: dict(r, path=str(Path(r["path"]).with_suffix(".png")))                                              # noqa: E731
    good = [png(r) for r in rows if r["role"] == "train_fit" and r["label"] == "good" and ok(r)]
    dev = [png(r) for r in rows if r["role"] == "train_dev" and r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]]
    if a.limit:
        good, dev = good[: a.limit], dev[: a.limit]
    C["data"]["root"] = str((CABLE / a.variant).relative_to(ROOT))
    print(f"[{a.variant}] bo nho tu {len(good)} anh tot · cham {len(dev)} anh", flush=True)
    model, proc, _ = vlm_run.load(C, "qwen3vl_2b")
    try:
        Fg, _ = E21.qwen_features(model, proc, good, "good", a.limit, sample_frac=C["knn"]["bank_frac"], seed=C["seed"])
        Fd, _ = E21.qwen_features(model, proc, dev, "dev", a.limit)
    finally:
        del model, proc
        vlm_run.release()
    owner = np.concatenate([np.full(len(f), i, np.int32) for i, f in enumerate(Fg)])
    bank = np.concatenate(Fg)
    del Fg
    rs = rare_scores(bank, owner)
    print(f"bo nho {len(bank)} o · do hiem: trung vi {np.median(rs):.3f} p95 {np.percentile(rs, 95):.3f} max {rs.max():.3f}", flush=True)
    res = {"exp": "LVL-EXP-024", "variant": a.variant, "bank_patches": int(len(bank)), "bank_images": len(good),
           "rarity": {"median": round(float(np.median(rs)), 4), "p95": round(float(np.percentile(rs, 95)), 4)}, "by_removal": {}}
    heats = {}
    for r_pct in CFG24["removal_pct"]:
        keep = rs <= np.percentile(rs, 100 - r_pct) if r_pct else np.ones(len(rs), bool)
        heat = E21.knn(bank[keep], Fd)
        s = np.array([E20.image_score(h.reshape(1, -1))[0] for h in heat])
        heats[r_pct] = (heat, s)
        if not a.limit:
            res["by_removal"][str(r_pct)] = {"bank_kept": int(keep.sum()), **E20.evaluate(f"{a.variant}_r{r_pct}", dev, s)}
    if a.limit:
        print("thu kho xong", flush=True)
        return
    # gom vung tren ban r tot nhat (chon tren train_dev — ghi ro)
    best = max(CFG24["removal_pct"], key=lambda r: res["by_removal"][str(r)]["auroc"])
    res["best_removal_pct_on_train_dev"] = best
    heat, s = heats[best]
    from scipy.ndimage import gaussian_filter
    rg = CFG24["regions"]
    goodcells = np.concatenate([gaussian_filter(h.astype(np.float32), rg["sigma_cells"]).ravel() for h, r in zip(heat, dev) if r["label"] == "good"])
    thr = float(np.percentile(goodcells, rg["thr_pct_good_cells"]))
    drafts = []
    for r, h, si in zip(dev, heat, s):
        im = Image.open(ROOT / C["data"]["root"] / r["path"])
        m = np.asarray(Image.open(CABLE / "mask" / r["path"])) > 0
        if a.variant == "crop":
            mm = cmap[r["image_id"]]
            x1, y1, x2, y2 = json.loads(mm["crop_xyxy"])
            m = m[y1:y2, x1:x2]
            if mm["rot90"] == "True":
                m = np.rot90(m, k=1)
        gh, gw = h.shape
        mc = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((gw, gh), Image.BOX)) / 255.0 >= 0.5
        drafts.append({"image_id": r["image_id"], "path": r["path"], "label": r["label"], "run": r["run"], "frame": r["frame"],
                       "score_knn": round(float(si), 5), "regions": regions_smooth(h, mc, thr, im.size, rg["sigma_cells"], rg["top_k"])})
    res["regions_thr"] = round(thr, 5)
    res["images_with_region"] = {lab: sum(1 for d in drafts if d["label"] == lab and d["regions"]) for lab in ("anomaly", "good")}
    with (res_dir / "drafts_train_dev.jsonl").open("w", encoding="utf-8") as fh:
        for d in drafts:
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    (res_dir / "metrics_train_dev.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    np.savez_compressed(runs / f"heat_r{best}.npz", **{d["image_id"]: h for d, h in zip(drafts, heat)})
    print("xong:", {k: v["auroc"] for k, v in res["by_removal"].items()}, "· chon r", best, "· vung", res["images_with_region"], flush=True)


if __name__ == "__main__":
    main()
