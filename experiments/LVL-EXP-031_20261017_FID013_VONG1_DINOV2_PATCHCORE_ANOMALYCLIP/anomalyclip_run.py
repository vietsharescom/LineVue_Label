"""LVL-EXP-031 nhanh E1-ZS1 AnomalyCLIP (zero-shot detector tren ROI cap LineVue) — chay bang .venv-aclip.
Repo `models/anomalyclip` (zqhang/AnomalyCLIP, MIT); CLIP ViT-L/14@336px tai vao `models/clip`.
Suy luan nhu test_one_example.py cua repo: features 6 12 18 24, anh 518, DPAM 20, sigma 4; KHONG dung anh LineVue de xay detector.
  .venv-aclip/Scripts/python.exe experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/anomalyclip_run.py [--limit N]
@req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT / "models" / "anomalyclip"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import exp031 as E  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    import torch
    import AnomalyCLIP_lib
    from PIL import Image
    from prompt_ensemble import AnomalyCLIP_PromptLearner
    from scipy.ndimage import gaussian_filter
    from utils import get_transform
    cfg = E.C["branches"]["anomalyclip"]
    rows, cmap, bank, held_rows, dev = E.load_sets()                 # bo nho KHONG dung (zero-shot) — chi kiem sha256 / tap
    if a.limit:
        held_rows = held_rows[:max(2, a.limit // 2)]
        dev = [r for r in dev if r["label"] == "anomaly"][:a.limit // 2] + [r for r in dev if r["label"] == "good"][:a.limit - a.limit // 2]
    out_dir = E.RUNS / "dry" if a.limit else E.RUNS
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(111)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    params = {"Prompt_length": 12, "learnabel_text_embedding_depth": 9, "learnabel_text_embedding_length": 4}
    model, _ = AnomalyCLIP_lib.load("ViT-L/14@336px", device="cuda", design_details=params, download_root=str(ROOT / "models" / "clip"))
    model.eval()
    args = argparse.Namespace(image_size=cfg["input"])
    preprocess, _ = get_transform(args)
    ck = REPO / cfg["checkpoint"]
    pl = AnomalyCLIP_PromptLearner(model.to("cpu"), params)
    pl.load_state_dict(torch.load(ck, map_location="cpu")["prompt_learner"])
    pl.to("cuda"); model.to("cuda")
    model.visual.DAPM_replace(DPAM_layer=20)
    with torch.no_grad():
        prompts, tok, comp = pl(cls_id=None)
        tf = model.encode_text_learn(prompts, tok, comp).float()
        tf = torch.stack(torch.chunk(tf, dim=0, chunks=2), dim=1)
        tf = tf / tf.norm(dim=-1, keepdim=True)
    feats_list = [6, 12, 18, 24]
    ev = held_rows + dev
    maps = []
    for i, r in enumerate(ev):
        ims, tiles, fr = E.tiles_of(r, cmap[r["image_id"]])
        x = torch.stack([preprocess(Image.fromarray(t)) for t in ims]).cuda()
        with torch.no_grad():
            _, patch = model.encode_image(x, feats_list, DPAM_layer=20)
            am = []
            for p in patch:
                p = p / p.norm(dim=-1, keepdim=True)
                sim, _ = AnomalyCLIP_lib.compute_similarity(p, tf[0])
                sm = AnomalyCLIP_lib.get_similarity_map(sim[:, 1:, :], cfg["input"])
                am.append((sm[..., 1] + 1 - sm[..., 0]) / 2.0)
            am = torch.stack(am).sum(0).cpu().numpy()
        tm = [gaussian_filter(m, sigma=4) for m in am]
        maps.append(E.s0.pixel_to_grid(E.s0.tiles_to_pixel_map(tm, tiles, fr), E.GRID))
        if i % 50 == 0:
            print(f"  [anomalyclip] cham {i}/{len(ev)} · {time.time() - t0:.0f}s", flush=True)
    clip_pt = ROOT / "models" / "clip" / "ViT-L-14-336px.pt"
    info = {"branch": "anomalyclip", "repo_commit": (REPO / ".git").exists() and __import__("subprocess").run(
                ["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "checkpoint": cfg["checkpoint"], "checkpoint_sha256": hashlib.sha256(ck.read_bytes()).hexdigest(),
            "clip_weights": clip_pt.name, "clip_sha256": hashlib.sha256(clip_pt.read_bytes()).hexdigest() if clip_pt.exists() else None,
            "features_list": feats_list, "image_size": cfg["input"], "dpam_layer": 20, "sigma": 4,
            "vram_peak_mb": torch.cuda.max_memory_allocated() / 2**20, "torch": torch.__version__, "n_eval": len(ev),
            "t_total_s": time.time() - t0, "s_per_eval_image": (time.time() - t0) / max(1, len(ev)), "uses_linevue_images_to_build": False}
    np.savez_compressed(out_dir / "maps_anomalyclip.npz", ids=np.array([r["image_id"] for r in ev]), maps=np.stack(maps).astype(np.float32))
    (out_dir / "resources_anomalyclip.json").write_text(json.dumps(info, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(f"xong [anomalyclip] {len(maps)} ban do · VRAM dinh {info['vram_peak_mb']:.0f} MB · {info['t_total_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
