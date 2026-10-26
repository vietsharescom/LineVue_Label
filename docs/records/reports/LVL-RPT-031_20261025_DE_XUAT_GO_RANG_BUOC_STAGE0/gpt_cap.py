"""RPT-031 §14 (Andy #1810, QD 138): so box GPT / anh so voi so vet GT3 v1.3 (N1-P0 / N1-P1 EXP-053 da luu). CPU, 0 USD.
  python docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/gpt_cap.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
import exp053 as X  # noqa: E402


def main():
    g = X.thuoc("chinh")
    ids = g["images"]
    nv = {i: sum(1 for b in g["boxes"][i] if b["kind"] == "defect") for i in ids}
    out = {}
    for s in ("N1-P0", "N1-P1"):
        P = X.load_source(s)
        nb = [len(P.get(i, [])) for i in ids]
        v = [nv[i] for i in ids]
        out[s] = {"box_max": max(nb), "phan_bo": {str(k): nb.count(k) for k in sorted(set(nb))}, "anh_0_box": nb.count(0),
                  "corr_vet_box": round(float(np.corrcoef(v, nb)[0, 1]), 2),
                  "box_tb_anh_ge12_vet": round(float(np.mean([b for b, x in zip(nb, v) if x >= 12])), 2),
                  "box_tb_anh_lt12_vet": round(float(np.mean([b for b, x in zip(nb, v) if x < 12])), 2)}
    (HERE / "gpt_cap.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
