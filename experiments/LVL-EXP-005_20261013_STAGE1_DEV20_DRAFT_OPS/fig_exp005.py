"""Hinh cho bao cao Word EXP-005 — so doc tu results/ops.json + nhap trong projects/hydro_sim/preds (khong GPU).
Chay tu goc repo ($env:PYTHONPATH='src'): python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/fig_exp005.py
Mau: dataviz reference palette slot 1-3 (validate_palette.js light PASS; contrast WARN -> chu giai + bang so trong bao cao)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C_DEL, C_EDIT, C_ADD = "#eb6834", "#2a78d6", "#1baf7a"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
S = json.loads((RES / "ops.json").read_text(encoding="utf-8"))
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
LBL = {"qwen3vl_2b": "Qwen3-VL 2B → SAM 3", "qwen3vl_4b": "Qwen3-VL 4B → SAM 3"}


def fig1_ops():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.7), sharey=True)
    for ax, (k, m) in zip(axes, S["models"].items()):
        cls = list(m["per_class"])
        d = [m["per_class"][c].get("DELETE", 0) for c in cls]
        e = [m["per_class"][c].get("EDIT_any", 0) + m["per_class"][c].get("EDIT_class", 0) for c in cls]
        a = [m["per_class"][c].get("ADD", 0) for c in cls]
        y = range(len(cls))
        ax.barh(y, d, color=C_DEL, height=0.62, label="DELETE (xoá nháp thừa)", edgecolor="white", linewidth=2)
        ax.barh(y, e, left=d, color=C_EDIT, height=0.62, label="EDIT (sửa box / mask / lớp)", edgecolor="white", linewidth=2)
        ax.barh(y, a, left=[i + j for i, j in zip(d, e)], color=C_ADD, height=0.62, label="ADD (vẽ thêm vật sót)",
                edgecolor="white", linewidth=2)
        for i, (x1, x2, x3) in enumerate(zip(d, e, a)):
            ax.text(x1 + x2 + x3 + 0.4, i, str(x1 + x2 + x3), va="center", fontsize=9, color=INK)
        ax.set_yticks(list(y))
        ax.set_yticklabels([NAME[c] for c in cls], color=INK)
        ax.set_title(f"{LBL[k]} — tổng {sum(d) + sum(e) + sum(a)} thao tác, ACCEPT {m['totals'].get('ACCEPT', 0)}",
                     loc="left", fontsize=10, color=INK)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color=GRID)
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED)
        ax.set_xlabel("số thao tác người phải làm (20 khung DEV)", color=MUTED)
    axes[0].invert_yaxis()
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"Sửa nháp vs gán từ đầu: gán từ đầu ≈ {S['models']['qwen3vl_2b']['n_gold']} thao tác ADD cho 20 khung",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIG / "fig1_ops.png", dpi=170)
    plt.close(fig)


def fig2_example():
    """Mot khung DEV co loi: nhap 2B (do) va 4B (xanh duong) cua MOI lop vs nhan chuyen gia (xanh la)."""
    ctx = exp003.Ctx(exp003.cfg_load())
    pf = {x["frame"]: x["operations"] for x in S["models"]["qwen3vl_2b"]["per_frame"] if not x["clean"]}
    f = max(pf, key=pf.get)
    img = Image.open(ctx.path(f)).convert("RGB")
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    for ax, k in zip(axes, ("qwen3vl_2b", "qwen3vl_4b")):
        ax.imshow(img)
        ax.axis("off")
        n = 0
        for p in sorted((ROOT / "projects" / "hydro_sim" / "preds").glob(f"*/sam3_exp005_{k}.jsonl")):
            for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                if r["image_id"] == f:
                    x, y, w, h = r["prompt_box_original"]
                    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=C_DEL, lw=1.6))
                    n += 1
        for a in ctx.ann.get(f, []):
            x, y, w, h = a["bbox"]
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec="#00c853", lw=2.6))
        ax.set_title(f"{LBL[k]}: {n} box nháp (cam) · {len(ctx.ann.get(f, []))} nhãn chuyên gia (xanh lá)",
                     fontsize=9.5, loc="left", color=INK)
    fig.suptitle(f"Ví dụ khung DEV {f} (khung có nhiều thao tác nhất với 2B)", x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_example.png", dpi=150)
    plt.close(fig)
    (RES / "fig_info.json").write_text(json.dumps({"fig2_frame": f}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_ops()
    fig2_example()
    print("->", FIG)
