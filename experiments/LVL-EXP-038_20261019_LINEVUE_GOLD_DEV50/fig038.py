"""LVL-EXP-038 — bieu do so sanh (Andy #1126): truoc / sau thang do Gold LineVue, muc vet theo nguon, chat luong mask SAM 3 theo kieu goi y.
  python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/fig038.py
Doc: results/score_gold_v1.json, results/before_after.json (ghi o day), EXP-037 results/summary.json (Hydro mask)."""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E37 = ROOT / "experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH"
sys.path[:0] = [str(ROOT / "src"), str(E37), str(HERE)]
FIGS = HERE / "figs"
SRC = [("GPT A-box", "A-box", "GPT nguyên khung (box)"), ("GPT A-point", "A-point", "GPT nguyên khung (point)"),
       ("GPT cat cap x2 (S2, khong mask)", "S2", "GPT cắt cáp ×2 (box)"), ("Qwen3-VL-4B (EXP-036, 20 anh)", "Q", "Qwen3-VL-4B (box, 20 ảnh)")]


def before_after():
    import analyze037 as A
    import exp038 as E
    rows = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/gold_linevue/v1/images.json").read_text(encoding="utf-8"))}
    its = {i["image_id"]: i for i in E.items()}
    G = A.gpt_rows()
    s2 = E._jl(E.RUNS / "gpt_crop.jsonl")
    q36 = E._jl(ROOT / "runs/LVL-EXP-036/sam.jsonl")

    def flag(k, iid):
        if k in ("A-box", "A-point"):
            W, H = A.img_size(its[iid]["path"])
            return bool(A.parse(G[f"L50|{iid}|{k}|"]["raw"], W, H))
        if k == "S2":
            return bool(s2[iid]["boxes_xywh"])
        return bool(q36[iid]["dets"]) if iid in q36 else None

    out = {}
    for _, k, _ in SRC:
        for key in ("client", "andy"):
            c = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
            for iid, r in rows.items():
                f = flag(k, iid)
                if f is None:
                    continue
                pos = (r["client_label"] == "anomaly") if key == "client" else (r["andy_label"] == "Anomaly")
                c["TP" if f and pos else "FP" if f else "FN" if pos else "TN"] += 1
            c["P"] = round(c["TP"] / max(1, c["TP"] + c["FP"]), 3)
            c["R"] = round(c["TP"] / max(1, c["TP"] + c["FN"]), 3)
            out[f"{k}|{key}"] = c
    (HERE / "results" / "before_after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main():
    FIGS.mkdir(exist_ok=True)
    ba = before_after()
    sc = json.loads((HERE / "results/score_gold_v1.json").read_text(encoding="utf-8"))["scores"]
    names = [n for _, _, n in SRC]
    x = np.arange(len(SRC))
    # 1. truoc / sau cap anh
    fig, ax = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    for a, m, title in ((ax[0], "P", "Precision cấp ảnh (đúng khi báo 'có lỗi')"), (ax[1], "R", "Recall cấp ảnh (bắt được ảnh lỗi)")):
        b = [ba[f"{k}|client"][m] for _, k, _ in SRC]
        f = [ba[f"{k}|andy"][m] for _, k, _ in SRC]
        a.bar(x - 0.2, b, 0.4, label="TRƯỚC: nhãn khách good / anomaly", color="#adb5bd")
        a.bar(x + 0.2, f, 0.4, label="SAU: Gold LineVue (Andy xác minh)", color="#1c7ed6")
        for i, (u, v) in enumerate(zip(b, f)):
            a.text(i - 0.2, u + 0.02, f"{u:.2f}", ha="center", fontsize=9)
            a.text(i + 0.2, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
        a.set_xticks(x, names, rotation=12)
        a.set_ylim(0, 1.15)
        a.set_title(title)
    ax[0].legend(loc="lower left")
    fig.suptitle("Cùng 50 ảnh, cùng dự đoán — chỉ đổi thước đo: nhãn khách lẫn (20 / 25 ảnh 'good' có vết)")
    fig.tight_layout()
    fig.savefig(FIGS / "before_after_image_level.png", dpi=130)
    plt.close(fig)
    # 2. muc vet
    fig, ax = plt.subplots(figsize=(11, 5))
    for j, (m, col, lab) in enumerate((("defect_P", "#2b8a3e", "Precision vết"), ("defect_R", "#c92a2a", "Recall vết (bắt được bao nhiêu vết)"),
                                         ("defect_F1", "#1c7ed6", "F1 vết"))):
        vals = [sc[s][m] for s, _, _ in SRC]
        ax.bar(x + (j - 1) * 0.27, vals, 0.27, label=lab, color=col)
        for i, v in enumerate(vals):
            ax.text(i + (j - 1) * 0.27, v + 0.015, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xticks(x, names, rotation=10)
    ax.set_ylim(0, 1)
    ax.set_title("Mức VẾT trên Gold LineVue v1 (188 vết, box IoU ≥ 0,3) — chỉ đo được SAU khi có thước")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGS / "defect_level_by_source.png", dpi=130)
    plt.close(fig)
    # 3. mask SAM 3 theo kieu goi y — Hydro (mask chuyen gia doc lap)
    H = json.loads((E37 / "results/summary.json").read_text(encoding="utf-8"))["H20"]
    items = [("Box chuyên gia → SAM 3 (trần)", H["Tran SAM 3 (box chuyen gia)"]["mask_mIoU_gold"], "#e8590c"),
             ("GPT box → SAM 3", H["GPT A-box (khong lop)"]["mask_mIoU_gold"], "#1c7ed6"),
             ("GPT point → SAM 3", H["GPT A-point (khong lop)"]["mask_mIoU_gold"], "#74c0fc"),
             ("Qwen 2B box → SAM 3", H["Qwen qwen2b_box (theo lop, luu EXP-005 / 008)"]["mask_mIoU_gold"], "#868e96"),
             ("Qwen 4B box → SAM 3", H["Qwen qwen4b_box (theo lop, luu EXP-005 / 008)"]["mask_mIoU_gold"], "#868e96"),
             ("Qwen 4B point → SAM 3", H["Qwen qwen4b_point (theo lop, luu EXP-005 / 008)"]["mask_mIoU_gold"], "#ced4da")]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.barh([i[0] for i in items], [i[1] for i in items], color=[i[2] for i in items])
    for k, it in enumerate(items):
        ax.text(it[1] + 0.005, k, f"{it[1]:.3f}", va="center")
    ax.invert_yaxis()
    ax.set_xlim(0, 0.6)
    ax.set_title("Chất lượng mask SAM 3 theo kiểu gợi ý — Hydro DEV20, mask chuyên gia độc lập (EXP-037)")
    fig.tight_layout()
    fig.savefig(FIGS / "mask_quality_by_prompt.png", dpi=130)
    plt.close(fig)
    print("ok")


if __name__ == "__main__":
    main()
