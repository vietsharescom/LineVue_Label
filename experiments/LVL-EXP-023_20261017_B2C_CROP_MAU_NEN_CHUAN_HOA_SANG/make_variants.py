"""LVL-EXP-023 — tao 3 bo anh B2c tu bo cap EXP-022 (khong goi model; KHONG sua data/raw, LineVue_v1, crop/bgfill cu):
  crop_gray        crop day cap (cung khung + xoay 90 do nhu B2a) + ngoai mask = xam (128, 128, 128)
  crop_green       ... ngoai mask = xanh la tuong phan (0, 160, 60)  (gan phong Hydro)
  crop_green_clahe ... CLAHE (OpenCV, kenh L cua Lab, clip 2.0, luoi 8 x 8) tren vung cap ROI, roi to ngoai mask xanh la
Nguon anh = cung tep goc nhu EXP-022 (cable_map_full.csv source_path: JPEG goc / PNG goc old_defect_folder). PNG khong nen mat.
  python scripts/run_exp.py LVL-EXP-023 -- python experiments/LVL-EXP-023_20261017_B2C_CROP_MAU_NEN_CHUAN_HOA_SANG/make_variants.py"""
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CABLE = ROOT / "data/clean/LineVue_v1_cable"
GRAY, GREEN = (128, 128, 128), (0, 160, 60)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    man = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))}
    rows = list(csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8")))
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    out = []
    for i, r in enumerate(rows):
        if not r["crop_xyxy"]:
            continue
        rel = Path(man[r["image_id"]]["path"]).with_suffix(".png")
        arr = np.asarray(Image.open(ROOT / r["source_path"]).convert("RGB"))
        m = np.asarray(Image.open(CABLE / "mask" / rel)) > 0
        x1, y1, x2, y2 = json.loads(r["crop_xyxy"])
        c, cm = arr[y1:y2, x1:x2].copy(), m[y1:y2, x1:x2]
        lab = cv2.cvtColor(c, cv2.COLOR_RGB2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        c_eq = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        rec = {"image_id": r["image_id"], "frac_outside_mask": round(float(1 - cm.mean()), 4)}
        for name, base, col in (("crop_gray", c, GRAY), ("crop_green", c, GREEN), ("crop_green_clahe", c_eq, GREEN)):
            v = base.copy()
            v[~cm] = col
            if r["rot90"] == "True":
                v = np.rot90(v, k=1)                       # cung phep xoay B2a: hoan vi mang, khong noi suy
            p = CABLE / name / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.ascontiguousarray(v)).save(p, "PNG", compress_level=6)
            rec[f"{name}_sha256"] = sha(p)
        out.append(rec)
        if i % 200 == 0:
            print(f"  ({i + 1}/{len(rows)}) {r['image_id'][-36:]} xam ngoai mask {rec['frac_outside_mask']}", flush=True)
    mp = CABLE / "variants_b2c_map.csv"
    with mp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"xong {len(out)} anh x 3 bo -> {mp.relative_to(ROOT)} · ti le ngoai mask trung vi {np.median([o['frac_outside_mask'] for o in out]):.3f}", flush=True)


if __name__ == "__main__":
    main()
