"""Hinh bao cao LVL-EXP-017: (1) TPR vs FPR 4 cau hinh + duong doan mo; (2) recall / bao nham theo luot (point);
(3) anh vi du co diem / box Qwen ve len (TP, FN, FP, TN — 2B point; FP — 2B box).
Chay: python experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/fig_exp017.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import yaml  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402

RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-017"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
C_POINT, C_BOX = "#2a78d6", "#eb6834"          # palette.md slot 1 / 2 — validate_palette.js PASS (light)


def load(form, key):
    return json.loads((RES / f"metrics_train_dev_{form}_{key}.json").read_text(encoding="utf-8"))


def fig_roc():
    fig, ax = plt.subplots(figsize=(6.2, 5.2), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    ax.text(0.62, 0.55, "đoán mò (TPR = FPR)", color=INK2, fontsize=8, rotation=38)
    for form, col in (("point", C_POINT), ("box", C_BOX)):
        for key, mk, name in (("qwen3vl_2b", "o", "2B"), ("qwen3vl_4b", "s", "4B")):
            il = load(form, key)["image_level"]
            x, y = il["false_alarm_rate_good"], il["recall"]
            ax.scatter([x], [y], s=90, marker=mk, color=col, edgecolor=SURFACE, linewidth=2, zorder=3)
            off = {("point", "2B"): (10, 4), ("point", "4B"): (-20, -30), ("box", "2B"): (8, -14), ("box", "4B"): (8, -14)}[(form, name)]
            ax.annotate(f"{name} {form}\nTPR {y:.2f} · FPR {x:.2f}", (x, y), xytext=off,
                        textcoords="offset points", fontsize=7.5, color=INK)
    ax.scatter([0], [1], marker="*", s=120, color=INK2, zorder=3)
    ax.annotate("hoàn hảo", (0, 1), xytext=(6, -12), textcoords="offset points", fontsize=7.5, color=INK2)
    ax.set_xlim(-0.03, 1.05); ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR / recall)", fontsize=9, color=INK2)
    ax.set_title("Qwen zero-shot trên LineVue train_dev (296 ảnh)\nxanh = point · cam = box · tròn = 2B · vuông = 4B",
                 fontsize=9.5, color=INK, loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    fig.tight_layout(); fig.savefig(FIGS / "fig1_tpr_fpr.png", facecolor=SURFACE); plt.close(fig)


def fig_runs():
    m2, m4 = load("point", "qwen3vl_2b")["by_run"], load("point", "qwen3vl_4b")["by_run"]
    runs = [r for r in m2 if r.startswith("inspection")]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, (title, field) in zip(axs, (("Bắt được ảnh lỗi (recall)", "recall"), ("Báo nhầm ảnh tốt", "false_alarm_rate_good"))):
        ax.set_facecolor(SURFACE)
        xs = range(len(runs))
        for off, m, col, name in ((-0.2, m2, C_POINT, "2B point"), (0.2, m4, C_BOX, "4B point")):
            for x, r in zip(xs, runs):
                v = m[r]
                k, n = (v["tp"], v["tp"] + v["fn"]) if field == "recall" else (v["fp"], v["fp"] + v["tn"])
                if n == 0:
                    continue
                small = n < 5                                     # it anh -> lam mo + gach cheo, de khong doc nham
                ax.bar(x + off, k / n, width=0.38, color=col, alpha=0.35 if small else 1.0, hatch="//" if small else None,
                       edgecolor=SURFACE if not small else col, linewidth=1 if small else 2,
                       label=name if x == 0 else None)
                ax.text(x + off, k / n + 0.02, f"{k}/{n}", ha="center", fontsize=5.5, color=INK2, rotation=90)
        ax.set_xticks(list(xs), [r.replace("inspection_", "insp ") for r in runs], fontsize=7, rotation=45, color=INK2)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        ax.set_ylim(0, 1.18)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=7.5)
    axs[0].legend(fontsize=7.5, frameon=False)
    fig.text(0.01, 0.01, "Số trên cột = đúng / tổng ảnh. Cột mờ gạch chéo = lượt < 5 ảnh (vd insp 40 recall 1/1) — KHÔNG đọc là tốt. "
             "Không cột = lượt không có loại ảnh đó; 0/n = cột trống có nhãn.",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(FIGS / "fig2_by_run_point.png", facecolor=SURFACE); plt.close(fig)


def raws(form, key):
    d = {}
    for line in (RUNS / f"raw_{form}_{key}.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            d[r["image_id"]] = r
    return d


def fig_examples():
    c = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    rows = {r["image_id"]: r for r in json.loads((ROOT / c["data"]["manifest"]).read_text(encoding="utf-8"))}
    ids = [i for i in (RES / "images_sample50.txt").read_text(encoding="utf-8").split() if i]
    rp, rb = raws("point", "qwen3vl_2b"), raws("box", "qwen3vl_2b")
    want = [("TP — ảnh lỗi, có điểm", True, True, rp, "point"), ("FN — ảnh lỗi, không điểm", True, False, rp, "point"),
            ("FP — ảnh tốt, có điểm", False, True, rp, "point"), ("TN — ảnh tốt, không điểm", False, False, rp, "point"),
            ("FP box — ảnh tốt, có box", False, True, rb, "box"), ("TP box — ảnh lỗi, có box", True, True, rb, "box")]
    tiles = []
    for title, gt, pred, raw, form in want:
        for i in ids:
            r, rec = rows[i], raw.get(i)
            if rec is None:
                continue
            dets = vlm_run.parse(rec, "rel1000") or []
            if (r["label"] == "anomaly") == gt and bool(dets) == pred:
                im = Image.open(ROOT / c["data"]["root"] / r["path"]).convert("RGB")
                d = ImageDraw.Draw(im)
                for x, y, w, h in dets:
                    if w == 0 and h == 0:
                        d.ellipse([x - 18, y - 18, x + 18, y + 18], outline=(255, 40, 40), width=6)
                    else:
                        d.rectangle([x, y, x + w, y + h], outline=(255, 40, 40), width=6)
                im.thumbnail((640, 360))
                lab = "anomaly" if r["label"] == "anomaly" else "good"
                tiles.append((f"{title} · Qwen 2B {form}\nnhãn khách: {lab} · {r['run']} f{r['frame']}\n{Path(r['path']).name}", im))
                break
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.8), dpi=150, gridspec_kw={"hspace": 0.45})
    fig.patch.set_facecolor(SURFACE)
    for ax, (t, im) in zip(axs.flat, tiles):
        ax.imshow(im); ax.set_title(t, fontsize=7, color=INK); ax.axis("off")
    for ax in list(axs.flat)[len(tiles):]:
        ax.axis("off")
    fig.suptitle("Ví dụ Qwen 2B (mẫu 50 ảnh) — vòng / khung đỏ = đề xuất của Qwen", fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.02, wspace=0.05, hspace=0.45); fig.savefig(FIGS / "fig3_examples_2b.png", facecolor=SURFACE); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    fig_roc(); fig_runs(); fig_examples()
    print(sorted(p.name for p in FIGS.iterdir()))
