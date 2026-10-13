"""Hinh EXP-004 (Andy #314 "ket qua the nao, bao cao co hinh anh"): DIEM (EXP-004) vs BOX (EXP-002), cung gold v1, cung model.
Ve cho model nao DA CO results/metrics_<model>.json (4B dang chay -> them khi xong). So doc tu results/*.json, khong go tay.
fig1_point_vs_box.png — P / R / F1 gop + Recall / Precision theo lop · fig2_point_examples.png — 4 khung gold (cung khung fig8 EXP-002)
Chay tu goc repo: python experiments/LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD/fig_exp004.py"""
import json
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np
from scipy.optimize import linear_sum_assignment

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E2 = HERE.parent / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03"
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402
from lvl.bench import cfg_load  # noqa: E402
from lvl.data import load_cableinspect, read_ids  # noqa: E402
from lvl.score import _hit  # noqa: E402

NAME = {"qwen3vl_2b": "Qwen3-VL 2B", "qwen3vl_4b": "Qwen3-VL 4B"}
FIG = HERE / "figs"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


KEYS = [k for k in NAME if (HERE / "results" / f"metrics_{k}.json").exists()]
PT = {k: J(HERE / "results" / f"metrics_{k}.json") for k in KEYS}
BX = {k: J(E2 / "results" / f"metrics_{k}.json") for k in KEYS}
CLS = sorted(PT[KEYS[0]]["gold_v1"]["per_class"])


def p(x):
    return 100 * (x or 0)


def fig_compare():
    fig, ax = plt.subplots(1 + len(KEYS), 1, figsize=(13, 4.2 + 4.2 * len(KEYS)),
                           gridspec_kw={"height_ratios": [1] + [1.25] * len(KEYS)})
    a = ax[0]
    x, w = np.arange(3), 0.2
    bars = []
    for k in KEYS:
        bars += [(f"{NAME[k]} · BOX (EXP-002)", BX[k]["gold_v1"]["aggregate"], "#9ab7de" if k.endswith("2b") else "#f0b48a"),
                 (f"{NAME[k]} · ĐIỂM (EXP-004)", PT[k]["gold_v1"]["aggregate"], "#2f6db5" if k.endswith("2b") else "#d9661f")]
    for i, (lab, g, col) in enumerate(bars):
        v = [p(g["f1"]), p(g["precision"]), p(g["recall"])]
        r = a.bar(x + (i - (len(bars) - 1) / 2) * w, v, w, color=col, label=lab)
        for b_, val in zip(r, v):
            a.text(b_.get_x() + b_.get_width() / 2, val + 1, f"{val:.1f}", ha="center", fontsize=8.5, fontweight="bold")
    a.set_xticks(x, ["F1", "Precision (đúng / vẽ ra)", "Recall (tìm được / lỗi thật)"])
    a.set_ylim(0, 80)
    a.set_ylabel("%")
    a.set_title("GỘP (7 lớp = 1 lớp “lỗi”) — điểm: Recall TĂNG, Precision GIẢM so với box", loc="left", fontweight="bold")
    a.legend(frameon=False, fontsize=8.5, ncol=2)
    for j, k in enumerate(KEYS, 1):
        b = ax[j]
        y = np.arange(len(CLS))
        pt, bx = PT[k]["gold_v1"]["per_class"], BX[k]["gold_v1"]["per_class"]
        for off, (lab, d, col, met) in zip((-0.3, -0.1, 0.1, 0.3), [
                ("Recall box", bx, "#9ab7de", "recall"), ("Recall điểm", pt, "#2f6db5", "recall"),
                ("Precision box", bx, "#f3c9a8", "precision"), ("Precision điểm", pt, "#d9661f", "precision")]):
            v = [p(d[c][met]) for c in CLS]
            r = b.barh(y + off, v, 0.2, color=col, label=lab)
            for rr, val in zip(r, v):
                b.text(val + 0.6, rr.get_y() + rr.get_height() / 2, f"{val:.1f}", va="center", fontsize=7)
        b.set_yticks(y, [f"{c}\n({pt[c]['n_gt']} box gold)" for c in CLS], fontsize=8.5)
        b.invert_yaxis()
        b.set_xlim(0, 105)
        b.set_xlabel("%")
        b.set_title(f"{NAME[k]} — TÁCH 7 LỚP: Recall / Precision của box và điểm", loc="left", fontweight="bold")
        b.legend(frameon=False, fontsize=8, loc="upper right", ncol=2)
    fig.suptitle("EXP-004 — Qwen trả ĐIỂM vs BOX trên cùng hydro_sim gold v1 (289 khung · 494 box)\n"
                 "Điểm trúng = nằm trong box gold cùng lớp · box trúng = IoU ≥ 0,3 → luật điểm DỄ hơn", fontsize=12, fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.94))
    plt.savefig(FIG / "fig1_point_vs_box.png", dpi=140)
    plt.close()


def assign(preds, gts):
    if not preds or not gts:
        return set(), set()
    m = np.array([[_hit(pp, g.box) for g in gts] for pp in preds])
    wgt = np.where(m >= 0.3, min(len(preds), len(gts)) + 1 + m, 0.0)
    r, c = linear_sum_assignment(-wgt)
    ok = [(i, j) for i, j in zip(r, c) if m[i, j] >= 0.3]
    return {i for i, _ in ok}, {j for _, j in ok}


def fig_examples():
    c = cfg_load(HERE / "config.yaml")
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(read_ids(HERE / c["gold"]["gold_v1"]["frames"]))
    frames = [x["frame"] for x in J(E2 / "results" / "fig8_info.json")["panels"]][::2]      # cung 4 khung fig8 EXP-002
    gts_f = {}
    for g in ds.gts:
        gts_f.setdefault(g.frame_id, []).append(g)
    recs = {k: vlm_run._jsonl(ROOT / "runs" / "LVL-EXP-004" / f"pred_{k}.jsonl") for k in KEYS}
    fig, ax = plt.subplots(len(frames), len(KEYS), figsize=(7.5 * len(KEYS), 2.9 * len(frames)), squeeze=False)
    info = []
    for row, f in enumerate(frames):
        gts = gts_f[f]
        for col, k in enumerate(KEYS):
            pts = []
            for cl in sorted(c["class_prompts"]):
                r = recs[k].get((f, cl))
                pts += list(vlm_run.parse(r, "rel1000") or []) if r else []
            hit_p, hit_g = assign(pts, gts)
            img = cv2.cvtColor(cv2.imread(ds.frames[f].path), cv2.COLOR_BGR2RGB)
            ys = []
            for j, g in enumerate(gts):
                x, y, w, h = map(int, g.box)
                cv2.rectangle(img, (x, y), (x + w, y + h), (40, 190, 60) if j in hit_g else (255, 200, 0), 7)
                ys += [y, y + h]
            for i, q in enumerate(pts):
                cx, cy = int(q[0]), int(q[1])
                cv2.circle(img, (cx, cy), 14, (40, 110, 255) if i in hit_p else (230, 40, 40), -1)
                cv2.circle(img, (cx, cy), 14, (255, 255, 255), 3)
                ys += [cy - 20, cy + 20]
            y0, y1 = max(0, min(ys) - 50), min(img.shape[0], max(ys) + 50)
            a = ax[row, col]
            a.imshow(img[y0:y1])
            a.axis("off")
            n = (len(hit_p), len(pts) - len(hit_p), len(gts) - len(hit_g))
            a.set_title(f"{NAME[k]} ĐIỂM — đúng {n[0]} · thừa {n[1]} · sót {n[2]}\n{f}", fontsize=9.5, loc="left")
            info.append({"frame": f, "model": k, "tp": n[0], "fp": n[1], "fn": n[2]})
    fig.suptitle("EXP-004 — Ví dụ ĐIỂM trên khung gold v1 (cùng khung Hình 3 EXP-002)\nxanh lá = gold được trúng · vàng = gold bị SÓT · "
                 "chấm xanh dương = điểm ĐÚNG · chấm đỏ = điểm THỪA", fontsize=10.5)
    plt.tight_layout(rect=(0, 0, 1, 0.94))
    plt.savefig(FIG / "fig2_point_examples.png", dpi=120)
    plt.close()
    return info


def fig_points_per_answer():
    """Hinh 3: moi cau tra loi co bao nhieu diem (0 = rong / khong doc duoc) + phan diem den tu cau tra loi lap >= 6 diem."""
    import collections
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    stats = {}
    for i, k in enumerate(KEYS):
        recs = [json.loads(x) for x in (ROOT / "runs" / "LVL-EXP-004" / f"pred_{k}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        n = [len(vlm_run.parse(r, "rel1000") or []) for r in recs]
        unp = sum(vlm_run.parse(r, "rel1000") is None for r in recs)
        c = collections.Counter(min(x, 6) for x in n)
        lab = ["0", "1", "2", "3", "4", "5", "≥ 6"]
        v = [c.get(j, 0) for j in range(7)]
        col = "#2f6db5" if k.endswith("2b") else "#d9661f"
        b = ax[0].bar(np.arange(7) + (i - 0.5) * 0.4, v, 0.4, color=col, label=NAME[k])
        for r_, val in zip(b, v):
            ax[0].text(r_.get_x() + r_.get_width() / 2, val + 15, str(val), ha="center", fontsize=8)
        big = sum(x for x in n if x >= 6)
        stats[k] = {"calls": len(recs), "unparsed": unp, "one_point": c.get(1, 0), "runaway_calls": sum(x >= 6 for x in n),
                    "runaway_points": big, "points": sum(n)}
    ax[0].set_xticks(np.arange(7), ["0", "1", "2", "3", "4", "5", "≥ 6"])
    ax[0].set_xlabel("Số điểm trong một câu trả lời (0 = rỗng hoặc không đọc được)")
    ax[0].set_ylabel("Số câu trả lời (/ 2.023)")
    ax[0].set_title("A. Gần như luôn trả ĐÚNG 1 điểm / câu hỏi", loc="left", fontweight="bold")
    ax[0].legend(frameon=False)
    y = np.arange(len(KEYS))
    for i, k in enumerate(KEYS):
        s = stats[k]
        normal = s["points"] - s["runaway_points"]
        ax[1].barh(i, normal, color="#9e9e9e", label="điểm từ câu trả lời bình thường" if i == 0 else None)
        ax[1].barh(i, s["runaway_points"], left=normal, color="#d9534f", label="điểm từ câu trả lời LẶP ≥ 6 điểm" if i == 0 else None)
        ax[1].text(s["points"] + 30, i, f"{s['runaway_points']} / {s['points']} điểm ({100 * s['runaway_points'] / s['points']:.0f} %) "
                   f"từ {s['runaway_calls']} câu trả lời lặp · không đọc được {s['unparsed']} ({100 * s['unparsed'] / s['calls']:.1f} %)",
                   va="center", fontsize=9)
    ax[1].set_yticks(y, [NAME[k] for k in KEYS])
    ax[1].invert_yaxis()
    ax[1].set_xlim(0, max(s["points"] for s in stats.values()) * 2.3)
    ax[1].set_xlabel("Tổng số điểm trả về")
    ax[1].set_title("B. Câu trả lời LẶP tạo phần lớn điểm thừa (4B) · 2B hỏng định dạng", loc="left", fontweight="bold")
    ax[1].legend(frameon=False, loc="lower right", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(FIG / "fig3_points_per_answer.png", dpi=140)
    plt.close()
    return stats


def fig_evaluation():
    """Hinh 4: cach cham DIEM + phep tinh P / R / F1 tu TP / FP / FN (gop, 2 model)."""
    from matplotlib.patches import FancyBboxPatch
    fig, (top, bot) = plt.subplots(2, 1, figsize=(14, 7.5), gridspec_kw={"height_ratios": [0.75, 1]})
    fig.suptitle("EXP-004 — Cách chấm ĐIỂM và kết quả đếm (gold v1, gộp 7 lớp)", fontsize=13, fontweight="bold")
    top.set_xlim(0, 100)
    top.set_ylim(0, 26)
    top.axis("off")
    n = {k: PT[k]["gold_v1"]["aggregate"]["n_pred"] for k in KEYS}
    steps = [(1, "Đầu vào\nẢnh hydro_sim\ngold v1 · 289 khung\n+ câu hỏi 1 lớp", "#e8eef7"),
             (21, "Model\nQwen3-VL 2B / 4B\n“Point to every …”", "#fbe6d5"),
             (41, "Đầu ra\nĐiểm (x, y), gộp 7 lớp\n" + " · ".join(f"{NAME[k].split()[-1]} {n[k]:,}" for k in KEYS) + " điểm", "#e8eef7"),
             (61, "Ghép 1–1 với box gold\n(gộp: không xét tên lớp)\nĐÚNG khi điểm NẰM TRONG box", "#eef5e9"),
             (81, "Đếm\nTP · FP · FN\n→ P · R · F1", "#f3e8f5")]
    for x0, txt, col in steps:
        top.add_patch(FancyBboxPatch((x0, 9), 17, 15, boxstyle="round,pad=0.4", fc=col, ec="#1f3a5f", lw=1.3))
        top.text(x0 + 8.5, 16.5, txt, ha="center", va="center", fontsize=9.5)
    for x0 in (18.6, 38.6, 58.6, 78.6):
        top.annotate("", (x0 + 2.2, 16.5), (x0, 16.5), arrowprops={"arrowstyle": "-|>", "color": "#1f3a5f", "lw": 1.6})
    top.text(50, 3.5, "Luật điểm DỄ hơn box (box cần IoU ≥ 0,3) · một box gold chỉ nhận 1 điểm đúng; điểm thứ hai trong cùng box = THỪA\n"
             "Precision = TP / (TP + FP)   ·   Recall = TP / (TP + FN)   ·   F1 = 2·TP / (2·TP + FP + FN)", ha="center", va="center",
             fontsize=9.5, color="#333333")
    g = {k: PT[k]["gold_v1"]["aggregate"] for k in KEYS}
    y = np.arange(len(KEYS))
    left = np.zeros(len(KEYS))
    for key, lab, col in [("tp", "TP — điểm đúng", "#3a9d5d"), ("fp", "FP — điểm thừa", "#d9534f"), ("fn", "FN — lỗi bị sót", "#9e9e9e")]:
        v = np.array([g[k][key] for k in KEYS])
        bars = bot.barh(y, v, left=left, color=col, label=lab, height=0.5)
        for r_, val in zip(bars, v):
            bot.text(r_.get_x() + r_.get_width() / 2, r_.get_y() + r_.get_height() / 2, str(val), ha="center", va="center",
                     color="white", fontweight="bold")
        left += v
    for i, k in enumerate(KEYS):
        tp, fp, fn = g[k]["tp"], g[k]["fp"], g[k]["fn"]
        bot.text(left[i] + 40, i, f"Precision = {tp} / {tp + fp} = {p(g[k]['precision']):.1f} %\nRecall     = {tp} / {tp + fn} = "
                 f"{p(g[k]['recall']):.1f} %\nF1         = {2 * tp} / {2 * tp + fp + fn} = {p(g[k]['f1']):.1f} %",
                 va="center", fontsize=9.5, family="DejaVu Sans Mono")
    bot.set_yticks(y, [NAME[k] for k in KEYS])
    bot.invert_yaxis()
    bot.set_xlim(0, left.max() * 1.75)
    bot.set_xlabel("Số điểm / số lỗi")
    bot.legend(frameon=False, loc="lower right", ncol=3)
    bot.set_title("Từ số đếm ra chỉ số — tìm được nhiều lỗi (TP cao, FN thấp) nhưng điểm thừa (FP) rất nhiều", loc="left", fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.95))
    plt.savefig(FIG / "fig4_evaluation.png", dpi=140)
    plt.close()

if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    fig_compare()
    info = fig_examples()
    ppa = fig_points_per_answer()
    fig_evaluation()
    (HERE / "results" / "fig_info.json").write_text(json.dumps({"models": KEYS, "examples": info, "points_per_answer": ppa}, indent=1) + "\n", encoding="utf-8")
    print("models:", KEYS)
    print(json.dumps(info))
