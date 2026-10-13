"""LVL-EXP-011 v1.0 — Stage 1 tren GOLD voi DIEM: diem Qwen3-VL da luu (EXP-004, gold v1) -> SAM 3 (cung cau hinh / luat EXP-003,
goi y diem nhu EXP-008) -> mask -> box + point + OBB suy tu mask; dat canh nhap BOX da co (EXP-003 tang b, khong chay lai) va
cham ca hai nguon goi y cung thuoc: box F1 (box suy tu mask) · point (diem goc Qwen + diem suy tu mask) · mask + OBB (FID-005).
Chay tu goc repo:
  python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/exp011.py --fake
  python scripts/run_exp.py LVL-EXP-011 -- python experiments/LVL-EXP-011_20261013_QWEN_POINT_SAM3_GOLD/exp011.py
@req SRS-CS-006 SRS-CS-007 SRS-ST1-003"""
import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
E4 = ROOT / "experiments" / "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD"
sys.path[:0] = [str(ROOT / "src"), str(E3)]
import exp003  # noqa: E402
from lvl import geometry, masks, sam3_run, score, score_mask, vlm_run  # noqa: E402
from lvl.data import Gt, read_ids  # noqa: E402
from lvl.store import ProjectStore  # noqa: E402

EXP = "LVL-EXP-011"
RES = HERE / "results"
MODELS = ("qwen3vl_2b", "qwen3vl_4b")


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_points(ctx, frames, key, fake):
    """Diem Qwen EXP-004 (da luu) -> SAM 3 theo lop. Tra {class_id: duong dan tep nhap}, dem."""
    pred = ROOT / "runs" / "LVL-EXP-004" / f"pred_{key}.jsonl"
    sc = json.loads((E4 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
    recs = vlm_run._jsonl(pred)
    cnt = Counter()
    paths, qpts = {}, defaultdict(list)
    for name, cid in sorted(ctx.class_map.items()):
        items = []
        for f in frames:
            r = recs.get((f, name))
            if r is None:
                cnt["missing"] += 1
                continue
            b = vlm_run.parse(r, sc)
            if b is None:
                cnt["unparsed"] += 1
                continue
            pts = [x for x in b if x[2] == 0 and x[3] == 0]
            cnt["box_answers_dropped"] += len(b) - len(pts)
            cnt["points"] += len(pts)
            qpts[(f, cid)] += [(p[0], p[1]) for p in pts]
            if pts:
                items.append({"image_id": f, "path": ctx.path(f),
                              "predictions": [{"prediction_id": f"{f}#{i}", "box": [p[0], p[1], 0, 0]} for i, p in enumerate(pts)]})
        rid = f"exp011_p_{key}"
        seg = exp003._seg(ctx, fake)
        p = ctx.out.path("preds", f"{cid}/{seg.file_prefix}_{rid}.jsonl")
        if items and not p.exists():
            print(f"{key} {cid}: {sum(len(i['predictions']) for i in items)} diem / {len(items)} anh -> SAM 3", flush=True)
            sam3_run.run(ctx.out, ctx.raw, ctx.seg_cfg(), class_id=cid, definition_version=1, prompt_source="vlm",
                         items=items, run_id=rid, segmenter=seg)
        paths[cid] = p if p.exists() else None
    return paths, qpts, {"input": str(pred.relative_to(ROOT)), "input_sha256": _sha(pred), **cnt}


def read_drafts(p):
    """Tep nhap SAM 3 -> [{frame, mask|None, box (suy tu mask), point (suy tu mask), obb, status}] (bo ban ghi cong tu choi)."""
    out, st = [], Counter()
    if p is None:
        return out, st
    for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
        st[r["mask_status"]] += 1
        if r.get("invalid_reason") in ("bad_point", "bad_box"):
            st["gate_rejected"] += 1
            continue
        m = geometry.decode_rle(r["mask_rle"]).astype(bool) if r["mask_status"] == "valid" else None
        rp = geometry.reference_point(m) if m is not None else None
        o = masks.obb_info(m) if m is not None else None
        out.append({"frame": r["image_id"], "mask": m, "box": tuple(masks.bbox_from_mask(m)) if m is not None else None,
                    "point": (float(rp[0]), float(rp[1])) if rp is not None else None, "obb": o})
    return out, st


def score_class(golds, meta, drafts, qpts, cid, sc):
    fr = {f: meta["frame_units"].get(f, f"frame:{f}") for f in meta["images"]}
    gts = [Gt(g.frame_id, tuple(g.box), cid, g.unit) for g in golds]
    U = score.units_of(fr, gts)
    thr = sc["iou_main"]

    def f1(preds):
        c = score.per_frame(fr, preds, gts, thr)
        s = score.prf(*map(int, np.sum(list(c.values()), 0)))
        return {**s, "f1_ci95": score.bootstrap_f1(c, U, sc["bootstrap"]["n"], sc["bootstrap"]["seed"])}

    out = {"n_gold": len(gts), "n_drafts": len(drafts), "n_with_mask": sum(d["mask"] is not None for d in drafts),
           "n_with_obb": sum(d["obb"] is not None for d in drafts)}
    out["box_from_mask"] = f1([score.Pred(d["frame"], d["box"], cid) for d in drafts if d["box"]])
    out["point_from_mask_in_box"] = f1([score.Pred(d["frame"], (*d["point"], 0, 0), cid) for d in drafts if d["point"]])
    if qpts is not None:
        out["point_qwen_raw_in_box"] = f1([score.Pred(f, (x, y, 0, 0), c) for (f, c), ps in qpts.items() if c == cid for x, y in ps])
    gm = [g for g in golds if g.mask is not None]
    hit = 0
    for g in gm:
        H, W = g.mask.shape
        hit += any(g.mask[int(min(max(d["point"][1], 0), H - 1)), int(min(max(d["point"][0], 0), W - 1))]
                   for d in drafts if d["frame"] == g.frame_id and d["point"])
    out["point_from_mask_in_gold_mask"] = {"hit": hit, "n": len(gm)}
    box_only = {g.frame_id for g in golds if g.mask is None}
    fm = {f: u for f, u in fr.items() if f not in box_only}
    if gm:
        mp = [score_mask.MaskPred(d["frame"], cid, d["mask"], d["box"]) for d in drafts if d["frame"] in fm]
        out["mask_obb_fid005"] = score_mask.score_masks(fm, mp, [g for g in gm if g.frame_id in fm], thr=thr,
                                                        extra=tuple(sc["iou_extra"]), n_boot=sc["bootstrap"]["n"],
                                                        seed=sc["bootstrap"]["seed"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    ctx = exp003.Ctx(exp003.cfg_load(), fake=a.fake)
    if a.fake:
        ctx.out = ProjectStore(ROOT / "runs" / EXP / "fake" / "projects", ctx.pc["project_id"])
    tb = ctx.c["tier_b"]
    frames = read_ids(ROOT / tb["exp002_dir"] / tb["gold_frames"])
    sc = ctx.c["scoring"]
    seg = exp003._seg(ctx, a.fake)                      # cong licence SAM 3 (C0)
    res = {"exp": EXP, "fake": a.fake, "frames": len(frames), "licence": "model_licences.sam3 qua (exp003._seg)", "models": {}}
    runs = {}
    for key in exp003.cfg_load()["tier_b"]["models"]:
        paths, qpts, cnt = run_points(ctx, frames, key, a.fake)
        runs[key] = (paths, qpts)
        res["models"][key] = {"point_input": cnt}
    store_box = ctx.store                                # nhap BOX EXP-003 tang b nam o du an that (khong chay lai)
    for cid in sorted(tb["gold_versions"]):
        golds, meta = score_mask.load_gold(ctx.store, cid, tb["gold_versions"][cid], "LVL-EXP-011 box vs point tren gold" + (
            " — KIEM DUONG ONG (--fake), khong phai ket qua" if a.fake else ""), "exp011")
        for key, (paths, qpts) in runs.items():
            dp, stp = read_drafts(paths.get(cid))
            pb = store_box.path("preds", f"{cid}/{seg.file_prefix}_exp003_b_{key}.jsonl")
            db, stb = read_drafts(pb if pb.exists() else None)
            res["models"][key].setdefault("per_class", {})[cid] = {
                "point_prompt": {"sam_status": dict(stp), **score_class(golds, meta, dp, qpts, cid, sc)},
                "box_prompt_exp003b": {"sam_status": dict(stb), "source": str(pb.relative_to(ROOT)) if pb.exists() else None,
                                       **score_class(golds, meta, db, None, cid, sc)}}
        print("cham xong", cid, flush=True)
    _write("exp011_fake.json" if a.fake else "exp011.json", res)


if __name__ == "__main__":
    main()
