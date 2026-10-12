"""ENGLISH figures for the EXP-002 report (Andy #295, for James). Runs the SAME plotting code (fig_results.py, fig_examples.py,
EXP-001 fig_exp001.fig_f1) with only the label text replaced VI -> EN, so every number is identical to the Vietnamese figures.
Output: figs/en/*.png. Does not rewrite results/*.json. Run from repo root:
  python experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/fig_en.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
EN = HERE / "figs" / "en"

R_RESULTS = [
    ("EXP-002 — Qwen3-VL 2B vs 4B tìm lỗi (box) trên hydro_sim gold v1 · 289 khung · 494 box · F1 @ IoU 0,3\\nCột TRÁI = GỘP (7 lớp = 1 lớp “lỗi”)   ·   Cột PHẢI = TÁCH 7 LỚP (phải đúng tên lớp)",
     "EXP-002 — Qwen3-VL 2B vs 4B defect detection (box) on hydro_sim gold v1 · 289 frames · 494 boxes · F1 @ IoU 0.3\\nLEFT column = MERGED (7 classes = 1 class “defect”)   ·   RIGHT column = PER CLASS (class name must match)"),
    ('"Precision\\n(box đúng / box vẽ)", "Recall\\n(lỗi tìm được / lỗi thật)"', '"Precision\\n(correct / drawn)", "Recall\\n(found / true defects)"'),
    ("A. GỘP (7 lớp = 1 lớp “lỗi”, không xét tên lớp) — 2B ≈ 4B", "A. MERGED (7 classes = 1 “defect” class, name ignored) — 2B ≈ 4B"),
    ("box · {M['qwen3vl_2b']['per_class'][c]['n_units']} nhóm", "boxes · {M['qwen3vl_2b']['per_class'][c]['n_units']} group(s)"),
    ("B. TÁCH 7 LỚP — F1, phải đúng tên lớp\\n(nền xám = < 5 nhóm độc lập → chỉ mô tả)", "B. PER CLASS — F1, class name must match\\n(grey = < 5 independent groups → descriptive only)"),
    ("bent · long scratch · spaced\\n(cả 2 model ≈ 0)", "bent · long scratch · spaced\\n(both models ≈ 0)"),
    ("2B (xanh) và 4B (cam)\\ncùng lớp nằm sát nhau", "2B (blue) and 4B (orange)\\nof the same class lie close together"),
    ("Recall % (tìm được bao nhiêu lỗi thật)", "Recall % (share of true defects found)"),
    ("Precision % (box vẽ ra đúng bao nhiêu)", "Precision % (share of drawn boxes that are correct)"),
    ("C. TÁCH 7 LỚP — Precision vs Recall: hầu hết P < 15 %, vẽ thừa", "C. PER CLASS — Precision vs Recall: most P < 15 %"),
    ('"IoU ≥ 0,3\\n(chấm chính)", "IoU ≥ 0,5", "IoU ≥ 0,7\\n(box rất sát)"', '"IoU ≥ 0.3\\n(main score)", "IoU ≥ 0.5", "IoU ≥ 0.7\\n(very tight box)"'),
    ('d_.set_ylabel("F1 gộp %")', 'd_.set_ylabel("Merged F1 %")'),
    ("D. GỘP — đòi box sát hơn → F1 giảm mạnh: box lệch vị trí", "D. MERGED — tighter box required → F1 drops sharply: boxes are misplaced"),
    ("EXP-002 — Cách đánh giá detect và kết quả đếm (gold v1, gộp mọi lỗi, IoU ≥ 0,3)", "EXP-002 — How detection is scored, and the counts (gold v1, merged, IoU ≥ 0.3)"),
    ('"Đầu vào\\nẢnh hydro_sim\\ngold v1 · 289 khung\\n+ câu hỏi 1 lớp"', '"Input\\nhydro_sim image\\ngold v1 · 289 frames\\n+ question for 1 class"'),
    ('"Đầu ra\\nBox dự đoán, gộp 7 lớp\\n(bỏ box trùng IoU ≥ 0,5)\\n2B 772 · 4B {n4} box"', '"Output\\npredicted boxes, 7 classes merged\\n(duplicates IoU ≥ 0.5 removed)\\n2B 772 · 4B {n4} boxes"'),
    ('"Ghép 1–1 với box gold\\n(gộp: không xét tên lớp;\\nHungarian) đúng khi IoU ≥ 0,3"', '"1-to-1 match with gold boxes\\n(merged: class name ignored;\\nHungarian) correct if IoU ≥ 0.3"'),
    ('"Đếm\\nTP · FP · FN\\n→ P · R · F1"', '"Count\\nTP · FP · FN\\n→ P · R · F1"'),
    ('"TP = box đúng (ghép được box gold)   ·   FP = box thừa (không ghép được)   ·   FN = lỗi bị sót (box gold không ai ghép)\\n"',
     '"TP = correct box (matched to a gold box)   ·   FP = extra box (unmatched)   ·   FN = missed defect (gold box left unmatched)\\n"'),
    ('("tp", "TP — box đúng", "#3a9d5d"), ("fp", "FP — box thừa", "#d9534f"), ("fn", "FN — lỗi bị sót", "#9e9e9e")',
     '("tp", "TP — correct box", "#3a9d5d"), ("fp", "FP — extra box", "#d9534f"), ("fn", "FN — missed defect", "#9e9e9e")'),
    ('bot.set_xlabel("Số box")', 'bot.set_xlabel("Number of boxes")'),
    ("Từ số đếm ra chỉ số — box thừa (FP) gần gấp 3 box đúng (TP) → Precision thấp", "From counts to metrics — extra boxes (FP) are almost 3× correct boxes (TP) → low Precision"),
    ('FIG / "fig6_results_overview.png"', 'EN / "fig6_results_overview.png"'),
    ('FIG / "fig7_evaluation.png"', 'EN / "fig7_evaluation.png"'),
]
R_EXAMPLES = [
    ('f"{name} — đúng {n[0]} · thừa {n[1]} · sót {n[2]}\\n{f} · lỗi thật: {lab}"', 'f"{name} — correct {n[0]} · extra {n[1]} · missed {n[2]}\\n{f} · true defects: {lab}"'),
    ('"Ví dụ trên khung GOLD v1 (gộp, IoU ≥ 0,3) — xanh lá = box gold được tìm thấy · vàng = box gold bị SÓT · "',
     '"Examples on GOLD v1 frames (merged, IoU ≥ 0.3) — green = gold box found · yellow = gold box MISSED · "'),
    ('"xanh dương = box model ĐÚNG · đỏ = box model THỪA"', '"blue = model box CORRECT · red = model box EXTRA"'),
    ('out = HERE / "figs" / "fig8_gold_examples.png"', 'out = HERE / "figs" / "en" / "fig8_gold_examples.png"'),
    ('    (HERE / "results" / "fig8_info.json").write_text(', '    (lambda *a, **k: None)('),
    ("    main()\n    fp_breakdown()", "    main()"),
]
R_EXP001 = [
    ('("RF-DETR 7 lớp (train đủ)"', '("RF-DETR 7 classes (fully trained)"'),
    ('("YOLO11n 7 lớp (train đủ)"', '("YOLO11n 7 classes (fully trained)"'),
    ('("Qwen3-VL-2B (LVL, tại chỗ)"', '("Qwen3-VL-2B (LVL, local)"'),
    ('"có train (mốc tham chiếu)", "api": "API độc quyền, zero-shot", "lvl": "Qwen3-VL — đo mới tại chỗ, hỏi theo lớp"',
     '"trained (reference)", "api": "proprietary API, zero-shot", "lvl": "Qwen3-VL — new local run, asked per class"'),
    ('"VLM mở, zero-shot (đã lưu)"', '"open VLM, zero-shot (stored)"'),
    ("F1 gộp (%) — IoU 0,3, KTC 95 % bootstrap theo lỗi vật lý", "Merged F1 (%) — IoU 0.3, 95 % CI bootstrap by physical defect"),
    ("G-579: Qwen3-VL-2B zero-shot so với GPT-6 và các model đã lưu", "G-579: Qwen3-VL-2B zero-shot vs GPT-6 and stored models"),
    ('FIG / "fig1_f1_models.png"', 'EN / "fig1_f1_models_exp001.png"'),
]


def run(path, repl, call=None):
    src = path.read_text(encoding="utf-8")
    for a, b in repl:
        if a not in src:
            raise SystemExit(f"[fig_en] text not found in {path.name}: {a[:70]!r}")
        src = src.replace(a, b)
    g = {"__file__": str(path), "__name__": "__main__" if call is None else "fig_en_exec", "EN": EN}
    exec(compile(src, str(path), "exec"), g)
    if call:
        g[call]()


if __name__ == "__main__":
    EN.mkdir(parents=True, exist_ok=True)
    run(HERE / "fig_results.py", R_RESULTS)
    run(HERE / "fig_examples.py", R_EXAMPLES)
    run(HERE.parent / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "fig_exp001.py", R_EXP001, call="fig_f1")
