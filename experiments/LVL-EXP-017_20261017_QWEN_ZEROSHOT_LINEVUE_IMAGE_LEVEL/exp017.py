"""LVL-EXP-017 — Qwen3-VL 2B / 4B zero-shot KHONG LOP tren anh LineVue (train_dev), cham CAP ANH theo nhan khach.
  python scripts/run_exp.py LVL-EXP-017 -- python experiments/LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/exp017.py --set sample50
  --set sample50|train_dev · --limit N (thu kho) · --model KEY · --form box|point · --score-only
Dung lai lvl.vlm_run.load / ask / parse / release (giong EXP-014). Cau tra loi tho luu runs/LVL-EXP-017/ (chay lai bo qua anh da co).
@req SRS-P1-002 SRS-P1-003 D-06 D-08"""
import argparse
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import vlm_run  # noqa: E402


def cfg_load(p):
    """config EXP-017 (khong qua lvl.bench.cfg_load — ham do kiem khai bao bench Hydro)."""
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))

RES = HERE / "results"
RUNS = ROOT / "runs" / "LVL-EXP-017"


def load_rows(c):
    rows = json.loads((ROOT / c["data"]["manifest"]).read_text(encoding="utf-8"))
    return [r for r in rows if r.get("role") == c["data"]["role"]]


def sample50(rows, n_by_label, seed):
    """Rai deu: moi nhom toi da 1 anh, xoay vong theo luot, thu tu on dinh theo hash(seed, nhom)."""
    out = []
    for lab, n in n_by_label.items():
        by_run = defaultdict(list)
        seen = set()
        for r in sorted((r for r in rows if r["label"] == lab),
                        key=lambda r: hashlib.sha256(f"{seed}|{r['physical_unit_id']}|{r['image_id']}".encode()).hexdigest()):
            if r["physical_unit_id"] in seen:
                continue
            seen.add(r["physical_unit_id"])
            by_run[r["run"]].append(r)
        runs = sorted(by_run)
        pick, i = [], 0
        while len(pick) < n and any(by_run.values()):
            q = by_run[runs[i % len(runs)]]
            if q:
                pick.append(q.pop(0))
            i += 1
        if len(pick) < n:                     # it nhom hon n -> them anh khac nhom da chon (ghi ro trong ket qua)
            rest = [r for r in rows if r["label"] == lab and r not in pick]
            random.Random(seed).shuffle(rest)
            pick += rest[:n - len(pick)]
        out += pick
    return out


def run_model(c, key, form, items, limit):
    out = RUNS / f"raw_{form}_{key}.jsonl"
    done = {}
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["image_id"]] = r
    todo = [r for r in items if r["image_id"] not in done][: limit or None]
    print(f"== {form} {key}: {len(items)} anh, da co {len(items) - len([r for r in items if r['image_id'] not in done])}, chay {len(todo)}", flush=True)
    if not todo:
        return
    model, proc, load_s = vlm_run.load(c, key)
    text = c["forms"][form]["prompt_template"].replace("{prompt}", c["class_prompts"]["defect"]).replace("{name}", "defect")
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with out.open("a", encoding="utf-8") as fh:
            for i, r in enumerate(todo):
                rec = vlm_run.ask(model, proc, ROOT / c["data"]["root"] / r["path"], text, c.get("generation", {}))
                rec.update({"image_id": r["image_id"], "model": key, "form": form, "load_sec": round(load_s, 1)})
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                if i % 25 == 0 or i == len(todo) - 1:
                    print(f"({i + 1}/{len(todo)}) {r['image_id'][-30:]} {rec['sec']}s {rec['vram_peak_mb']}MB :: {rec['raw'][:80]!r}", flush=True)
    finally:
        del model, proc
        vlm_run.release()


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def score(c, key, form, items, tag):
    out = RUNS / f"raw_{form}_{key}.jsonl"
    raw = {}
    for line in out.read_text(encoding="utf-8").splitlines() if out.exists() else []:
        if line.strip():
            r = json.loads(line)
            raw[r["image_id"]] = r
    scale = c["forms"][form]["scale"]
    per = []
    for r in items:
        rec = raw.get(r["image_id"])
        if rec is None:
            continue
        dets = vlm_run.parse(rec, scale)
        per.append({"image_id": r["image_id"], "gt": r["label"] == c["scoring"]["positive"], "group": r["physical_unit_id"],
                    "run": r["run"], "unreadable": dets is None, "n_det": len(dets or []), "pred": bool(dets),
                    "sec": rec["sec"], "vram_peak_mb": rec["vram_peak_mb"]})

    def metrics(ps):
        tp = sum(p["pred"] and p["gt"] for p in ps)
        fp = sum(p["pred"] and not p["gt"] for p in ps)
        fn = sum(not p["pred"] and p["gt"] for p in ps)
        tn = sum(not p["pred"] and not p["gt"] for p in ps)
        P, R, F = prf(tp, fp, fn)
        return {"n": len(ps), "tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": round(P, 4), "recall": round(R, 4),
                "f1": round(F, 4), "false_alarm_rate_good": round(fp / (fp + tn), 4) if fp + tn else None}

    groups = defaultdict(list)
    for p in per:
        groups[p["group"]].append(p)
    gl = [{"gt": ps[0]["gt"], "pred": any(x["pred"] for x in ps)} for ps in groups.values()]   # nhom "co loi" neu >= 1 anh co de xuat
    bs = c["scoring"]["bootstrap"]
    rng = random.Random(bs["seed"])
    keys = list(groups)
    f1s, rs, fas = [], [], []
    for _ in range(bs["n"]):
        smp = [p for k in (rng.choice(keys) for _ in keys) for p in groups[k]]
        m = metrics(smp)
        f1s.append(m["f1"]); rs.append(m["recall"])
        if m["false_alarm_rate_good"] is not None:
            fas.append(m["false_alarm_rate_good"])

    def ci(v):
        v = sorted(v)
        return [round(v[int(0.025 * len(v))], 4), round(v[int(0.975 * len(v)) - 1], 4)] if v else None

    by_run = {}
    for run in sorted({p["run"] for p in per}):
        by_run[run] = metrics([p for p in per if p["run"] == run])
    res = {"exp": "LVL-EXP-017", "set": tag, "model": key, "form": form, "scale": scale,
           "image_level": metrics(per), "group_level": metrics(gl),
           "ci95_group_bootstrap": {"f1": ci(f1s), "recall": ci(rs), "false_alarm_rate_good": ci(fas)},
           "unreadable": sum(p["unreadable"] for p in per), "sec_median": sorted(p["sec"] for p in per)[len(per) // 2] if per else None,
           "vram_peak_mb_max": max((p["vram_peak_mb"] for p in per), default=None), "by_run": by_run,
           "note": "cham theo nhan khach (anomaly / good), chua dien giai nghiep vu (FID-011 §3)"}
    RES.mkdir(exist_ok=True)
    (RES / f"metrics_{tag}_{form}_{key}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    il, g = res["image_level"], res["group_level"]
    print(f"[{tag}] {form:5s} {key}: anh P {il['precision']} R {il['recall']} F1 {il['f1']} bao nham {il['false_alarm_rate_good']} · "
          f"nhom R {g['recall']} F1 {g['f1']} KTC F1 {res['ci95_group_bootstrap']['f1']} · hong {res['unreadable']}", flush=True)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["sample50", "train_dev"], default="sample50")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--model", action="append")
    ap.add_argument("--form", choices=["box", "point"], action="append")
    ap.add_argument("--score-only", action="store_true")
    a = ap.parse_args(argv)
    c = cfg_load(HERE / "config.yaml")
    rows = load_rows(c)
    items = sample50(rows, c["data"]["sample50"], c["seed"]) if a.set == "sample50" else rows
    RES.mkdir(exist_ok=True)
    (RES / f"images_{a.set}.txt").write_text("\n".join(r["image_id"] for r in items) + "\n", encoding="utf-8")
    print(f"tap {a.set}: {len(items)} anh ({sum(r['label'] == 'anomaly' for r in items)} loi / {sum(r['label'] == 'good' for r in items)} tot), "
          f"{len({r['physical_unit_id'] for r in items})} nhom, {len({r['run'] for r in items})} luot", flush=True)
    summary = []
    for key in a.model or [m["key"] for m in c["models"]]:
        for form in a.form or ["point", "box"]:
            if not a.score_only:
                run_model(c, key, form, items, a.limit)
            if not a.limit:
                summary.append(score(c, key, form, items, a.set))
    if summary:
        (RES / f"summary_{a.set}.json").write_text(json.dumps(
            [{k: s[k] for k in ("model", "form", "image_level", "group_level", "ci95_group_bootstrap", "unreadable", "sec_median",
                                "vram_peak_mb_max")} for s in summary], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
