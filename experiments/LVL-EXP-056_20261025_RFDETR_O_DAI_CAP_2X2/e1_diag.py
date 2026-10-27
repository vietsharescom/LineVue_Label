"""E1 (QD 154 / 156, RPT-033 §I) — chan doan vet sot: du doan LAI VALID + GT3 voi R1-tile / R0-full checkpoint cuoi
KHONG cat top-10, luu ca nhap tho (truoc NMS) -> moi vet Andy xep MOT nguyen nhan (thu tu kiem ghi truoc):
  trung@10        : ghep tam 1-1 trong top 10 (luat chinh EXP-056)
  tranh_1_1       : co nhap top 10 cham vet nhung nhap do da ghep vet khac (1 nhap cham nhieu vet — box to / vet sat nhau)
  hang_11_20      : nhap sau NMS cham vet o hang 11..20      · hang_gt20 : o hang > 20
  bi_NMS          : chi nhap tho (truoc NMS) cham vet
  mep_o / ngoai_o : (chi nhanh o) vet khong nam >= 50 % trong o nao / tam vet ngoai moi o
  khong_nhap      : khong nhap nao (ke ca tho, diem >= 0,01) cham vet
CHI MO TA (GT3 khoa = khong chon tren GT3). Khong doi cau hinh, khong train.
  python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/e1_diag.py --run chinh_thuc [--skip-predict]
-> runs/LVL-EXP-056/chinh_thuc/raw_<nhanh>_<tap>.json · results/chinh_thuc/e1_diag.json · figs/fig10_e1_vet_sot.png"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp056 as E  # noqa: E402  (doc --run)
import report_figs as F  # noqa: E402

from lvl import stage0_e2e as s0  # noqa: E402

ARMS = ["R1-tile", "R0-full"]
SETS = ["VALID", "GT3"]
CAUSES = ["trung@10", "tranh_1_1", "hang_11_20", "hang_gt20", "bi_NMS", "mep_o", "ngoai_o", "khong_nhap"]


def raw_predict(arm, ids):
    """-> {image_id: {"raw": [...truoc NMS], "nms": [...sau NMS, xep diem]}} — cung det / o / NMS nhu exp056.predict."""
    import numpy as np
    from PIL import Image

    from lvl.stage2_models import RFDetrBox, load_rgb
    info = E._read(E.RUNS / "models" / arm / "train_info.json")
    det = RFDetrBox(E.ROOT / info["weights_last"], threshold=E.C["predict"]["min_score"])
    classes, tile, _ = E._arm(arm)
    mf, cr = E.manifest(), E.crops()
    out = {}
    for i in ids:
        p = E.ROOT / E.C["data"]["root"] / mf[i]["path"]
        if not tile:
            got = [{"box": list(map(float, b)), "score": float(sc)} for b, sc, c in det(load_rgb(p))]
        else:
            im = Image.open(p).convert("RGB")
            got = []
            for t in E.square_tiles(cr[i], *im.size, E.C["tile"]["size"], E.C["tile"]["overlap"]):
                sub = np.asarray(im.crop(tuple(int(round(x)) for x in t)))
                for b, sc, c in det(sub):
                    got.append({"box": [float(b[0]) + t[0], float(b[1]) + t[1], float(b[2]), float(b[3])], "score": float(sc)})
        out[i] = {"raw": got, "nms": s0.rank_by_score(E.nms_keep(got, E.C["predict"]["nms_iou"]))}
    return out


def _in_tiles(g, tiles):
    x, y, w, h = g["bbox"]
    best = 0.0
    cx, cy = x + w / 2, y + h / 2
    centre = False
    for tx0, ty0, tx1, ty1 in tiles:
        iw = max(0.0, min(x + w, tx1) - max(x, tx0))
        ih = max(0.0, min(y + h, ty1) - max(y, ty0))
        best = max(best, iw * ih / max(1e-6, w * h))
        centre |= tx0 <= cx <= tx1 and ty0 <= cy <= ty1
    return best, centre


def classify(rec, D, tiles):
    top = s0._valid(rec["nms"])[:10]
    hit = {b for _, b in s0.one_to_one(top, D)}
    rows = []
    for j, g in enumerate(D):
        if j in hit:
            c = "trung@10"
        elif any(s0.touch(p["box"], g["bbox"]) for p in top):
            c = "tranh_1_1"
        else:
            ranks = [k for k, p in enumerate(rec["nms"]) if s0.touch(p["box"], g["bbox"])]
            if ranks and min(ranks) < 20:
                c = "hang_11_20"
            elif ranks:
                c = "hang_gt20"
            elif any(s0.touch(p["box"], g["bbox"]) for p in rec["raw"]):
                c = "bi_NMS"
            elif tiles is not None:
                frac, centre = _in_tiles(g, tiles)
                c = "khong_nhap" if frac >= E.C["tile"]["min_box_frac"] else ("mep_o" if centre else "ngoai_o")
            else:
                c = "khong_nhap"
        # kiem chat: nhap KHOP vet (IoU >= 0,3) dau tien o hang nao (~300 nhap / anh -> "cham" de xay ra ngau nhien)
        r03 = [k for k, p in enumerate(rec["nms"]) if F._iou(p["box"], g["bbox"]) >= 0.3]
        k03 = min(r03) if r03 else None
        rows.append({"lop": g["lop"], "w": min(g["bbox"][2], g["bbox"][3]), "nguyen_nhan": c,
                     "khop_iou03": ("top10" if k03 is not None and k03 < 10 else "hang_11_20" if k03 is not None and k03 < 20
                                    else "hang_gt20" if k03 is not None else ("tho" if any(F._iou(p["box"], g["bbox"]) >= 0.3 for p in rec["raw"]) else "khong"))})
    return rows


def main():
    S = F.sets()
    mf, cr = E.manifest(), E.crops()
    res, curve = {}, {}
    for s in SETS:
        gt, units = S[s]
        for a in ARMS:
            rp = E.RUNS / f"raw_{a}_{s.lower()}.json"
            if "--skip-predict" not in sys.argv or not rp.exists():
                E._write(rp, {"at": E._now(), "arm": a, "ckpt": "last", "set": s, "preds": raw_predict(a, gt["images"])})
            R = E._read(rp)["preds"]
            rows = []
            tile = E._arm(a)[1]
            for i in gt["images"]:
                D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
                im_wh = (mf[i]["width"], mf[i]["height"])
                tiles = E.square_tiles(cr[i], *im_wh, E.C["tile"]["size"], E.C["tile"]["overlap"]) if tile else None
                rows += [{**r, "image_id": i, "video": units[i]} for r in classify(R[i], D, tiles)]
            n = len(rows)
            cnt = Counter(r["nguyen_nhan"] for r in rows)
            by_cls = {}
            for r in rows:
                by_cls.setdefault(r["lop"], Counter())[r["nguyen_nhan"]] += 1
            res[f"{s}|{a}"] = {"n_vet": n, "nguyen_nhan": {c: cnt.get(c, 0) for c in CAUSES},
                               "ty_le": {c: round(cnt.get(c, 0) / n, 3) for c in CAUSES},
                               "theo_lop": {k: dict(v) for k, v in sorted(by_cls.items())},
                               "R_top10_kiem_lai": round(cnt["trung@10"] / n, 4),
                               "vet_sot_khop_iou03": dict(Counter(r["khop_iou03"] for r in rows if r["nguyen_nhan"] != "trung@10")),
                               "moi_vet_khop_iou03": dict(Counter(r["khop_iou03"] for r in rows)),
                               "n_tho_tb_anh": round(sum(len(R[i]["raw"]) for i in gt["images"]) / len(gt["images"]), 1),
                               "n_sau_NMS_tb_anh": round(sum(len(R[i]["nms"]) for i in gt["images"]) / len(gt["images"]), 1)}
            preds = {i: R[i]["nms"] for i in gt["images"]}
            sc = s0.score_at_k(preds, gt, units, ks=tuple(range(1, 21)), n_boot=200, seed=0)
            curve[f"{s}|{a}"] = {int(k): v["r"] for k, v in sc["curve"].items()}
    E._write(E.RES / "e1_diag.json", {"at": E._now(), "ghi_chu": "E1 chi mo ta — GT3 khoa, khong chon; checkpoint cuoi",
                                      "nguyen_nhan_thu_tu": CAUSES, "ket_qua": res, "R_theo_K_1_20": curve})
    fig(res, curve)
    for k, r in res.items():
        print(k, "n", r["n_vet"], "R@10", r["R_top10_kiem_lai"], r["nguyen_nhan"], "tho / sau NMS", r["n_tho_tb_anh"], r["n_sau_NMS_tb_anh"])
        print("   vet sot — nhap khop IoU>=0,3:", r["vet_sot_khop_iou03"], "| moi vet:", r["moi_vet_khop_iou03"])
    for k, c in curve.items():
        print("R@K", k, {x: c[x] for x in (5, 10, 15, 20)})


def fig(res, curve):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.dpi": 160})
    col = {"trung@10": "#1baf7a", "tranh_1_1": "#eda100", "hang_11_20": "#86b6ef", "hang_gt20": "#2a78d6", "bi_NMS": "#e87ba4",
           "mep_o": "#6250d6", "ngoai_o": "#52514e", "khong_nhap": "#e34948"}
    lab = {"trung@10": "trúng (top 10)", "tranh_1_1": "chạm nhưng nháp đã ghép vết khác", "hang_11_20": "chỉ có nháp hạng 11–20",
           "hang_gt20": "chỉ có nháp hạng > 20", "bi_NMS": "bị NMS loại", "mep_o": "mép ô", "ngoai_o": "ngoài ô", "khong_nhap": "không có nháp"}
    fig_, axs = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.6, 1]})
    keys = list(res)
    left = [0.0] * len(keys)
    for c in CAUSES:
        v = [res[k]["ty_le"][c] for k in keys]
        if not any(v):
            continue
        axs[0].barh(range(len(keys)), v, left=left, color=col[c], label=lab[c], edgecolor="#fcfcfb", linewidth=1.5)
        for y, (x0, w) in enumerate(zip(left, v)):
            if w >= 0.06:
                axs[0].text(x0 + w / 2, y, f"{w:.0%}", ha="center", va="center", fontsize=7, color="white" if c in ("khong_nhap", "hang_gt20", "mep_o", "ngoai_o") else "#0b0b0b")
        left = [a + b for a, b in zip(left, v)]
    axs[0].set_yticks(range(len(keys)))
    axs[0].set_yticklabels([f"{k.replace('|', ' · ')} ({res[k]['n_vet']} vết)" for k in keys])
    axs[0].set_xlim(0, 1)
    axs[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=4, frameon=False, fontsize=7)
    axs[0].set_title("(a) Mỗi vết Andy — vì sao trúng / sót (checkpoint cuối)", loc="left", fontsize=9.5)
    sty = {"VALID|R1-tile": ("#eda100", "-"), "VALID|R0-full": ("#2a78d6", "-"), "GT3|R1-tile": ("#eda100", "--"), "GT3|R0-full": ("#2a78d6", "--")}
    for k, c in curve.items():
        ks = sorted(c)
        axs[1].plot(ks, [c[x] for x in ks], color=sty[k][0], ls=sty[k][1], lw=2, label=k.replace("|", " · "))
    axs[1].axvline(10, color="#8a8a85", lw=1, ls=":")
    axs[1].set_xlabel("K (số nháp / ảnh) — K > 10 chỉ chẩn đoán")
    axs[1].set_ylim(0, 0.8)
    axs[1].grid(axis="y", color="#e4e3df", lw=0.6)
    axs[1].legend(frameon=False, fontsize=7.5, loc="lower right")
    axs[1].set_title("(b) Recall theo K = 1…20 (luật chạm)", loc="left", fontsize=9.5)
    fig_.suptitle("Hình 10. E1 — chẩn đoán vết sót trên VALID + GT3 (chỉ mô tả, GT3 không dùng để chọn)", x=0.01, ha="left", fontsize=10.5)
    fig_.tight_layout(rect=(0, 0, 1, 0.93))
    fig_.savefig(HERE / "figs" / "fig10_e1_vet_sot.png")
    plt.close(fig_)


if __name__ == "__main__":
    main()
