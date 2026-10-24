"""LVL-EXP-046 (FID-017 v1.7 §3.3, Andy #1562) — [GPU] ban do S4 / S5 cho 21 anh co box `vet` task 39 (thuoc 70 box).
  S4 PatchCore (chay bang .venv-ad): cung cau hinh EXP-031 / b1_patchcore_gpu.py, kho = B0 (526 anh), coreset 10 % giu chu
     tung phan tu; cham moi anh BO phan tu bo nho cua chinh anh do (tranh tu khop — 14 / 21 anh nam trong B0).
  S5 AnomalyCLIP (chay bang .venv-aclip): zero-shot nhu exp031/anomalyclip_run.py (khong kho).
  -> runs/LVL-EXP-046/maps_S4_t39.npz | maps_S5_t39.npz (luoi 23 x 42); cham bang `exp046.py t39_score`.
  python scripts/run_exp.py LVL-EXP-046 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/t39_maps_gpu.py s4
  python scripts/run_exp.py LVL-EXP-046 -- .venv-aclip/Scripts/python.exe experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/t39_maps_gpu.py s5"""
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
RUNS = ROOT / "runs" / "LVL-EXP-046"
E31_DIR = ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP"


def _e31():
    sys.path.insert(0, str(E31_DIR))
    sp = importlib.util.spec_from_file_location("exp031", E31_DIR / "exp031.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _ids():
    r = json.loads((RUNS / "b1_result.json").read_text(encoding="utf-8"))
    return sorted(i for i, v in r["boxes"].items() if v)


def s4():
    import torch
    from anomalib.models.components import KCenterGreedy
    from anomalib.models.image.patchcore.torch_model import PatchcoreModel
    e31 = _e31()
    ids = _ids()
    rows, cmap, bank_rows, _, _ = e31.load_sets()
    by = {x["image_id"]: x for x in rows}
    cfg = e31.C["branches"]["patchcore"]
    torch.manual_seed(e31.C["seed"])
    net = PatchcoreModel(layers=cfg["layers"], backbone=cfg["backbone"], pre_trained=True).cuda().eval()

    def emb(ims):
        x = e31.to_tensor(ims, cfg["input"], "bilinear").cuda()
        with torch.no_grad():
            ft = net.feature_extractor(x)
            ft = {k: net.feature_pooler(v) for k, v in ft.items()}
            return net.generate_embedding(ft)
    torch.cuda.reset_peak_memory_stats()
    t0, store, owner = time.time(), [], []
    for x in bank_rows:
        e = net.reshape_embedding(emb(e31.tiles_of(x, cmap[x["image_id"]])[0])).half().cpu()
        store.append(e)
        owner += [x["image_id"]] * len(e)
    E = torch.cat(store)
    del store
    kc = KCenterGreedy(embedding=E, sampling_ratio=cfg["coreset"])
    kc.model.fit(E)
    net.cpu()
    torch.cuda.empty_cache()
    feats = torch.cat([kc.model.transform(E[j:j + 100000].float()).half() for j in range(0, len(E), 100000)]).cuda()
    sq = feats.float().pow(2).sum(1)
    idx = torch.randint(high=len(E), size=(1,), device=feats.device).squeeze()
    sel, mind = [idx], None
    for _ in range(kc.coreset_size - 1):                                  # = b1_patchcore_gpu.py (greedy fp16)
        d = (sq - 2 * (feats @ feats[idx]).float() + sq[idx]).clamp_min_(0)
        mind = d if mind is None else torch.minimum(mind, d)
        idx = torch.argmax(mind)
        mind[idx] = 0.0
        sel.append(idx)
    sel = torch.stack(sel).cpu()
    del feats, kc, sq, mind
    torch.cuda.empty_cache()
    net.cuda()
    mem = E[sel].clone().cuda().float()
    mem_owner = np.asarray([owner[k] for k in sel.tolist()])
    n_all = len(E)
    del E
    mn = mem.pow(2).sum(1)
    t_bank = time.time() - t0
    maps, n_excl = [], {}
    for i in ids:
        ex = torch.from_numpy(mem_owner == i).cuda()
        n_excl[i] = int(ex.sum())
        ims, tiles, fr = e31.tiles_of(by[i], cmap[i])
        e = emb(ims)
        n, _, gh, gw = e.shape
        q = net.reshape_embedding(e).float()
        qn = q.pow(2).sum(1)
        sc = []
        for j in range(0, len(q), 512):
            dd = qn[j:j + 512, None] - 2 * (q[j:j + 512] @ mem.T) + mn[None]
            dd[:, ex] = float("inf")
            sc.append(dd.min(1).values.clamp_min_(0).sqrt())
        sc = torch.cat(sc)
        maps.append(e31.s0.pixel_to_grid(e31.s0.tiles_to_pixel_map(list(sc.reshape(n, gh, gw).cpu().numpy()), tiles, fr), e31.GRID))
    RUNS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(RUNS / "maps_S4_t39.npz", ids=np.array(ids), maps=np.stack(maps).astype(np.float32))
    info = {"src": "S4 PatchCore kho B0, bo bo nho cung anh", "n_bank_images": len(bank_rows), "n_bank_patches": n_all,
            "n_memory": int(len(mem)), "n_eval": len(ids), "memory_excluded_per_image": n_excl, "t_bank_s": round(t_bank, 1),
            "t_total_s": round(time.time() - t0, 1), "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)}
    (HERE / "results" / "t39_s4_gpu.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in info.items() if k != "memory_excluded_per_image"}), flush=True)


def s5():
    import hashlib

    import torch
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    REPO = ROOT / "models" / "anomalyclip"
    sys.path.insert(0, str(REPO))
    e31 = _e31()
    import AnomalyCLIP_lib
    from prompt_ensemble import AnomalyCLIP_PromptLearner
    from utils import get_transform
    ids = _ids()
    rows, cmap, _, _, _ = e31.load_sets()
    by = {x["image_id"]: x for x in rows}
    cfg = e31.C["branches"]["anomalyclip"]
    torch.manual_seed(111)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    params = {"Prompt_length": 12, "learnabel_text_embedding_depth": 9, "learnabel_text_embedding_length": 4}
    model, _ = AnomalyCLIP_lib.load("ViT-L/14@336px", device="cuda", design_details=params, download_root=str(ROOT / "models" / "clip"))
    model.eval()
    preprocess, _ = get_transform(argparse.Namespace(image_size=cfg["input"]))
    ck = REPO / cfg["checkpoint"]
    pl = AnomalyCLIP_PromptLearner(model.to("cpu"), params)
    pl.load_state_dict(torch.load(ck, map_location="cpu")["prompt_learner"])
    pl.to("cuda")
    model.to("cuda")
    model.visual.DAPM_replace(DPAM_layer=20)
    with torch.no_grad():
        prompts, tok, comp = pl(cls_id=None)
        tf = model.encode_text_learn(prompts, tok, comp).float()
        tf = torch.stack(torch.chunk(tf, dim=0, chunks=2), dim=1)
        tf = tf / tf.norm(dim=-1, keepdim=True)
    maps = []
    for i in ids:                                                         # = exp031/anomalyclip_run.py
        ims, tiles, fr = e31.tiles_of(by[i], cmap[i])
        x = torch.stack([preprocess(Image.fromarray(t)) for t in ims]).cuda()
        with torch.no_grad():
            _, patch = model.encode_image(x, [6, 12, 18, 24], DPAM_layer=20)
            am = []
            for p in patch:
                p = p / p.norm(dim=-1, keepdim=True)
                sim, _ = AnomalyCLIP_lib.compute_similarity(p, tf[0])
                sm = AnomalyCLIP_lib.get_similarity_map(sim[:, 1:, :], cfg["input"])
                am.append((sm[..., 1] + 1 - sm[..., 0]) / 2.0)
            am = torch.stack(am).sum(0).cpu().numpy()
        tm = [gaussian_filter(m, sigma=4) for m in am]
        maps.append(e31.s0.pixel_to_grid(e31.s0.tiles_to_pixel_map(tm, tiles, fr), e31.GRID))
    RUNS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(RUNS / "maps_S5_t39.npz", ids=np.array(ids), maps=np.stack(maps).astype(np.float32))
    info = {"src": "S5 AnomalyCLIP zero-shot (nhu EXP-031)", "checkpoint": cfg["checkpoint"],
            "checkpoint_sha256": hashlib.sha256(ck.read_bytes()).hexdigest(), "n_eval": len(ids),
            "t_total_s": round(time.time() - t0, 1), "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)}
    # kiem tai lap: anh co trong ban do EXP-031 phai trung
    z = np.load(ROOT / "runs/LVL-EXP-031/maps_anomalyclip.npz", allow_pickle=True)
    old = dict(zip(list(z["ids"]), z["maps"]))
    both = [k for k, i in enumerate(ids) if i in old]
    if both:
        info["reproduce_vs_exp031"] = {"n": len(both), "max_abs": float(max(np.abs(maps[k] - old[ids[k]]).max() for k in both))}
    (HERE / "results" / "t39_s5_gpu.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    {"s4": s4, "s5": s5}[sys.argv[1]]()
