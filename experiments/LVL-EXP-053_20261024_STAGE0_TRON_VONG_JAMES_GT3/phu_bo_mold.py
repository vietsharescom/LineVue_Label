"""LVL-EXP-053 — PHAN TICH PHU (Andy #1777 "bo moc ra thi tinh lai chi so"): chon SAU khi xem so lan A, KHONG thay ket qua chinh.
Vung `mold` tren GT3 v1.3 -> `ignore` (khong tinh FN; nhap chi cham mold bo khoi mau so P) · goi ten: bo mold o ca box hoi lan anh mau.
  python scripts/run_exp.py LVL-EXP-053 -- python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/phu_bo_mold.py
-> results/phu_bo_mold.json + .md"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp053 as E  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402

DROP = "mold"


def main():
    P, mf = E.project(), E.manifest()
    g = E.thuoc("chinh", P)
    g2 = {**g, "boxes": {i: [dict(b, kind="ignore") if b["lop"] == DROP and b["kind"] == "defect" else b for b in v]
                         for i, v in g["boxes"].items()}}
    ids = g["images"]
    units = {i: mf[i]["group_id"] for i in ids}
    nb, seed = E.C["cham"]["n_boot"], E.C["seed"]
    srcs = {s: E.load_source(s) for s in E.SOURCES}
    box = {s: s0.score_source(v, g2, units, nb, seed) for s, v in srcs.items() if v is not None}
    pairs = {f"{b} - {a}": s0.paired_delta(box[a]["per_image"], box[b]["per_image"], units, ids, nb, seed)
             for k, a in enumerate(sorted(box)) for b in sorted(box)[k + 1:]}
    emb = E.load_emb()
    anch = E._read(E.RUNS / "anchors.json")["anchors"]
    q = [(E._bkey(i, b["bbox"]), b["lop"]) for i in ids for b in g["boxes"][i]
         if b["kind"] == "defect" and b["lop"] != DROP and E._bkey(i, b["bbox"]) in emb]
    ten = {}
    for bo, rows in anch.items():
        rows = [r for r in rows if r["lop"] != DROP]
        for meth in ("knn", "logistic"):
            ten[f"{bo} {meth} K=all"] = E.name_metrics(E.naming(emb, rows, q, "all", seed, meth))
    named = {}
    for s, v in srcs.items():
        if v is None:
            continue
        qs = [(E._bkey(i, p["box"]), "_") for i in ids for p in v.get(i, []) if E._bkey(i, p["box"]) in emb]
        pred = {r["key"]: r["top3"][0] for r in E.naming(emb, [r for r in anch["A-moi"] if r["lop"] != DROP], qs, "all", seed, "knn")}
        named[s] = s0.score_named({i: [dict(p, class_id=pred.get(E._bkey(i, p["box"]))) for p in v.get(i, [])] for i in ids}, g2)
    out = {"note": "phan tich phu — chon sau khi xem so lan A; ket qua chinh = results/score.json", "bo_lop": DROP,
           "n_vet_con": sum(1 for v in g2["boxes"].values() for b in v if b["kind"] == "defect"),
           "box": {s: {k: v for k, v in r.items() if k != "per_image"} for s, r in box.items()}, "pairs": pairs,
           "ten_oracle": {"n": len(q), "cau_hinh": ten}, "ten_predicted_box": named}
    E._write(E.RES / "phu_bo_mold.json", out)
    md = [f"Phân tích phụ — bỏ `{DROP}` (vết còn {out['n_vet_con']})", "",
          "| Nguồn | P tâm | R tâm [KTC] | F1 tâm | nháp / ảnh |", "|---|---|---|---|---|"]
    for s, r in box.items():
        t = r["tam"]
        md.append(f"| {s} | {t['p']} | {t['r']} {t['r_ci95']} | {t['f1']} | {r['drafts_per_image']['mean']} |")
    print("\n".join(md))
    (E.RES / "phu_bo_mold.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: {m: (x["obs"], x["ci95"]) for m, x in v.items()} for k, v in pairs.items()}, ensure_ascii=False))
    print(json.dumps({k: (v["top1"], v["top3"], v["macro_top1"]) for k, v in ten.items()}, ensure_ascii=False))
    print(json.dumps({k: (v["recall_co_lop"], v["recall_by_class"]) for k, v in named.items()}, ensure_ascii=False))
    print(json.dumps({s: r["recall_by_class"] for s, r in box.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
