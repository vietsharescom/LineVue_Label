"""LVL-EXP-055 v0.3 APPROVED (QD 140 / 142 / 144) — kho "binh thuong" sach cho ban do S4.
Buoc da code:
  diag : [CPU, 0 USD] buoc 0 heatmap diagnostic (README §2.1) tren ban do S4 (kho B0) + S5 DA LUU cua 24 anh GT3
         (`runs/LVL-EXP-046/maps_S{4,5}_f85.npz`, luoi 23 x 42) — GT3 = DEV_DIAGNOSTIC, chi chan doan, KHONG chon cau hinh.
         Cach do = EXP-046 `t39_score`: o luoi trong box nguoi (theo lop) vs o cap ngoai moi box cung anh -> AUROC gop /
         theo anh / theo lop; shadow vs lanh bao rieng; o trong box `ignore` bo khoi ca hai phia.
         Doc (README §2.1, mo ta): mold / deposit AUROC <= 0,6 -> ban do khong thay -> dung kho sach dung huong;
         > 0,6 ma de xuat van truot -> loi o dung box.
Buoc sau (bank / s4_build / maps / props / qwen / score) viet tiep — chua co.
  python scripts/run_exp.py LVL-EXP-055 -- python experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/exp055.py diag"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
RES = HERE / "results"
MAPS = ROOT / "runs" / "LVL-EXP-046"
GRID = (23, 42)
READ_THR = 0.6                                         # nguong doc (mo ta) — README §2.1, ghi truoc


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def auroc(pos, neg):
    """Mann-Whitney (= EXP-046 t39_score). Hoa -> thu tu on dinh (mergesort)."""
    a = np.concatenate([pos, neg])
    rk = np.empty(len(a))
    rk[np.argsort(a, kind="mergesort")] = np.arange(1, len(a) + 1)
    return float((rk[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def cell_mask(box_xywh, cc, rr, cg):
    """o luoi co tam trong box (va tren cap); box nho hon 1 o -> o gan tam box nhat (= EXP-046)."""
    x, y, w, h = box_xywh
    mb = (cc >= x) & (cc <= x + w) & (rr >= y) & (rr <= y + h) & cg
    if not mb.any():
        mb = np.zeros(cg.shape, bool)
        mb[np.unravel_index(np.argmin((cc - (x + w / 2)) ** 2 + (rr - (y + h / 2)) ** 2), cg.shape)] = True
    return mb


CABLE_GT3 = ROOT / "runs" / "LVL-EXP-044" / "cable" / "mask"         # mask cap 24 anh GT3 (EXP-044 f85_cable.py) — ban do f85 dung mask nay


def cable_mask(i):
    from PIL import Image
    mp = next(CABLE_GT3.glob(f"*/{i}.png"), None)
    if mp is None:
        raise SystemExit(f"thieu mask cap {i} trong {CABLE_GT3}")
    return np.asarray(Image.open(mp).convert("L")) > 127


def diag():
    import exp053 as X

    from lvl import anomaly_region as ar
    mf = X.manifest()
    g = X.thuoc("chinh")
    out = {"at": _now(), "thuoc": "GT3 v1.3 (DEV_DIAGNOSTIC — khong chon cau hinh)", "grid": list(GRID), "read_thr": READ_THR,
           "maps": {}, "nguon": {}}
    for s in ("S4", "S5"):
        p = MAPS / f"maps_{s}_f85.npz"
        z = np.load(p, allow_pickle=True)
        M = dict(zip(list(z["ids"]), z["maps"]))
        out["maps"][s] = {"file": str(p.relative_to(ROOT)).replace("\\", "/"), "n": len(M)}
        P, N, per_img = [], [], []
        cls, sh = {}, ([], [])
        for i in g["images"]:
            if i not in M:
                continue
            m = M[i]
            W, H = mf[i]["width"], mf[i]["height"]
            cg = ar.cable_grid(cable_mask(i), m.shape)
            cc, rr = np.meshgrid((np.arange(GRID[1]) + 0.5) * W / GRID[1], (np.arange(GRID[0]) + 0.5) * H / GRID[0])
            any_box = np.zeros(GRID, bool)
            ign = np.zeros(GRID, bool)
            per = []
            for b in g["boxes"][i]:
                mb = cell_mask(b["bbox"], cc, rr, cg)
                any_box |= mb
                if b["kind"] == "ignore":
                    ign |= mb
                else:
                    per.append((b["kind"], b["lop"], mb))
            lanh = cg & ~any_box
            if not lanh.any():
                continue
            pout = m[lanh]
            dfx = np.zeros(GRID, bool)
            for kind, lop, mb in per:
                mb = mb & ~ign
                if not mb.any():
                    continue
                if kind == "defect":
                    dfx |= mb
                    cls.setdefault(lop, ([], []))
                    cls[lop][0].append(m[mb])
                    cls[lop][1].append(pout)
                else:
                    sh[0].append(m[mb])
                    sh[1].append(pout)
            if dfx.any():
                P.append(m[dfx])
                N.append(pout)
                per_img.append(auroc(m[dfx], pout))
        P, N = np.concatenate(P), np.concatenate(N)
        byc = {k: {"n_box": len(v[0]), "n_cell": int(sum(len(x) for x in v[0])),
                   "auroc": round(auroc(np.concatenate(v[0]), np.concatenate(v[1])), 4)} for k, v in sorted(cls.items())}
        for k, v in byc.items():
            v["doc"] = "thay (> 0,6)" if v["auroc"] > READ_THR else "khong thay (<= 0,6)"
        out["nguon"][s] = {"n_images": len(per_img), "n_cell_vet": int(len(P)), "n_cell_lanh": int(len(N)),
                           "auroc_pooled": round(auroc(P, N), 4), "auroc_per_image_mean": round(float(np.mean(per_img)), 4),
                           "auroc_per_image_min_max": [round(min(per_img), 4), round(max(per_img), 4)],
                           "by_class": byc,
                           "shadow_vs_lanh": round(auroc(np.concatenate(sh[0]), np.concatenate(sh[1])), 4) if sh[0] else None,
                           "n_shadow_box": len(sh[0])}
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "heatmap_diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for s, v in out["nguon"].items():
        print(s, json.dumps({k: v[k] for k in ("auroc_pooled", "auroc_per_image_mean", "shadow_vs_lanh", "n_images")}),
              json.dumps({k: (x["auroc"], x["n_box"]) for k, x in v["by_class"].items()}, ensure_ascii=False))


if __name__ == "__main__":
    {"diag": diag}[sys.argv[1]]()
