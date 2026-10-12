"""Hinh cho bao cao Word EXP-001. Chay tu goc repo:
  python experiments/LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579/fig_exp001.py
So doc tu results/*.json — khong go tay. Mo: tat ca tren G-579 (579 khung val cu, 441 box, 29 loi vat ly)."""
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
RES, FIG = HERE / "results", HERE / "figs"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


S = J(RES / "stored_rescored.json")["models"]
Q = J(RES / "metrics_qwen3vl_2b.json")
MAIN = [  # (ten hien thi, ket qua aggregate, nhom)
    ("RF-DETR 7 lớp (train đủ)", S["RF-DETR 7cls full"]["aggregate"], "train"),
    ("YOLO11n 7 lớp (train đủ)", S["YOLO11n 7cls full"]["aggregate"], "train"),
    ("GPT-6 Astra", S["GPT-6 Astra"]["aggregate"], "api"),
    ("Qwen3-VL-2B (LVL, tại chỗ)", Q["G579"]["aggregate"], "lvl"),
    ("Qwen2.5-VL-3B", S["Qwen2.5-VL-3B"]["aggregate"], "open"),
    ("GPT-4o", S["GPT-4o"]["aggregate"], "api"),
    ("InternVL3-2B", S["InternVL3-2B"]["aggregate"], "open"),
]
COL = {"train": "#7f8c8d", "api": "#8e44ad", "lvl": "#d9661f", "open": "#2f6db5"}
LEG = {"train": "có train (mốc tham chiếu)", "api": "API độc quyền, zero-shot", "lvl": "Qwen3-VL — đo mới tại chỗ, hỏi theo lớp",
       "open": "VLM mở, zero-shot (đã lưu)"}


def fig_f1():
    names = [m[0] for m in MAIN][::-1]
    agg = [m[1] for m in MAIN][::-1]
    grp = [m[2] for m in MAIN][::-1]
    f1 = np.array([100 * a["f1"] for a in agg])
    lo = np.array([100 * a["f1_ci95"][0] for a in agg])
    hi = np.array([100 * a["f1_ci95"][1] for a in agg])
    plt.figure(figsize=(9.5, 4))
    plt.barh(names, f1, xerr=[f1 - lo, hi - f1], color=[COL[g] for g in grp], capsize=3, ecolor="#444")
    for i, v in enumerate(f1):
        plt.text(hi[i] + 1, i, f"{v:.1f}", va="center", fontsize=9, fontweight="bold")
    from matplotlib.patches import Patch
    plt.legend(handles=[Patch(color=c, label=LEG[g]) for g, c in COL.items()], fontsize=8, loc="lower right")
    plt.xlabel("F1 gộp (%) — IoU 0,3, KTC 95 % bootstrap theo lỗi vật lý")
    plt.xlim(0, 100)
    plt.title("G-579: Qwen3-VL-2B zero-shot so với GPT-6 và các model đã lưu", fontsize=11)
    plt.tight_layout()
    plt.savefig(FIG / "fig1_f1_models.png", dpi=150)
    plt.close()


def fig_pr():
    plt.figure(figsize=(7, 4.6))
    for n, a, g in MAIN:
        plt.scatter(100 * a["recall"], 100 * a["precision"], s=70, color=COL[g])
        off = {"GPT-6 Astra": (-75, 6), "YOLO11n 7 lớp (train đủ)": (6, -12)}.get(n, (5, 4))
        plt.annotate(n, (100 * a["recall"], 100 * a["precision"]), fontsize=8, xytext=off, textcoords="offset points")
    plt.xlabel("Recall (%) — tìm được bao nhiêu lỗi")
    plt.ylabel("Precision (%) — box đúng / box vẽ ra")
    plt.xlim(0, 100)
    plt.ylim(0, 100)
    plt.title("Qwen3-VL-2B tìm được nhiều (recall cao) nhưng vẽ thừa rất nhiều", fontsize=11)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG / "fig2_precision_recall.png", dpi=150)
    plt.close()


def fig_calibration():
    cal = J(RES / "calibration.json")
    names = [k for k, v in cal.items() if isinstance(v, dict)]
    x = np.arange(len(names))
    plt.figure(figsize=(9, 3.3))
    plt.bar(x - 0.2, [cal[n]["expect"] for n in names], 0.4, label="Số Auto_Label đã công bố", color="#9bb7d4")
    plt.bar(x + 0.2, [cal[n]["f1"] for n in names], 0.4, label="LVL tính lại (dự đoán đã lưu)", color="#1f3a5f")
    for i, n in enumerate(names):
        plt.text(i, max(cal[n]["expect"], cal[n]["f1"]) + 2, f"Δ {cal[n]['diff']:+.2f}", ha="center", fontsize=8)
    plt.xticks(x, names, fontsize=8, rotation=10)
    plt.ylabel("F1 gộp (%) — đáp án cũ")
    plt.ylim(0, 95)
    plt.title("B3 hiệu chuẩn: bộ chấm LVL tái lập số của dự án trước (lệch ≤ 0,04, ngưỡng 0,2)", fontsize=10)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG / "fig3_calibration.png", dpi=150)
    plt.close()


def fig_per_class():
    cls = sorted(Q["G579"]["per_class"])
    x = np.arange(len(cls))
    series = [("Qwen3-VL-2B (zero-shot)", [Q["G579"]["per_class"][c]["f1"] for c in cls], COL["lvl"]),
              ("RF-DETR (train đủ)", [S["RF-DETR 7cls full"]["per_class"][c]["f1"] for c in cls], "#7f8c8d"),
              ("YOLO11n (train đủ)", [S["YOLO11n 7cls full"]["per_class"][c]["f1"] for c in cls], "#b2babb")]
    plt.figure(figsize=(10, 3.6))
    for i, (lab, v, c) in enumerate(series):
        plt.bar(x + (i - 1) * 0.27, [100 * (t or 0) for t in v], 0.27, label=lab, color=c)
    plt.xticks(x, [f"{c}\n({Q['G579']['per_class'][c]['n_units']} lỗi)" for c in cls], fontsize=8)
    plt.ylabel("F1 (%) — IoU 0,3")
    plt.title("Theo lớp trên G-579 — CHỈ MÔ TẢ (chỉ 3 / 7 lớp có ≥ 5 lỗi vật lý; phép chia cũ lệch lớp)", fontsize=10)
    plt.ylim(0, 118)
    plt.legend(fontsize=8, ncol=3, loc="upper center")
    plt.tight_layout()
    plt.savefig(FIG / "fig4_per_class.png", dpi=150)
    plt.close()


def fig_few_label():
    """Mon tham chieu: model co train voi chi 44 box / lop (3 seed) vs train du — zero-shot con cach bao xa."""
    rows = [("RF-DETR", "RF-DETR 7cls full", "RF-DETR 7cls 44/class s{}"), ("YOLO11n", "YOLO11n 7cls full", "YOLO11n 7cls 44/class s{}")]
    plt.figure(figsize=(8, 3.3))
    for i, (lab, full, few) in enumerate(rows):
        f = [100 * S[few.format(s)]["aggregate"]["f1"] for s in range(3)]
        plt.scatter([i] * 3, f, color="#2f6db5", s=40, label="44 box / lớp (3 seed)" if i == 0 else None, zorder=3)
        plt.scatter([i], [100 * S[full]["aggregate"]["f1"]], color="#1f3a5f", marker="D", s=60, label="train đủ" if i == 0 else None, zorder=3)
    plt.axhline(100 * Q["G579"]["aggregate"]["f1"], color=COL["lvl"], ls="--")
    plt.text(1.45, 100 * Q["G579"]["aggregate"]["f1"] + 1.5, "Qwen3-VL-2B zero-shot", color=COL["lvl"], ha="right", fontsize=8)
    plt.axhline(100 * S["GPT-6 Astra"]["aggregate"]["f1"], color=COL["api"], ls=":")
    plt.text(1.45, 100 * S["GPT-6 Astra"]["aggregate"]["f1"] + 1.5, "GPT-6 zero-shot", color=COL["api"], ha="right", fontsize=8)
    plt.xticks([0, 1], [r[0] for r in rows])
    plt.xlim(-0.5, 1.5)
    plt.ylim(0, 100)
    plt.ylabel("F1 gộp (%)")
    plt.title("Mốc tham chiếu: model train với chỉ 44 box / lớp đã vượt xa zero-shot", fontsize=10)
    plt.legend(fontsize=8, loc="lower left")
    plt.tight_layout()
    plt.savefig(FIG / "fig5_few_label_reference.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig_f1()
    fig_pr()
    fig_calibration()
    fig_per_class()
    fig_few_label()
    print("ok")
