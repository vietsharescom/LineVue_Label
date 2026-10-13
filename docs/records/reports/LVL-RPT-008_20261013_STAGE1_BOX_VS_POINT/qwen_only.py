"""Phan 1 LVL-RPT-008: danh gia QWEN RIENG (chua co SAM 3) tren 20 khung DEV — box (EXP-005) vs diem (EXP-008), cung luat ghep
FID-001 §3.4 / lvl.score.match: ghep 1-1 Hungarian TRONG lop; box trung khi IoU >= 0,3, diem trung khi nam trong box chuyen gia.
Doc ban ghi tho runs/LVL-EXP-005|008 (khong GPU). Ghi results/qwen_only.json.
Chay tu goc repo ($env:PYTHONPATH='src'): python docs/records/reports/LVL-RPT-008_20261013_STAGE1_BOX_VS_POINT/qwen_only.py"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
import exp003  # noqa: E402
from lvl import vlm_run  # noqa: E402
from lvl.data import read_ids  # noqa: E402
from lvl.score import Pred, match  # noqa: E402

E = ROOT / "experiments"
SRC = {"box": ("LVL-EXP-005", "dev20_all7_{k}.jsonl", E / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03"),
       "point": ("LVL-EXP-008", "dev20_all7_points_{k}.jsonl", E / "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD")}


def main():
    ctx = exp003.Ctx(exp003.cfg_load())
    dev = read_ids(E / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "frames_dev20.txt")
    out = {"frames": len(dev), "split_v3": dict(Counter(ctx.sp.s.image_split.get(f) for f in dev)),
           "gold_by_class": dict(Counter(a["class_id"] for f in dev for a in ctx.ann.get(f, []))),
           "n_gold": sum(len(ctx.ann.get(f, [])) for f in dev), "clean_frames": sum(1 for f in dev if not ctx.ann.get(f)),
           "rule": "ghep 1-1 trong lop; box trung IoU >= 0,3; diem trung khi nam trong box chuyen gia (lvl.score.match)", "models": {}}
    for kind, (exp, pat, cfgdir) in SRC.items():
        for k in ("qwen3vl_2b", "qwen3vl_4b"):
            sc = json.loads((cfgdir / "results" / f"coord_check_{k}.json").read_text(encoding="utf-8"))["chosen"]
            recs = [json.loads(x) for x in (ROOT / "runs" / exp / pat.format(k=k)).read_text(encoding="utf-8").splitlines() if x.strip()]
            tp = fp = fn = unparsed = refused = 0
            per = {}
            for r in recs:
                cid = ctx.class_map[r["cls"]]
                golds = [Pred(r["frame_id"], tuple(a["bbox"]), cid) for a in ctx.ann.get(r["frame_id"], []) if a["class_id"] == cid]
                b = vlm_run.parse(r, sc)
                bad = b is None
                if bad:
                    unparsed += 1
                    b = []                                  # luot hong = khong co du doan (vat that tinh FN), KHONG tinh la tu choi
                keep = [x for x in b if (x[2] == 0 and x[3] == 0) == (kind == "point")]
                refused += (not bad) and not keep and not golds
                t, f_, n = match([Pred(r["frame_id"], tuple(x), cid) for x in keep], golds, 0.3)
                tp, fp, fn = tp + t, fp + f_, fn + n
                c = per.setdefault(cid, Counter())
                c.update({"tp": t, "fp": f_, "fn": n})
            out["models"][f"{kind}_{k}"] = {
                "calls": len(recs), "unparsed": unparsed, "tp": tp, "fp": fp, "fn": fn,
                "recall": tp / (tp + fn) if tp + fn else None, "precision": tp / (tp + fp) if tp + fp else None,
                "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
                "correct_refusals": refused, "per_class": {c: dict(v) for c, v in per.items()}}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "qwen_only.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for k, v in out["models"].items():
        print(k, {x: (round(v[x], 3) if isinstance(v[x], float) else v[x]) for x in ("calls", "unparsed", "tp", "fp", "fn", "recall", "precision", "f1", "correct_refusals")})
    print({k: out[k] for k in ("frames", "split_v3", "n_gold", "clean_frames", "gold_by_class")})


if __name__ == "__main__":
    main()
