"""EXP-030 — ghi moc AUROC trong luot (QĐ 39) cua bien the A vao results/auroc_within.json (FID-013 v0.6 sua #14).
Tinh lai tu results/drafts_A_train_dev.jsonl bang stage0.auroc_within_runs; khong chay GPU.
Chay: python experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/within_run.py
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from lvl.stage0 import auroc_within_runs  # noqa: E402

src = HERE / "results" / "drafts_A_train_dev.jsonl"
rows = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
y = [r["label"] == "anomaly" for r in rows]
s = [r["image_score_A"] for r in rows]
res = auroc_within_runs(y, s, [r["run"] for r in rows], [r["group"] for r in rows], n=1000, seed=0)
out = {
    "exp": "LVL-EXP-030", "variant": "A", "metric": "auroc_within_runs (QĐ 39)",
    "definition": "trung binh AUROC cac luot co du 2 nhan, trong so = so nhom cua luot; luot 1 nhan -> undefined (loai); "
                  "KTC 95 % bootstrap lay lai nhom trong tung luot, n=1000, seed=0",
    "source": src.name, "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
    "n_images": len(rows), "n_runs": len(res["per_run"]), "n_runs_both": res["n_runs_both"],
    "auroc_within": res["auroc_within"], "ci95": res["ci95"], "per_run": res["per_run"],
}
dst = HERE / "results" / "auroc_within.json"
dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("n_images", "n_runs", "n_runs_both", "auroc_within", "ci95", "source_sha256")}, ensure_ascii=False))
