"""Hinh bao cao LVL-EXP-021: (1) ROC S1 "mat" Qwen + kNN, cung cac diem Qwen hoi bang chu (EXP-017 / 018);
(2) anh vi du heatmap + vung (point + OBB heatmap, OBB mask SAM 3, ten Qwen), ghi ten tep goc.
Chay: python experiments/LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/fig_exp021.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-021"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
C_S1, C_QWEN = "#2a78d6", "#8a8984"


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5)


def qwen_text_points():
    out = []
    for s in json.loads((ROOT / "experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/results/summary_train_dev.json").read_text(encoding="utf-8")):
        if s["form"] == "point":
            il = s["image_level"]
            out.append((f"EXP-017 P0 {s['model'][-2:].upper()}", il["false_alarm_rate_good"], il["recall"]))
    for pk in ("P1_khach", "P2_mo"):
        il = json.loads((ROOT / f"experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/results/metrics_train_dev_{pk}_qwen3vl_2b.json").read_text(encoding="utf-8"))["image_level"]
        out.append((f"EXP-018 {pk[:2]} 2B", il["fpr"], il["tpr"]))
    return out


def fig_roc(m, d):
    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    fpr, tpr, _ = roc_curve([r["label"] == "anomaly" for r in d], [r["score_knn"] for r in d])
    s = m["S1_qwen_knn"]
    ax.plot(fpr, tpr, color=C_S1, lw=2, label=f"S1 \"mắt\" Qwen 2B + kNN — AUROC {s['auroc']:.2f} (KTC {s['auroc_ci95_group'][0]:.2f}–{s['auroc_ci95_group'][1]:.2f})")
    for name, x, y in qwen_text_points():
        ax.scatter([x], [y], s=40, color=C_QWEN, zorder=3)
        ax.annotate(name, (x, y), xytext=(5, -9), textcoords="offset points", fontsize=6.5, color=INK2)
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.04)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR)", fontsize=9, color=INK2)
    ax.set_title("EXP-021 trên LineVue train_dev (296 ảnh)\nđường = Phương án B (\"mắt\" Qwen so với ảnh tốt) · chấm xám = Qwen hỏi bằng chữ",
                 fontsize=8.8, color=INK, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    _clean(ax)
    fig.tight_layout(); fig.savefig(FIGS / "fig1_roc.png", facecolor=SURFACE); plt.close(fig)


def fig_examples(d):
    H = np.load(RUNS / "heat_train_dev.npz")
    an = sorted([r for r in d if r["label"] == "anomaly"], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d if r["label"] == "good"], key=lambda r: -r["score_knn"])
    with_reg = [r for r in an if r["regions"]][:2] + [r for r in gd if r["regions"]][:2]
    pick = [("ảnh lỗi điểm cao nhất", an[0]), ("ảnh lỗi điểm thấp nhất", an[-1]), ("ảnh tốt điểm cao nhất", gd[0]), ("ảnh tốt điểm thấp nhất", gd[-1])]
    pick += [("ảnh lỗi có vùng" if r["label"] == "anomaly" else "ảnh tốt có vùng", r) for r in with_reg]
    allv = np.concatenate([H[k].ravel() for k in H.files])
    lo, hi = float(np.percentile(allv, 50)), float(np.percentile(allv, 99.9))
    cmap = plt.get_cmap("inferno")
    fig, axs = plt.subplots(2, 4, figsize=(16, 6.9), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for ax, (title, r) in zip(axs.flat, pick):
        im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
        h = H[r["image_id"]]
        hm = Image.fromarray((cmap(np.clip((h - lo) / (hi - lo), 0, 1))[:, :, :3] * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
        im = Image.blend(im, hm, 0.4)
        dr = ImageDraw.Draw(im)
        names = []
        for g in r["regions"]:
            if g["obb"]:
                dr.polygon([tuple(p) for p in g["obb"]], outline=(0, 255, 120), width=6)
            if g.get("sam3") and g["sam3"]["obb"]:
                dr.polygon([tuple(p) for p in g["sam3"]["obb"]], outline=(0, 200, 255), width=6)
            x, y = g["point"]
            dr.ellipse([x - 18, y - 18, x + 18, y + 18], outline=(255, 255, 255), width=6)
            if g.get("qwen_name"):
                names.append(g["qwen_name"])
        im.thumbnail((640, 360))
        ax.imshow(im); ax.axis("off")
        ax.set_title(f"{title} · {'báo lỗi' if r['flag_knn'] else 'không báo'} · điểm {r['score_knn']:.3f}"
                     f"{' · Qwen: ' + ', '.join(names) if names else ''}\nnhãn khách: {r['label']} · {r['run']} f{r['frame']}\n{Path(r['path']).name}",
                     fontsize=6.2, color=INK)
    fig.suptitle("EXP-021 — màu nóng = ô khác ảnh tốt nhiều (lưới ô Qwen 42 × 23); vòng trắng = point; xanh lá = OBB heatmap; xanh dương = OBB mask SAM 3",
                 fontsize=9.2, color=INK, x=0.01, ha="left")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.02, wspace=0.05, hspace=0.5)
    fig.savefig(FIGS / "fig2_examples_heat_point_obb.png", facecolor=SURFACE); plt.close(fig)


def fig_heat_panels(d):
    """v1.5 (Andy tin #659): heatmap RIENG co thang mau — moi hang: anh goc | heatmap (diem o = 1 - cos) | phu + vung."""
    H = np.load(RUNS / "heat_train_dev.npz")
    an = sorted([r for r in d if r["label"] == "anomaly" and r["run"].startswith("inspection")], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d if r["label"] == "good" and r["run"].startswith("inspection")], key=lambda r: -r["score_knn"])
    rows = [("ảnh LỖI điểm cao nhất", an[0]), ("ảnh LỖI điểm trung vị", an[len(an) // 2]),
            ("ảnh TỐT điểm cao nhất", gd[0]), ("ảnh TỐT điểm trung vị", gd[len(gd) // 2])]
    vmin = float(min(H[r["image_id"]].min() for _, r in rows)); vmax = float(max(H[r["image_id"]].max() for _, r in rows))
    fig, axs = plt.subplots(len(rows), 3, figsize=(15, 3.1 * len(rows)), dpi=150, gridspec_kw={"width_ratios": [1, 1.08, 1]})
    fig.patch.set_facecolor(SURFACE)
    for (title, r), (a0, a1, a2) in zip(rows, axs):
        im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
        h = H[r["image_id"]]
        a0.imshow(im); a0.axis("off")
        a0.set_title(f"{title} · điểm ảnh {r['score_knn']:.3f}\n{r['run']} f{r['frame']} · {Path(r['path']).name}", fontsize=6.6, color=INK, loc="left")
        hm = a1.imshow(h, cmap="inferno", vmin=vmin, vmax=vmax, interpolation="nearest", aspect="auto")
        a1.set_title(f"heatmap {h.shape[1]} × {h.shape[0]} ô (1 − cos tới ô ảnh tốt gần nhất)", fontsize=6.6, color=INK, loc="left")
        a1.set_xticks([]); a1.set_yticks([])
        fig.colorbar(hm, ax=a1, fraction=0.035, pad=0.02).ax.tick_params(labelsize=6)
        hmap = Image.fromarray((plt.get_cmap("inferno")(np.clip((h - vmin) / (vmax - vmin), 0, 1))[:, :, :3] * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
        ov = Image.blend(im, hmap, 0.5)
        dr = ImageDraw.Draw(ov)
        for g in r["regions"]:
            if g["obb"]:
                dr.polygon([tuple(p) for p in g["obb"]], outline=(0, 255, 120), width=6)
            x, y = g["point"]
            dr.ellipse([x - 18, y - 18, x + 18, y + 18], outline=(255, 255, 255), width=6)
        a2.imshow(ov); a2.axis("off")
        a2.set_title(f"phủ 50 % + vùng ({len(r['regions'])} vùng; xanh lá = OBB, trắng = point)", fontsize=6.6, color=INK, loc="left")
    fig.suptitle("EXP-021 — heatmap \"mắt\" Qwen 2B so với 586 ảnh tốt: ô càng sáng càng khác ảnh tốt (cùng thang màu cho 4 hàng)",
                 fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(FIGS / "fig3_heatmap_panels.png", facecolor=SURFACE); plt.close(fig)


def fig_why_crop(d):
    """v1.6 (Andy tin #660–#662): vi sao phai crop — anh rung idx001134 (anh loi diem cao nhat): 3 vung = tan cay, khong tren cap;
    anh dat insp_04 f12331 (anh loi diem thap nhat): heatmap tim deu, khong vung."""
    H = np.load(RUNS / "heat_train_dev.npz")
    by = {r["image_id"]: r for r in d}
    forest = next(r for k, r in by.items() if k.endswith("idx001134_001134"))
    soil = next(r for k, r in by.items() if k.endswith("f00012331_001013"))
    cmap = plt.get_cmap("inferno")
    allv = np.concatenate([H[forest["image_id"]].ravel(), H[soil["image_id"]].ravel()])
    lo, hi = float(np.percentile(allv, 50)), float(allv.max())

    def overlay(r, label_regions):
        im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
        h = H[r["image_id"]]
        hm = Image.fromarray((cmap(np.clip((h - lo) / (hi - lo), 0, 1))[:, :, :3] * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
        ov = Image.blend(im, hm, 0.45)
        dr = ImageDraw.Draw(ov)
        if label_regions:
            for k, g in enumerate(sorted(r["regions"], key=lambda g: (g["point"][0] > im.width / 2, g["point"][1])), 1):
                x, y = g["point"]
                dr.ellipse([x - 60, y - 60, x + 60, y + 60], outline=(255, 40, 40), width=8)
                dr.text((x - 95, y - 110), f"R{k}", fill=(255, 40, 40), font_size=60)
        return im, ov

    fig, axs = plt.subplots(2, 4, figsize=(17, 7.6), dpi=150, gridspec_kw={"width_ratios": [1.6, 1, 1, 1]})
    fig.patch.set_facecolor(SURFACE)
    im, ov = overlay(forest, True)
    axs[0][0].imshow(ov); axs[0][0].axis("off")
    axs[0][0].set_title(f"ẢNH LỖI điểm cao nhất ({forest['score_knn']:.3f}, báo lỗi) — cáp đi trên RỪNG\n{Path(forest['path']).name}", fontsize=7, color=INK, loc="left")
    regs = sorted(forest["regions"], key=lambda g: (g["point"][0] > im.width / 2, g["point"][1]))
    for k, (ax, g) in enumerate(zip(axs[0][1:], regs), 1):
        x, y = g["point"]
        ax.imshow(im.crop((max(0, x - 180), max(0, y - 180), min(im.width, x + 180), min(im.height, y + 180)))); ax.axis("off")
        ax.set_title(f"R{k} phóng to · point ({x}, {y}) · điểm vùng {g['score']:.3f}\n= TÁN CÂY, không phải cáp · Qwen: {g.get('qwen_name') or '—'}",
                     fontsize=7, color=INK, loc="left")
    im2, ov2 = overlay(soil, False)
    axs[1][0].imshow(ov2); axs[1][0].axis("off")
    axs[1][0].set_title(f"ẢNH LỖI điểm thấp nhất ({soil['score_knn']:.3f}, KHÔNG báo — FN) — cáp đi trên NỀN ĐẤT\n{Path(soil['path']).name}", fontsize=7, color=INK, loc="left")
    axs[1][1].imshow(im2); axs[1][1].axis("off"); axs[1][1].set_title("ảnh gốc (không phủ)", fontsize=7, color=INK, loc="left")
    hmap = axs[1][2].imshow(H[soil["image_id"]], cmap="inferno", vmin=lo, vmax=hi, interpolation="nearest", aspect="auto")
    axs[1][2].set_xticks([]); axs[1][2].set_yticks([])
    axs[1][2].set_title("heatmap ảnh đất: gần như tím đều (giống ảnh tốt)", fontsize=7, color=INK, loc="left")
    fig.colorbar(hmap, ax=axs[1][2], fraction=0.04).ax.tick_params(labelsize=6)
    hm1 = axs[1][3].imshow(H[forest["image_id"]], cmap="inferno", vmin=lo, vmax=hi, interpolation="nearest", aspect="auto")
    axs[1][3].set_xticks([]); axs[1][3].set_yticks([])
    axs[1][3].set_title("heatmap ảnh rừng: vàng ở tán cây, cột cáp không sáng", fontsize=7, color=INK, loc="left")
    fig.colorbar(hm1, ax=axs[1][3], fraction=0.04).ax.tick_params(labelsize=6)
    fig.suptitle("Vì sao phải crop cáp: \"mắt\" Qwen + so với ảnh tốt đo ĐỘ LẠ CỦA CẢNH (rừng lạ → điểm cao; đất quen → điểm thấp), không đo lỗi trên cáp",
                 fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(FIGS / "fig4_why_crop_forest_vs_soil.png", facecolor=SURFACE); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    m = json.loads((RES / "metrics_train_dev.json").read_text(encoding="utf-8"))
    d = [json.loads(l) for l in (RES / "drafts_train_dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    fig_roc(m, d); fig_examples(d); fig_heat_panels(d); fig_why_crop(d)
    print(sorted(p.name for p in FIGS.iterdir()))
