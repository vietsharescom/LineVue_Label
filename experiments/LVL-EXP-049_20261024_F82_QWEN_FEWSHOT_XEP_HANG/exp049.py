"""LVL-EXP-049 (README v1.0 APPROVED, QD 111) — FID-017 v1.5 §3.9 F8.2 P1: Qwen few-shot (1 duong + 1 am) tren 404 de xuat ban do cu
S3 + S4 + S5 (EXP-041 `_q3_props`), so voi zero-shot Q3 (cung de xuat, `q3_qwen.jsonl` nf4) theo luat F8.1b (`decide_ranking`).
  examples : [CPU] chon + cat 2 o vi du (K-49a) -> runs/LVL-EXP-049/ex_pos.png, ex_neg.png, examples.json
  qwen_gpu : [GPU] K-49b (20 de xuat zero-shot chay lai, lech s <= 1e-3) -> s few-shot moi de xuat -> qwen_fs.jsonl (ghi tiep duoc)
  score    : [CPU] GT2 / GT1 / A_strict: AUROC s · V1-rank K 3 / 5 · dAUROC (V1 fs - V1 zs) · dF1 · spaced -> results/f82.json + .md
  python scripts/run_exp.py LVL-EXP-049 -- python experiments/LVL-EXP-049_20261024_F82_QWEN_FEWSHOT_XEP_HANG/exp049.py <buoc>"""
import hashlib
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

RUNS = ROOT / "runs" / "LVL-EXP-049"
RES = HERE / "results"
SEED = 49
LABELS = ROOT / "projects/linevue/data/labels/reviewed/s1b002.json"
OUT = RUNS / "qwen_fs.jsonl"
FS_TEXT = ("Example 1 shows a cable region WITH a visible structural defect inside the red box. "
           "Example 2 shows a cable region WITHOUT any defect inside the red box. Now look at the next image. ")


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def examples():
    from PIL import Image

    from lvl import qwen_verify as qv
    labs = json.loads(LABELS.read_text(encoding="utf-8"))["labels"]
    mf = e41.manifest()
    man, _, _ = e41.gold_dev()
    gruns = {mf[i]["run"] for i in man["images"]}
    pos = [l for l in labs if l["class_id"] == "spaced_strand" and mf[l["image_id"]]["run"] not in gruns]
    if not pos:
        raise SystemExit("K-49a: khong co vet spaced_strand ngoai run gold_dev")
    p = pos[0]
    i = p["image_id"]
    t38 = set(json.loads((ROOT / "runs/LVL-EXP-044/f85_select.json").read_text(encoding="utf-8"))["images"])
    if mf[i]["role"] != "train_fit" or i in man["images"] or i in t38:
        raise SystemExit("K-49a: anh vi du khong hop le")
    im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")
    W, H = im.size
    box = [float(v) for v in p["bbox"]]
    it_pos = {"box": box, "crop": list(qv.square_crop(box, W, H, mult=4.0, lo=128, hi=640))}
    cab = e41._cable_mask(i)
    ys, xs = np.nonzero(cab)
    rng = np.random.default_rng(SEED)
    others = [l["bbox"] for l in labs if l["image_id"] == i]
    for _ in range(20000):
        k = int(rng.integers(len(xs)))
        b = [float(xs[k] - box[2] / 2), float(ys[k] - box[3] / 2), box[2], box[3]]
        if b[0] < 0 or b[1] < 0 or b[0] + b[2] > W or b[1] + b[3] > H:
            continue
        c = qv.square_crop(b, W, H, mult=4.0, lo=128, hi=640)          # ca O CAT khong cham nhan nao (khong lo vet ben canh)
        cbox = [c[0], c[1], c[2], c[2]]
        inside = cab[int(b[1]):int(b[1] + b[3]), int(b[0]):int(b[0] + b[2])].mean() if b[2] >= 1 and b[3] >= 1 else 0
        if all(qv.ioa(o, cbox) < 0.01 for o in others) and inside >= 0.8:
            break
    else:
        b = None
    neg_img, neg_src, deviation = im, i, None
    if b is None:                                   # LECH README (ghi ro): o am cung anh luon lo vet -> anh Andy xac minh `lanh` (task 39)
        vg = sorted(k for k, v in json.loads((ROOT / "runs/LVL-EXP-046/b1_result.json").read_text(encoding="utf-8"))["verdicts"].items()
                    if v == "verified_good")
        neg_src = vg[0]
        neg_img = Image.open(ROOT / e41.C["data"]["root"] / mf[neg_src]["path"]).convert("RGB")
        W2, H2 = neg_img.size
        cab2 = e41._cable_mask(neg_src)
        ys2, xs2 = np.nonzero(cab2)
        for _ in range(20000):
            k = int(rng.integers(len(xs2)))
            b = [float(xs2[k] - box[2] / 2), float(ys2[k] - box[3] / 2), box[2], box[3]]
            if b[0] < 0 or b[1] < 0 or b[0] + b[2] > W2 or b[1] + b[3] > H2:
                continue
            if cab2[int(b[1]):int(b[1] + b[3]), int(b[0]):int(b[0] + b[2])].mean() >= 0.8:
                break
        W, H = W2, H2
        deviation = (f"o am cung anh {i} luon lo vet trong o cat 4x -> lay o am tu anh Andy xac minh lanh (task 39): {neg_src} "
                     f"(run {mf[neg_src]['run']} co trong gold_dev — lech K-49a cho o am)")
    it_neg = {"box": b, "crop": list(qv.square_crop(b, W, H, mult=4.0, lo=128, hi=640))}
    RUNS.mkdir(parents=True, exist_ok=True)
    rec = {"image_id": i, "run": mf[i]["run"], "role": mf[i]["role"], "pos": it_pos, "neg": it_neg, "neg_image_id": neg_src,
           "deviation": deviation, "gold_dev_runs": sorted(gruns), "label_annotation_id": p.get("annotation_id"), "at": _now()}
    for name, it, src in (("pos", it_pos, im), ("neg", it_neg, neg_img)):
        t = e41._q0_image(src, it, "M")
        t.save(RUNS / f"ex_{name}.png")
        rec[f"{name}_sha256"] = hashlib.sha256((RUNS / f"ex_{name}.png").read_bytes()).hexdigest()
    (RUNS / "examples.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    RES.mkdir(exist_ok=True)
    (HERE / "figs").mkdir(exist_ok=True)
    sheet = Image.new("RGB", (2 * 448 + 10, 448), "white")
    sheet.paste(Image.open(RUNS / "ex_pos.png"), (0, 0))
    sheet.paste(Image.open(RUNS / "ex_neg.png"), (458, 0))
    sheet.save(HERE / "figs" / "examples.png")
    e41._write(RES / "examples.json", rec)


def _yesno_multi(model, proc, content):
    import torch
    msgs = [{"role": "user", "content": content}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt").to(model.device)
    ids = {c: proc.tokenizer(c, add_special_tokens=False).input_ids for c in (*e41.Q0_CAND["yes"], *e41.Q0_CAND["no"])}
    with torch.inference_mode():
        ls = torch.log_softmax(model(**inp).logits[0, -1].float(), -1)
    lp = {c: float(ls[v[0]]) for c, v in ids.items()}
    del inp
    torch.cuda.empty_cache()
    return lp


def _s(lp):
    from lvl import qwen_verify as qv
    ly = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["yes"]))
    ln = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["no"]))
    return qv.yes_no_score(ly, ln)


def qwen_gpu():
    import time

    from PIL import Image

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    ims, _, _, _ = e41._ladder_ctx()
    props = e41._q3_props(ims)["map"]
    mf = e41.manifest()
    old = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    pos, neg = Image.open(RUNS / "ex_pos.png").convert("RGB"), Image.open(RUNS / "ex_neg.png").convert("RGB")
    done = {r["key"] for r in e41._jl(OUT)}
    model, proc, _ = vlm_run.load(e41.C, e41.C["models"][0]["key"])
    text = e41.Q0_PROMPTS["M"]
    try:
        rep, n = [], 0
        for i in ims:                                                    # K-49b
            if n >= 20:
                break
            im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")
            W, H = im.size
            for k, p in enumerate(props[i][:2]):
                it = {"box": p["box"], "crop": list(qv.square_crop(p["box"], W, H, mult=4.0, lo=128, hi=640))}
                lp, _, _ = e41._yesno_fast(model, proc, e41._q0_image(im, it, "M"), text)
                rep.append(abs(_s(lp) - old[f"map:{i}:{k}"]))
                n += 1
        k49b = {"n": len(rep), "max_abs": round(max(rep), 6), "pass": max(rep) <= 1e-3}
        print("K-49b", k49b, flush=True)
        RES.mkdir(exist_ok=True)
        e41._write(RES / "k49b.json", k49b)
        if not k49b["pass"]:
            raise SystemExit("K-49b FAIL — dung")
        RUNS.mkdir(parents=True, exist_ok=True)
        with OUT.open("a", encoding="utf-8") as fh:
            for i in ims:
                im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")
                W, H = im.size
                for k, p in enumerate(props[i]):
                    key = f"map:{i}:{k}"
                    if key in done or p["box"][2] <= 0 or p["box"][3] <= 0:
                        continue
                    it = {"box": p["box"], "crop": list(qv.square_crop(p["box"], W, H, mult=4.0, lo=128, hi=640))}
                    t0 = time.time()
                    lp = _yesno_multi(model, proc, [{"type": "text", "text": "Example 1:"}, {"type": "image", "image": pos},
                                                    {"type": "text", "text": "Example 2:"}, {"type": "image", "image": neg},
                                                    {"type": "text", "text": FS_TEXT}, {"type": "image", "image": e41._q0_image(im, it, "M")},
                                                    {"type": "text", "text": text}])
                    fh.write(json.dumps({"key": key, "image_id": i, "s": _s(lp), "lp": lp, "sec": round(time.time() - t0, 3),
                                         "quant": "nf4", "model": e41.C["models"][0]["hf_id"], "prompt_sha256": e41._sha(FS_TEXT + text),
                                         "at": _now()}) + "\n")
                    fh.flush()
    finally:
        del model, proc
        vlm_run.release()


def score():
    import exp048 as e48

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    ims, images, units, gold = e41._ladder_ctx()
    R, _ = e48.rulers(ims, gold)
    props = e41._q3_props(ims)["map"]
    zs = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q3Q) if r["quant"] == "nf4"}
    fs = {r["key"]: r["s"] for r in e41._jl(OUT)}
    keys = [f"map:{i}:{k}" for i in ims for k in range(len(props[i]))]
    miss = [k for k in keys if k not in fs]
    if miss:
        raise SystemExit(f"thieu {len(miss)} de xuat — chay qwen_gpu")

    def srank(d):
        v = sorted(d[k] for k in keys)
        return lambda x: float(np.searchsorted(v, x, side="right")) / len(v)
    rz, rf = srank(zs), srank(fs)

    def lst(i, S, rk):
        return [{**p, "class_id": "_region", "s": S[f"map:{i}:{k}"], "v1": (p["rank_pct"] + rk(S[f"map:{i}:{k}"])) / 2}
                for k, p in enumerate(props[i])]
    sets = {}
    for K in (3, 5):
        sets[f"map top{K}"] = {i: lst(i, zs, rz)[:K] for i in ims}
        sets[f"V1 zero-shot top{K}"] = {i: sorted(lst(i, zs, rz), key=lambda p: -p["v1"])[:K] for i in ims}
        sets[f"V1 few-shot top{K}"] = {i: sorted(lst(i, fs, rf), key=lambda p: -p["v1"])[:K] for i in ims}

    def spaced(P):
        h = n = 0
        for i in ims:
            Gi = [g for g in gold.get(i, []) if "spaced" in str(g["class_id"])]
            h += len(rs._match(P.get(i, []), [{"bbox": g["bbox"]} for g in Gi], rs.IOU_MAIN))
            n += len(Gi)
        return h / n if n else 0.0
    good = [i for i in ims if str(images[i]).lower() == "good"]
    out = {"scored_at": _now(), "n_props": len(keys), "rulers": {}}
    for ru in ("A", "gold_v1", "A_strict"):
        G, IG = R[ru]
        gb = {i: [{"bbox": g["bbox"], "class_id": "_"} for g in G[i]] for i in ims}
        tab = {n: {**e48.prf(P, G, IG, ims), "spaced_GT1": round(spaced(P), 4), "nhap_good": sum(len(P.get(i, [])) for i in good)}
               for n, P in sets.items()}
        it = {"zs": {}, "fs": {}, "v1zs": {}, "v1fs": {}}
        for i in ims:
            Lz, Lf = lst(i, zs, rz), lst(i, fs, rf)
            m = {a for a, _, _ in rs._match(Lz, [{"bbox": g["bbox"]} for g in G[i]], rs.IOU_MAIN)}
            for k, (a, b) in enumerate(zip(Lz, Lf)):
                key = f"{i}:{k}"
                it["zs"][key], it["fs"][key] = (units[i], int(k in m), a["s"]), (units[i], int(k in m), b["s"])
                it["v1zs"][key], it["v1fs"][key] = (units[i], int(k in m), a["v1"]), (units[i], int(k in m), b["v1"])
        auc = {k: qv.auroc_ci(list(v.values()), seed=SEED) for k, v in it.items()}
        d_auc_v1 = qv.auroc_delta_ci(it["v1zs"], it["v1fs"], seed=SEED)
        d_auc_s = qv.auroc_delta_ci(it["zs"], it["fs"], seed=SEED)
        pr = {}
        for K in (3, 5):
            d = e41._paired_delta(sets[f"V1 zero-shot top{K}"], sets[f"V1 few-shot top{K}"], gb, ims, units)
            ds = round(spaced(sets[f"V1 few-shot top{K}"]) - spaced(sets[f"V1 zero-shot top{K}"]), 4)
            pr[f"K{K}"] = {"dF1": d["dF1"], "dP": d["dP"], "d_spaced": ds}
        dec = qv.decide_ranking(d_auc_v1["ci95"], pr["K3"]["dF1"]["ci95"], pr["K3"]["d_spaced"])
        out["rulers"][ru] = {"table": tab, "auroc": auc, "dAUROC_V1_fs_minus_zs": d_auc_v1, "dAUROC_s_fs_minus_zs": d_auc_s,
                             "pairs": pr, "decision": dec}
    e41._write(RES / "f82.json", out)
    A = out["rulers"]["A"]
    L = ["| Cấu hình (GT2) | F1 | P · R | spaced (GT1) | nháp / ảnh Good |", "|---|---|---|---|---|"]
    L += [f"| {n} | {r['f1']} | {r['p']} · {r['r']} | {r['spaced_GT1']} | {r['nhap_good']} |" for n, r in A["table"].items()]
    L += ["", f"AUROC s: zero-shot {A['auroc']['zs']['auroc']} {A['auroc']['zs']['ci95']} · few-shot {A['auroc']['fs']['auroc']} "
          f"{A['auroc']['fs']['ci95']} · Δ(s) {A['dAUROC_s_fs_minus_zs']}",
          f"AUROC xếp hạng V1: zero-shot {A['auroc']['v1zs']['auroc']} · few-shot {A['auroc']['v1fs']['auroc']} · **Δ {A['dAUROC_V1_fs_minus_zs']}**",
          f"K3: ΔF1 {A['pairs']['K3']['dF1']} · Δ spaced {A['pairs']['K3']['d_spaced']} · K5: ΔF1 {A['pairs']['K5']['dF1']} · Δ spaced {A['pairs']['K5']['d_spaced']}",
          f"**Quyết (decide_ranking, GT2): {A['decision']}** · GT1 {out['rulers']['gold_v1']['decision']} · A_strict {out['rulers']['A_strict']['decision']}"]
    (RES / "f82.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


if __name__ == "__main__":
    {"examples": examples, "qwen_gpu": qwen_gpu, "score": score}[sys.argv[1]]()
