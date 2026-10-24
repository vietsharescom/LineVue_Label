"""LVL-EXP-046 (QD 108 buoc 3, Andy #1541 / #1545) — [GPU, chay bang .venv-ad] S4 PatchCore voi kho = B1 / B2.
Cung cau hinh EXP-031 (wide_resnet50_2 layer2 + layer3, o cap 256, pooler 3 x 3, coreset 10 %, KCenterGreedy + SparseRandomProjection,
greedy fp16 GPU) nhung kho = anh B1 (`runs/LVL-EXP-046/b1_result.json`). B2 = B1 bo phan tu bo nho coreset ngoai lai
(`anomaly_region.b2_keep`, phan vi 99,5, khoang cach toi phan tu cua ANH KHAC) — ap tren bo nho coreset thay vi toan bo patch
(~440k x 1536 chieu: NN day du ~nhieu gio GPU) — lech FID §3.3 ghi ro. Ban do luoi 23 x 42 cho anh danh gia.
  python scripts/run_exp.py LVL-EXP-046 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/b1_patchcore_gpu.py [--dry]"""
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
B2_Q = 99.5


def main():
    import torch
    from anomalib.models.components import KCenterGreedy
    from anomalib.models.image.patchcore.torch_model import PatchcoreModel

    from lvl import anomaly_region as ar
    dry = "--dry" in sys.argv
    hyd = next((a.split("=")[1] for a in sys.argv if a.startswith("--hydro=")), None)   # Hc | Hs (QD 110)
    sp = importlib.util.spec_from_file_location(
        "exp031", ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP/exp031.py")
    e31 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(e31)
    ev = json.loads((RUNS / "t10_ids.json").read_text(encoding="utf-8"))["ids"]
    if hyd:
        bank_ids, out = [], RUNS
    elif dry:
        bank_ids = json.loads((RUNS / "b1_select.json").read_text(encoding="utf-8"))["b1_sample"][:4]
        ev, out = ev[:3], RUNS / "dry"
    else:
        r = json.loads((RUNS / "b1_result.json").read_text(encoding="utf-8"))
        if r["by_state"]["unreviewed"] or r["by_state"]["conflict"]:
            raise SystemExit("B1 chua xet het — chay b1_pull truoc")
        bank_ids, ev, out = r["B1"], sorted(set(ev) | set(r["normal_calibration"])), RUNS
    rows, cmap, _, _, _ = e31.load_sets()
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
    if hyd:                                                       # kho Hydro: dai da chuan hoa; 4 o vuong ngau nhien / dai
        import random

        from PIL import Image
        files = sorted((RUNS / "hydro_bank" / {"Hc": "strip", "Hs": "strip_s"}[hyd]).glob("*.png"))
        if hyd == "Hs":                                           # 1 dai con / khung, xoay vong top / mid / bot
            tags = ("top", "mid", "bot")
            files = [p for k, p in enumerate(sorted({f.name.rsplit("__", 1)[0] for f in files})) for p in
                     [RUNS / "hydro_bank" / "strip_s" / f"{p}__{tags[k % 3]}.png"]]
        rnd = random.Random(e31.C["seed"])
        for p in files:
            s = np.asarray(Image.open(p).convert("RGB"))
            h, w = s.shape[:2]
            tl = e31.s0.tile_boxes(w, h, min(w, h), e31.C["tiles"]["overlap"])
            tl = rnd.sample(tl, min(4, len(tl)))
            ims = [s[int(ty):int(ty) + int(sd), int(tx):int(tx) + int(sd)] for tx, ty, sd, _ in tl]
            e = net.reshape_embedding(emb(ims)).half().cpu()
            store.append(e)
            owner += [p.name] * len(e)
        bank_ids = [p.name for p in files]
    for i in ([] if hyd else bank_ids):
        e = net.reshape_embedding(emb(e31.tiles_of(by[i], cmap[i])[0])).half().cpu()
        store.append(e)
        owner += [i] * len(e)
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
    for _ in range(kc.coreset_size - 1):                                  # = exp031.run_patchcore (greedy, khong tao N x D)
        d = (sq - 2 * (feats @ feats[idx]).float() + sq[idx]).clamp_min_(0)
        mind = d if mind is None else torch.minimum(mind, d)
        idx = torch.argmax(mind)
        mind[idx] = 0.0
        sel.append(idx)
    sel = torch.stack(sel).cpu()
    del feats, kc, sq, mind
    torch.cuda.empty_cache()
    net.cuda()
    mem = E[sel].clone()
    mem_owner = [owner[k] for k in sel.tolist()]
    del E
    keep, thr, _ = ar.b2_keep(mem.float().numpy(), mem_owner, q=B2_Q, device="cuda")
    banks = {hyd: mem} if hyd else {"B1": mem, "B2": mem[torch.from_numpy(keep)]}
    t_bank = time.time() - t0
    res = {}
    for name, m_ in banks.items():
        mm = m_.cuda().float()
        mn = mm.pow(2).sum(1)
        maps = []
        for i in ev:
            ims, tiles, fr = e31.tiles_of(by[i], cmap[i])
            e = emb(ims)
            n, d_, gh, gw = e.shape
            q = net.reshape_embedding(e).float()
            sc = torch.cat([(qn[j:j + 512, None] - 2 * (q[j:j + 512] @ mm.T) + mn[None]).min(1).values.clamp_min_(0).sqrt()
                            for qn in [q.pow(2).sum(1)] for j in range(0, len(q), 512)])
            maps.append(e31.s0.pixel_to_grid(e31.s0.tiles_to_pixel_map(list(sc.reshape(n, gh, gw).cpu().numpy()), tiles, fr), e31.GRID))
        out.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / f"maps_S4_{name}.npz", ids=np.array(ev), maps=np.stack(maps).astype(np.float32))
        res[name] = {"n_memory": int(len(m_))}
        del mm
    info = {"dry": dry, "n_bank_images": len(bank_ids), "n_bank_patches": len(owner), "n_eval": len(ev), "b2_q": B2_Q,
            "b2_thr": round(thr, 6), "b2_dropped": int((~keep).sum()), "b2_applied_on": "coreset memory (lech FID: tinh toan)",
            "banks": res, "t_bank_s": round(t_bank, 1), "t_total_s": round(time.time() - t0, 1),
            "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)}
    tag = f"{hyd}_s4_gpu" if hyd else "b1_s4_gpu"
    info["bank"] = hyd or "B1/B2"
    (out / f"{tag}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    if not dry:
        (HERE / "results" / f"{tag}.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
