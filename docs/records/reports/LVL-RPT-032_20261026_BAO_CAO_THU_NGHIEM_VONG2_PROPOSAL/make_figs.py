"""LVL-RPT-032 — hinh bao cao toan qua trinh thu nghiem vong 2 (Andy #1842). CHI DOC tep ket qua da luu — khong goi model / API.
Nguon: EXP-053 results/score.json · RPT-031 match11.json / gpt_cap.json · runs/LVL-EXP-053/n1_p*.json · EXP-055 results/heatmap_diag.json ·
       EXP-056 results/score_valid.json + runs/LVL-EXP-056/preds_*_valid.json + models/*/metrics.csv · manifest VALID khoa.
Bang mau: dataviz reference categorical 1-4 (#2a78d6 · #eb6834 · #1baf7a · #eda100) — validator light ALL PASS; contrast WARN
aqua / vang (2,7 / 2,1:1) -> moi cot co so ghi truc tiep + bang so trong README (relief). Hinh tinh (Word / PNG) -> khong co hover.
  python docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/make_figs.py"""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
FIG = HERE / "figs"
E53 = ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"
E55 = ROOT / "experiments" / "LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4"
E56 = ROOT / "experiments" / "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2"
R31 = ROOT / "docs" / "records" / "reports" / "LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0"
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, GRID, SURF, MUTE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb", "#b8b6b0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _ax(ax, title, sub=None):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=11.5, color=INK, fontweight="bold", pad=24 if sub else 8)
    if sub:
        ax.text(0, 1.025, sub, transform=ax.transAxes, fontsize=8.5, color=INK2)


def _save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.patch.set_facecolor(SURF)
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("hinh", name)


def _bars(ax, x, vals, w, color, lab):
    b = ax.bar(x, vals, w, color=color, edgecolor=SURF, linewidth=2, label=lab, zorder=3)
    for r, v in zip(b, vals):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.012, f"{v:.2f}".replace(".", ","), ha="center", va="bottom", fontsize=8, color=INK,
                bbox=dict(fc=SURF, ec="none", pad=0.6), zorder=4)
    return b


# ----------------------------------------------------------------------------- 1. luong du lieu
def fig1_luong():
    fig, ax = plt.subplots(figsize=(12, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    fig.patch.set_facecolor(SURF)

    def box(x, y, w, h, t, c, fill="#ffffff"):
        ax.add_patch(mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fill, ec=c, lw=1.6))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.2, color=INK, wrap=True)

    def arr(x1, y1, x2, y2, c=INK2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2))
    ax.text(0.1, 5.75, "Luồng dữ liệu vòng 1 → vòng 2 (V0) — ảnh nào vào bước nào", fontsize=11.5, fontweight="bold", color=INK)
    box(0.1, 4.2, 2.6, 1.1, "GT3 v1.3 (gold_dev)\n24 ảnh · 254 vết + 7 bóng\nđóng băng d4150b19", C2)
    box(0.1, 2.6, 2.6, 1.1, "Lô tăng mẫu task 41/42\n60 ảnh train_fit · 459 box\nnhãn ĐẦY ĐỦ (v1.5)", C1)
    box(0.1, 1.0, 2.6, 1.1, "Ảnh mẫu cũ task 35 + 39\n53 ảnh train_fit · 220 box\nTHIẾU mold → task 44", MUTE)
    box(3.4, 4.2, 2.6, 1.1, "EXP-053 lần A (25/10)\nGPT P0/P1 · bản đồ N2 · N3\nchấm GT3 (một lần)", C2)
    box(3.4, 2.6, 2.6, 1.1, "Manifest VALID khoá\ntách theo VIDEO · seed\nsha 52f1a1e1", C1)
    box(3.4, 1.0, 2.6, 1.1, "Ảnh mẫu gọi tên\nA-mới 112 ảnh / 679 box\n(không VALID / train / kho)", MUTE)
    box(6.7, 4.2, 2.4, 1.1, "RPT-031 · EXP-055 bước 0\nchấm lại dữ liệu đã lưu\nGT3 = CHẨN ĐOÁN", C2)
    box(6.7, 3.15, 2.4, 0.85, "VALID 15 ảnh · 3 video\n172 vết (chọn cấu hình)", C3)
    box(6.7, 2.05, 2.4, 0.85, "TRAIN 45 ảnh · 10 video\n266 vết (học)", C1)
    box(9.6, 2.6, 2.3, 1.4, "EXP-056 RF-DETR 2 × 2\ntrain = 45 · chấm VALID\nGT3: chưa (chấm 1 lần\nsau khi khoá)", C4)
    arr(2.7, 4.75, 3.4, 4.75)
    arr(2.7, 3.15, 3.4, 3.15)
    arr(2.7, 1.55, 3.4, 1.55)
    arr(6.0, 4.75, 6.7, 4.75)
    arr(6.0, 3.3, 6.7, 3.55)
    arr(6.0, 3.0, 6.7, 2.5)
    arr(9.1, 3.55, 9.6, 3.4)
    arr(9.1, 2.5, 9.6, 3.0)
    ax.text(0.1, 0.35, "Luật: GT3 không train / không ảnh mẫu / không chọn cấu hình · train ↔ VALID không chung video · ảnh thiếu nhãn không vào VALID / train / kho",
            fontsize=8.2, color=INK2)
    _save(fig, "fig1_luong_du_lieu.png")


# ----------------------------------------------------------------------------- 2. EXP-053 GT3
def fig2_exp053():
    m = _read(R31 / "match11.json")
    e10 = _read(E53 / "results" / "e10_iou05.json") if (E53 / "results" / "e10_iou05.json").exists() else None
    srcs = ["N1-P0", "N1-P1", "N2", "N3"]
    name = ["GPT P0", "GPT P1", "Bản đồ N2", "N3 gộp"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    x = np.arange(len(srcs))
    w = 0.38
    ax = axs[0]
    _ax(ax, "Precision: ghép một–nhiều phóng đại", "GT3 v1.3 · 24 ảnh · 254 vết (RPT-031 §18, V0)")
    _bars(ax, x - w / 2, [m[s]["mot_nhieu"]["p"] for s in srcs], w, MUTE, "một–nhiều (coverage)")
    _bars(ax, x + w / 2, [m[s]["mot_mot"]["p"] for s in srcs], w, C1, "1–1 (số chính vòng 2)")
    ax.set_xticks(x, name)
    ax.set_ylim(0, 1.15)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax = axs[1]
    _ax(ax, "Recall: mọi nguồn ≤ 0,23", "cùng thước — recall gần như không đổi khi đổi cách ghép")
    _bars(ax, x - w / 2, [m[s]["mot_nhieu"]["r"] for s in srcs], w, MUTE, "một–nhiều")
    _bars(ax, x + w / 2, [m[s]["mot_mot"]["r"] for s in srcs], w, C1, "1–1")
    ax.set_xticks(x, name)
    ax.set_ylim(0, 0.6)
    ax.axhline(0.55, color=C2, lw=1.2, ls="--")
    ax.text(3.45, 0.565, "mục tiêu R@10 0,55 (QĐ 143)", ha="right", fontsize=8, color=INK2)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, "fig2_exp053_gt3.png")
    return e10


# ----------------------------------------------------------------------------- 3. tran mem GPT
def fig3_gpt_cap():
    sys.path.insert(0, str(E53))
    import exp053 as X
    g = X.thuoc("chinh")
    ids = g["images"]
    nv = [sum(1 for b in g["boxes"][i] if b["kind"] == "defect") for i in ids]
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    _ax(ax, "GPT trả ~2 box / ảnh bất kể ảnh có bao nhiêu vết", "mỗi chấm = 1 ảnh GT3 (EXP-053 lần A, V0) · đường chéo = số box bằng số vết")
    for s, c, mk, lab in (("N1-P0", C1, "o", "GPT P0"), ("N1-P1", C2, "s", "GPT P1")):
        P = X.load_source(s)
        nb = [len(P.get(i, [])) for i in ids]
        jit = (np.arange(len(ids)) % 3 - 1) * 0.12
        ax.scatter(np.array(nv) + jit, nb, s=46, c=c, marker=mk, edgecolors=SURF, linewidths=1.5, label=lab, zorder=3)
    lim = max(nv) + 1
    ax.plot([0, lim], [0, lim], color=MUTE, lw=1, ls="--", zorder=1)
    ax.set_xlabel("số vết Andy vẽ trên ảnh", color=INK2)
    ax.set_ylabel("số box GPT trả về", color=INK2)
    ax.set_xlim(0, lim)
    ax.set_ylim(-0.5, lim)
    ax.legend(frameon=False, fontsize=8)
    _save(fig, "fig3_gpt_tran_mem.png")


# ----------------------------------------------------------------------------- 4. heatmap
def fig4_heatmap():
    d = _read(E55 / "results" / "heatmap_diag.json")["nguon"]
    cls = ["mold", "deposit", "crushed", "long_scratch"]
    fig, ax = plt.subplots(figsize=(8, 4))
    _ax(ax, "Bản đồ bất thường không phân biệt mold / deposit với cáp lành", "AUROC ô trong box vs ô cáp lành · 24 ảnh GT3 (chẩn đoán) · EXP-055 bước 0, V0")
    x = np.arange(len(cls))
    w = 0.36
    _bars(ax, x - w / 2, [d["S4"]["by_class"][c]["auroc"] for c in cls], w, C1, "S4 PatchCore (kho B0)")
    _bars(ax, x + w / 2, [d["S5"]["by_class"][c]["auroc"] for c in cls], w, C3, "S5 AnomalyCLIP")
    ax.axhline(0.5, color=INK2, lw=1, ls=":")
    ax.axhline(0.6, color=C2, lw=1.2, ls="--")
    ax.text(3.5, 0.505, "0,5 = đoán", ha="right", fontsize=8, color=INK2)
    ax.text(3.5, 0.605, "0,6 = ngưỡng đọc (ghi trước)", ha="right", fontsize=8, color=INK2)
    ax.set_xticks(x, [f"{c}\n({d['S4']['by_class'][c]['n_box']} box)" for c in cls])
    ax.set_ylim(0.3, 0.9)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, "fig4_heatmap_auroc.png")


# ----------------------------------------------------------------------------- 5-8. EXP-056
ARMS = ["R0-full", "R1-full", "R0-tile", "R1-tile"]
ANAME = {"R0-full": "1 lớp · cả ảnh", "R1-full": "6 lớp · cả ảnh", "R0-tile": "1 lớp · ô dải cáp", "R1-tile": "6 lớp · ô dải cáp"}
ACOL = {"R0-full": MUTE, "R1-full": C4, "R0-tile": C1, "R1-tile": C2}


def _s56():
    return _read(E56 / "results" / "score_valid.json")


def fig5_2x2():
    s = _s56()["score"]
    met = [("r", "R@10"), ("p", "Precision"), ("f1", "F1@10")]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    _ax(ax, "RF-DETR 2 × 2 trên VALID: ô dải cáp là tác dụng chính", "VALID 15 ảnh / 3 video / 172 vết · ghép tâm 1–1 · K = 10 · low-data pilot (45 ảnh train) · V0")
    x = np.arange(len(met))
    w = 0.2
    for k, a in enumerate(ARMS):
        _bars(ax, x + (k - 1.5) * w, [s[a]["main"][m] for m, _ in met], w, ACOL[a], ANAME[a])
    ax.axhline(0.55, color=INK2, lw=1, ls="--", xmin=0.02, xmax=0.32)
    ax.text(-0.42, 0.565, "mục tiêu R 0,55", fontsize=8, color=INK2)
    ax.axhline(0.60, color=INK2, lw=1, ls="--", xmin=0.69, xmax=0.98)
    ax.text(2.42, 0.615, "mục tiêu F1 0,60", fontsize=8, color=INK2, ha="right")
    ax.set_xticks(x, [n for _, n in met])
    ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper left")
    _save(fig, "fig5_rfdetr_2x2.png")


def fig6_curve():
    s = _s56()["score"]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    _ax(ax, "Recall theo số nháp / ảnh (R@1…10)", "VALID · ghép tâm 1–1 · nháp xếp theo điểm RF-DETR")
    ks = list(range(1, 11))
    for a in ARMS:
        c = s[a]["curve"]
        r = [c[str(k)]["r"] if str(k) in c else c[k]["r"] for k in ks]
        ax.plot(ks, r, color=ACOL[a], lw=2, marker="o", ms=5, mec=SURF, mew=1.5, label=ANAME[a], zorder=3)
        ax.text(10.15, r[-1], f"{r[-1]:.2f}".replace(".", ","), va="center", fontsize=8, color=INK)
    ax.axhline(0.55, color=INK2, lw=1, ls="--")
    ax.text(1, 0.565, "mục tiêu 0,55", fontsize=8, color=INK2)
    ax.set_xlabel("số nháp tối đa / ảnh (K)", color=INK2)
    ax.set_ylabel("recall", color=INK2)
    ax.set_xticks(ks)
    ax.set_ylim(0, 0.7)
    ax.set_xlim(0.6, 10.9)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, "fig6_recall_theo_k.png")


def fig7_class_width():
    s = _s56()["score"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    cls = ["mold", "crushed", "long_scratch", "deposit"]
    ax = axs[0]
    _ax(ax, "Recall theo lớp (VALID)", "deposit chỉ 10 vết · discoloration 1 vết = NOT_EVALUABLE")
    x = np.arange(len(cls))
    w = 0.38
    for k, a in enumerate(("R0-full", "R1-tile")):
        _bars(ax, x + (k - 0.5) * w, [s[a]["recall_by_class"][c]["r"] for c in cls], w, ACOL[a], ANAME[a])
    ax.set_xticks(x, [f"{c}\n({s['R1-tile']['recall_by_class'][c]['n']} vết)" for c in cls])
    ax.set_ylim(0, 0.85)
    ax.legend(frameon=False, fontsize=8)
    ax = axs[1]
    wb = ["0-13", "13-19", "19-inf"]
    _ax(ax, "Recall theo bề rộng vết (cạnh ngắn, px)", "vết mảnh ≤ 13 px: 0,04 → 0,53")
    x = np.arange(len(wb))
    for k, a in enumerate(("R0-full", "R1-tile")):
        _bars(ax, x + (k - 0.5) * w, [s[a]["recall_by_width"][b]["r"] for b in wb], w, ACOL[a], ANAME[a])
    ax.set_xticks(x, [f"{b.replace('-inf', '+').replace('-', '–')} px\n({s['R1-tile']['recall_by_width'][b]['n']} vết)" for b in wb])
    ax.set_ylim(0, 0.85)
    ax.legend(frameon=False, fontsize=8)
    _save(fig, "fig7_lop_be_rong.png")


def fig8_video_curve():
    d = _s56()
    s = d["score"]
    import valid_selection as vs
    from lvl import stage0_e2e as s0
    v = vs.load()
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    ax = axs[0]
    _ax(ax, "Recall@10 theo từng video VALID", "luật 2b: cùng chiều ≥ 2 / 3 video — R0-tile, R1-tile tốt hơn mốc ở 3 / 3")
    vids = v["valid_videos"]
    for k, a in enumerate(ARMS):
        per = s0.score_at_k(_read(ROOT / "runs" / "LVL-EXP-056" / f"preds_{a}_valid.json")["preds"],
                            s0.gt_from_labels(_read(ROOT / "projects/linevue/data/labels/m0_rare_labels.json")["labels"],
                                              __import__("yaml").safe_load((ROOT / "configs/projects/linevue.project.yaml").read_text(encoding="utf-8")),
                                              images=v["valid"]), {i: v["units"][i] for i in v["valid"]}, n_boot=10)
        rows = per["per_image"]
        rv = []
        for u in vids:
            ims = [i for i in v["valid"] if v["units"][i] == u]
            tp, gn = sum(rows[i]["tp"] for i in ims), sum(rows[i]["g_n"] for i in ims)
            rv.append(tp / gn)
        ax.plot(range(len(vids)), rv, color=ACOL[a], lw=2, marker="o", ms=7, mec=SURF, mew=1.5, label=ANAME[a], zorder=3)
    ax.set_xticks(range(len(vids)), [f"{u}\n({sum(1 for i in v['valid'] if v['units'][i] == u)} ảnh)" for u in vids])
    ax.set_ylim(0, 0.8)
    ax.set_ylabel("recall@10", color=INK2)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax = axs[1]
    _ax(ax, "Đường học R1-tile: 50 % → 100 % video train", "24 ảnh / 5 video → 45 ảnh / 10 video · tập nhỏ, nhiễu")
    a50, a100 = s["R1-tile_f50"]["main"], s["R1-tile"]["main"]
    xs = np.arange(3)
    w = 0.38
    _bars(ax, xs - w / 2, [a50["r"], a50["p"], a50["f1"]], w, MUTE, "50 % (24 ảnh)")
    _bars(ax, xs + w / 2, [a100["r"], a100["p"], a100["f1"]], w, C2, "100 % (45 ảnh)")
    ax.set_xticks(xs, ["R@10", "Precision", "F1@10"])
    ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, "fig8_video_duong_hoc.png")


def fig9_map():
    fig, ax = plt.subplots(figsize=(8, 4))
    _ax(ax, "val mAP50 khi train (thước COCO) — thấp dù recall ghép tâm cao", "mAP chấm IoU chặt + đúng lớp → không hợp box mảnh DEC-001 (CA-051) · chỉ dùng chẩn đoán train")
    for a in ARMS:
        rows = [r for r in csv.DictReader((ROOT / "runs" / "LVL-EXP-056" / "models" / a / "metrics.csv").open()) if r.get("val/mAP_50")]
        ax.plot([int(r["epoch"]) for r in rows], [float(r["val/mAP_50"]) for r in rows], color=ACOL[a], lw=2, label=ANAME[a])
    ax.set_xlabel("epoch", color=INK2)
    ax.set_ylabel("val mAP50", color=INK2)
    ax.legend(frameon=False, fontsize=8)
    _save(fig, "fig9_val_map50.png")


def fig10_examples():
    from PIL import Image
    import valid_selection as vs
    v = vs.load()
    mf = {r["image_id"]: r for r in _read(ROOT / "projects/linevue/split/v4/manifest.json")}
    lab = _read(ROOT / "projects/linevue/data/labels/m0_rare_labels.json")["labels"]
    pr = _read(ROOT / "runs" / "LVL-EXP-056" / "preds_R1-tile_valid.json")["preds"]
    p0 = _read(ROOT / "runs" / "LVL-EXP-056" / "preds_R0-full_valid.json")["preds"]
    vids = v["valid_videos"]
    pick = []
    for u in vids:                                                     # anh nhieu vet nhat moi video (tat dinh)
        ims = [i for i in v["valid"] if v["units"][i] == u]
        pick.append(max(ims, key=lambda i: (len(lab[i]), i)))
    import exp056 as E6
    cr = E6.crops()
    fig, axs = plt.subplots(1, len(pick), figsize=(4.0 * len(pick), 9.5))
    for ax, i in zip(np.atleast_1d(axs), pick):
        im = Image.open(ROOT / "data/clean/LineVue_v1" / mf[i]["path"]).convert("RGB")
        ax.imshow(im)
        x0, y0, x1, y1 = cr[i]                                          # phong vao dai cap (+ le 60 px) cho de nhin vet manh
        ax.set_xlim(max(0, x0 - 60), min(im.size[0], x1 + 60))
        ax.set_ylim(min(im.size[1], y1 + 10), max(0, y0 - 10))
        for b in lab[i]:
            if b.get("lop") in ("shadow", "bong_ram", "ignore"):
                continue
            x, y, w, h = b["bbox"]
            ax.add_patch(mpatches.Rectangle((x, y), w, h, fill=False, ec="#ffffff", lw=1.2))
        for q in pr[i]:
            x, y, w, h = q["box"]
            ax.add_patch(mpatches.Rectangle((x, y), w, h, fill=False, ec=C2, lw=1.6))
        for q in p0[i]:
            x, y, w, h = q["box"]
            ax.add_patch(mpatches.Rectangle((x, y), w, h, fill=False, ec=C1, lw=1.2, ls="--"))
        n = len([b for b in lab[i] if b.get("lop") not in ("shadow", "bong_ram", "ignore")])
        ax.set_title(f"{v['units'][i]} · {n} vết", fontsize=9, color=INK)
        ax.axis("off")
    hand = [mpatches.Patch(fc="none", ec="#9a9893", label="box Andy (trắng)"), mpatches.Patch(fc="none", ec=C2, label="R1-tile (6 lớp · ô)"),
            mpatches.Patch(fc="none", ec=C1, ls="--", label="R0-full (1 lớp · cả ảnh)")]
    fig.legend(handles=hand, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle("Ví dụ ảnh VALID (ảnh nhiều vết nhất mỗi video — chọn tất định, không chọn theo kết quả)", x=0.01, ha="left",
                 fontsize=11.5, fontweight="bold", color=INK)
    _save(fig, "fig10_vi_du_valid.png")


def fig11_sensitivity():
    """Phan tich do nhay (CHON SAU KHI XEM — chi mo ta): bo box co canh ngan >= 0,8 be rong dai cap ("ca dai"); khong box Andy nao
    > 0,51. Ghi results/sensitivity_box_ca_dai.json."""
    sys.path.insert(0, str(E56))
    import exp056 as E6
    import valid_selection as vs
    from lvl import stage0_e2e as s0
    v = vs.load()
    cr = E6.crops()
    gt = E6.gt_of(v["valid"], E6.labels())
    u = {i: v["units"][i] for i in v["valid"]}

    def frac(i, b):
        x0, y0, x1, y1 = cr[i]
        return min(b[2], b[3]) / min(x1 - x0, y1 - y0)
    andy = [frac(i, b["bbox"]) for i in v["valid"] for b in gt["boxes"][i] if b["kind"] == "defect"]
    out = {"nguong": 0.8, "andy_max_frac": round(max(andy), 3), "andy_median_frac": round(float(np.median(andy)), 3), "arms": {}}
    for a in ARMS:
        P = _read(ROOT / "runs" / "LVL-EXP-056" / f"preds_{a}_valid.json")["preds"]
        big = sum(1 for i, L in P.items() for p in L if frac(i, p["box"]) >= 0.8)
        n = sum(len(L) for L in P.values())
        P2 = {i: [p for p in L if frac(i, p["box"]) < 0.8] for i, L in P.items()}
        r0 = s0.score_at_k(P, gt, u, n_boot=10)["main"]
        r1 = s0.score_at_k(P2, gt, u, n_boot=10)["main"]
        out["arms"][a] = {"n_box": n, "box_ca_dai": big, "goc": {k: r0[k] for k in ("r", "p", "f1")}, "bo_ca_dai": {k: r1[k] for k in ("r", "p", "f1")}}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "sensitivity_box_ca_dai.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(10, 4.2))
    _ax(ax, "Độ nhạy: bỏ box rộng gần cả dải cáp (cạnh ngắn ≥ 0,8 bề rộng dải)",
        f"không box Andy nào > {out['andy_max_frac']:.2f} bề rộng dải · chọn SAU khi xem → chỉ mô tả · R@10 VALID".replace(".", ","))
    x = np.arange(len(ARMS))
    w = 0.38
    _bars(ax, x - w / 2, [out["arms"][a]["goc"]["r"] for a in ARMS], w, MUTE, "gốc (số đã báo)")
    _bars(ax, x + w / 2, [out["arms"][a]["bo_ca_dai"]["r"] for a in ARMS], w, C1, "bỏ box cả dải")
    ax.set_xticks(x, [f"{ANAME[a]}\n({out['arms'][a]['box_ca_dai']} / {out['arms'][a]['n_box']} box cả dải)" for a in ARMS])
    ax.set_ylim(0, 0.7)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, "fig11_do_nhay_box_ca_dai.png")


if __name__ == "__main__":
    fig11_sensitivity()
    fig1_luong()
    fig2_exp053()
    fig3_gpt_cap()
    fig4_heatmap()
    fig5_2x2()
    fig6_curve()
    fig7_class_width()
    fig8_video_curve()
    fig9_map()
    fig10_examples()
