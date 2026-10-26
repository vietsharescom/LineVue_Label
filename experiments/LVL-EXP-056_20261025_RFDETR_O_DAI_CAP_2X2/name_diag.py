"""LVL-EXP-056 — CHAN DOAN gọi tên theo lớp của nhánh nhiều lớp (R1) trên VALID (Andy #1860: so EXP-053 C0 / C1).
Khong chon cau hinh, khong thay `score` (vi tri 1 lop). Ban thu (low-data pilot, checkpoint best — CT-080).
  predicted-box : trong cac cap ghep tam 1-1 @ K = 10 (nhap <-> vet), % nhap co `cls` = lop vet (top-1)
  oracle-box    : khong co (RF-DETR khong cham box nguoi) -> khong so thang oracle EXP-053; so cung kieu = "dung cho + dung ten / vet"
  python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/name_diag.py
  -> results/name_diag_valid.json"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp056 as E  # noqa: E402

ARMS = ("R1-full", "R1-tile", "R1-tile_f50")


def main():
    v, lab = E.valid(), E.labels()
    gt = E.gt_of(v["valid"], lab)
    K = E.C["predict"]["k"]
    out = {"at": E._now(), "note": "chan doan — ban thu truoc task 44, checkpoint best chon tren VALID (CT-080); khong chon cau hinh",
           "k": K, "arms": {}}
    for a in ARMS:
        p = E.RUNS / f"preds_{a}_valid.json"
        if not p.exists():
            continue
        P = E._read(p)["preds"]
        n_vet = hit = right = 0
        conf, by = Counter(), {}
        for i in v["valid"]:
            D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
            pr = E.s0.rank_by_score(P.get(i, []))[:K]
            n_vet += len(D)
            for pi, gi in E.s0.one_to_one(pr, D):
                hit += 1
                g, c = D[gi]["lop"], pr[pi]["cls"]
                ok = g == c
                right += ok
                conf[f"{g} -> {c}"] += 1
                b = by.setdefault(g, [0, 0])
                b[0] += ok
                b[1] += 1
        out["arms"][a] = {"n_vet": n_vet, "dung_cho": hit, "dung_cho_dung_ten": right,
                          "top1_tren_box_dung_cho": round(right / hit, 4) if hit else None,
                          "dung_cho_dung_ten_tren_vet": round(right / n_vet, 4) if n_vet else None,
                          "theo_lop": {k: {"dung": x, "n": n, "top1": round(x / n, 3)} for k, (x, n) in sorted(by.items())},
                          "nham_nhieu_nhat": [f"{k} ({n})" for k, n in conf.most_common(8) if k.split(" -> ")[0] != k.split(" -> ")[1]]}
    (E.RES / "name_diag_valid.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for a, r in out["arms"].items():
        print(a, {k: r[k] for k in ("n_vet", "dung_cho", "dung_cho_dung_ten", "top1_tren_box_dung_cho", "dung_cho_dung_ten_tren_vet")})
        print("  theo lop", r["theo_lop"])
        print("  nham", r["nham_nhieu_nhat"])


if __name__ == "__main__":
    main()
