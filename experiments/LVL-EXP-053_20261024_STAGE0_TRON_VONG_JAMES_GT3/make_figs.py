"""LVL-EXP-053 — hinh bao cao lan A (Andy #1787) + chi so chuan E10 (AIMS §13.1: box VLM khong diem -> P / R / F1 @ IoU 0,5, ghep 1-1).
Chi DOC tep da cham / da chay (results/score.json, phu_bo_mold.json, tong_ket_dung_sai.json, runs/LVL-EXP-053/*) — khong goi model.
  python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/make_figs.py  -> figs/*.png + results/e10_iou05.json
Bang mau: dataviz reference categorical 1-4 (#2a78d6 · #eb6834 · #1baf7a · #eda100), validator light ALL PASS; contrast WARN aqua / yellow
-> so ghi tren cot + bang trong README."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp053 as E  # noqa: E402
from lvl import region_score as rs  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402

FIG = HERE / "figs"
COL = {"N1-P0": "#2a78d6", "N1-P1": "#eb6834", "N2": "#1baf7a", "N3": "#eda100"}
NAME = {"N1-P0": "GPT P0 (câu mở)", "N1-P1": "GPT P1 (Class Card)", "N2": "N2 bản đồ + Qwen", "N3": "N3 gộp P1 + N2"}
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SEQ = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
ORDER = ["crushed", "long_scratch", "mold", "deposit", "discoloration", "welded_strand", "other"]


def _ax(ax, title, sub=None):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.set_title(title, loc="left", fontsize=12, color=INK, fontweight="bold", pad=22 if sub else 8)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=INK2)


def _save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.patch.set_facecolor(SURF)
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("hinh", FIG / name)


def e10():
    """Chi so chinh chuan E10 cho box khong diem: P / R / F1 @ IoU 0,5 ghep 1-1 (Hungarian) — vet that, bo ignore / shadow."""
    g = E.thuoc("chinh")
    out = {}
    for s in E.SOURCES:
        P = E.load_source(s)
        tp = n_p = n_g = 0
        for i in g["images"]:
            G = [{"bbox": b["bbox"]} for b in g["boxes"][i] if b["kind"] == "defect"]
            Q = [p for p in P.get(i, []) if p["box"][2] > 0 and p["box"][3] > 0]
            tp += len(rs._match(Q, G, 0.5))
            n_p += len(Q)
            n_g += len(G)
        out[s] = {**rs._prf(tp, n_p - tp, n_g - tp), "iou": 0.5, "ghep": "hungarian 1-1", "thuoc": "GT3 v1.3"}
    E._write(E.RES / "e10_iou05.json", out)
    return out


def fig_box(sc, phu, e):
    """Fig 1: R tam (KTC) co mold / bo mold + F1 IoU 0,5 (E10) theo nguon."""
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    S = list(sc["box"])
    x = np.arange(len(S))
    ax = axs[0]
    for k, (lab, src, off) in enumerate((("có mold (254 vết)", sc["box"], -0.18), ("bỏ mold (172 vết)", phu["box"], 0.18))):
        r = [src[s]["v1.3"]["tam"] if "v1.3" in src[s] else src[s]["tam"] for s in S]
        v = [t["r"] for t in r]
        lo = [t["r"] - t["r_ci95"][0] for t in r]
        hi = [t["r_ci95"][1] - t["r"] for t in r]
        bars = ax.bar(x + off, v, 0.34, color=[COL[s] for s in S], alpha=1.0 if k == 0 else 0.55, edgecolor=SURF, linewidth=2,
                      yerr=[lo, hi], ecolor=INK2, capsize=3, label=lab)
        for b, val in zip(bars, v):
            ax.text(b.get_x() + b.get_width() / 2, 0.005, f"{val:.2f}", ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(x, [NAME[s] for s in S], fontsize=8, rotation=12)
    ax.set_ylim(0, 0.5)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=INK2, label="có mold (254 vết)"), Patch(color=INK2, alpha=0.45, label="bỏ mold (172 vết)")],
              fontsize=8, frameon=False, loc="upper left")
    _ax(ax, "Recall ghép tâm (KTC 95 %)", "cột đậm = có mold · cột nhạt = bỏ mold · thước GT3 v1.3")
    ax = axs[1]
    v = [e[s]["f1"] for s in S]
    bars = ax.bar(x, v, 0.55, color=[COL[s] for s in S], edgecolor=SURF, linewidth=2)
    for b, s in zip(bars, S):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.005, f"F1 {e[s]['f1']:.2f}\nP {e[s]['precision']:.2f} · R {e[s]['recall']:.2f}",
                ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_xticks(x, [NAME[s] for s in S], fontsize=8, rotation=12)
    ax.set_ylim(0, 0.25)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _ax(ax, "Chỉ số chuẩn E10: F1 @ IoU 0,5 (ghép 1–1)", "box người mảnh (DEC-001) → IoU chặt thấp")
    fig.tight_layout()
    _save(fig, "fig1_tim_vet_theo_nguon.png")


def fig_heat(tk):
    """Fig 2: recall theo lop x nguon (o = tim / tong)."""
    S = [s for s in E.SOURCES if s in tk["lop"]["crushed"]]
    M = np.array([[tk["lop"][c][s]["dung"] / max(tk["lop"][c]["n"], 1) for s in S] for c in ORDER])
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    cmap = matplotlib.colors.ListedColormap(SEQ)
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for a in range(len(ORDER)):
        for b in range(len(S)):
            r = tk["lop"][ORDER[a]]
            ax.text(b, a, f"{r[S[b]]['dung']}/{r['n']}", ha="center", va="center", fontsize=9, color=INK if M[a, b] < 0.55 else "#ffffff")
    ax.set_xticks(range(len(S)), [NAME[s] for s in S], fontsize=8, rotation=12)
    ax.set_yticks(range(len(ORDER)), [f"{c} ({tk['lop'][c]['n']})" for c in ORDER], fontsize=9)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, colors=INK2)
    ax.set_title("Vết tìm ra / tổng theo lớp (ghép tâm, GT3 v1.3)", loc="left", fontsize=12, color=INK, fontweight="bold", pad=22)
    ax.text(0, 1.02, "màu đậm = tìm được nhiều · mold 1 / 82 ở mọi nguồn", transform=ax.transAxes, fontsize=9, color=INK2)
    fig.tight_layout()
    _save(fig, "fig2_tim_vet_theo_lop.png")


def fig_cover():
    """Fig 3: tran coverage — (trai) recall theo be ngang vet; (phai) so vet vs so nhap / anh (N3)."""
    g = E.thuoc("chinh")
    N3 = E.load_source("N3")
    rows = [(i, b, any(s0.touch(p["box"], b["bbox"]) for p in N3.get(i, []))) for i in g["images"] for b in g["boxes"][i] if b["kind"] == "defect"]
    sh = np.array([min(b["bbox"][2], b["bbox"][3]) for _, b, _ in rows])
    q = np.percentile(sh, [33, 66])
    bins = [("≤ %d px" % q[0], sh <= q[0]), ("%d–%d px" % (q[0], q[1]), (sh > q[0]) & (sh <= q[1])), ("> %d px" % q[1], sh > q[1])]
    hit = np.array([h for _, _, h in rows])
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    ax = axs[0]
    v = [hit[m].mean() for _, m in bins]
    bars = ax.bar(range(3), v, 0.55, color=COL["N3"], edgecolor=SURF, linewidth=2)
    for b, (lab, m) in zip(bars, bins):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, f"{hit[m].sum()}/{m.sum()}", ha="center", fontsize=9, color=INK)
    ax.set_xticks(range(3), [l for l, _ in bins], fontsize=9)
    ax.set_ylim(0, 0.65)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _ax(ax, "Recall N3 theo cạnh ngắn của vết", "vết mảnh gần như không được đề xuất")
    ax = axs[1]
    nv = np.array([sum(b["kind"] == "defect" for b in g["boxes"][i]) for i in g["images"]])
    nd = np.array([len(N3.get(i, [])) for i in g["images"]])
    nf = np.array([sum(h for j, _, h in rows if j == i) for i in g["images"]])
    ax.scatter(nv, nd, s=40, color=COL["N3"], edgecolor=SURF, linewidth=1.5, label="số nháp N3 / ảnh", zorder=3)
    ax.scatter(nv, nf, s=40, color=COL["N1-P0"], edgecolor=SURF, linewidth=1.5, label="số vết tìm ra / ảnh", zorder=3, marker="s")
    m = max(nv.max(), 1)
    ax.plot([0, m], [0, m], color=INK2, lw=1, ls="--")
    ax.text(m * 0.62, m * 0.7, "nháp = vết", fontsize=8, color=INK2, rotation=30)
    ax.set_xlabel("số vết trên ảnh (GT3 v1.3)", fontsize=9, color=INK2)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    _ax(ax, "Ảnh càng dày vết, nháp càng thiếu", "100 nháp cho 254 vết → trần recall ~0,37")
    fig.tight_layout()
    _save(fig, "fig3_tran_coverage.png")


def fig_names(sc):
    """Fig 4: goi ten oracle-box: A-cu vs A-moi, kNN / logistic + moc."""
    o = sc["ten_oracle"]["cau_hinh"]
    keys = [("A-cu knn K=all", "A-cũ kNN"), ("A-cu logistic K=all", "A-cũ logistic"), ("A-moi knn K=all", "A-mới kNN"),
            ("A-moi logistic K=all", "A-mới logistic")]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = np.arange(len(keys))
    t1 = [o[k]["top1"] for k, _ in keys]
    t3 = [o[k]["top3"] for k, _ in keys]
    b1 = ax.bar(x - 0.18, t1, 0.34, color=COL["N1-P0"], edgecolor=SURF, linewidth=2, label="top-1")
    b3 = ax.bar(x + 0.18, t3, 0.34, color=COL["N1-P1"], edgecolor=SURF, linewidth=2, label="top-3")
    for bs in (b1, b3):
        for b in bs:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, f"{b.get_height():.2f}", ha="center", fontsize=8, color=INK)
    maj = sc["ten_oracle"]["moc_lop_dong_nhat"]["top1"]
    shf = o["A-moi knn K=all XAO NHAN (sanity)"]["top1"]
    ax.axhline(maj, color=INK2, lw=1, ls="--")
    ax.text(3.45, maj + 0.01, f"đoán lớp đông nhất {maj:.2f}", fontsize=8, color=INK2, ha="right")
    ax.axhline(shf, color=INK2, lw=1, ls=":")
    ax.text(3.45, shf + 0.01, f"xáo nhãn {shf:.2f}", fontsize=8, color=INK2, ha="right")
    ax.set_xticks(x, [n for _, n in keys], fontsize=9)
    ax.set_ylim(0, 1.0)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    _ax(ax, "Gọi tên trên box Andy (254 vết) — ảnh mẫu cũ 53 vs mới 112", "A-cũ không có mold / discoloration (86 box không gọi được)")
    fig.tight_layout()
    _save(fig, "fig4_goi_ten.png")


def fig_funnel(sc):
    """Fig 5: pheu Stage 0 — 254 vet -> tim ra (N3) -> dung ten (predicted-box)."""
    n = 254
    found = sc["box"]["N3"]["v1.3"]["tam"]["g_hit"]
    named = sc["ten_predicted_box"]["N3"]["tp_vi_tri_va_lop"]
    st = [("vết trên thước", n), ("được nháp N3 chạm", found), ("đúng chỗ + đúng tên", named)]
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for k, (lab, v) in enumerate(st):
        ax.barh(k, v, 0.6, color=SEQ[5 - 2 * k], edgecolor=SURF, linewidth=2)
        ax.text(v + 3, k, f"{v}  ({v / n:.0%})", va="center", fontsize=10, color=INK)
    ax.set_yticks(range(3), [l for l, _ in st], fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 300)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _ax(ax, "Phễu Stage 0 (N3, GT3 v1.3) — mất nhiều nhất ở bước tìm vết", "mask / OBB đạt: chờ Andy đánh dấu task 43")
    fig.tight_layout()
    _save(fig, "fig5_pheu_stage0.png")


def fig_example():
    """Fig 6: anh vi du nhieu vet — box Andy tim ra (xanh) / sot (cam) + nhap N3 (net dut)."""
    from PIL import Image
    g = E.thuoc("chinh")
    N3 = E.load_source("N3")
    mf, cr = E.manifest(), E.crops()
    i = max(g["images"], key=lambda k: sum(b["kind"] == "defect" for b in g["boxes"][k]) * 100 + len(N3.get(k, [])))
    i = sorted(g["images"], key=lambda k: -sum(b["kind"] == "defect" for b in g["boxes"][k]))[1]   # anh day vet thu 2 (18 vet, 7 nhap)
    im = Image.open(E.image_path(mf, i)).convert("RGB")
    x0, y0, x1, y1 = [int(v) for v in cr[i]]
    pad = 40
    x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
    fig, ax = plt.subplots(figsize=(10, 4.5) if (x1 - x0) > (y1 - y0) else (5, 8))
    ax.imshow(np.asarray(im)[y0:y1, x0:x1])
    from matplotlib.patches import Rectangle
    for b in g["boxes"][i]:
        if b["kind"] != "defect":
            continue
        hit = any(s0.touch(p["box"], b["bbox"]) for p in N3.get(i, []))
        x, y, w, h = b["bbox"]
        ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, lw=1.6, ec=COL["N1-P0"] if hit else COL["N1-P1"]))
        ax.text(x - x0, y - y0 - 2, b["lop"], fontsize=6, color="#ffffff", bbox=dict(fc=COL["N1-P0"] if hit else COL["N1-P1"], ec="none", pad=0.6))
    for p in N3.get(i, []):
        x, y, w, h = p["box"]
        ax.add_patch(Rectangle((x - x0, y - y0), w, h, fill=False, lw=1.2, ec="#ffffff", ls="--"))
    ax.set_xticks([])
    ax.set_yticks([])
    nv = sum(b["kind"] == "defect" for b in g["boxes"][i])
    nh = sum(any(s0.touch(p["box"], b["bbox"]) for p in N3.get(i, [])) for b in g["boxes"][i] if b["kind"] == "defect")
    ax.set_title(f"Ví dụ 1 ảnh GT3: {nv} vết · {len(N3.get(i, []))} nháp N3 · tìm ra {nh}", loc="left", fontsize=11, color=INK, fontweight="bold")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=COL["N1-P0"], lw=2, label="vết Andy — được nháp chạm"),
                       Line2D([], [], color=COL["N1-P1"], lw=2, label="vết Andy — bị sót"),
                       Line2D([], [], color=INK2, lw=1.5, ls="--", label="nháp N3 (viền trắng nét đứt)")],
              fontsize=8, frameon=True, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    fig.tight_layout()
    _save(fig, "fig6_vi_du_anh.png")
    return i


def main():
    sc = E._read(E.RES / "score.json")
    phu = E._read(E.RES / "phu_bo_mold.json")
    tk = E._read(E.RES / "tong_ket_dung_sai.json")
    e = e10()
    print(json.dumps({s: (v["precision"], v["recall"], v["f1"]) for s, v in e.items()}))
    fig_box(sc, phu, e)
    fig_heat(tk)
    fig_cover()
    fig_names(sc)
    fig_funnel(sc)
    print("anh vi du:", fig_example())


if __name__ == "__main__":
    main()
