"""Hinh cho bao cao Word EXP-008 — so doc tu results/ops.json (+ EXP-005 results/ops.json, evidence.json cung 20 khung DEV)
+ nhap SAM 3 da luu projects/hydro_sim/preds/<lop>/sam3_exp008_<model>.jsonl + nhan chuyen gia TRAIN (khung DEV ∈ TRAIN v3).
Khong GPU, khong gold, khong chay lai model.
  fig1_ops.png          — thao tac nguoi phai lam theo lop (2B / 4B), nhap DIEM
  fig2_point_vs_box.png — cung 20 khung: tong thao tac DIEM (EXP-008) vs BOX (EXP-005) theo loai thao tac
  fig3_same_object.png  — cung 8 loi co mask: IoU mask SAM 3 voi 4 kieu goi y (box / diem x Qwen / chuyen gia)
  fig4_examples.png     — anh: diem Qwen 4B (★) -> mask SAM 3 tren 4 khung DEV
Chay tu goc repo: python experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/fig_exp008.py
Mau: dataviz reference palette slot 1-3 (nhu EXP-003 / 005)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E5 = ROOT / "experiments" / "LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import geometry  # noqa: E402

RES, FIG = HERE / "results", HERE / "figs"
P8 = json.loads((RES / "ops.json").read_text(encoding="utf-8"))
P5 = json.loads((E5 / "results" / "ops.json").read_text(encoding="utf-8"))
EV = json.loads((E5 / "results" / "evidence.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
C_DEL, C_EDIT, C_ADD = "#eb6834", "#2a78d6", "#1baf7a"
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
GOLD = "#00c853"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}
LBL = {"qwen3vl_2b": "Qwen3-VL 2B", "qwen3vl_4b": "Qwen3-VL 4B"}


def _axes(ax, grid="x"):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _ops(d):
    return (d.get("DELETE", 0), d.get("EDIT_any", 0) + d.get("EDIT_class", 0), d.get("ADD", 0))


def fig1_ops():
    cls = sorted(NAME)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), sharey=True)
    for ax, (k, m) in zip(axes, P8["models"].items()):
        y = np.arange(len(cls))
        d, e, a = zip(*(_ops(m["per_class"].get(c, {})) for c in cls))
        ax.barh(y, d, color=C_DEL, height=0.62, edgecolor="white", linewidth=2, label="DELETE (xoá nháp thừa)")
        ax.barh(y, e, left=d, color=C_EDIT, height=0.62, edgecolor="white", linewidth=2, label="EDIT (sửa box / mask / lớp)")
        ax.barh(y, a, left=np.add(d, e), color=C_ADD, height=0.62, edgecolor="white", linewidth=2, label="ADD (vẽ thêm vật sót)")
        for i, t in enumerate(np.add(np.add(d, e), a)):
            ax.text(t + 1, i, str(t), va="center", fontsize=9, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels([NAME[c] for c in cls], color=INK)
        ax.set_title(f"{LBL[k]} → SAM 3 — tổng {m['operations_total']} thao tác, ACCEPT {m['totals'].get('ACCEPT', 0)}",
                     loc="left", fontsize=10, color=INK)
        ax.set_xlabel("số thao tác người phải làm (20 khung DEV)", color=MUTED)
        _axes(ax)
    axes[0].invert_yaxis()
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"Nháp ĐIỂM: gán từ đầu ≈ {P8['models']['qwen3vl_2b']['n_gold']} thao tác ADD cho 20 khung", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIG / "fig1_ops.png", dpi=170)
    plt.close(fig)


def fig2_point_vs_box():
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    rows = []
    for k in ("qwen3vl_2b", "qwen3vl_4b"):
        rows.append((f"{LBL[k]} — BOX (EXP-005)", _ops(P5["models"][k]["totals"])))
        rows.append((f"{LBL[k]} — ĐIỂM (EXP-008)", _ops(P8["models"][k]["totals"])))
    for i, (lab, (d, e, a)) in enumerate(rows):
        ax.barh(i, d, color=C_DEL, height=0.6, edgecolor="white", linewidth=2, label="DELETE" if i == 0 else None)
        ax.barh(i, e, left=d, color=C_EDIT, height=0.6, edgecolor="white", linewidth=2, label="EDIT" if i == 0 else None)
        ax.barh(i, a, left=d + e, color=C_ADD, height=0.6, edgecolor="white", linewidth=2, label="ADD" if i == 0 else None)
        ax.text(d + e + a + 2, i, str(d + e + a), va="center", fontsize=9, color=INK)
    n = P8["models"]["qwen3vl_2b"]["n_gold"]
    ax.axvline(n, color=INK, linestyle="--", linewidth=1.2)
    ax.text(n + 2, 0.5, f"gán từ đầu = {n}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=INK)
    ax.invert_yaxis()
    ax.set_xlabel("tổng thao tác người phải làm (20 khung DEV, cùng luật FID-006 §3.4)", color=MUTED)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=3, frameon=False, fontsize=9)
    _axes(ax)
    ax.set_title("Cùng 20 khung: điểm hay box, nháp vẫn tốn gấp ~6–9× gán từ đầu\n(gần hết là xoá nháp thừa)", loc="left",
                 fontsize=10.5, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_point_vs_box.png", dpi=170)
    plt.close(fig)


def fig3_same_object():
    po = EV["per_object"]
    conds = [("e_mask_iou", "box chuyên gia", "s", C3), ("q_mask_iou", "box Qwen (EXP-005)", "o", C2),
             ("qp_mask_iou", "điểm Qwen (EXP-008)", "D", C1), ("p_mask_iou", "1 điểm chuyên gia", "^", MUTED)]
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    for i, o in enumerate(po):
        vals = [o[k] for k, *_ in conds if o.get(k) is not None]
        ax.plot([min(vals), max(vals)], [i, i], color=GRID, linewidth=3, zorder=1)
        for k, lab, mk, col in conds:
            if o.get(k) is not None:
                ax.plot(o[k], i, mk, color=col, markersize=8, markeredgecolor="white", markeredgewidth=1.2, zorder=2,
                        label=lab if i == 0 else None)
    ax.set_yticks(range(len(po)))
    ax.set_yticklabels([f"{NAME[o['cls']]} · {o['frame'][:7]}…{o['frame'][-3:]}" + (" (điểm Qwen trong box)" if o["qp_in_box"] else "")
                        for o in po], color=INK, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("IoU mask SAM 3 vs mask chuyên gia — cùng lỗi, cùng SAM 3, chỉ đổi gợi ý", color=MUTED)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.15), ncol=4, frameon=False, fontsize=8.5)
    _axes(ax)
    f2 = lambda v: f"{v:.2f}".replace(".", ",")  # noqa: E731
    ax.set_title(f"TB: box chuyên gia {f2(EV['mean_mask_iou_expert_box'])} · box Qwen {f2(EV['mean_mask_iou_qwen_box'])} · "
                 f"điểm Qwen {f2(EV['mean_mask_iou_qwen_point'])} · điểm chuyên gia {f2(EV['mean_mask_iou_expert_point'])}",
                 loc="left", fontsize=10, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_same_object.png", dpi=170)
    plt.close(fig)


def fig4_examples(model="qwen3vl_4b"):
    ctx = exp003.Ctx(exp003.cfg_load())
    drafts = []
    for c in NAME:
        p = ctx.store.path("preds", f"{c}/sam3_exp008_{model}.jsonl")
        if p.exists():
            for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                r["cls"] = c
                drafts.append(r)
    pf = {x["frame"]: x for x in P8["models"][model]["per_frame"]}
    welded = sorted({d["image_id"] for d in drafts if d["cls"] == "welded_strand"
                     and any(a["class_id"] == "welded_strand" for a in ctx.ann.get(d["image_id"], []))})
    worst = max((f for f in pf if not pf[f]["clean"]), key=lambda f: (pf[f]["operations"], f))
    clean = max((f for f in pf if pf[f]["clean"]), key=lambda f: (pf[f]["operations"], f))
    ls = sorted({d["image_id"] for d in drafts if d["cls"] == "long_scratch" and d.get("prompt_point")
                 and any(a["class_id"] == "long_scratch" and a["bbox"][0] <= d["prompt_point"][0] <= a["bbox"][0] + a["bbox"][2]
                         and a["bbox"][1] <= d["prompt_point"][1] <= a["bbox"][1] + a["bbox"][3] for a in ctx.ann.get(d["image_id"], []))})
    picks = [(welded[0] if welded else worst, "welded: điểm Qwen trúng lỗi → mask vẫn là cả sợi cáp"),
             (ls[0] if ls else worst, "long scratch: điểm trong box chuyên gia → mask cả sợi cáp"),
             (worst, f"khung có nhiều thao tác nhất ({pf[worst]['operations']})"),
             (clean, f"khung SẠCH vẫn có nháp ({pf[clean]['operations']} thao tác xoá)")]
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.6))
    for ax, (f, title) in zip(axes.ravel(), picks):
        img = Image.open(ctx.path(f)).convert("RGB")
        W, H = img.size
        ov = np.zeros((H, W, 4))
        n = 0
        for d in drafts:
            if d["image_id"] == f and d["mask_status"] == "valid":
                ov[geometry.decode_rle(d["mask_rle"]).astype(bool)] = (*matplotlib.colors.to_rgb(C1), 0.35)
        ax.imshow(img)
        ax.imshow(ov)
        for a in ctx.ann.get(f, []):
            x, y, w, h = a["bbox"]
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=GOLD, lw=2.2))
        for d in drafts:
            if d["image_id"] == f and d.get("prompt_point"):
                ax.plot(*d["prompt_point"], "*", color="#ffd400", markersize=12, markeredgecolor=INK)
                n += 1
        ax.set_title(f"{title}\n{f} · {n} điểm Qwen · {len(ctx.ann.get(f, []))} nhãn chuyên gia", fontsize=9, loc="left", color=INK)
        ax.axis("off")
    fig.suptitle(f"{LBL[model]}: ★ = điểm Qwen (mọi lớp được hỏi) · tô xanh dương = mask SAM 3 · khung xanh lá = nhãn chuyên gia",
                 x=0.01, ha="left", fontsize=10, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(FIG / "fig4_examples.png", dpi=130)
    plt.close(fig)
    (RES / "fig_info.json").write_text(json.dumps({"fig4_frames": {t: f for f, t in picks}}, indent=1, ensure_ascii=False) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig1_ops()
    fig2_point_vs_box()
    fig3_same_object()
    fig4_examples()
    print("->", FIG)
