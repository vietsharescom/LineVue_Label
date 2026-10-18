"""LVL-EXP-031 — FID-013 v0.7 vong 1: detector-only tren o cap LineVue (train_dev), so moc Qwen-kNN (EXP-030 A).
Nhanh: dinov2_tile (E1-B) · dinov2_full (phu, ngoai FID) · patchcore (E1-C1, chay bang .venv-ad) · anomalyclip (E1-ZS1).
  python scripts/run_exp.py LVL-EXP-031 -- python experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/exp031.py --branch dinov2_tile
  .venv-ad/Scripts/python.exe .../exp031.py --branch patchcore
  python .../exp031.py --part metrics            (CPU — doc runs/LVL-EXP-031/maps_*.npz)
  --limit N: thu kho (it anh, ghi vao runs/LVL-EXP-031/dry/, khong ghi results)
@req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import csv
import hashlib
import json
import os
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import stage0 as s0  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-031"
CABLE = ROOT / C["data"]["cable_root"]
B030 = ROOT / C["baseline"]["exp030_dir"]
HF_CACHE = ROOT / "models" / "hf"
GRID = tuple(C["grid"])
MEM_PT = RUNS / "patchcore_memory.pt"                          # main() doi sang runs/.../dry/ khi --limit
MEAN, STD = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- du lieu (giong EXP-030, kiem sha256)
def load_sets():
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    b = C["baseline"]
    held = (B030 / b["heldout"]).read_text(encoding="utf-8").split()
    got = hashlib.sha256("\n".join(held).encode()).hexdigest()
    if got != b["heldout_sha256_list"]:
        raise SystemExit(f"DUNG: sha256 danh sach 58 good de rieng lech ({got})")
    if sha256(B030 / b["drafts"]) != b["drafts_sha256"]:
        raise SystemExit("DUNG: sha256 drafts_A_train_dev.jsonl (moc Qwen-kNN) lech")
    ok = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"] and not cmap[r["image_id"]]["flags"]   # noqa: E731
    good = [r for r in rows if r["role"] == C["data"]["fit_role"] and r["label"] == "good" and ok(r)]
    hs = set(held)
    bank = [r for r in good if r["image_id"] not in hs]
    held_rows = [r for r in good if r["image_id"] in hs]
    dev = [r for r in rows if r["role"] == C["data"]["eval_role"] and r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]]
    n = (len(bank), len(held_rows), len(dev))
    if n != (b["n_bank_images"], b["n_heldout"], b["n_dev"]):
        raise SystemExit(f"DUNG: so anh bo nho / de rieng / dev = {n} khac EXP-030")
    return rows, cmap, bank, held_rows, dev


def png(r):
    return str(Path(r["path"]).with_suffix(".png"))


def load_img(r):
    from PIL import Image
    return np.asarray(Image.open(CABLE / "bgfill" / png(r)).convert("RGB"))


def load_mask(r):
    from PIL import Image
    return np.asarray(Image.open(CABLE / "mask" / png(r))) > 0


def tiles_of(r, cm):
    """-> (anh o [s, s, 3] list, tiles, Frame dai)."""
    strip, fr = s0.cable_strip(load_img(r), json.loads(cm["crop_xyxy"]), cm["rot90"] == "True")
    h, w = strip.shape[:2]
    tiles = s0.tile_boxes(w, h, min(w, h), C["tiles"]["overlap"])
    ims = [strip[int(ty):int(ty) + int(s), int(tx):int(tx) + int(s)] for tx, ty, s, _ in tiles]
    return ims, tiles, fr


def to_tensor(ims, size, interp="bicubic"):
    import torch
    from PIL import Image
    m = {"bicubic": Image.BICUBIC, "bilinear": Image.BILINEAR}[interp]
    sz = size if isinstance(size, (tuple, list)) else (size, size)
    a = np.stack([np.asarray(Image.fromarray(i).resize(tuple(sz), m), np.float32) / 255.0 for i in ims])
    a = (a - MEAN) / STD
    return torch.from_numpy(a.transpose(0, 3, 1, 2).copy())


# ----------------------------------------------------------------------------- nhanh
class Dinov2:
    def __init__(self, cfg):
        import torch
        from transformers import AutoModel
        self.cfg = cfg
        self.m = AutoModel.from_pretrained(cfg["model"], cache_dir=str(HF_CACHE), dtype=torch.float16).cuda().eval()

    def feats(self, ims, size):
        import torch
        x = to_tensor(ims, size, self.cfg["interp"]).cuda().half()
        with torch.inference_mode():
            o = self.m(pixel_values=x).last_hidden_state[:, 1:]
        gw, gh = (size[0] // 14, size[1] // 14) if isinstance(size, (tuple, list)) else (size // 14, size // 14)
        f = torch.nn.functional.normalize(o.float(), dim=-1).half()
        return f.reshape(len(ims), gh, gw, -1)

    def info(self):
        from huggingface_hub import snapshot_download
        snap = Path(snapshot_download(self.cfg["model"], cache_dir=str(HF_CACHE), local_files_only=True))
        w = sorted(snap.glob("*.safetensors")) or sorted(snap.glob("*.bin"))
        return {"model": self.cfg["model"], "revision": snap.name, "weights": w[0].name if w else None,
                "weights_sha256": sha256(w[0]) if w else None}


def knn_map(bank, f, chunk):
    q = f.reshape(-1, f.shape[-1])
    best = []
    for j in range(0, len(q), chunk):
        best.append((q[j:j + chunk] @ bank.T).max(1).values)
    import torch
    return (1 - torch.cat(best).float()).cpu().numpy().reshape(f.shape[:2])


def run_dinov2(name, bank_rows, eval_rows, cmap, rng):
    import torch
    cfg = C["branches"][name]
    net, full = Dinov2(cfg), name == "dinov2_full"
    size = tuple(cfg["input_wh"]) if full else cfg["input"]
    t0, parts = time.time(), []
    for i, r in enumerate(bank_rows):
        ims = [load_img(r)] if full else tiles_of(r, cmap[r["image_id"]])[0]
        f = net.feats(ims, size).reshape(-1, net.m.config.hidden_size)
        k = max(1, int(round(len(f) * C["knn"]["bank_frac"])))
        parts.append(f[torch.from_numpy(rng.choice(len(f), k, replace=False)).cuda()])
        if i % 100 == 0:
            print(f"  [{name}] bo nho {i}/{len(bank_rows)} · {time.time() - t0:.0f}s", flush=True)
    bank = torch.cat(parts)
    t_bank = time.time() - t0
    maps = []
    for i, r in enumerate(eval_rows):
        if full:
            img = load_img(r)
            m = knn_map(bank, net.feats([img], size)[0], C["knn"]["chunk"])
            import cv2
            pm = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
        else:
            ims, tiles, fr = tiles_of(r, cmap[r["image_id"]])
            f = net.feats(ims, size)
            pm = s0.tiles_to_pixel_map([knn_map(bank, x, C["knn"]["chunk"]) for x in f], tiles, fr)
        maps.append(s0.pixel_to_grid(pm, GRID))
        if i % 100 == 0:
            print(f"  [{name}] cham {i}/{len(eval_rows)} · {time.time() - t0:.0f}s", flush=True)
    return maps, {"n_bank_patches": int(len(bank)), "t_bank_s": t_bank, "t_total_s": time.time() - t0, **net.info()}


def run_patchcore(bank_rows, eval_rows, cmap, seed):
    import torch
    from anomalib.models.components import KCenterGreedy
    from anomalib.models.image.patchcore.torch_model import PatchcoreModel
    cfg = C["branches"]["patchcore"]
    torch.manual_seed(seed)
    net = PatchcoreModel(layers=cfg["layers"], backbone=cfg["backbone"], pre_trained=True).cuda().eval()

    def emb(ims):
        x = to_tensor(ims, cfg["input"], "bilinear").cuda()               # anomalib: Resize(256, antialias) bilinear + ImageNet
        with torch.no_grad():
            ft = net.feature_extractor(x)
            ft = {k: net.feature_pooler(v) for k, v in ft.items()}
            e = net.generate_embedding(ft)                                 # [n, 1536, 32, 32]
        return e
    t0, store = time.time(), []
    if MEM_PT.exists():                                                     # bo nho coreset da dung (CA-024: khong dung lai 30 phut)
        ck = torch.load(MEM_PT)
        print(f"  [patchcore] dung lai bo nho {MEM_PT.name}: {ck['n_coreset']} / {ck['n_all']} patch", flush=True)
        return _score_patchcore(net, emb, ck['memory'], ck['n_all'], ck['proj_dims'], eval_rows, cmap, t0, cfg)
    for i, r in enumerate(bank_rows):
        e = emb(tiles_of(r, cmap[r["image_id"]])[0])
        store.append(net.reshape_embedding(e).half().cpu())
        if i % 100 == 0:
            print(f"  [patchcore] bo nho {i}/{len(bank_rows)} · {time.time() - t0:.0f}s", flush=True)
    E = torch.cat(store); del store
    print(f"  [patchcore] {len(E)} patch x {E.shape[1]} — coreset {cfg['coreset']}", flush=True)
    kc = KCenterGreedy(embedding=E, sampling_ratio=cfg["coreset"])        # anomalib: SparseRandomProjection(eps 0.9)
    kc.model.fit(E)                                                         # fit chi dung shape (JL theo n mau) + device (CPU)
    net.cpu()                                                               # giai phong GPU cho vong greedy (CA-024: tran VRAM -> cham)
    torch.cuda.empty_cache()
    feats = torch.cat([kc.model.transform(E[j:j + 100000].float()).half() for j in range(0, len(E), 100000)]).cuda()   # chieu tren CPU
    print(f"  [patchcore] chieu {feats.shape[1]} chieu · coreset {kc.coreset_size}", flush=True)
    # = KCenterGreedy.select_coreset_idxs (min khoang cach toi tam, chon diem xa nhat, dat 0) — khac: ||f - c||^2 = ||f||^2 - 2 f.c + ||c||^2
    # (nhan ma tran-vector, khong tao tensor tam N x D: ban dau tran VRAM 6 GB -> 0,43 s / vong, #770)
    sq = feats.float().pow(2).sum(1)
    print(f"  [patchcore] VRAM truoc greedy {torch.cuda.memory_allocated() / 2**20:.0f} MB (reserved {torch.cuda.memory_reserved() / 2**20:.0f})", flush=True)
    mind, tg = None, time.time()
    idx = torch.randint(high=len(E), size=(1,), device=feats.device).squeeze()
    sel = [idx]
    for k in range(kc.coreset_size - 1):
        d = (sq - 2 * (feats @ feats[idx]).float() + sq[idx]).clamp_min_(0)
        mind = d if mind is None else torch.minimum(mind, d)
        idx = torch.argmax(mind)
        mind[idx] = 0.0
        sel.append(idx)
        if k in (100, 1000) or k % 20000 == 0:
            torch.cuda.synchronize()
            print(f"  [patchcore] coreset {k}/{kc.coreset_size} · {time.time() - t0:.0f}s · {(time.time() - tg) / max(1, k) * 1000:.1f} ms / vong", flush=True)
    n_all, proj_dims = len(E), int(feats.shape[1])
    del feats, kc, sq, mind
    torch.cuda.empty_cache()
    net.cuda()
    mem = E[torch.stack(sel).cpu()].clone()
    del E
    torch.save({"memory": mem, "n_all": n_all, "proj_dims": proj_dims, "n_coreset": len(sel)}, MEM_PT)
    return _score_patchcore(net, emb, mem, n_all, proj_dims, eval_rows, cmap, t0, cfg)


def _score_patchcore(net, emb, mem, n_all, proj_dims, eval_rows, cmap, t0, cfg):
    import torch
    torch.cuda.empty_cache()
    mem = mem.cuda().float()
    mn = mem.pow(2).sum(1)
    t_bank = time.time() - t0
    maps = []
    for i, r in enumerate(eval_rows):
        ims, tiles, fr = tiles_of(r, cmap[r["image_id"]])
        e = emb(ims)
        n, d, gh, gw = e.shape
        q = net.reshape_embedding(e).float()
        # khoang cach L2 toi phan tu bo nho gan nhat: ||q||^2 - 2 q.m + ||m||^2 theo khuc 512 (cdist fp32 tran VRAM — CA-024)
        sc = torch.cat([(qn[j:j + 512, None] - 2 * (q[j:j + 512] @ mem.T) + mn[None]).min(1).values.clamp_min_(0).sqrt()
                        for qn in [q.pow(2).sum(1)] for j in range(0, len(q), 512)])
        tm = sc.reshape(n, gh, gw).cpu().numpy()
        maps.append(s0.pixel_to_grid(s0.tiles_to_pixel_map(list(tm), tiles, fr), GRID))
        if i == 10 or i % 100 == 0:
            print(f"  [patchcore] cham {i}/{len(eval_rows)} · {time.time() - t0:.0f}s", flush=True)
    import anomalib
    import timm
    return maps, {"n_bank_patches": n_all, "n_coreset": int(len(mem)), "proj_dims": proj_dims,
                  "t_bank_s": t_bank, "t_total_s": time.time() - t0, "anomalib": anomalib.__version__, "timm": timm.__version__,
                  "backbone": cfg["backbone"]}


# ----------------------------------------------------------------------------- chi so
def metrics(dev, held_rows, rows, branches, dry=False):
    from lvl.stage0 import auroc_within_runs
    base = {d["image_id"]: d for d in map(json.loads, (B030 / C["baseline"]["drafts"]).read_text(encoding="utf-8").splitlines())}
    y = [r["label"] == "anomaly" for r in dev]
    runs, groups = [r["run"] for r in dev], [r["physical_unit_id"] for r in dev]
    sA = [base[r["image_id"]]["image_score_A"] for r in dev]
    out = {"exp": "LVL-EXP-031", "n_dev": len(dev), "n_held": len(held_rows), "grid": GRID, "baseline_qwen_knn": {}, "branches": {}}
    wa = auroc_within_runs(y, sA, runs, groups, n=C["bootstrap"]["n"], seed=C["bootstrap"]["seed"])
    out["baseline_qwen_knn"] = {"auroc_within": wa["auroc_within"], "ci95": wa["ci95"], "n_runs_both": wa["n_runs_both"],
                                "macro": macro(wa["per_run"]), "per_run": wa["per_run"]}
    src = RUNS / ("dry" if dry else "")
    RES.mkdir(exist_ok=True)
    for b in branches:
        p = src / f"maps_{b}.npz"
        if not p.exists():
            out["branches"][b] = {"status": "khong co ban do (chua chay / loi)"}
            continue
        z = np.load(p, allow_pickle=False)
        ids = list(z["ids"])
        mp = {i: m for i, m in zip(ids, z["maps"])}
        if any(r["image_id"] not in mp for r in dev + held_rows):
            out["branches"][b] = {"status": "thieu anh trong ban do"}
            continue
        ct = {r["image_id"]: s0.mask_on_grid(load_mask(r), GRID) for r in dev + held_rows}
        ss, st = zip(*[s0.image_score(mp[r["image_id"]], ct[r["image_id"]], C["score"]["frac"], C["score"]["min_k"]) for r in dev])
        w = auroc_within_runs(y, list(ss), runs, groups, s2=sA, n=C["bootstrap"]["n"], seed=C["bootstrap"]["seed"])
        rg = C["regions"]
        thr = s0.region_threshold([(mp[r["image_id"]], ct[r["image_id"]]) for r in held_rows], rg["q"], rg["sigma_tokens"])
        recs = []
        for r, sc_, stt in zip(dev, ss, st):
            f = s0.Frame((r["width"], r["height"]))
            regs = s0.regions(mp[r["image_id"]], ct[r["image_id"]], thr, f, rg["sigma_tokens"], rg["top_k"], rg["min_tokens"]) if stt == "scored" else []
            recs.append({"image_id": r["image_id"], "label": r["label"], "run": r["run"], "group": r["physical_unit_id"], "status": stt,
                         "image_score": sc_, "image_score_qwen_A": base[r["image_id"]]["image_score_A"], "n_regions": len(regs), "regions": regs})
        res = json.loads((src / f"resources_{b}.json").read_text(encoding="utf-8")) if (src / f"resources_{b}.json").exists() else {}
        out["branches"][b] = {
            "auroc_within": w["auroc_within"], "ci95": w["ci95"], "n_runs_both": w["n_runs_both"], "macro": macro(w["per_run"]),
            "delta_vs_qwen_knn": w["delta"], "delta_ci95": w["delta_ci95"], "per_run": w["per_run"],
            "auroc_pooled": s0.auroc(y, list(ss)), "spearman_vs_qwen_knn": s0.spearman(list(ss), sA),
            "status": {k: list(st).count(k) for k in s0.STATUS}, "region_threshold": thr, "fp_good": s0.fp_good(recs),
            "maps_sha256": sha256(p), "resources": res}
        if not dry:
            with (RES / f"drafts_{b}_train_dev.jsonl").open("w", encoding="utf-8") as fh:
                for d in recs:
                    fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    return out


def macro(per_run):
    v = [x for x in per_run.values() if x != "undefined"]
    return float(np.mean(v)) if v else None


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", choices=list(C["branches"]))
    ap.add_argument("--part", choices=["maps", "metrics"], default="maps")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    rows, cmap, bank, held_rows, dev = load_sets()
    out_dir = RUNS / "dry" if a.limit else RUNS
    if a.limit:
        bank = bank[:a.limit]
        held_rows = held_rows[:max(2, a.limit // 2)]
        dev = [r for r in dev if r["label"] == "anomaly"][:a.limit // 2] + [r for r in dev if r["label"] == "good"][:a.limit - a.limit // 2]
    if a.part == "metrics":
        res = metrics(dev, held_rows, rows, list(C["branches"]), dry=bool(a.limit))
        if a.limit:
            print(json.dumps({b: v.get("auroc_within", v.get("status")) for b, v in res["branches"].items()}, default=float), flush=True)
            return
        RES.mkdir(exist_ok=True)
        (RES / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
        print("xong metrics:", json.dumps({b: (round(v["auroc_within"], 3) if v.get("auroc_within") is not None else v.get("status"))
                                           for b, v in res["branches"].items()}), flush=True)
        return
    import torch
    out_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("HF_HUB_CACHE", str(HF_CACHE))
    torch.cuda.reset_peak_memory_stats()
    ev = held_rows + dev
    print(f"[{a.branch}] bo nho {len(bank)} · de rieng {len(held_rows)} · dev {len(dev)}", flush=True)
    rng = np.random.default_rng(C["seed"])
    global MEM_PT
    MEM_PT = out_dir / "patchcore_memory.pt"
    if a.branch.startswith("dinov2"):
        maps, info = run_dinov2(a.branch, bank, ev, cmap, rng)
    elif a.branch == "patchcore":
        maps, info = run_patchcore(bank, ev, cmap, C["seed"])
    else:
        raise SystemExit("anomalyclip: chay bang anomalyclip_run.py (moi truong / repo rieng)")
    info.update({"branch": a.branch, "vram_peak_mb": torch.cuda.max_memory_allocated() / 2**20, "torch": torch.__version__,
                 "n_eval": len(ev), "seed": C["seed"], "s_per_eval_image": info["t_total_s"] / max(1, len(ev))})
    np.savez_compressed(out_dir / f"maps_{a.branch}.npz", ids=np.array([r["image_id"] for r in ev]), maps=np.stack(maps).astype(np.float32))
    (out_dir / f"resources_{a.branch}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"xong [{a.branch}] {len(maps)} ban do · VRAM dinh {info['vram_peak_mb']:.0f} MB · {info['t_total_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
