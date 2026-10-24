"""LVL-EXP-046 T10 (FID-017 §3.3, Andy #1529) — [GPU, chay bang .venv-ad] S4 PatchCore: ban do PIXEL (1/4 khung, 270 x 480,
nan = khong phu) cho anh trong runs/LVL-EXP-046/t10_ids.json, dung lai bo nho coreset EXP-031 (patchcore_memory.pt) —
cung cau hinh EXP-031 (wide_resnet50_2 layer2 + layer3, o cap 256, pooler 3 x 3), chi KHONG gop ve luoi 23 x 42.
  python scripts/run_exp.py LVL-EXP-046 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/t10_patchcore_gpu.py"""
import importlib.util
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNS = ROOT / "runs" / "LVL-EXP-046"
OUT = RUNS / "pix_patchcore.npz"
SCALE = 4                                       # 1920 x 1080 -> 480 x 270


def main():
    import cv2
    import torch
    sp = importlib.util.spec_from_file_location(
        "exp031", ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/exp031.py")
    e31 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(e31)
    from anomalib.models.image.patchcore.torch_model import PatchcoreModel
    ids = json.loads((RUNS / "t10_ids.json").read_text(encoding="utf-8"))["ids"]
    rows, cmap, _, _, _ = e31.load_sets()
    by = {r["image_id"]: r for r in rows}
    cfg = e31.C["branches"]["patchcore"]
    torch.manual_seed(e31.C["seed"])
    net = PatchcoreModel(layers=cfg["layers"], backbone=cfg["backbone"], pre_trained=True).cuda().eval()
    ck = torch.load(e31.RUNS / "patchcore_memory.pt")
    mem = ck["memory"].cuda().float()
    mn = mem.pow(2).sum(1)
    torch.cuda.reset_peak_memory_stats()
    t0, maps, done = time.time(), [], []
    for k, i in enumerate(ids):
        r = by[i]
        ims, tiles, fr = e31.tiles_of(r, cmap[i])
        x = e31.to_tensor(ims, cfg["input"], "bilinear").cuda()
        with torch.no_grad():
            ft = net.feature_extractor(x)
            ft = {a: net.feature_pooler(b) for a, b in ft.items()}
            e = net.generate_embedding(ft)
        n, d, gh, gw = e.shape
        q = net.reshape_embedding(e).float()
        sc = torch.cat([(qn[j:j + 512, None] - 2 * (q[j:j + 512] @ mem.T) + mn[None]).min(1).values.clamp_min_(0).sqrt()
                        for qn in [q.pow(2).sum(1)] for j in range(0, len(q), 512)])
        pm = e31.s0.tiles_to_pixel_map(list(sc.reshape(n, gh, gw).cpu().numpy()), tiles, fr)
        cov = np.isfinite(pm).astype(np.float32)
        wh = (1920 // SCALE, 1080 // SCALE)              # co dinh 480 x 270 (mot so anh khong 1920 x 1080; t10_score phong ve co goc)
        v = cv2.resize(np.nan_to_num(pm, nan=0.0), wh, interpolation=cv2.INTER_AREA)
        c = cv2.resize(cov, wh, interpolation=cv2.INTER_AREA)
        maps.append(np.where(c > 0.5, v / np.maximum(c, 1e-9), np.nan).astype(np.float16))
        done.append(i)
        if k % 25 == 0:
            print(f"  [t10 patchcore] {k}/{len(ids)} · {time.time() - t0:.0f}s", flush=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, ids=np.array(done), maps=np.stack(maps))
    info = {"n": len(done), "t_total_s": round(time.time() - t0, 1), "s_per_image": round((time.time() - t0) / len(done), 3),
            "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1), "n_coreset": ck["n_coreset"],
            "scale": SCALE, "shape": list(maps[0].shape)}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "t10_patchcore_gpu.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
