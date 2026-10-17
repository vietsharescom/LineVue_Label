"""LVL-EXP-018 — Qwen3-VL 2B / 4B voi prompt KIEU KHACH (Andy #512 / #623): tim loi + TU DAT TEN, tren anh LineVue (train_dev).
  python scripts/run_exp.py LVL-EXP-018 -- python experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/exp018.py --set sample50
  --set sample50|train_dev · --limit N (thu kho) · --model KEY · --prompt P1_khach|P2_mo · --score-only
Cham cap anh theo nhan khach nhu EXP-017 (P / R / F1 + TPR / FPR, AIMS E10) + thong ke ten loi Qwen dat. Dung lai lvl.vlm_run.load / ask / parse / release.
@req SRS-P1-002 SRS-P1-003 D-06 D-08"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import vlm_run  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES = HERE / "results"
RUNS = ROOT / "runs" / "LVL-EXP-018"


def load_items(tag):
    rows = [r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8")) if r.get("role") == C["data"]["role"]]
    if tag == "train_dev":
        return rows
    ids = [s.strip() for s in (ROOT / C["data"]["sample50_from"]).read_text(encoding="utf-8").splitlines() if s.strip()]
    by = {r["image_id"]: r for r in rows}
    return [by[i] for i in ids]


def _jsonl(p):
    d = {}
    for line in p.read_text(encoding="utf-8").splitlines() if p.exists() else []:
        if line.strip():
            r = json.loads(line)
            d[r["image_id"]] = r
    return d


def run_model(key, pk, items, limit):
    out = RUNS / f"raw_{pk}_{key}.jsonl"
    done = _jsonl(out)
    todo = [r for r in items if r["image_id"] not in done][: limit or None]
    print(f"== {pk} {key}: {len(items)} anh, da co {len(items) - len([r for r in items if r['image_id'] not in done])}, chay {len(todo)}", flush=True)
    if not todo:
        return
    model, proc, load_s = vlm_run.load(C, key)
    text = " ".join(C["prompts"][pk]["text"].split())
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with out.open("a", encoding="utf-8") as fh:
            for i, r in enumerate(todo):
                rec = vlm_run.ask(model, proc, ROOT / C["data"]["root"] / r["path"], text, C.get("generation", {}))
                rec.update({"image_id": r["image_id"], "model": key, "prompt": pk, "load_sec": round(load_s, 1)})
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                if i % 25 == 0 or i == len(todo) - 1:
                    print(f"({i + 1}/{len(todo)}) {r['image_id'][-30:]} {rec['sec']}s {rec['vram_peak_mb']}MB :: {rec['raw'][:90]!r}", flush=True)
    finally:
        del model, proc
        vlm_run.release()


def names_of(rec):
    """Ten loi Qwen dat cho cac diem doc duoc (vlm_run.parse bo nhan -> doc lai JSON)."""
    raw = rec["raw"]
    s, e = raw.find("["), raw.rfind("]") + 1
    try:
        items = json.loads(raw[s:e]) if 0 <= s < e else []
    except Exception:
        return []
    st = C["scoring"]["names"]
    out = []
    for it in items if isinstance(items, list) else []:
        if isinstance(it, dict) and isinstance(it.get("point_2d"), list) and len(it["point_2d"]) == 2:
            n = str(it.get("label", "")).strip(st["strip"])
            out.append(n.lower() if st["lower"] else n)
    return out


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def metrics(ps):
    tp = sum(p["pred"] and p["gt"] for p in ps)
    fp = sum(p["pred"] and not p["gt"] for p in ps)
    fn = sum(not p["pred"] and p["gt"] for p in ps)
    tn = sum(not p["pred"] and not p["gt"] for p in ps)
    P, R, F = prf(tp, fp, fn)
    tpr = tp / (tp + fn) if tp + fn else None
    fpr = fp / (fp + tn) if fp + tn else None
    return {"n": len(ps), "tp": tp, "fn": fn, "fp": fp, "tn": tn, "precision": round(P, 4), "recall": round(R, 4), "f1": round(F, 4),
            "tpr": None if tpr is None else round(tpr, 4), "fpr": None if fpr is None else round(fpr, 4),
            "youden": None if tpr is None or fpr is None else round(tpr - fpr, 4)}


def score(key, pk, items, tag, raw_path, exp="LVL-EXP-018"):
    raw = _jsonl(raw_path)
    per, names = [], {"anomaly": Counter(), "good": Counter()}
    for r in items:
        rec = raw.get(r["image_id"])
        if rec is None:
            continue
        dets = vlm_run.parse(rec, C["scale"])
        nm = names_of(rec) if dets else []
        names[r["label"]].update(nm)
        per.append({"image_id": r["image_id"], "gt": r["label"] == C["scoring"]["positive"], "group": r["physical_unit_id"], "run": r["run"],
                    "unreadable": dets is None, "n_det": len(dets or []), "pred": bool(dets), "names": nm, "sec": rec["sec"],
                    "vram_peak_mb": rec["vram_peak_mb"]})
    groups = defaultdict(list)
    for p in per:
        groups[p["group"]].append(p)
    bs = C["scoring"]["bootstrap"]
    rng, keys = random.Random(bs["seed"]), list(groups)
    f1s, yjs = [], []
    for _ in range(bs["n"]):
        m = metrics([p for k in (rng.choice(keys) for _ in keys) for p in groups[k]])
        f1s.append(m["f1"])
        if m["youden"] is not None:
            yjs.append(m["youden"])

    def ci(v):
        v = sorted(v)
        return [round(v[int(0.025 * len(v))], 4), round(v[int(0.975 * len(v)) - 1], 4)] if v else None

    top = C["scoring"]["names"]["top"]
    res = {"exp": exp, "set": tag, "model": key, "prompt": pk, "image_level": metrics(per),
           "group_level": metrics([{"gt": ps[0]["gt"], "pred": any(x["pred"] for x in ps)} for ps in groups.values()]),
           "ci95_group_bootstrap": {"f1": ci(f1s), "youden": ci(yjs)},
           "unreadable": sum(p["unreadable"] for p in per), "sec_median": sorted(p["sec"] for p in per)[len(per) // 2] if per else None,
           "vram_peak_mb_max": max((p["vram_peak_mb"] for p in per), default=None),
           "by_run": {run: metrics([p for p in per if p["run"] == run]) for run in sorted({p["run"] for p in per})},
           "names_top": {lab: names[lab].most_common(top) for lab in names},
           "names_distinct": {lab: len(names[lab]) for lab in names},
           "per_image": [{k: p[k] for k in ("image_id", "gt", "pred", "n_det", "names")} for p in per],
           "note": "cham theo nhan khach (anomaly / good), chua dien giai nghiep vu"}
    RES.mkdir(exist_ok=True)
    (RES / f"metrics_{tag}_{pk}_{key}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    il = res["image_level"]
    print(f"[{tag}] {pk:9s} {key}: P {il['precision']} R {il['recall']} F1 {il['f1']} TPR {il['tpr']} FPR {il['fpr']} J {il['youden']} "
          f"KTC J {res['ci95_group_bootstrap']['youden']} · hong {res['unreadable']} · ten loi (anh loi) {res['names_top']['anomaly'][:5]}", flush=True)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["sample50", "train_dev"], default="sample50")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--model", action="append")
    ap.add_argument("--prompt", action="append")
    ap.add_argument("--score-only", action="store_true")
    a = ap.parse_args(argv)
    items = load_items(a.set)
    RES.mkdir(exist_ok=True)
    (RES / f"images_{a.set}.txt").write_text("\n".join(r["image_id"] for r in items) + "\n", encoding="utf-8")
    print(f"tap {a.set}: {len(items)} anh ({sum(r['label'] == 'anomaly' for r in items)} loi / {sum(r['label'] == 'good' for r in items)} tot)", flush=True)
    summary = []
    for key in a.model or [m["key"] for m in C["models"]]:
        if not a.limit:                                   # P0 = EXP-017 point, cham lai cung ham (khong goi Qwen)
            summary.append(score(key, "P0_exp017", items, a.set, ROOT / C["baseline"]["raw_dir"] / f"raw_point_{key}.jsonl", "LVL-EXP-017"))
        for pk in a.prompt or list(C["prompts"]):
            if not a.score_only:
                run_model(key, pk, items, a.limit)
            if not a.limit:
                summary.append(score(key, pk, items, a.set, RUNS / f"raw_{pk}_{key}.jsonl"))
    if summary:
        (RES / f"summary_{a.set}.json").write_text(json.dumps(
            [{k: s[k] for k in ("model", "prompt", "image_level", "group_level", "ci95_group_bootstrap", "unreadable", "sec_median",
                                "vram_peak_mb_max", "names_top", "names_distinct")} for s in summary], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
