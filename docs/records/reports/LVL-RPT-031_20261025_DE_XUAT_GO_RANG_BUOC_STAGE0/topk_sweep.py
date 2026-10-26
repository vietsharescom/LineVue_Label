"""RPT-031 §9 (Andy #1797, QD 133): quet top_k N2 (va N3 = N1-P1 + N2) tren GT3 v1.3 tu du lieu EXP-053 / EXP-044 da luu.
CPU, 0 USD, khong chay lai model. So mo ta (GT3 da nhin thay) — KHONG dung de chon k.
  python docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/topk_sweep.py"""
import collections as Co
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
import exp053 as X  # noqa: E402

KS = (3, 5, 7, None)  # None = giu het


def main():
    s0 = X.s0
    mf = X.manifest()
    g13 = X.thuoc("chinh")
    ids = g13["images"]
    units = {i: mf[i]["group_id"] for i in ids}
    nb, seed = X.C["cham"]["n_boot"], X.C["seed"]
    n1 = X.load_source("N1-P1")
    N = X.C["nguon"]["N2"]

    N["top_k"] = 10 ** 6
    full = X.n2_from_exp044(ids)
    N["top_k"] = 3
    reproduces = all([p["box"] for p in X.load_source("N2").get(i, [])] == [p["box"] for p in X.n2_from_exp044(ids).get(i, [])]
                     for i in ids)
    rows = []
    for k in KS:
        N["top_k"] = k or 10 ** 6
        n2 = X.n2_from_exp044(ids)
        n3 = s0.merge_n3(n1, n2, X.C["nguon"]["merge_iou"])
        for name, src in (("N2", n2), ("N3", n3)):
            r = s0.score_source(src, g13, units, nb, seed)
            rows.append({"k": k or "all", "nguon": name, "tam": r["tam"], "iou03": r["iou03"],
                         "drafts_per_image": r["drafts_per_image"], "recall_by_class": r["recall_by_class"]})
    out = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "thuoc": "GT3 v1.3 (EXP-053 config)",
           "props_per_image": dict(sorted(Co.Counter(len(v) for v in full.values()).items())),
           "props_total": sum(len(v) for v in full.values()), "top3_reproduces_n2_json": reproduces, "rows": rows}
    (HERE / "topk_sweep.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("props_per_image", "props_total", "top3_reproduces_n2_json")}))
    for x in rows:
        t = x["tam"]
        rc = {c: v for c, v in x["recall_by_class"].items() if c in ("mold", "deposit")}
        print(x["k"], x["nguon"], t["p"], t["r"], t.get("r_ci95"), x["drafts_per_image"]["mean"], json.dumps(rc, ensure_ascii=False))


if __name__ == "__main__":
    main()
