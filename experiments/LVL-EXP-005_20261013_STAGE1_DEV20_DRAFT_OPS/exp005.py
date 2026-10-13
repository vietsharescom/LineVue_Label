"""LVL-EXP-005 — FID-006 §3.5 buoc 2a: 20 khung DEV (TRAIN v3), Qwen3-VL 2B + 4B hoi DU 7 lop moi khung -> SAM 3 -> nhap;
DO THAO TAC TU DONG so nhan chuyen gia (ADD / DELETE / EDIT-box / EDIT-mask / EDIT-lop / ACCEPT, FID-006 §3.4). Khong gold, khong TEST.
Chay tu goc repo ($env:PYTHONPATH='src'):
  python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/exp005.py --fake    # thu kho: chi ban ghi Qwen da co, SAM gia
  python scripts/run_exp.py LVL-EXP-005 -- python experiments/LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS/exp005.py
@req SRS-ST1-002 SRS-ST1-003 SRS-ST1-004"""
import argparse
import copy
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E2 = ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03"
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
sys.path[:0] = [str(ROOT / "src"), str(E3)]
import exp003  # noqa: E402
from lvl import geometry, masks, sam3_run, vlm_run  # noqa: E402
from lvl.data import load_cableinspect, read_ids  # noqa: E402
from lvl.score import iou as box_iou  # noqa: E402
from lvl.store import ProjectStore  # noqa: E402

RES = HERE / "results"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
BINS = ((0.0, 0.3), (0.3, 0.7), (0.7, 0.9), (0.9, 1.01))


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def vlm_cfg():
    c = yaml.safe_load((E2 / "config.yaml").read_text(encoding="utf-8"))
    c["_dir"] = E2
    c = copy.deepcopy(c)
    c["exp"] = C["exp"]                                            # ban ghi tho vao runs/LVL-EXP-005
    return c


def qwen(key, dev, fake):
    """140 luot / model (20 khung x 7 lop). Dung lai ban ghi DEV cua EXP-002 khi CUNG loi goi (cung prompt, anh, max_pixels)."""
    c = vlm_cfg()
    out = ROOT / "runs" / C["exp"] / ("fake" if fake else "") / f"dev20_all7_{key}.jsonl"
    calls = [(f, cls) for f in dev for cls in sorted(c["class_prompts"])]
    src = ROOT / "runs" / "LVL-EXP-002" / f"dev_{key}.jsonl"
    if not out.exists() and src.exists():
        keep = set(calls)
        lines = [ln for ln in src.read_text(encoding="utf-8").splitlines()
                 if ln.strip() and (json.loads(ln)["frame_id"], json.loads(ln)["cls"]) in keep]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        print(f"{key}: dung lai {len(lines)} luot tu {src.name}", flush=True)
    if fake:
        return vlm_run._jsonl(out), calls
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(dev)
    return vlm_run._run_calls(c, key, calls, out, ds), calls


def _hung(D, G, sim, thr):
    if not D or not G:
        return []
    m = np.array([[sim(d, g) for g in G] for d in D])
    valid = m >= thr
    r, c = linear_sum_assignment(np.where(valid, min(m.shape) + 1 + m, 0.0), maximize=True)
    return [(i, j, float(m[i, j])) for i, j in zip(r, c) if valid[i, j]]


def ops(drafts, golds, classes, thr=0.3, ok=0.9):
    """FID-006 §3.4 (cung luat 2 nhanh): ghep 1-1 trong lop theo IoU box >= thr -> ACCEPT (box >= ok VA mask >= ok neu gold co mask)
    / EDIT-box / EDIT-mask; nhap con lai ghep CHEO lop -> EDIT-lop; con lai DELETE (nhap) / ADD (gold). Cap da ghep = EDIT,
    khong tinh DELETE + ADD. Mask nhap rong / khong hop le = invalid (khong tinh dat)."""
    res = {c: Counter() for c in classes}
    bins = {c: Counter() for c in classes}
    left_d, left_g = [], []
    for c in classes:
        D = [d for d in drafts if d["class_id"] == c]
        G = [g for g in golds if g["class_id"] == c]
        pairs = _hung(D, G, lambda d, g: box_iou(d["box"], g["bbox"]), thr)
        md, mg = {i for i, _, _ in pairs}, {j for _, j, _ in pairs}
        for i, j, bi in pairs:
            d, g = D[i], G[j]
            for lo, hi in BINS:
                if lo <= bi < hi:
                    bins[c][f"{lo}-{min(hi, 1.0)}"] += 1
            mask_ok = True
            if g["mask"] is not None:
                if d["mask"] is None:
                    res[c]["invalid_mask"] += 1
                    mask_ok = False
                else:
                    mask_ok = masks.mask_iou(d["mask"], g["mask"]) >= ok
            box_ok = bi >= ok
            if box_ok and mask_ok:
                res[c]["ACCEPT"] += 1
            else:
                res[c]["EDIT_box"] += not box_ok
                res[c]["EDIT_mask"] += not mask_ok
                res[c]["EDIT_any"] += 1
        left_d += [D[i] for i in range(len(D)) if i not in md]
        left_g += [G[j] for j in range(len(G)) if j not in mg]
    cross = _hung(left_d, left_g, lambda d, g: box_iou(d["box"], g["bbox"]) if d["class_id"] != g["class_id"] else 0.0, thr)
    cd, cg = {i for i, _, _ in cross}, {j for _, j, _ in cross}
    for _, j, _ in cross:
        res[left_g[j]["class_id"]]["EDIT_class"] += 1
    for i, d in enumerate(left_d):
        if i not in cd:
            res[d["class_id"]]["DELETE"] += 1
    for j, g in enumerate(left_g):
        if j not in cg:
            res[g["class_id"]]["ADD"] += 1
    return res, bins


def run(fake=False):
    ctx = exp003.Ctx(exp003.cfg_load(), fake=fake)
    if fake:
        ctx.out = ProjectStore(ROOT / "runs" / C["exp"] / "fake" / "projects", ctx.pc["project_id"])
    dev = exp003._dev_frames(ctx)                                  # kiem: moi khung dev thuoc TRAIN v3
    name_to_id = {n: cid for n, cid in ctx.class_map.items()}
    classes = sorted(name_to_id.values())
    seg_cfg = ctx.seg_cfg()
    summary = {"frames": len(dev), "clean_frames": sum(1 for f in dev if not ctx.ann.get(f)), "models": {}}
    for key in C["models"]:
        recs, calls = qwen(key, dev, fake)
        scale = json.loads((E2 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
        unparsed, missing = 0, 0
        per_cls_items = defaultdict(list)
        for f, name in calls:
            r = recs.get((f, name))
            if r is None:
                missing += 1
                continue
            b = vlm_run.parse(r, scale)
            if b is None:
                unparsed += 1
                continue
            if b:
                per_cls_items[name_to_id[name]].append({"image_id": f, "path": ctx.path(f), "predictions":
                                                        [{"prediction_id": f"{f}#{i}", "box": list(x)} for i, x in enumerate(b)]})
        rid = f"exp005_{key}"
        drafts = []
        for cid in classes:
            items = per_cls_items.get(cid, [])
            seg = exp003._seg(ctx, fake)
            p = ctx.out.path("preds", f"{cid}/{seg.file_prefix}_{rid}.jsonl")
            if items and not p.exists():
                print(f"{key} {cid}: {sum(len(i['predictions']) for i in items)} box / {len(items)} anh -> SAM 3", flush=True)
                sam3_run.run(ctx.out, ctx.raw, seg_cfg, class_id=cid, definition_version=1, prompt_source="vlm",
                             items=items, run_id=rid, segmenter=seg)
            if p.exists():
                for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                    drafts.append({"frame_id": r["image_id"], "class_id": cid, "box": tuple(r["prompt_box_original"]),
                                   "mask": geometry.decode_rle(r["mask_rle"]) if r["mask_status"] == "valid" else None})
        tot, bins_tot, per_frame_edits = {c: Counter() for c in classes}, {c: Counter() for c in classes}, []
        for f in dev:
            golds = [{"class_id": a["class_id"], "bbox": tuple(a["bbox"]),
                      "mask": masks.decode(a["mask"], *a["mask"]["size"]) if a["mask"] else None} for a in ctx.ann.get(f, [])]
            res, bins = ops([d for d in drafts if d["frame_id"] == f], golds, classes)
            n = 0
            for c in classes:
                tot[c].update(res[c])
                bins_tot[c].update(bins[c])
                n += sum(res[c][k] for k in ("ADD", "DELETE", "EDIT_any", "EDIT_class"))
            per_frame_edits.append({"frame": f, "clean": not ctx.ann.get(f), "operations": n})
        all_ = sum(tot.values(), Counter())
        n_gold = sum(len(ctx.ann.get(f, [])) for f in dev)
        summary["models"][key] = {
            "coord_scale": scale, "calls": len(calls), "missing_calls": missing, "unparsed": unparsed,
            "n_drafts": len(drafts), "n_gold": n_gold, "totals": dict(all_),
            "accept_share_of_gold": all_["ACCEPT"] / n_gold if n_gold else None,
            "operations_per_frame_median": statistics.median([x["operations"] for x in per_frame_edits]),
            "clean_frame_deletes": sum(x["operations"] for x in per_frame_edits if x["clean"]),
            "per_class": {c: dict(tot[c]) for c in classes}, "box_iou_bins_matched": {c: dict(bins_tot[c]) for c in classes},
            "per_frame": per_frame_edits}
    summary["limit"] = ("20 khung DEV da dung chon thang toa do (EXP-002 B4) — so mo ta, khong phai danh gia doc lap; "
                        "thao tac dem TU DONG so nhan chuyen gia, chua co thoi gian nguoi (buoc 2b CVAT)")
    _write("ops_fake.json" if fake else "ops.json", summary)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    run(a.fake)
