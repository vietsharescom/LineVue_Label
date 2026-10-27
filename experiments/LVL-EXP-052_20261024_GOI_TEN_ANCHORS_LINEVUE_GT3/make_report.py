"""LVL-EXP-052: hinh so sanh + bao cao Word tu README (dung bo chuyen Markdown -> Word cua LVL-RPT-019, nhu EXP-053 / 056).
  python experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/make_report.py --ver v1.2"""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_p = next((ROOT / "docs/records/reports").glob("LVL-RPT-019_*")) / "make_report.py"
_s = importlib.util.spec_from_file_location("rpt019_make", _p)
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)


def fig():
    """Hinh 1: top-1 / top-3 goi ten — EXP-053 (GT3, box Andy, 25/10) vs EXP-052 (VALID, box Andy + nhap R1-tile) + moc."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    e53 = json.loads((ROOT / "experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/results/score.json").read_text(encoding="utf-8"))["ten_oracle"]
    c = e53["cau_hinh"]
    s = json.loads((HERE / "results/score_valid.json").read_text(encoding="utf-8"))["ket_qua"]
    a, b = s["a_nhap_R1tile"], s["b_box_Andy"]
    rows = [  # (nhan, top1, top3, moc top1, xao top1)
        ("EXP-053 GT3 · box Andy\nlogistic (25/10)", c["A-moi logistic K=all"]["top1"], c["A-moi logistic K=all"]["top3"], e53["moc_lop_dong_nhat"]["top1"],
         c["A-moi knn K=all XAO NHAN (sanity)"]["top1"]),
        ("EXP-053 GT3 · box Andy\nkNN (25/10)", c["A-moi knn K=all"]["top1"], c["A-moi knn K=all"]["top3"], e53["moc_lop_dong_nhat"]["top1"],
         c["A-moi knn K=all XAO NHAN (sanity)"]["top1"]),
        ("EXP-052 VALID · box Andy\nlogistic (27/10)", b["top1"], b["top3"], b["moc_doan_1_lop_top1"], b["xao_nhan_top1_tb"]),
        ("EXP-052 VALID · nháp R1-tile\nlogistic (27/10)", a["top1"], a["top3"], a["moc_doan_1_lop_top1"], a["xao_nhan_top1_tb"]),
    ]
    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.dpi": 160})
    fig_, ax = plt.subplots(figsize=(11, 4.2))
    w = 0.2
    ser = [("top-1 gọi tên", 1, "#2a78d6"), ("mốc: đoán 1 lớp đông nhất", 3, "#8a8a85"), ("xáo nhãn ảnh mẫu", 4, "#e87ba4"), ("top-3 gọi tên", 2, "#86b6ef")]
    for j, (lab, idx, col) in enumerate(ser):
        xs = [i + (j - 1.5) * w for i in range(len(rows))]
        ys = [r[idx] for r in rows]
        bars = ax.bar(xs, ys, w * 0.92, color=col, label=lab, zorder=2)
        for bb, y in zip(bars, ys):
            ax.text(bb.get_x() + bb.get_width() / 2, y + 0.012, f"{y:.2f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([r[0] for r in rows], fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y", color="#e4e3df", lw=0.6)
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper left")
    ax.set_title("Hình 1. Gọi tên bằng ảnh mẫu — EXP-053 (25/10, GT3) vs EXP-052 (27/10, VALID); top-3 VALID: mốc 'luôn gợi ý 3 lớp đông nhất' = 0,94–0,97",
                 loc="left", fontsize=10)
    fig_.tight_layout()
    (HERE / "figs").mkdir(exist_ok=True)
    fig_.savefig(HERE / "figs" / "fig1_so_sanh_goi_ten.png")
    plt.close(fig_)


def build(ver):
    from docx import Document
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10)
    for sct in doc.sections:
        sct.left_margin = sct.right_margin = Cm(1.8)
    R.md(doc, HERE / "README.md")
    out = HERE / f"report_{ver}.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    ap.add_argument("--fig", action="store_true")
    A = ap.parse_args()
    if A.fig:
        fig()
    print("ghi", build(A.ver))
