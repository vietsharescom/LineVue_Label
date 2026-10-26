"""LVL-EXP-053 — bang tong ket DUNG / SAI theo lop x nguon (Andy #1779 "bao cao bang tong ket dung sai tat ca loi").
Chi doc tep da cham (khong tinh lai cau hinh): GT3 v1.3, nhap N1-P0 / N1-P1 / N2 / N3, vector + anh mau A-moi.
  python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/tong_ket.py -> results/tong_ket_dung_sai.md + .json"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp053 as E  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402

ORDER = ["crushed", "long_scratch", "mold", "deposit", "discoloration", "welded_strand", "other"]


def main():
    g = E.thuoc("chinh")
    ids = g["images"]
    D = [(i, b) for i in ids for b in g["boxes"][i] if b["kind"] == "defect"]
    tot = Counter(b["lop"] for _, b in D)
    srcs = {s: E.load_source(s) for s in E.SOURCES}
    emb = E.load_emb()
    anch = E._read(E.RUNS / "anchors.json")["anchors"]["A-moi"]
    seed = E.C["seed"]
    # ten oracle-box (box Andy): logistic A-moi K=all (cau hinh tot nhat lan A) + kNN (cau hinh chinh FID-015)
    q = [(E._bkey(i, b["bbox"]), b["lop"]) for i, b in D if E._bkey(i, b["bbox"]) in emb]
    orc = {m: {r["key"]: r["top3"][0] for r in E.naming(emb, anch, q, "all", seed, m)} for m in ("knn", "logistic")}
    out = {"n_vet": len(D), "lop": {}}
    for c in ORDER:
        row = {"n": tot[c]}
        for s, P in srcs.items():
            found = sum(any(s0.touch(p["box"], b["bbox"]) for p in P.get(i, [])) for i, b in D if b["lop"] == c)
            row[s] = {"dung": found, "sot": tot[c] - found}
        for m in orc:
            ks = [(E._bkey(i, b["bbox"]), b["lop"]) for i, b in D if b["lop"] == c]
            row[f"ten_{m}"] = {"dung": sum(orc[m].get(k) == c for k, _ in ks), "sai": sum(orc[m].get(k) not in (None, c) for k, _ in ks),
                               "nham_thanh": dict(Counter(orc[m].get(k) for k, _ in ks if orc[m].get(k) not in (None, c)).most_common(3))}
        out["lop"][c] = row
    fp = {}
    for s, P in srcs.items():
        n = sum(len(P.get(i, [])) for i in ids)
        bad = [(i, p) for i in ids for p in P.get(i, []) if not any(s0.touch(p["box"], b["bbox"]) for b in g["boxes"][i] if b["kind"] == "defect")]
        on_sh = sum(any(s0.touch(p["box"], b["bbox"]) for b in g["boxes"][i] if b["kind"] == "nuisance") for i, p in bad)
        fp[s] = {"nhap": n, "bao_nham": len(bad), "tren_bong": on_sh}
    out["bao_nham"] = fp
    E._write(E.RES / "tong_ket_dung_sai.json", out)
    S = list(srcs)
    md = ["# EXP-053 — tổng kết đúng / sai theo lớp (GT3 v1.3, 24 ảnh · 254 vết · ghép tâm · số V0)", "",
          "**Tìm vết:** đúng = vết được ≥ 1 nháp chạm · sót = không nháp nào chạm. **Gọi tên:** trên box Andy (oracle-box), ảnh mẫu A-mới 112 ảnh.", "",
          "| Lớp | Vết | " + " | ".join(f"{s} đúng / sót" for s in S) + " | Tên kNN đúng / sai | Tên logistic đúng / sai | Hay nhầm thành (logistic) |",
          "|---|---|" + "---|" * len(S) + "---|---|---|"]
    T = defaultdict(int)
    for c, r in out["lop"].items():
        cells = [f"{r[s]['dung']} / {r[s]['sot']}" for s in S]
        for s in S:
            T[s] += r[s]["dung"]
        T["k"] += r["ten_knn"]["dung"]
        T["l"] += r["ten_logistic"]["dung"]
        nh = ", ".join(f"{k} {v}" for k, v in r["ten_logistic"]["nham_thanh"].items()) or "—"
        md.append(f"| {c} | {r['n']} | " + " | ".join(cells) + f" | {r['ten_knn']['dung']} / {r['ten_knn']['sai']} | "
                  f"{r['ten_logistic']['dung']} / {r['ten_logistic']['sai']} | {nh} |")
    n = out["n_vet"]
    md.append(f"| **Tổng** | **{n}** | " + " | ".join(f"**{T[s]} / {n - T[s]}**" for s in S) + f" | **{T['k']} / {n - T['k']}** | **{T['l']} / {n - T['l']}** | |")
    md += ["", "| Nguồn | Nháp | Báo nhầm (không chạm vết nào) | trong đó trên bóng |", "|---|---|---|---|"]
    md += [f"| {s} | {v['nhap']} | {v['bao_nham']} | {v['tren_bong']} |" for s, v in fp.items()]
    (E.RES / "tong_ket_dung_sai.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
