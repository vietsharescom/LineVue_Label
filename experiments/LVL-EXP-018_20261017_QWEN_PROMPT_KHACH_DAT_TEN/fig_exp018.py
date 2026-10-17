"""Hinh bao cao LVL-EXP-018: (1) TPR vs FPR 3 prompt x 2 model; (2) ten loi Qwen dat — top 10 tren anh loi vs anh tot;
(3) anh vi du co diem + ten loi ve len, ghi ten tep goc (P1 / P2, 2B + 4B).
Chay: python experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/fig_exp018.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import yaml  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402

RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-018"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d0d0cc"
COL = {"P0_exp017": "#8a8984", "P1_khach": "#2a78d6", "P2_mo": "#eb6834"}     # palette.md slot 1 / 2 + xam trung tinh
NAME = {"P0_exp017": "P0 (EXP-017)", "P1_khach": "P1 khách #512", "P2_mo": "P2 mở"}
MODELS = (("qwen3vl_2b", "o", "2B"), ("qwen3vl_4b", "s", "4B"))


def load(pk, key):
    """train_dev neu co; 4B P1 / P2 dung som (Andy tin #641) -> lay mau 50, ghi '(mau 50)' tren hinh."""
    p = RES / f"metrics_train_dev_{pk}_{key}.json"
    m = json.loads((p if p.exists() else RES / f"metrics_sample50_{pk}_{key}.json").read_text(encoding="utf-8"))
    m["_tag"] = "" if p.exists() else " (mẫu 50)"
    return m


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=7.5)


def fig_roc():
    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=150)
    fig.patch.set_facecolor(SURFACE); ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--")
    ax.text(0.62, 0.55, "đoán mò (TPR = FPR)", color=INK2, fontsize=8, rotation=38)
    for pk in COL:
        for key, mk, mname in MODELS:
            mm = load(pk, key)
            il = mm["image_level"]
            x, y = il["fpr"], il["tpr"]
            ax.scatter([x], [y], s=90, marker=mk, color=COL[pk], edgecolor=SURFACE, linewidth=2, zorder=3)
            ax.annotate(f"{NAME[pk]} {mname}{mm['_tag']}\nJ {il['youden']:.2f}", (x, y), xytext=(7, -4), textcoords="offset points", fontsize=6.8, color=INK)
    ax.set_xlim(-0.03, 1.05); ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel("Báo nhầm trên ảnh tốt (FPR)", fontsize=9, color=INK2)
    ax.set_ylabel("Bắt được ảnh lỗi (TPR / recall)", fontsize=9, color=INK2)
    ax.set_title("Qwen point trên LineVue train_dev (296 ảnh) — 3 prompt\nxám = P0 · xanh = P1 khách · cam = P2 mở · tròn = 2B · vuông = 4B · J = TPR − FPR",
                 fontsize=8.8, color=INK, loc="left")
    _clean(ax)
    fig.tight_layout(); fig.savefig(FIGS / "fig1_tpr_fpr_prompts.png", facecolor=SURFACE); plt.close(fig)


def fig_names():
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.4), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for row, (key, _, mname) in enumerate(MODELS):
        for col, pk in enumerate(("P1_khach", "P2_mo")):
            ax = axs[row][col]; ax.set_facecolor(SURFACE)
            m = load(pk, key)
            a = dict(m["names_top"]["anomaly"]); g = dict(m["names_top"]["good"])
            names = [n for n, _ in sorted({**{k: 0 for k in g}, **a}.items(), key=lambda kv: -(a.get(kv[0], 0) + g.get(kv[0], 0)))][:10][::-1]
            ys = range(len(names))
            ax.barh([y + 0.2 for y in ys], [a.get(n, 0) for n in names], height=0.38, color=COL[pk], label="trên ảnh lỗi")
            ax.barh([y - 0.2 for y in ys], [g.get(n, 0) for n in names], height=0.38, color=GRID, label="trên ảnh tốt")
            ax.set_yticks(list(ys), [n[:28] or "(trống)" for n in names], fontsize=7, color=INK)
            ax.set_title(f"{NAME[pk]} · {mname}{m['_tag']} — {m['names_distinct']['anomaly']} tên khác nhau trên ảnh lỗi, "
                         f"{m['names_distinct']['good']} trên ảnh tốt", fontsize=7.8, color=INK, loc="left")
            _clean(ax)
            if row == 0 and col == 0:
                ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.text(0.01, 0.005, "Số = lần Qwen dùng tên đó (một ảnh có thể nhiều điểm). Tên chỉ chuẩn hoá chữ thường + bỏ dấu câu; chưa gom từ gần nghĩa.",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(FIGS / "fig2_defect_names.png", facecolor=SURFACE); plt.close(fig)


def raws(pk, key):
    d = {}
    for line in (RUNS / f"raw_{pk}_{key}.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            d[r["image_id"]] = r
    return d


def names_of(rec):
    raw = rec["raw"]; s, e = raw.find("["), raw.rfind("]") + 1
    try:
        items = json.loads(raw[s:e]) if 0 <= s < e else []
    except Exception:
        return []
    return [str(it.get("label", "")) for it in items if isinstance(it, dict) and isinstance(it.get("point_2d"), list) and len(it["point_2d"]) == 2]


def fig_examples():
    rows = {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}
    ids = [i for i in (RES / "images_sample50.txt").read_text(encoding="utf-8").split() if i]
    try:
        font = ImageFont.truetype("arial.ttf", 34)
    except OSError:
        font = ImageFont.load_default()
    want = [(pk, key, mname, gt) for pk in ("P1_khach", "P2_mo") for key, _, mname in MODELS for gt in (True, False)]
    tiles = []
    for pk, key, mname, gt in want:
        raw = raws(pk, key)
        for i in ids:
            r, rec = rows[i], raw.get(i)
            if rec is None or (r["label"] == "anomaly") != gt:
                continue
            dets = vlm_run.parse(rec, C["scale"]) or []
            if not dets:
                continue
            nm = names_of(rec)
            im = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
            d = ImageDraw.Draw(im)
            for k, (x, y, _, _) in enumerate(dets):
                d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=(255, 40, 40), width=7)
                if k < len(nm):
                    d.text((x + 26, y - 20), nm[k][:24], fill=(255, 255, 0), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
            im.thumbnail((640, 360))
            kind = "TP — ảnh lỗi" if gt else "FP — ảnh tốt"
            tiles.append((f"{NAME[pk]} · Qwen {mname} · {kind}\nnhãn khách: {r['label']} · {r['run']} f{r['frame']}\n{Path(r['path']).name}", im))
            ids = [x for x in ids if x != i] + [i]          # o sau uu tien anh khac
            break
    fig, axs = plt.subplots(2, 4, figsize=(16, 6.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for ax, (t, im) in zip(axs.flat, tiles):
        ax.imshow(im); ax.set_title(t, fontsize=6.5, color=INK); ax.axis("off")
    for ax in list(axs.flat)[len(tiles):]:
        ax.axis("off")
    fig.suptitle("Ví dụ (mẫu 50 ảnh) — vòng đỏ = điểm Qwen, chữ vàng = tên lỗi Qwen tự đặt", fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.02, wspace=0.05, hspace=0.5)
    fig.savefig(FIGS / "fig3_examples_names.png", facecolor=SURFACE); plt.close(fig)


if __name__ == "__main__":
    FIGS.mkdir(exist_ok=True)
    fig_roc(); fig_names(); fig_examples()
    print(sorted(p.name for p in FIGS.iterdir()))
