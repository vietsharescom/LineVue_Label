"""Bang tong (master table) LVL-EXP-017 (bang tong): moi luot x model x dang — TP / FN / FP / TN / P / R / F1 / FPR / TPR - FPR.
Doc results/metrics_train_dev_<form>_<model>.json -> results/summary_table.md (dan vao README §4.0).
Chay: python experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/summary_table.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
CONF = [("qwen3vl_2b", "point", "2B point"), ("qwen3vl_4b", "point", "4B point"),
        ("qwen3vl_2b", "box", "2B box"), ("qwen3vl_4b", "box", "4B box")]


def f(v, nd=2):
    return "—" if v is None else f"{round(v, nd) + 0.0:.{nd}f}".replace("-0,00", "0,00").replace(".", ",").replace("-0,00", "0,00")


def row(name, m):
    tp, fn, fp, tn = m["tp"], m["fn"], m["fp"], m["tn"]
    has_pos = tp + fn > 0                      # luot khong co anh loi -> P / R / F1 khong xac dinh ("—"), chi bao FPR
    p = tp / (tp + fp) if has_pos and tp + fp else (0.0 if has_pos else None)
    r = tp / (tp + fn) if has_pos else None
    f1 = (2 * p * r / (p + r) if p + r else 0.0) if has_pos else None
    fpr = fp / (fp + tn) if fp + tn else None
    y = r - fpr if r is not None and fpr is not None else None
    small = " ⚠" if 0 < tp + fn < 5 or 0 < fp + tn < 5 else ""
    return f"| {name}{small} | {tp + fn} | {fp + tn} | {tp} | {fn} | {fp} | {tn} | {f(p)} | {f(r)} | {f(f1)} | {f(fpr)} | {f(y)} |"


def main():
    head = "| {} | Ảnh lỗi | Ảnh tốt | TP | FN | FP | TN | Precision | Recall (TPR) | F1 | Báo nhầm (FPR) | TPR − FPR |"
    sep = "|---|---|---|---|---|---|---|---|---|---|---|---|"
    out = ["**Tổng train_dev (296 ảnh)**", "", head.format("Model · dạng"), sep]
    ms = {name: json.loads((RES / f"metrics_train_dev_{form}_{key}.json").read_text(encoding="utf-8")) for key, form, name in CONF}
    for name, m in ms.items():
        out.append(row(name, m["image_level"]))
    out.append("| *Mốc: luôn nói \"có lỗi\"* | 157 | 139 | 157 | 0 | 139 | 0 | 0,53 | 1,00 | 0,69 | 1,00 | 0,00 |")
    runs = list(ms["2B point"]["by_run"])
    for name in ms:
        out += ["", f"**Theo lượt — {name}**", "", head.format("Lượt"), sep]
        for run in runs:
            m = ms[name]["by_run"][run]
            out.append(row(run, m))
    (RES / "summary_table.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:9]))


if __name__ == "__main__":
    main()
