"""LVL-EXP-043 (README phai APPROVED — run_exp.py tu choi neu chua) — FID-017 v1.2 §3.9 F8.3 (a): bo phan loai nhe
(logistic) tren embedding Qwen3-VL-4B DONG BANG cua o quanh vung, so voi diem zero-shot Q0 tren CUNG o.
  items : [CPU] tap train tu lo Stage 1 s1b002 (train_fit): duong = vet Andy duyet · am kho = nhap Qwen tu nhien Andy xoa ·
          am phu = o ngau nhien tren cap; bo anh gan trung gold_dev (dHash <= 6) · tap eval = o Q0 EXP-041 (gold_dev)
  feats : [GPU] 1 luot forward / muc (NF4 nhu Q0): vector an lop -1 / -9 tai vi tri cuoi prompt + diem s YES / NO   ~15 phut
  score : [CPU] chon C bang leave-one-run-out tren TRAIN -> fit -> AUROC pos vs N1 tren eval, ΔAUROC so s (bootstrap don vi)
  python scripts/run_exp.py LVL-EXP-043 -- python experiments/LVL-EXP-043_20261023_QWEN_PHAN_LOAI_NHE_EMBEDDING/exp043.py <buoc>"""
import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

import exp041 as e41  # noqa: E402  (C, manifest, gold_dev, _cable_mask, _q0_image, Q0_PROMPTS, Q0_CAND)

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-043"
RES = HERE / "results"
ITEMS, FEATS = RUNS / "items.json", RUNS / "feats.npz"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ------------------------------------------------------------------ CPU
def items():
    import numpy as np

    from lvl import qwen_verify as qv
    from lvl import split_audit
    mf = e41.manifest()
    rv = json.loads((ROOT / C["train"]["reviewed"]).read_text(encoding="utf-8"))
    dr = json.loads((ROOT / C["train"]["drafts"]).read_text(encoding="utf-8"))
    batch_ims = sorted({x["image_id"] for x in dr["drafts"]} | {x["image_id"] for x in rv["labels"]}
                       | set(json.loads((ROOT / C["train"]["drafts"].replace("drafts", "batches")).read_text(encoding="utf-8"))["images"]))
    roles = {i: mf[i]["role"] for i in batch_ims}
    if set(roles.values()) != {"train_fit"}:
        raise SystemExit(f"lo train co vai tro khac train_fit: {set(roles.values())}")
    man, _, _ = e41.gold_dev()
    dev = [mf[i] for i in sorted(man["images"])]
    near = split_audit._near_pairs([mf[i] for i in batch_ims], dev, C["train"]["exclude_near_dup_dhash"])
    drop = sorted({a for a, _, _ in near})
    keep_ims = [i for i in batch_ims if i not in drop]
    kept_ids = {x["annotation_id"] for x in rv["labels"]}
    out, rng = [], np.random.default_rng(C["seed"])

    def add(i, kind, box, cls=None, src=None):
        crop = qv.square_crop(box, mf[i]["width"], mf[i]["height"], mult=4.0, lo=128, hi=640)
        out.append({"key": f"tr:{kind}:{i}:{sum(1 for t in out if t['image_id'] == i and t['kind'] == kind)}", "split": "train",
                    "image_id": i, "run": mf[i]["run"], "unit": mf[i]["physical_unit_id"], "kind": kind,
                    "label": int(kind == "pos"), "class_id": cls, "box": [round(float(v), 2) for v in box], "crop": list(crop),
                    "src": src})
    n_hard_total, no_mask = 0, []
    for i in keep_ims:
        L = [x for x in rv["labels"] if x["image_id"] == i]
        D = [x for x in dr["drafts"] if x["image_id"] == i and str(x.get("injected_error")) != "True"]
        for x in L:
            add(i, "pos", x["bbox"], x["class_id"], x["annotation_source"])
        for x in D:
            if x["annotation_id"] not in kept_ids:
                n_hard_total += 1
                add(i, "neg_hard", x["box"], x.get("class_id"), "qwen_draft_deleted")
        try:
            cab = e41._cable_mask(i)
        except StopIteration:                                           # anh khong co mask cap -> khong lay am ngau nhien
            no_mask.append(i)
            continue
        ys, xs = np.nonzero(cab)
        busy = [x["bbox"] for x in L] + [x["box"] for x in D]
        sizes = [(x["bbox"][2], x["bbox"][3]) for x in rv["labels"]]
        got = 0
        for _ in range(500):
            if got == C["train"]["random_per_image"] or not len(xs):
                break
            w, h = sizes[int(rng.integers(len(sizes)))]
            k = int(rng.integers(len(xs)))
            b = [float(xs[k] - w / 2), float(ys[k] - h / 2), float(w), float(h)]
            if b[0] < 0 or b[1] < 0 or b[0] + w > cab.shape[1] or b[1] + h > cab.shape[0]:
                continue
            if any(qv.ioa(b, o) >= 0.1 for o in busy):
                continue
            add(i, "neg_rand", b)
            busy.append(b)
            got += 1
    q0 = json.loads((ROOT / C["eval"]["q0_items"]).read_text(encoding="utf-8"))
    ev = [{**t, "split": "eval", "key": "ev:" + t["key"]} for t in q0["items"]]
    cnt = {k: sum(1 for t in out if t["kind"] == k) for k in ("pos", "neg_hard", "neg_rand")}
    meta = {"train_counts": cnt, "train_images": len(keep_ims), "train_runs": sorted({mf[i]["run"] for i in keep_ims}),
            "batch_images": len(batch_ims), "dropped_near_dup_images": drop, "near_dup_pairs": len(near),
            "no_cable_mask_images": no_mask, "train_by_run": {r: sum(1 for t in out if t["run"] == r) for r in
                                                              sorted({t["run"] for t in out})},
            "eval_counts": q0["counts"], "at": _now()}
    RUNS.mkdir(parents=True, exist_ok=True)
    ITEMS.write_text(json.dumps({"meta": meta, "items": out + ev}, ensure_ascii=False, indent=1), encoding="utf-8")
    RES.mkdir(exist_ok=True)
    (RES / "items_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(meta, ensure_ascii=False), flush=True)


# ------------------------------------------------------------------ GPU
def feats():
    import numpy as np
    import torch
    from PIL import Image

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    data = json.loads(ITEMS.read_text(encoding="utf-8"))["items"]
    mf = e41.manifest()
    text = e41.Q0_PROMPTS["M"]
    model, proc, load_s = vlm_run.load(e41.C, e41.C["models"][0]["key"])
    ids = {c: proc.tokenizer(c, add_special_tokens=False).input_ids for c in (*e41.Q0_CAND["yes"], *e41.Q0_CAND["no"])}
    if any(len(v) != 1 for v in ids.values()):
        raise SystemExit(f"chuoi tra loi khong phai 1 token: {ids}")
    keys, H = [], {str(L): [] for L in C["feature"]["layers"]}
    s, secs, cur, im = [], [], None, None
    t0 = time.time()
    try:
        for n, it in enumerate(data):
            if it["image_id"] != cur:
                cur = it["image_id"]
                im = Image.open(ROOT / e41.C["data"]["root"] / mf[cur]["path"]).convert("RGB")
            msgs = [{"role": "user", "content": [{"type": "image", "image": e41._q0_image(im, it, "M")},
                                                 {"type": "text", "text": text}]}]
            inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                           return_tensors="pt").to(model.device)
            t = time.time()
            with torch.inference_mode():
                o = model(**inp, output_hidden_states=True)
            ls = torch.log_softmax(o.logits[0, -1].float(), -1)
            ly = math.log(sum(math.exp(float(ls[ids[c][0]])) for c in e41.Q0_CAND["yes"]))
            ln = math.log(sum(math.exp(float(ls[ids[c][0]])) for c in e41.Q0_CAND["no"]))
            for L in C["feature"]["layers"]:
                H[str(L)].append(o.hidden_states[L][0, -1].float().cpu().numpy())
            keys.append(it["key"])
            s.append(qv.yes_no_score(ly, ln))
            secs.append(time.time() - t)
            del inp, o
            torch.cuda.empty_cache()
            if n % 50 == 0:
                print(f"feats {n}/{len(data)} {it['split']} {it['kind']} {time.time() - t0:.0f}s", flush=True)
    finally:
        del model, proc
        vlm_run.release()
    np.savez_compressed(FEATS, keys=np.array(keys), s=np.array(s), sec=np.array(secs),
                        **{f"h{L}": np.stack(v) for L, v in H.items()})
    print(f"-> {FEATS} · {len(keys)} muc · load {load_s}s · {time.time() - t0:.0f}s", flush=True)


# ------------------------------------------------------------------ CPU
def score():
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import LeaveOneGroupOut
    from sklearn.preprocessing import StandardScaler

    from lvl import qwen_verify as qv
    data = json.loads(ITEMS.read_text(encoding="utf-8"))
    it = {t["key"]: t for t in data["items"]}
    z = np.load(FEATS)
    keys = list(z["keys"])
    idx = {k: n for n, k in enumerate(keys)}
    tr = [k for k in keys if it[k]["split"] == "train"]
    ev = [k for k in keys if it[k]["split"] == "eval"]
    y_tr = np.array([it[k]["label"] for k in tr])
    g_tr = np.array([it[k]["run"] for k in tr])
    s = z["s"]
    # doi chieu tai lap: s eval moi vs s Q0 da luu (cung o, cung NF4)
    old = {"ev:" + r["key"]: r["s"] for r in e41._jl(ROOT / C["eval"]["q0_scores"])
           if r["variant"] == "M" and e41._qnorm(r.get("quant")) == "nf4"}
    diffs = [abs(s[idx[k]] - old[k]) for k in ev if k in old]
    out = {"scored_at": _now(), "meta": data["meta"], "repro_s_vs_q0": {"n": len(diffs), "max_abs": round(float(max(diffs)), 4),
                                                                         "median_abs": round(float(np.median(diffs)), 4)},
           "layers": {}}
    ev_main = [k for k in ev if it[k]["kind"] in ("pos", "n1")]
    base = {k: (it[k]["unit"], it[k]["label"], float(s[idx[k]])) for k in ev_main}
    out["zero_shot"] = {"pos_vs_n1": qv.auroc_ci(list(base.values()), seed=C["seed"]),
                        "train_auroc": round(float(roc_auc_score(y_tr, s[[idx[k] for k in tr]])), 4)}
    for L in C["feature"]["layers"]:
        X = z[f"h{L}"]
        Xtr, Xev = X[[idx[k] for k in tr]], X[[idx[k] for k in ev]]
        cv = {}
        for c in C["classifier"]["C_grid"]:
            pred = np.zeros(len(tr))
            for a, b in LeaveOneGroupOut().split(Xtr, y_tr, g_tr):
                if len(set(y_tr[a])) < 2:
                    pred[b] = 0.5
                    continue
                sc = StandardScaler().fit(Xtr[a])
                m = LogisticRegression(C=c, class_weight="balanced", max_iter=5000).fit(sc.transform(Xtr[a]), y_tr[a])
                pred[b] = m.decision_function(sc.transform(Xtr[b]))
            cv[c] = round(float(roc_auc_score(y_tr, pred)), 4)
        best = max(cv, key=lambda c: (cv[c], -c))                       # hoa -> C nho hon (rang buoc manh hon)
        sc = StandardScaler().fit(Xtr)
        m = LogisticRegression(C=best, class_weight="balanced", max_iter=5000).fit(sc.transform(Xtr), y_tr)
        f = dict(zip(ev, m.decision_function(sc.transform(Xev))))
        new = {k: (it[k]["unit"], it[k]["label"], float(f[k])) for k in ev_main}
        zs = (np.array([base[k][2] for k in ev_main]) - np.mean([base[k][2] for k in ev_main])) / np.std([base[k][2] for k in ev_main])
        zf = (np.array([new[k][2] for k in ev_main]) - np.mean([new[k][2] for k in ev_main])) / np.std([new[k][2] for k in ev_main])
        ens = {k: (it[k]["unit"], it[k]["label"], float((a + b) / 2)) for k, a, b in zip(ev_main, zs, zf)}
        d = qv.auroc_delta_ci(base, new, n_boot=C["bootstrap"]["n"], seed=C["seed"])
        lo, hi = d["ci95"]
        dec = "PASS" if lo > 0 else ("FAIL" if hi < 0.02 else "INCONCLUSIVE")
        n2 = [k for k in ev if it[k]["kind"] in ("pos", "n2")]
        by_cls = {}
        for cl in sorted({it[k]["class_id"] for k in ev_main if it[k]["kind"] == "pos"}):
            sub = [k for k in ev_main if it[k]["kind"] == "n1" or it[k]["class_id"] == cl]
            by_cls[cl] = {"n_pos": sum(1 for k in sub if it[k]["label"]),
                          "zero_shot": round(float(roc_auc_score([it[k]["label"] for k in sub], [base[k][2] for k in sub])), 4),
                          "clf": round(float(roc_auc_score([it[k]["label"] for k in sub], [new[k][2] for k in sub])), 4)}
        out["layers"][str(L)] = {"cv_auroc_by_C": {str(k): v for k, v in cv.items()}, "C": best,
                                 "clf_pos_vs_n1": qv.auroc_ci(list(new.values()), seed=C["seed"]),
                                 "delta_vs_zero_shot": d, "decision": dec,
                                 "ensemble_pos_vs_n1": qv.auroc_ci(list(ens.values()), seed=C["seed"]),
                                 "ensemble_delta": qv.auroc_delta_ci(base, ens, n_boot=C["bootstrap"]["n"], seed=C["seed"]),
                                 "clf_pos_vs_n2": round(float(roc_auc_score([it[k]["label"] for k in n2], [f[k] for k in n2])), 4),
                                 "zero_shot_pos_vs_n2": round(float(roc_auc_score([it[k]["label"] for k in n2],
                                                                                  [s[idx[k]] for k in n2])), 4),
                                 "by_class_vs_n1": by_cls}
        print(f"lop {L}: C {best} cv {cv} · clf {out['layers'][str(L)]['clf_pos_vs_n1']['auroc']} · Δ {d} · {dec}", flush=True)
    out["sec_per_item_median"] = round(float(np.median(z["sec"])), 3)
    e41._write(RES / "f83a.json", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["items", "feats", "score"])
    {"items": items, "feats": feats, "score": score}[ap.parse_args().step]()
