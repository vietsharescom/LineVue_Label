"""LVL-RPT-034 — hinh tu so lieu da luu (khong chay model):
  fig1  5 hinh chong nhap chay thu D9 (runs/D9_smoke/20261027T185028/overlay_*.jpg) ghep mot hang
  fig2  P / R theo so nhap moi anh K (VALID, R1-tile checkpoint cuoi) — EXP-056 results/chinh_thuc/score_valid.json
  fig3  R@10 theo lop (VALID, R1-tile cuoi) + top-1 / top-3 goi ten (EXP-052 score_valid.json)
  python docs/records/reports/LVL-RPT-034_20261027_D9_TICH_HOP_PIPELINE_VA_NHAP_LINEVUE/make_figs.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SMOKE = ROOT / "runs" / "D9_smoke" / "20261027T185028"
E56 = ROOT / "experiments" / "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2" / "results" / "chinh_thuc" / "score_valid.json"
E52 = ROOT / "experiments" / "LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3" / "results" / "score_valid.json"
FIGS = HERE / "figs"


def _j(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def fig1():
    res = _j(SMOKE / "result.json")
    ims = [Image.open(SMOKE / f"overlay_{i}.jpg").convert("RGB") for i in res["images"]]
    H = 900
    ims = [im.resize((round(im.width * H / im.height), H)) for im in ims]
    gap, top = 16, 40
    W = sum(im.width for im in ims) + gap * (len(ims) + 1)
    out = Image.new("RGB", (W, H + top + gap), "white")
    d = ImageDraw.Draw(out)
    x = gap
    for k, (im, i) in enumerate(zip(ims, res["images"])):
        out.paste(im, (x, top))
        d.text((x, 10), f"{k + 1}. {i.split('unspecified_')[-1][:14]} ({i.split('_unspecified')[0][-13:]})", fill="black")
        x += im.width + gap
    out.save(FIGS / "fig1_nhap_chay_thu_5_anh.jpg", quality=88)


def fig2():
    c = _j(E56)["score"]["R1-tile_last"]["curve"]
    ks = sorted(int(k) for k in c)
    p = [c[str(k)]["p"] for k in ks]
    r = [c[str(k)]["r"] for k in ks]
    fp = [c[str(k)]["fp_per_image"] for k in ks]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(ks, p, "o-", color="#1f6fb4", label="Precision")
    ax.plot(ks, r, "s-", color="#d9622b", label="Recall")
    ax.set_xlabel("số nháp mỗi ảnh (K)")
    ax.set_ylim(0, 1.05)
    ax.set_xticks(ks)
    ax.grid(alpha=0.3)
    ax2 = ax.twinx()
    ax2.bar(ks, fp, alpha=0.18, color="gray", label="FP / ảnh")
    ax2.set_ylabel("FP / ảnh")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=3, fontsize=8)
    ax.set_title("VALID 15 ảnh / 172 vết — RF-DETR R1-tile checkpoint cuối (EXP-056)", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_p_r_theo_k.png", dpi=150)
    plt.close(fig)


def fig3():
    rc = _j(E56)["score"]["R1-tile_last"]["recall_by_class"]
    cls = [c for c, v in rc.items() if v.get("r") is not None]
    nm = _j(E52)["ket_qua"]["a_nhap_R1tile"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [3, 2]})
    a.bar(cls, [rc[c]["r"] for c in cls], color="#1f6fb4")
    for k, c in enumerate(cls):
        a.text(k, rc[c]["r"] + 0.02, f"{rc[c]['r']:.2f}\n(n {rc[c]['n']})", ha="center", fontsize=7)
    a.set_ylim(0, 1.05)
    a.set_title("R@10 theo lớp — VALID (EXP-056)", fontsize=9)
    a.tick_params(axis="x", labelsize=8, rotation=15)
    vals = [nm["top1"], nm["top3"], nm["moc_doan_3_lop_dong_nhat_top3"]]
    b.bar(["top-1", "top-3", "mốc đoán\n3 lớp"], vals, color=["#d9622b", "#d9622b", "gray"])
    for k, v in enumerate(vals):
        b.text(k, v + 0.02, f"{v:.2f}", ha="center", fontsize=8)
    b.set_ylim(0, 1.1)
    b.set_title(f"Gọi tên trên nháp khớp vết (n {nm['n']}, EXP-052)", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_r_theo_lop_va_goi_ten.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    fig3()
    print("xong", sorted(p.name for p in FIGS.iterdir()))
