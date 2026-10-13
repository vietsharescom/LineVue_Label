"""Hinh chung minh EXP-005 (+ diem EXP-008): CUNG nhan chuyen gia, CUNG SAM 3 — chi doi GOI Y:
  box Qwen (EXP-005)  ·  box chuyen gia (EXP-006 a_box)  ·  DIEM Qwen (EXP-008)  ·  1 diem chuyen gia (EXP-006 a_point).
Chi doc tep da co (khong GPU). Chay tu goc repo ($env:PYTHONPATH='src'):
  python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/fig_evidence.py"""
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
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import geometry, masks  # noqa: E402
from lvl.data import read_ids  # noqa: E402
from lvl.score import iou  # noqa: E402

PREDS = ROOT / "projects" / "hydro_sim" / "preds"
C_Q, C_E, C_G, C_P, C_QP = "#eb6834", "#2a78d6", "#1baf7a", "#6250d6", "#eda100"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
KEY = "qwen3vl_2b"
NAME = {"bent_strand": "bent", "broken_strand": "broken", "crushed": "crushed", "deposit": "deposit",
        "long_scratch": "long scratch", "spaced_strand": "spaced", "welded_strand": "welded"}


def short(f):
    return f"{f[:7]} #{int(f[-6:])}"


def f2(v):
    return "—" if v is None else f"{v:.2f}".replace(".", ",")


def _rows(pattern):
    out = {}
    for p in PREDS.glob(pattern):
        for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
            out.setdefault((r["image_id"], p.parent.name), []).append(r)
    return out


def _pt(r):
    return r["prompt_point"][:2] if r.get("prompt_point") else r["prompt_box_original"][:2]


def _mask(r):
    return geometry.decode_rle(r["mask_rle"]) if r and r["mask_status"] == "valid" else None


def collect():
    ctx = exp003.Ctx(exp003.cfg_load())
    dev = read_ids(ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "frames_dev20.txt")
    q = _rows(f"*/sam3_exp005_{KEY}.jsonl")
    qp = _rows(f"*/sam3_exp008_{KEY}.jsonl")
    has_qp = bool(qp)
    e = {r["source_prediction_id"]: r for rs in _rows("*/sam3_exp006_a_box.jsonl").values() for r in rs}
    ep = {r["source_prediction_id"]: r for rs in _rows("*/sam3_exp006_a_point.jsonl").values() for r in rs}
    items = []
    for f in dev:
        for k, a in enumerate(ctx.ann.get(f, [])):
            if a["mask"] is None:
                continue
            g = masks.decode(a["mask"], *a["mask"]["size"])
            gx, gy, gw, gh = a["bbox"]
            cand = q.get((f, a["class_id"]), [])
            qr = max(cand, key=lambda r: iou(r["prompt_box_original"], a["bbox"])) if cand else None
            pc = qp.get((f, a["class_id"]), [])
            qpr = min(pc, key=lambda r: (not (gx <= _pt(r)[0] <= gx + gw and gy <= _pt(r)[1] <= gy + gh),
                                         (_pt(r)[0] - gx - gw / 2) ** 2 + (_pt(r)[1] - gy - gh / 2) ** 2)) if pc else None
            er, pr = e.get(f"{f}#{k}"), ep.get(f"{f}#{k}")
            qm, em, pm, qpm = _mask(qr), _mask(er), _mask(pr), _mask(qpr)
            items.append({"frame": f, "k": k, "cls": a["class_id"], "gold_box": a["bbox"], "gold": g,
                          "q_box": qr["prompt_box_original"] if qr else None, "q_mask": qm,
                          "q_box_iou": iou(qr["prompt_box_original"], a["bbox"]) if qr else 0.0,
                          "q_mask_iou": masks.mask_iou(qm, g) if qm is not None else 0.0,
                          "e_mask": em, "e_mask_iou": masks.mask_iou(em, g) if em is not None else None,
                          "p_xy": _pt(pr) if pr else None, "p_mask": pm,
                          "p_mask_iou": masks.mask_iou(pm, g) if pm is not None else None,
                          "qp_xy": _pt(qpr) if qpr else None, "qp_mask": qpm,
                          "qp_in_box": bool(qpr) and gx <= _pt(qpr)[0] <= gx + gw and gy <= _pt(qpr)[1] <= gy + gh,
                          "qp_mask_iou": (masks.mask_iou(qpm, g) if qpm is not None else 0.0) if has_qp else None})
    return ctx, items, has_qp, qp


def _mean(items, k):
    v = [x[k] for x in items if x[k] is not None]
    return float(np.mean(v)) if v else None


def panel_pairs(ax, items, has_qp):
    it = sorted(items, key=lambda x: (x["e_mask_iou"] or 0))
    mk = [("q_mask_iou", "o", C_Q, "box Qwen"), ("e_mask_iou", "s", C_E, "box chuyên gia"),
          ("qp_mask_iou", "D", C_QP, "điểm Qwen"), ("p_mask_iou", "^", C_P, "1 điểm chuyên gia (oracle)")]
    mk = [m for m in mk if has_qp or m[0] != "qp_mask_iou"]
    off = np.linspace(-0.27, 0.27, len(mk))
    for i, x in enumerate(it):
        for (k, sym, col, lab), d in zip(mk, off):
            if x[k] is not None:
                ax.plot(x[k], i + d, sym, color=col, ms=8, mec="white", mew=1.5, label=f"gợi ý = {lab}" if i == 0 else None)
        ax.text(1.02, i, f"box Qwen IoU {f2(x['q_box_iou'])}", va="center", fontsize=8, color=MUTED, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(it)))
    ax.set_yticklabels([f"{NAME[x['cls']]} · {short(x['frame'])}" for x in it], fontsize=8.5, color=INK)
    ax.set_xlim(0, 1)
    ax.set_xlabel("IoU mask SAM 3 vs mask chuyên gia", color=MUTED)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.12), ncol=2, frameon=False, fontsize=8.5)
    means = " · ".join(f"{lab} {f2(_mean(it, k))}" for k, _, _, lab in mk)
    ax.set_title(f"Cùng {len(it)} lỗi, cùng SAM 3 — TB mask IoU: {means.replace(' (oracle)', '')}", loc="left", fontsize=9.5, color=INK)


def _overlay(img, m, col, alpha=0.5):
    out = img.copy()
    m = np.asarray(m).astype(bool)
    rgb = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)])
    out[m] = (out[m] * (1 - alpha) + rgb * alpha).astype(np.uint8)
    return out


def _show(ax, im, y0, y1, title, box=None, col=None, star=None, scol=None):
    ax.imshow(im[y0:y1])
    if box:
        ax.add_patch(Rectangle((box[0], box[1] - y0), box[2], box[3], fill=False, ec=col, lw=2.2))
    if star:
        ax.plot(star[0], star[1] - y0, "*", color=scol, ms=16, mec="black", mew=1)
    ax.set_title(title, fontsize=8.5, loc="left", color=INK)
    ax.axis("off")


def panel_example(axes, ctx, x, has_qp):
    img = np.array(Image.open(ctx.path(x["frame"])).convert("RGB"))
    gx, gy, gw, gh = x["gold_box"]
    ys = [gy, gy + gh] + ([x["q_box"][1], x["q_box"][1] + x["q_box"][3]] if x["q_box"] else [])
    y0, y1 = max(0, int(min(ys)) - 60), min(img.shape[0], int(max(ys)) + 60)
    _show(axes[0], _overlay(img, x["q_mask"], C_Q) if x["q_mask"] is not None else img, y0, y1,
          f"① box Qwen → SAM 3: {f2(x['q_mask_iou'])}", x["q_box"], C_Q)
    _show(axes[1], _overlay(img, x["e_mask"], C_E) if x["e_mask"] is not None else img, y0, y1,
          f"② box chuyên gia → SAM 3: {f2(x['e_mask_iou'])}", x["gold_box"], C_E)
    if not has_qp:
        _show(axes[2], img, y0, y1, "③ điểm Qwen → SAM 3: chưa chạy (EXP-008)")
    elif x["qp_xy"] is None:
        _show(axes[2], img, y0, y1, "③ điểm Qwen: Qwen không trả điểm lớp này")
    else:
        _show(axes[2], _overlay(img, x["qp_mask"], C_QP) if x["qp_mask"] is not None else img, y0, y1,
              f"③ điểm Qwen ({'trong' if x['qp_in_box'] else 'ngoài'} box) → SAM 3: {f2(x['qp_mask_iou'])}", star=x["qp_xy"], scol=C_QP)
    _show(axes[3], _overlay(img, x["p_mask"], C_P) if x["p_mask"] is not None else img, y0, y1,
          f"④ 1 điểm chuyên gia → SAM 3: {f2(x['p_mask_iou'])}", star=x["p_xy"], scol=C_P)
    _show(axes[4], _overlay(img, x["gold"], C_G), y0, y1, "⑤ mask chuyên gia (đáp án)", x["gold_box"], C_G)
    axes[0].text(-0.03, 0.5, f"{NAME[x['cls']]}\n{short(x['frame'])}", transform=axes[0].transAxes, ha="right", va="center",
                 fontsize=9, color=INK)


def absent_example(axes, ctx, has_qp, qp):
    """Lop VANG: box Qwen rong -> SAM 3 ca soi cap; diem Qwen cho cung lop vang -> SAM 3 ra gi."""
    q = _rows(f"*/sam3_exp005_{KEY}.jsonl")
    best = None
    for (f, cid), rs in q.items():
        if any(a["class_id"] == cid for a in ctx.ann.get(f, [])):
            continue
        for r in rs:
            if best is None or r["prompt_box_original"][2] > best[1]["prompt_box_original"][2]:
                best = ((f, cid), r)
    (f, cid), r = best
    img = np.array(Image.open(ctx.path(f)).convert("RGB"))
    b = r["prompt_box_original"]
    y0, y1 = max(0, int(b[1]) - 60), min(img.shape[0], int(b[1] + b[3]) + 60)
    _show(axes[0], img, y0, y1, f"① hỏi box “{NAME[cid]}” (lớp vắng) → {b[2]:.0f} px", b, C_Q)
    _show(axes[1], _overlay(img, _mask(r), C_Q), y0, y1, "② SAM 3 từ box đó = cả sợi cáp")
    pr = (qp.get((f, cid)) or [None])[0] if has_qp else None
    if not has_qp:
        _show(axes[2], img, y0, y1, "③ điểm Qwen: chưa chạy (EXP-008)")
    elif pr is None:
        _show(axes[2], img, y0, y1, f"③ hỏi điểm “{NAME[cid]}”: Qwen trả [] (từ chối đúng)")
    else:
        _show(axes[2], _overlay(img, _mask(pr), C_QP) if _mask(pr) is not None else img, y0, y1,
              f"③ hỏi điểm “{NAME[cid]}”: Qwen vẫn trả điểm → SAM 3", star=_pt(pr), scol=C_QP)
    axes[3].axis("off")
    golds = [NAME[a["class_id"]] for a in ctx.ann.get(f, [])] or ["không có — khung sạch"]
    _show(axes[4], img, y0, y1, f"⑤ chuyên gia: chỉ có {', '.join(golds)}")
    for a in ctx.ann.get(f, []):
        axes[4].add_patch(Rectangle((a["bbox"][0], a["bbox"][1] - y0), a["bbox"][2], a["bbox"][3], fill=False, ec=C_G, lw=2.2))
    axes[0].text(-0.03, 0.5, f"lớp vắng\n{short(f)}", transform=axes[0].transAxes, ha="right", va="center", fontsize=9, color=INK)
    return f"{cid} {f}"


def main():
    ctx, items, has_qp, qp = collect()
    out = HERE / "figs"
    out.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 0.5 * len(items) + 2.2))
    panel_pairs(ax, items, has_qp)
    fig.tight_layout()
    fig.savefig(out / "fig3_same_object.png", dpi=170)
    plt.close(fig)
    pick = [min((x for x in items if x["cls"] == "spaced_strand"), key=lambda x: x["q_box_iou"], default=None),
            max((x for x in items if x["cls"] == "crushed"), key=lambda x: (x["e_mask_iou"] or 0) - x["q_mask_iou"], default=None),
            max((x for x in items if x["cls"] == "deposit"), key=lambda x: x["q_box_iou"], default=None)]
    pick = [x for x in pick if x]
    fig, axes = plt.subplots(len(pick) + 1, 5, figsize=(22, 1.6 * (len(pick) + 1) + 0.8))
    absent = absent_example(axes[0], ctx, has_qp, qp)
    for row, x in zip(axes[1:], pick):
        panel_example(row, ctx, x, has_qp)
    fig.suptitle("Cùng ảnh, cùng SAM 3 — chỉ đổi gợi ý: box Qwen · box chuyên gia · điểm Qwen (★ vàng) · 1 điểm chuyên gia (★ tím) · đáp án. "
                 "Hàng 1: lớp vắng.", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out / "fig4_examples.png", dpi=120)
    plt.close(fig)
    keys = ("frame", "cls", "q_box_iou", "q_mask_iou", "e_mask_iou", "qp_in_box", "qp_mask_iou", "p_mask_iou")
    info = {"n_objects_with_gold_mask": len(items), "qwen_model": KEY, "qwen_points_available": has_qp,
            "mean_mask_iou_qwen_box": _mean(items, "q_mask_iou"), "mean_mask_iou_expert_box": _mean(items, "e_mask_iou"),
            "mean_mask_iou_qwen_point": _mean(items, "qp_mask_iou"), "mean_mask_iou_expert_point": _mean(items, "p_mask_iou"),
            "per_object": [{k: x[k] for k in keys} for x in items], "examples": [absent] + [f"{x['cls']} {x['frame']}" for x in pick]}
    (HERE / "results" / "evidence.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in info.items() if k != "per_object"}, ensure_ascii=False))
    for x in info["per_object"]:
        print(x)


if __name__ == "__main__":
    main()
