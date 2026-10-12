"""Hinh cho bao cao Word EXP-002. Chay tu goc repo:
  $env:PYTHONPATH='src'; python experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/fig_exp002.py
So lieu doc tu results/*.json va runs/LVL-EXP-002/*.jsonl — khong go tay. Anh minh hoa CHI dung khung DEV (TRAIN) + nhan
chuyen gia tho cua TRAIN: gold chi doc qua ham cham (FID-003 §3.5), khong ve gold."""
import json
import statistics
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402
from lvl.data import load_cableinspect, read_ids  # noqa: E402

RES, FIG, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-002"
KEYS = {"qwen3vl_2b": ("Qwen3-VL 2B", "#2f6db5"), "qwen3vl_4b": ("Qwen3-VL 4B (nf4)", "#d9661f")}
FAULT_SEC = 40          # CA-012: 4 luot 4B dau (51 s) do luc loi nap 2 lan — loai khoi hieu nang
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


M = {k: J(RES / f"metrics_{k}.json") for k in KEYS}
CLS = sorted(M["qwen3vl_2b"]["gold_v1"]["per_class"])


def fig_f1():
    x = np.arange(len(CLS))
    plt.figure(figsize=(10, 3.8))
    for i, (k, (lab, col)) in enumerate(KEYS.items()):
        pc = M[k]["gold_v1"]["per_class"]
        f1 = np.array([100 * (pc[c]["f1"] or 0) for c in CLS])
        lo = np.array([100 * (pc[c]["f1_ci95"] or [0, 0])[0] for c in CLS])
        hi = np.array([100 * (pc[c]["f1_ci95"] or [0, 0])[1] for c in CLS])
        plt.bar(x + (i - 0.5) * 0.38, f1, 0.38, color=col, label=lab,
                yerr=[np.clip(f1 - lo, 0, None), np.clip(hi - f1, 0, None)], capsize=3, ecolor="#555")
    plt.xticks(x, [f"{c}\n({M['qwen3vl_2b']['gold_v1']['per_class'][c]['n_units']} nhóm)" for c in CLS], fontsize=9)
    plt.ylabel("F1 (%) — IoU 0,3")
    plt.title("F1 theo lớp trên gold v1, KTC 95 % (bootstrap theo nhóm đơn vị) — chỉ mô tả", fontsize=11)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "fig1_f1_per_class.png", dpi=150)
    plt.close()


def fig_pr():
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for k, (lab, col) in KEYS.items():
        pc = M[k]["gold_v1"]["per_class"]
        p = [100 * pc[c]["precision"] for c in CLS]
        r = [100 * pc[c]["recall"] for c in CLS]
        ax[0].scatter(r, p, color=col, label=lab, s=40)
        for c, xx, yy in zip(CLS, r, p):
            if xx >= 20 and k == "qwen3vl_4b":                     # nhom gan 0 (bent, long scratch, spaced) ghi chung
                ax[0].annotate(c, (xx, yy), fontsize=8, xytext=(4, 4), textcoords="offset points")
    ax[0].annotate("bent · long scratch · spaced\n(cả 2 model, gần 0)", (3, 1.5), fontsize=8, xytext=(8, 60),
                   textcoords="offset points", arrowprops={"arrowstyle": "->", "color": "#666"})
    ax[0].set_xlabel("Recall (%)")
    ax[0].set_ylabel("Precision (%)")
    ax[0].set_xlim(0, 70)
    ax[0].set_ylim(0, 50)
    ax[0].set_title("Precision rất thấp — tìm được một phần, vẽ thừa nhiều", fontsize=10)
    ax[0].legend(fontsize=8)
    x = np.arange(len(CLS))
    for i, (k, (lab, col)) in enumerate(KEYS.items()):
        v = [100 * M[k]["gold_v1"]["per_class"][c]["image"]["fpr_clean"] for c in CLS]
        ax[1].bar(x + (i - 0.5) * 0.38, v, 0.38, color=col, label=lab)
    ax[1].set_xticks(x, CLS, rotation=25, fontsize=8)
    ax[1].set_ylabel("% khung không có lớp đó mà vẫn vẽ box")
    ax[1].set_ylim(0, 105)
    ax[1].set_title("Hỏi “tìm lớp X” → model vẽ box ở hầu hết khung", fontsize=10)
    plt.tight_layout()
    plt.savefig(FIG / "fig2_precision_recall.png", dpi=150)
    plt.close()


def fig_calibration():
    cal = J(RES / "calibration.json")
    names = [k for k, v in cal.items() if isinstance(v, dict)]
    exp = [cal[n]["expect"] for n in names]
    got = [cal[n]["f1"] for n in names]
    x = np.arange(len(names))
    plt.figure(figsize=(9, 3.3))
    plt.bar(x - 0.2, exp, 0.4, label="Số Auto_Label đã công bố", color="#9bb7d4")
    plt.bar(x + 0.2, got, 0.4, label="LVL tính lại (dự đoán đã lưu)", color="#1f3a5f")
    for i, n in enumerate(names):
        plt.text(i, max(exp[i], got[i]) + 2, f"Δ {cal[n]['diff']:+.2f}", ha="center", fontsize=8)
    plt.xticks(x, names, fontsize=8, rotation=10)
    plt.ylabel("F1 gộp (%) — G-579")
    plt.ylim(0, 95)
    plt.title("B3 hiệu chuẩn thang chấm: lệch tối đa ≤ 0,04 điểm (ngưỡng 0,2) — bộ chấm LVL tái lập đúng", fontsize=10)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG / "fig3_calibration.png", dpi=150)
    plt.close()


def fig_perf():
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.3))
    info = {}
    for k, (lab, col) in KEYS.items():
        rows = [json.loads(x) for x in (RUNS / f"pred_{k}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        ok = [r for r in rows if r["sec"] < FAULT_SEC]
        secs = [r["sec"] for r in ok]
        info[k] = {"n": len(ok), "excluded": len(rows) - len(ok), "sec_median": statistics.median(secs),
                   "vram_peak": max(r["vram_peak_mb"] for r in ok)}
        ax[0].hist(secs, bins=np.arange(0, 6.01, 0.1), alpha=0.6, color=col, label=f"{lab} (trung vị {info[k]['sec_median']:.2f} s)")
    ax[0].set_xlabel("giây / lượt hỏi")
    ax[0].set_ylabel("số lượt")
    ax[0].legend(fontsize=8)
    ax[0].set_title("Tốc độ (bỏ 4 lượt lỗi CA-012)", fontsize=10)
    ax[1].bar([KEYS[k][0] for k in KEYS], [info[k]["vram_peak"] for k in KEYS], color=[KEYS[k][1] for k in KEYS])
    ax[1].axhline(5.5 * 1024, color="red", ls="--")
    ax[1].text(1.4, 5.5 * 1024 + 80, "ngưỡng 5,5 GB", color="red", ha="right", fontsize=8)
    for i, k in enumerate(KEYS):
        ax[1].text(i, info[k]["vram_peak"] + 80, f"{info[k]['vram_peak']:,} MB", ha="center", fontsize=9)
    ax[1].set_ylim(0, 6.5 * 1024)
    ax[1].set_ylabel("VRAM đỉnh (MB)")
    ax[1].set_title("Bộ nhớ GPU — RTX 2060 6 GB", fontsize=10)
    plt.tight_layout()
    plt.savefig(FIG / "fig4_performance.png", dpi=150)
    plt.close()
    return info


def fig_dev_examples(c002):
    """3 khung DEV (TRAIN): nhan chuyen gia (xanh la) vs box 2B (do) / 4B (xanh duong) cho lop co tren khung."""
    ds = load_cableinspect(ROOT / c002["data"]["root"]).subset(read_ids(HERE / c002["dev"]["frames"]))
    recs = {k: vlm_run._jsonl(RUNS / f"dev_{k}.jsonl") for k in KEYS}
    by_f = {}
    for g in ds.gts:
        by_f.setdefault(g.frame_id, []).append(g)
    frames = sorted(by_f, key=lambda f: (-len(by_f[f]), f))[:3]
    fig, ax = plt.subplots(len(frames), 1, figsize=(10, 2.6 * len(frames)))
    for a, f in zip(np.atleast_1d(ax), frames):
        img = cv2.cvtColor(cv2.imread(ds.frames[f].path), cv2.COLOR_BGR2RGB)
        ys = []
        for g in by_f[f]:
            x, y, w, h = map(int, g.box)
            cv2.rectangle(img, (x, y), (x + w, y + h), (40, 200, 60), 6)
            ys += [y, y + h]
            for k, col in (("qwen3vl_2b", (230, 50, 50)), ("qwen3vl_4b", (40, 110, 255))):
                r = recs[k].get((f, g.label))
                for b in (vlm_run.parse(r, "rel1000") or []) if r else []:
                    bx, by, bw, bh = map(int, b)
                    cv2.rectangle(img, (bx, by), (bx + bw, by + bh), col, 3)
                    ys += [by, by + bh]
        y0, y1 = max(0, min(ys) - 60), min(img.shape[0], max(ys) + 60)
        a.imshow(img[y0:y1])
        a.axis("off")
        a.set_title(f"{f} — lớp: {', '.join(sorted({g.label for g in by_f[f]}))}", fontsize=9)
    fig.suptitle("Ví dụ khung DEV (TRAIN, không phải gold): xanh lá = nhãn chuyên gia · đỏ = 2B · xanh dương = 4B", fontsize=10)
    plt.tight_layout()
    plt.savefig(FIG / "fig5_dev_examples.png", dpi=130)
    plt.close()
    return frames


if __name__ == "__main__":
    from lvl.bench import cfg_load
    FIG.mkdir(exist_ok=True)
    fig_f1()
    fig_pr()
    fig_calibration()
    info = {"perf_clean": fig_perf(), "dev_example_frames": fig_dev_examples(cfg_load(HERE / "config.yaml"))}
    (RES / "fig_info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=1, ensure_ascii=False))
