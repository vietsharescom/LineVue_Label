"""LVL-EXP-050 (README v1.0 APPROVED, QD 111) — FID-017 v1.5 §3.9 F8.2-S2: Qwen nhan dien vung tren CHINH anh dai S2
(cat crop_xyxy -> x2 LANCZOS nhu GPT S2 / Q1) — vung = GPT + heatmap (75 box GPT S2 + 404 de xuat ban do cu, cung tap vung Q3);
so `s_S2path` voi `s_Q3` (o anh goc, da co) ghep cap. Bien the V-mark (ca dai + khung) · V-crop (o 4x trong dai + khung).
  regions  : [CPU] dung tap vung + toa do tren dai (K-50a) -> runs/LVL-EXP-050/regions.json
  qwen_gpu : [GPU] K-50b -> s moi vung x 2 bien the -> qwen_s2path.jsonl (ghi tiep duoc)
  score    : [CPU] dAUROC (s_S2path - s_Q3) GT2 / GT1 / A_strict -> PASS / FAIL / INCONCLUSIVE; bien the PASS -> F8.1b tren ban do
  python scripts/run_exp.py LVL-EXP-050 -- python experiments/LVL-EXP-050_20261024_F82_S2_QWEN_NHAN_DIEN_TREN_DAI_S2/exp050.py <buoc>"""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
import exp041 as e41  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-050"
RES = HERE / "results"
SEED = 50
OUT = RUNS / "qwen_s2path.jsonl"
VARIANTS = ("mark", "crop")


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _strip(i, mf, items):
    from PIL import Image

    from lvl import prep
    x0, y0, x1, y1 = items[i]
    im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB").crop((x0, y0, x1, y1))
    d = prep.design_size((0, 0, *im.size), e41.QS2_ZOOM, e41.QS2_MAXPIX)
    return im.resize(tuple(d), Image.LANCZOS), (x0, y0, d[0] / (x1 - x0), d[1] / (y1 - y0)), list(d)


def regions():
    from lvl import qwen_verify as qv
    ims, _, _, _ = e41._ladder_ctx()
    mf = e41.manifest()
    items = e41._qs2_items()
    props = e41._q3_props(ims)
    dw = {r["image_id"]: r["design_wh"] for r in e41._jl(e41.RUNS / e41.QS2Q) if r["bac"] == "QS2_nf4"}
    out, drop, k50a = [], 0, []
    for i in ims:
        if i not in items:
            continue
        x0, y0, x1, y1 = items[i]
        from lvl import prep
        d = list(prep.design_size((0, 0, x1 - x0, y1 - y0), e41.QS2_ZOOM, e41.QS2_MAXPIX))
        k50a.append(d == list(dw.get(i, d)))
        sx, sy = d[0] / (x1 - x0), d[1] / (y1 - y0)
        for src in ("gpt", "map"):
            for k, p in enumerate(props[src][i]):
                b = p["box"]
                if b[2] <= 0 or b[3] <= 0 or qv.ioa(b, [x0, y0, x1 - x0, y1 - y0]) < 0.5:
                    drop += 1
                    continue
                bs = [(b[0] - x0) * sx, (b[1] - y0) * sy, b[2] * sx, b[3] * sy]
                out.append({"key": f"{src}:{i}:{k}", "image_id": i, "src": src, "box": b, "box_strip": [round(v, 2) for v in bs],
                            "strip_wh": d})
    RUNS.mkdir(parents=True, exist_ok=True)
    rec = {"at": _now(), "n_regions": len(out), "dropped_outside_strip": drop, "k50a_design_wh_match": f"{sum(k50a)}/{len(k50a)}",
           "regions": out}
    (RUNS / "regions.json").write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    e41._write(RES / "regions.json", {k: v for k, v in rec.items() if k != "regions"})
    if sum(k50a) != len(k50a):
        raise SystemExit("K-50a FAIL: kich thuoc dai khac qs2_qwen.jsonl")


def _s(lp):
    from lvl import qwen_verify as qv
    ly = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["yes"]))
    ln = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["no"]))
    return qv.yes_no_score(ly, ln)


def qwen_gpu():
    import time

    from PIL import ImageDraw

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    R = json.loads((RUNS / "regions.json").read_text(encoding="utf-8"))["regions"]
    mf = e41.manifest()
    items = e41._qs2_items()
    old = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    done = {(r["key"], r["variant"]) for r in e41._jl(OUT)}
    model, proc, _ = vlm_run.load(e41.C, e41.C["models"][0]["key"])
    text = e41.Q0_PROMPTS["M"]
    try:
        from PIL import Image
        rep = []                                                          # K-50b: 20 vung cach Q3 (o anh goc)
        for r in R[:20]:
            im = Image.open(ROOT / e41.C["data"]["root"] / mf[r["image_id"]]["path"]).convert("RGB")
            it = {"box": r["box"], "crop": list(qv.square_crop(r["box"], *im.size, mult=4.0, lo=128, hi=640))}
            lp, _, _ = e41._yesno_fast(model, proc, e41._q0_image(im, it, "M"), text)
            rep.append(abs(_s(lp) - old[r["key"]]))
        k50b = {"n": len(rep), "max_abs": round(max(rep), 6), "pass": max(rep) <= 1e-3}
        print("K-50b", k50b, flush=True)
        RES.mkdir(exist_ok=True)
        e41._write(RES / "k50b.json", k50b)
        if not k50b["pass"]:
            raise SystemExit("K-50b FAIL — dung")
        cache = {}
        with OUT.open("a", encoding="utf-8") as fh:
            for r in R:
                i = r["image_id"]
                if i not in cache:
                    cache = {i: _strip(i, mf, items)}
                strip = cache[i][0]
                for v in VARIANTS:
                    if (r["key"], v) in done:
                        continue
                    bs = r["box_strip"]
                    if v == "mark":
                        img = strip.copy()
                        ImageDraw.Draw(img).rectangle([round(bs[0]), round(bs[1]), round(bs[0] + bs[2]), round(bs[1] + bs[3])],
                                                      outline=(255, 0, 0), width=3)
                    else:
                        it = {"box": bs, "crop": list(qv.square_crop(bs, *strip.size, mult=4.0, lo=128, hi=640))}
                        img = e41._q0_image(strip, it, "M")
                    t0 = time.time()
                    lp, _, _ = e41._yesno_fast(model, proc, img, text)
                    fh.write(json.dumps({"key": r["key"], "variant": v, "src": r["src"], "image_id": i, "s": _s(lp), "lp": lp,
                                         "sec": round(time.time() - t0, 3), "quant": "nf4", "model": e41.C["models"][0]["hf_id"],
                                         "prompt_sha256": e41._sha(text), "at": _now()}) + "\n")
                    fh.flush()
    finally:
        del model, proc
        vlm_run.release()


def score():
    import exp048 as e48

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    Rr, _ = e48.rulers(ims, gold)
    R = json.loads((RUNS / "regions.json").read_text(encoding="utf-8"))["regions"]
    q3 = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    new = {(r["key"], r["variant"]): r["s"] for r in e41._jl(OUT)}
    by = {}
    for r in R:
        by.setdefault((r["image_id"], r["src"]), []).append(r)
    out = {"scored_at": _now(), "n_regions": len(R), "rulers": {}}
    for ru in ("A", "gold_v1", "A_strict"):
        G = Rr[ru][0]
        lab = {}
        for (i, src), L in by.items():                                   # trung / truot: ghep 1-1 trong tung nguon (nhu Q3 diag)
            m = {a for a, _, _ in rs._match([{"box": x["box"]} for x in L], [{"bbox": g["bbox"]} for g in G[i]], rs.IOU_MAIN)}
            for k, x in enumerate(L):
                lab[x["key"]] = int(k in m)
        res = {}
        for v in VARIANTS:
            a = {x["key"]: (units[x["image_id"]], lab[x["key"]], q3[x["key"]]) for x in R}
            b = {x["key"]: (units[x["image_id"]], lab[x["key"]], new[(x["key"], v)]) for x in R if (x["key"], v) in new}
            d = qv.auroc_delta_ci(a, b, seed=SEED)
            dec = qv.PASS if d["ci95"][0] > 0 else (qv.FAIL if d["ci95"][1] < 0 else qv.INCONCLUSIVE)
            sub = {}
            for src in ("gpt", "map"):
                ka = [k for k in b if k.startswith(src)]
                sub[src] = {"auroc_q3": qv.auroc_ci([a[k] for k in ka], seed=SEED), "auroc_s2path": qv.auroc_ci([b[k] for k in ka], seed=SEED),
                            "n": len(ka), "n_hit": sum(a[k][1] for k in ka)}
            res[v] = {"auroc_q3": qv.auroc_ci(list(a.values()), seed=SEED), "auroc_s2path": qv.auroc_ci(list(b.values()), seed=SEED),
                      "dAUROC": d, "decision": dec, "by_source": sub}
        out["rulers"][ru] = res
    e41._write(RES / "s2path.json", out)
    L = ["| Thước · biến thể | AUROC s Q3 (ô ảnh gốc) | AUROC s dải S2 | **ΔAUROC [KTC]** | Quyết | GPT: Q3 → S2 | bản đồ: Q3 → S2 |",
         "|---|---|---|---|---|---|---|"]
    for ru, res in out["rulers"].items():
        for v, x in res.items():
            g, m = x["by_source"]["gpt"], x["by_source"]["map"]
            fmt = lambda a: a["auroc"] if a else "—"     # noqa: E731
            L.append(f"| {ru} · {v} | {x['auroc_q3']['auroc']} | {x['auroc_s2path']['auroc']} | **{x['dAUROC']['obs']} {x['dAUROC']['ci95']}** | "
                     f"**{x['decision']}** | {fmt(g['auroc_q3'])} → {fmt(g['auroc_s2path'])} (n {g['n']}, trúng {g['n_hit']}) | "
                     f"{fmt(m['auroc_q3'])} → {fmt(m['auroc_s2path'])} |")
    (RES / "s2path.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    {"regions": regions, "qwen_gpu": qwen_gpu, "score": score}[sys.argv[1]]()
