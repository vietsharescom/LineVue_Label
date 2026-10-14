"""LVL-EXP-010 — buoc 1a (FID-007 v1.3 §3.7b buoc 6): o 16 "chi giu neu tot hon tren gold" bang CODE THAT `stage2.evaluate_keep`
(T8), tren gold **v2** (definition_version 2, CT-018), 0 GPU — doc nhap da luu.
  ung vien  = moi seed EXP-010 (`runs/LVL-EXP-010/full/drafts_gold_s<k>.jsonl`)
  moc (dong bang TRUOC khi cham, P0-1) = nhap Stage 1 tot nhat CO BOX cua tung lop trong 4 lua chon: box Qwen 2B / 4B (EXP-002) ·
        box-tu-mask Qwen -> SAM 3 2B / 4B (EXP-003 tang b). Chon tren gold decision -> ghi `selected_on`.
  chi so cong = box F1 @ IoU 0,3 CO XET LOP, gop vi mo; min_gain 0, gold_decision_max_reads 5 (Andy #334).
KHONG ghi so su kien (record_keep) — can Andy dong y.
Chay tu goc repo:
  python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/keep_o16.py --selftest   # ban sao kho, ung vien = Qwen 4B
  python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/keep_o16.py              # that, sau khi EXP-010 xong
@req SRS-ST2-005 SRS-ST2-006"""
import argparse
import ast
import json
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import hydro_gold, score, score_mask, stage2, vlm_run  # noqa: E402
from lvl.data import Gt  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
CFG16 = {"min_gain": 0.0, "gold_decision_max_reads": 5}          # Andy #334 (FID-007 Q9 / Q12)
GOLD_V = 2                                                        # CT-018: gold v2 = dv 2 (noi dung = v1)


def counts_by_class(frames, preds, gts, classes, thr):
    """{class: {frame: (tp, fp, fn)}} — ghep 1-1 trong tung lop (cung ham score.match)."""
    out = {}
    for c in classes:
        pc = defaultdict(list)
        gc = defaultdict(list)
        for p in preds:
            if p.label == c:
                pc[p.frame_id].append(p)
        for g in gts:
            if g.label == c:
                gc[g.frame_id].append(g)
        out[c] = {f: score.match(pc.get(f, []), gc.get(f, []), thr) for f in frames}
    return out


def f1_of(counts):
    import numpy as np
    s = np.sum(list(counts.values()), 0) if counts else (0, 0, 0)
    return score.prf(*map(int, s))["f1"] or 0.0


def stage1_preds(store, pc, frames):
    """4 nguon nhap Stage 1 co box (da luu) -> {ten: [Pred]}."""
    names = {x["class_id"]: x["name"] for x in pc["classes"]}
    e2 = (HERE / C["stage1_baseline"]["exp002_dir"]).resolve()
    out = {}
    for key in C["stage1_baseline"]["models"]:
        sc = json.loads((e2 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
        recs = vlm_run._jsonl(ROOT / C["stage1_baseline"]["runs"] / f"pred_{key}.jsonl")
        P = []
        for f in frames:
            for c, n in names.items():
                r = recs.get((f, n))
                P += [score.Pred(f, tuple(b), c) for b in ((vlm_run.parse(r, sc) or []) if r else [])]
        out[f"qwen_box_{key}"] = P
        S = []
        for c in names:
            p = store.path("preds", c, f"sam3_exp003_b_{key}.jsonl")
            if not p.exists():
                continue
            for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                if r["mask_status"] == "valid" and r.get("mask_aabb") and r["image_id"] in frames:
                    S.append(score.Pred(r["image_id"], tuple(ast.literal_eval(r["mask_aabb"]) if isinstance(r["mask_aabb"], str)
                                                             else r["mask_aabb"]), c))
        out[f"sam3_boxprompt_{key}"] = S
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="ban sao kho; ung vien = Qwen 4B (kiem duong ong, KHONG phai ket qua)")
    a = ap.parse_args()
    real = ROOT / C["project"]["root"]
    root = real
    if a.selftest:
        root = Path(tempfile.mkdtemp(prefix="o16_selftest_"))
        shutil.copytree(real / "hydro_sim", root / "hydro_sim", ignore=shutil.ignore_patterns("cache", "models"))
    try:
        raw, pc, _, store, _ = hydro_gold._load(ROOT / C["project"]["config"], root)
        classes = sorted(x["class_id"] for x in pc["classes"])
        golds, gmeta, units = [], {}, {}
        for c in classes:
            g, m = score_mask.load_gold(store, c, GOLD_V, "LVL-EXP-010 o 16 (FID-007 §3.5) tren gold v2" + (
                " — SELFTEST ban sao, khong phai ket qua" if a.selftest else ""), "exp010_keep")
            golds += g
            gmeta[c] = {"annotation_hash": m["annotation_hash"], "gold_role": m["gold_role"], "definition_version": m["definition_version"]}
            units.update({f: m["frame_units"].get(f, f"frame:{f}") for f in m["images"]})
        frames = dict(sorted(units.items()))
        gts = [Gt(g.frame_id, tuple(g.box), g.label, g.unit) for g in golds]
        groups = {c: len({g.unit for g in golds if g.label == c}) for c in classes}
        thr = C["score"]["iou"]
        base = {k: counts_by_class(frames, P, gts, classes, thr) for k, P in stage1_preds(store, pc, frames).items()}
        pick = {c: max(base, key=lambda k: (f1_of(base[k][c]), k)) for c in classes}           # moc tot nhat co box / lop
        current = {"model_id": "stage1_best_box_per_class", "kind": "stage1_baseline", "baseline_frozen": True,
                   "selected_on": "gold decision (v1 = v2, cung nhan) — chon nguon Stage 1 tot nhat theo lop",
                   "gold": gmeta, "counts": {c: base[pick[c]][c] for c in classes}}
        out = {"gold_version": GOLD_V, "definition_version": sorted({v["definition_version"] for v in gmeta.values()}),
               "class_unit_groups": groups, "baseline_pick": {c: {"source": pick[c], "f1": round(f1_of(base[pick[c]][c]), 4)} for c in classes},
               "baseline_all_f1": {k: {c: round(f1_of(v[c]), 4) for c in classes} for k, v in base.items()}, "candidates": {}}
        if a.selftest:
            cands = {"SELFTEST_qwen_box_qwen3vl_4b": base["qwen_box_qwen3vl_4b"]}
        else:
            cands = {}
            for s in C["seeds"]:
                p = ROOT / "runs" / C["exp"] / "full" / f"drafts_gold_s{s}.jsonl"
                if not p.exists():
                    raise SystemExit(f"chua co {p} — EXP-010 chua xong")
                D = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
                cands[f"exp010_s{s}"] = counts_by_class(frames, [score.Pred(d["frame_id"], tuple(d["box"]), d["class_id"], d["box_score"])
                                                                 for d in D if d["frame_id"] in frames], gts, classes, thr)
        for name, cc in cands.items():
            cand = {"model_id": name, "gold": gmeta, "counts": cc}
            r = stage2.evaluate_keep(store, cfg=CFG16, frames=frames, candidate=cand, current=current, class_groups=groups,
                                     reason=f"o 16 mo phong hydro_sim: {name} vs moc Stage 1 (FID-007 v1.3 §3.7b buoc 6)",
                                     n_boot=C["score"]["n_boot"], seed=C["score"]["seed"])
            out["candidates"][name] = r
            print(name, r["outcome"], {c: (round(v["f1_a"], 3), round(v["f1_b"], 3), v["status"]) for c, v in r["classes"].items()},
                  "gop", round(r["aggregate"]["f1_a"], 3), "->", round(r["aggregate"]["f1_b"], 3), r["aggregate"]["delta_ci95"], flush=True)
        dst = HERE / "results" / ("keep_o16_selftest.json" if a.selftest else "keep_o16.json")
        dst.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("->", dst)
    finally:
        if a.selftest:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
