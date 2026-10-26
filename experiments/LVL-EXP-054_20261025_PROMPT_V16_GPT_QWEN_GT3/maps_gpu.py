"""LVL-EXP-054 buoc `maps` [GPU] (README §3, QD 145) — ban do S4 + S5 cho anh VALID_SELECTION.
Dung lai code EXP-046 t39_maps_gpu.py (S4 PatchCore cau hinh EXP-031 · S5 AnomalyCLIP zero-shot), KHONG sua EXP-046:
  - anh = VALID (manifest khoa, kiem sha) · khung cap: data/clean/LineVue_v1_cable (EXP-022) hoac runs/LVL-EXP-054/cable
  - S4 kho **B0′** = B0 (526 anh) bo moi anh thuoc video VALID (QD 145; FID-018 §3.4.2 (1)) -> dung lai coreset ->
    runs/LVL-EXP-054/s4_B0v_memory.pt (tep B0 cua EXP-046 giu nguyen); dung neu bo nho con phan tu cua video VALID
  -> runs/LVL-EXP-054/maps_S4_valid.npz | maps_S5_valid.npz · results/valid_s{4,5}_gpu.json
  python scripts/run_exp.py LVL-EXP-054 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/maps_gpu.py s4
  python scripts/run_exp.py LVL-EXP-054 -- .venv-aclip/Scripts/python.exe experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/maps_gpu.py s5"""
import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
RUNS = ROOT / "runs" / "LVL-EXP-054"
CABLE = RUNS / "cable"
E46 = ROOT / "experiments" / "LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0" / "t39_maps_gpu.py"
VALID_FILE = ROOT / "projects/linevue/data/splits/valid_selection_v1.json"
VALID_SHA = "52f1a1e1531197ee"                                   # = config.yaml valid.sha256 (khoa 25/10)


def valid():
    sha = hashlib.sha256(VALID_FILE.read_bytes()).hexdigest()
    if not sha.startswith(VALID_SHA):
        raise SystemExit(f"DUNG: manifest VALID sha {sha[:16]} khac khoa {VALID_SHA}")
    import valid_selection as vs
    return vs.load()


def bank_b0v(bank, rows, videos):
    """B0′ = B0 bo anh thuoc video VALID (QD 145). -> (bank moi, so anh bo)."""
    run = {r["image_id"]: r["run"] for r in rows}
    keep = [r for r in bank if run.get(r["image_id"]) not in videos]
    return keep, len(bank) - len(keep)


def load_e46():
    sp = importlib.util.spec_from_file_location("t39_maps_gpu", E46)
    m = importlib.util.module_from_spec(sp)
    sys.argv = [sys.argv[0], sys.argv[1], "--set=valid"]                # SET doc tu argv luc nap module
    sp.loader.exec_module(m)
    return m


def patched_e31(orig_e31, need_ids, videos, info):
    """-> ham _e31 moi: kho B0′ (bo video VALID) + khung cap EXP-054 cho anh `need_ids` khong co / bi co o EXP-022.
    Ghi vao `info`: so anh kho, danh sach anh lay cap EXP-054."""
    new = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}

    def _e31():
        e31 = orig_e31()                                               # SET khac f85 -> khong vao nhanh f85
        from PIL import Image
        orig_sets, orig_img, orig_mask = e31.load_sets, e31.load_img, e31.load_mask

        def load_sets():
            rows, cmap, bank, held, dev = orig_sets()
            bank2, n_drop = bank_b0v(bank, rows, videos)
            info.update({"n_bank_B0": len(bank), "n_bank_B0v": len(bank2), "n_drop_valid_videos": n_drop})
            add = {i: new[i] for i in need_ids if i in new and (i not in cmap or not cmap[i]["crop_sha256"] or cmap[i]["flags"])}
            miss = [i for i in need_ids if (i not in cmap or not cmap[i]["crop_sha256"] or cmap[i]["flags"]) and i not in add]
            if miss:
                raise SystemExit(f"DUNG: {len(miss)} anh khong co khung cap (vd {miss[:1]})")
            info["cable_from_exp054"] = sorted(add)
            return rows, {**cmap, **add}, bank2, held, dev

        def load_img(r):
            if r["image_id"] in info.get("cable_from_exp054", []):
                return np.asarray(Image.open(CABLE / "bgfill" / e31.png(r)).convert("RGB"))
            return orig_img(r)

        def load_mask(r):
            if r["image_id"] in info.get("cable_from_exp054", []):
                return np.asarray(Image.open(CABLE / "mask" / e31.png(r))) > 0
            return orig_mask(r)
        e31.load_sets, e31.load_img, e31.load_mask = load_sets, load_img, load_mask
        return e31
    return _e31


def main(step, set_name="valid", runs=RUNS, here=HERE, mem=None):
    """Ban do S4 / S5 cho anh VALID. Mac dinh = EXP-054 (kho B0′); EXP-055 goi voi `mem` = bo nho kho B1-vung (da dung)."""
    v = valid()
    ids, videos = sorted(v["valid"]), set(v["valid_videos"])
    m = load_e46()
    m.SET, m.RUNS, m.HERE, m.S4_MEM = set_name, runs, here, mem or RUNS / "s4_B0v_memory.pt"
    m._ids = lambda: ids
    info = {}
    m._e31 = patched_e31(m._e31, ids, videos, info)
    (here / "results").mkdir(exist_ok=True)
    if step == "s4" and mem is not None and not m.S4_MEM.exists():
        raise SystemExit(f"DUNG: chua co bo nho {m.S4_MEM.name} (chay s4_build truoc)")
    getattr(m, step)()
    e31 = m._e31()
    if {r["image_id"] for r in e31.load_sets()[2]} & set(ids):
        raise SystemExit("DUNG: anh VALID con trong kho B0′")
    if step == "s4":                                                   # kiem bo nho khong con phan tu video VALID
        import torch
        run = {r["image_id"]: r["run"] for r in e31.load_sets()[0]}
        own = torch.load(m.S4_MEM)["owner"]
        bad = sum(run.get(o) in videos for o in own)
        info.update({"memory": str(m.S4_MEM.relative_to(ROOT)), "n_memory": len(own), "memory_from_valid_videos": bad})
        if bad:
            raise SystemExit(f"DUNG: bo nho S4 con {bad} phan tu cua video VALID")
    info.update({"step": step, "set": set_name, "valid_sha256": VALID_SHA, "n_valid": len(ids), "valid_videos": sorted(videos)})
    (here / "results" / f"{set_name}_{step}_check.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n",
                                                                    encoding="utf-8", newline="\n")
    print(json.dumps(info, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("s4", "s5"):
        raise SystemExit("dung: maps_gpu.py s4|s5")
    main(sys.argv[1])
