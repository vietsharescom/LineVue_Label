"""B7 LVL-EXP-001: ve fig1-fig7 tu results/ (EXP §2.4). Khong tinh lai so — chi doc results/*.json (+ anh cho fig6).
  python -m lvl.figs --config <config.yaml>"""
import argparse
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .bench import ROOT, cfg_load  # noqa: E402

NOTE = "Hydro CableInspect-AD (mô phỏng, không phải LineVue) · LVL-EXP-001"
QCOL, RCOL, GCOL, OCOL = "#d08a00", "#3a6fb0", "#7a7a7a", "#9a5bb5"


def _load(c):
    R = c["_dir"] / "results"
    st = json.loads((R / "stored_rescored.json").read_text(encoding="utf-8"))
    q = {m["key"]: json.loads((R / f"metrics_{m['key']}.json").read_text(encoding="utf-8"))
         for m in c["models"] if (R / f"metrics_{m['key']}.json").exists()}
    return st, q


def _save(fig, c, name):
    d = c["_dir"] / "figs"
    fig.text(0.01, 0.005, NOTE, fontsize=7, color="#666")
    fig.savefig(d / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("ve", d / name)


def _col(name):
    return QCOL if name.startswith("qwen3") or "Qwen3" in name else RCOL if ("RF-DETR" in name or "YOLO" in name) else OCOL if "Qwen2.5" in name or "Intern" in name else GCOL


def _agg_rows(st, q):
    rows = [(f"{k} (Qwen3-VL, mới)", v["G579"]["aggregate"]) for k, v in q.items()]
    rows += [(k, v["aggregate"]) for k, v in st["models"].items() if "44/class" not in k]
    for fam in ("RF-DETR 7cls 44/class", "YOLO11n 7cls 44/class"):      # trung binh 3 seed
        rs = [v["aggregate"] for k, v in st["models"].items() if k.startswith(fam)]
        if rs:
            rows.append((f"{fam} (TB 3 seed)", {"f1": np.mean([r["f1"] for r in rs]), "f1_ci95": [min(r["f1_ci95"][0] for r in rs), max(r["f1_ci95"][1] for r in rs)],
                                                 "f1_iou0.5": np.mean([r["f1_iou0.5"] for r in rs]), "f1_iou0.7": np.mean([r["f1_iou0.7"] for r in rs]),
                                                 "precision": np.mean([r["precision"] for r in rs]), "recall": np.mean([r["recall"] for r in rs])}))
    return sorted(rows, key=lambda r: r[1]["f1"] or 0)


def fig1(c, st, q, classes):
    cols = [(f"{k}", v["G579"]["per_class"]) for k, v in q.items()]
    cols += [(k, v["per_class"]) for k, v in st["models"].items() if "per_class" in v and ("full" in k or k.endswith("s0"))]
    M = np.array([[100 * (pc[cl]["f1"] or 0) for _, pc in cols] for cl in classes])
    n = [cols[0][1][cl]["n_gt"] for cl in classes] if cols else [0] * len(classes)
    fig, ax = plt.subplots(figsize=(1.6 + 1.25 * len(cols), 0.55 * len(classes) + 1.8))
    im = ax.imshow(M, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(len(cols)), [x[0] for x in cols], rotation=30, ha="right", fontsize=8)
    ax.set_yticks(range(len(classes)), [f"{cl} (gold {k})" for cl, k in zip(classes, n)], fontsize=8)
    for i in range(len(classes)):
        for j in range(len(cols)):
            ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=8, color="white" if M[i, j] > 55 else "black")
    fig.colorbar(im, ax=ax, label="F1 % (IoU 0,3)")
    ax.set_title("F1 theo lớp × model — G-579 (val). Qwen3-VL zero-shot; RF-DETR / YOLO có train (mốc)", fontsize=9)
    _save(fig, c, "fig1_lop_x_model.png")
    if q:                                                              # G-can, chi Qwen3-VL
        fig, ax = plt.subplots(figsize=(7, 0.45 * len(classes) + 1.5))
        w = 0.8 / len(q)
        for j, (k, v) in enumerate(q.items()):
            f = [100 * (v["G_bal"]["per_class"][cl]["f1"] or 0) for cl in classes]
            lo = [100 * v["G_bal"]["per_class"][cl]["f1_ci95"][0] for cl in classes]
            hi = [100 * v["G_bal"]["per_class"][cl]["f1_ci95"][1] for cl in classes]
            y = np.arange(len(classes)) + j * w
            ax.barh(y, f, height=w, label=k, color=["#d08a00", "#8a5a00"][j % 2])
            ax.errorbar(f, y, xerr=[np.subtract(f, lo), np.subtract(hi, f)], fmt="none", ecolor="k", lw=0.8)
        ax.set_yticks(np.arange(len(classes)) + w / 2, [f"{cl} (gold {list(q.values())[0]['G_bal']['per_class'][cl]['n_gt']})" for cl in classes], fontsize=8)
        ax.set_xlabel("F1 % (IoU 0,3) + KTC 95%")
        ax.set_title("Ô 5 'Score the drafts on the gold set' — G-cân (442 khung, cân lớp), từng lớp", fontsize=9)
        ax.legend(fontsize=8)
        _save(fig, c, "fig1b_lop_gcan.png")


def fig2(c, st, q):
    """Hai nhom TACH RIENG (LVL-CONS-003 2.4): zero-shot (khong train) va moc co train — khong xep hang chung."""
    rows = _agg_rows(st, q)
    groups = [("Zero-shot (không train) — đúng điều kiện cold start", [r for r in rows if _col(r[0]) != RCOL]),
              ("Mốc tham chiếu: model CÓ TRAIN trên nhãn Hydro (quyết định 16, ngoài slide)", [r for r in rows if _col(r[0]) == RCOL])]
    n = [max(1, len(g[1])) for g in groups]
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 0.42 * sum(n) + 2.2), gridspec_kw={"height_ratios": n}, sharex=True)
    for ax, (title, gr) in zip(axes, groups):
        for i, (k, r) in enumerate(gr):
            f = 100 * (r["f1"] or 0)
            lo, hi = 100 * r["f1_ci95"][0], 100 * r["f1_ci95"][1]
            ax.barh(i, f, color=_col(k))
            ax.plot([lo, hi], [i, i], color="k", lw=1)
            cf = r.get("f1_crossfit")
            extra = f" (chọn chéo {100 * cf:.1f})" if cf is not None and abs((cf or 0) - (r["f1"] or 0)) > 1e-9 else ""
            ax.text(max(f, hi) + 1, i, f"{f:.1f}{extra}", va="center", fontsize=8)
        ax.set_yticks(range(len(gr)), [r[0] for r in gr], fontsize=8)
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlim(0, 110)
    axes[-1].set_xlabel("F1 gộp % (IoU 0,3) tại ngưỡng tốt nhất (cùng thang Auto_Label, lạc quan); vạch = KTC 95%; () = chọn ngưỡng chéo 2 nửa")
    fig.suptitle("Tìm lỗi (gộp 1 lớp) trên G-579 — đáp án đúng góc xoay", fontsize=10)
    _save(fig, c, "fig2_f1_gop_ktc.png")


def fig3(c, st, q, classes):
    cols = [(k, v["G579"]["per_class"]) for k, v in q.items()]
    cols += [(k, v["per_class"]) for k, v in st["models"].items() if "per_class" in v and "full" in k]
    fig, axes = plt.subplots(1, len(classes), figsize=(2.1 * len(classes), 2.6), sharey=True)
    for a, cl in zip(np.atleast_1d(axes), classes):
        for k, pc in cols:
            a.scatter(100 * (pc[cl]["recall"] or 0), 100 * (pc[cl]["precision"] or 0), color=_col(k), s=28, label=k)
        a.set_title(cl, fontsize=8)
        a.set_xlim(0, 100)
        a.set_ylim(0, 100)
        a.set_xlabel("recall %", fontsize=7)
    np.atleast_1d(axes)[0].set_ylabel("precision %", fontsize=7)
    np.atleast_1d(axes)[-1].legend(fontsize=6, loc="lower right")
    fig.suptitle("Precision / recall theo lớp (G-579): sót nhiều hay báo nhầm nhiều", fontsize=9)
    _save(fig, c, "fig3_pr_theo_lop.png")


def fig4(c, st, q):
    rows = _agg_rows(st, q)
    fig, ax = plt.subplots(figsize=(8, 4))
    x = [0.3, 0.5, 0.7]
    for k, r in rows:
        ax.plot(x, [100 * (r["f1"] or 0), 100 * (r["f1_iou0.5"] or 0), 100 * (r["f1_iou0.7"] or 0)], marker="o", color=_col(k), label=k, lw=1)
    ax.set_xticks(x, ["IoU 0,3", "0,5", "0,7"])
    ax.set_ylabel("F1 gộp %")
    ax.set_title("Độ sát box: F1 khi đòi box trùng chặt hơn (G-579)", fontsize=9)
    ax.legend(fontsize=6, ncol=2)
    _save(fig, c, "fig4_do_sat_box.png")


def fig5(c, q):
    fig, ax = plt.subplots(figsize=(6, 4))
    for k, v in q.items():
        p, f = v["perf"], 100 * (v["G579"]["aggregate"]["f1"] or 0)
        ax.scatter(p["sec_median"], f, s=(p["vram_peak_mb"] or 0) / 15, color=QCOL, alpha=0.7)
        ax.annotate(f"{k}\n{p['sec_median']:.2f} s/lượt · {p['vram_peak_mb'] / 1024:.1f} GB · nạp {p['load_sec']:.0f} s", (p["sec_median"], f), fontsize=7)
    ax.set_xlabel("giây / lượt (trung vị, 1 ảnh × 1 lớp) — RTX 2060 6 GB")
    ax.set_ylabel("F1 gộp % (G-579)")
    ax.set_title("Hiệu năng tại chỗ (SRS-P1-003): cỡ chấm = VRAM đỉnh. GPT: API, không đo được thời gian", fontsize=8)
    _save(fig, c, "fig5_hieu_nang.png")


def fig6(c, q, classes):
    from PIL import Image

    from .data import load_cableinspect, read_ids
    from .vlm_run import _jsonl, parse
    if not q:
        return
    best = max(q, key=lambda k: q[k]["G579"]["aggregate"]["f1"] or 0)
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(read_ids(c["_dir"] / "frames_gold_bal.txt"))
    recs = _jsonl(ROOT / "runs" / "LVL-EXP-001" / f"pred_{best}.jsonl")
    sc = json.loads((c["_dir"] / "results" / f"coord_check_{best}.json").read_text(encoding="utf-8"))["chosen"]
    rng = random.Random(0)                        # khung chon co dinh theo seed, khong theo ket qua
    fig, axes = plt.subplots(2, (len(classes) + 1) // 2, figsize=(4.2 * ((len(classes) + 1) // 2), 5.2))
    for a in axes.ravel():
        a.axis("off")
    for a, cl in zip(axes.ravel(), classes):
        fids = sorted({g.frame_id for g in ds.gts if g.label == cl})
        fid = rng.choice(fids)
        im = Image.open(ds.frames[fid].path).convert("RGB")
        gl = [g.box for g in ds.gts if g.frame_id == fid and g.label == cl]
        pl = parse(recs[(fid, cl)], sc) or [] if (fid, cl) in recs else []
        xs = [b[0] for b in gl + pl] + [b[0] + b[2] for b in gl + pl]
        ys = [b[1] for b in gl + pl] + [b[1] + b[3] for b in gl + pl]
        x0, x1 = max(0, min(xs) - 150), min(im.width, max(xs) + 150)
        y0, y1 = max(0, min(ys) - 120), min(im.height, max(ys) + 120)
        a.imshow(im.crop((int(x0), int(y0), int(x1), int(y1))))
        for b, col in [(b, "lime") for b in gl] + [(b, "red") for b in pl]:
            a.add_patch(plt.Rectangle((b[0] - x0, b[1] - y0), b[2], b[3], fill=False, ec=col, lw=1.5))
        a.set_title(f"{cl} · {fid}", fontsize=7)
    fig.suptitle(f"Kiểm bằng mắt — xanh: gold, đỏ: nháp {best} cho prompt của lớp (1 khung / lớp chọn theo seed 0)", fontsize=9)
    _save(fig, c, "fig6_anh_mau.png")


def fig7(c, st, q):
    rows = [(k, v["G579"]["aggregate_by_group"]) for k, v in q.items()]
    rows += [(k, v["aggregate_by_group"]) for k, v in st["models"].items() if "44/class" not in k]
    groups = sorted(rows[0][1]) if rows else []
    fig, ax = plt.subplots(figsize=(8, 3.6))
    w = 0.8 / max(1, len(rows))
    for j, (k, g) in enumerate(rows):
        ax.bar(np.arange(len(groups)) + j * w, [100 * (g[x] or 0) for x in groups], width=w, color=_col(k), label=k, edgecolor="white")
    ax.set_xticks(np.arange(len(groups)) + 0.4 - w / 2, [f"cáp {x}" for x in groups])
    ax.set_ylabel("F1 gộp %")
    ax.set_title("F1 gộp theo cáp (G-579): độ khó không đều giữa các cáp", fontsize=9)
    ax.legend(fontsize=6, ncol=3)
    _save(fig, c, "fig7_theo_cap.png")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    c = cfg_load(ap.parse_args(argv).config)
    st, q = _load(c)
    classes = sorted(c["class_prompts"])
    fig1(c, st, q, classes)
    fig2(c, st, q)
    fig3(c, st, q, classes)
    fig4(c, st, q)
    if q:
        fig5(c, q)
        fig6(c, q, classes)
    fig7(c, st, q)


if __name__ == "__main__":
    main()
