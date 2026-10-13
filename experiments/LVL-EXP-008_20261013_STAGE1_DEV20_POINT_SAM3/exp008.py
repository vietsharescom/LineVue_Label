"""LVL-EXP-008 — nhu EXP-005 nhung Qwen tra DIEM (cau hoi point_2d cua EXP-004) -> SAM 3 nhan DIEM -> nhap; dem thao tac
so nhan chuyen gia (cung luat EXP-005 / FID-006 §3.4). Box cua nhap = box suy tu mask SAM 3 (diem khong co box).
20 khung DEV (TRAIN v3) x 7 lop x Qwen3-VL 2B / 4B. Khong gold, khong TEST.
Chay tu goc repo ($env:PYTHONPATH='src'):
  python experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/exp008.py --fake
  python scripts/run_exp.py LVL-EXP-008 -- python experiments/LVL-EXP-008_20261013_STAGE1_DEV20_POINT_SAM3/exp008.py
@req SRS-CS-006 SRS-ST1-002 SRS-ST1-003"""
import argparse
import copy
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
E4 = ROOT / "experiments" / "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD"
E5 = ROOT / "experiments" / "LVL-EXP-005_20261013_STAGE1_DEV20_DRAFT_OPS"
sys.path[:0] = [str(ROOT / "src"), str(E3), str(E5)]
import exp003  # noqa: E402
import exp005  # noqa: E402  (dung lai luat dem thao tac `ops` — cung luat hai thi nghiem)
from lvl import geometry, masks, sam3_run, vlm_run  # noqa: E402
from lvl.data import load_cableinspect  # noqa: E402
from lvl.store import ProjectStore  # noqa: E402

RES = HERE / "results"
EXP = "LVL-EXP-008"
MODELS = ("qwen3vl_2b", "qwen3vl_4b")


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def qwen_points(key, dev, fake):
    c = yaml.safe_load((E4 / "config.yaml").read_text(encoding="utf-8"))
    c["_dir"] = E4
    c = copy.deepcopy(c)
    c["exp"] = EXP
    out = ROOT / "runs" / EXP / ("fake" if fake else "") / f"dev20_all7_points_{key}.jsonl"
    calls = [(f, cls) for f in dev for cls in sorted(c["class_prompts"])]
    src = ROOT / "runs" / "LVL-EXP-004" / f"dev_{key}.jsonl"          # cung loi goi (cau hoi diem, anh, max_pixels) -> dung lai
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


def _inside(pt, box):
    x, y = pt
    return box[0] <= x <= box[0] + box[2] and box[1] <= y <= box[1] + box[3]


def run(fake=False):
    ctx = exp003.Ctx(exp003.cfg_load(), fake=fake)
    if fake:
        ctx.out = ProjectStore(ROOT / "runs" / EXP / "fake" / "projects", ctx.pc["project_id"])
    dev = exp003._dev_frames(ctx)
    name_to_id = dict(ctx.class_map)
    classes = sorted(name_to_id.values())
    seg_cfg = ctx.seg_cfg()
    summary = {"frames": len(dev), "clean_frames": sum(1 for f in dev if not ctx.ann.get(f)), "models": {}}
    for key in MODELS:
        recs, calls = qwen_points(key, dev, fake)
        scale = json.loads((E4 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
        unparsed = missing = n_pts = n_box_answers = absent_with_pt = absent = 0
        per_cls_items = defaultdict(list)
        pts_by = defaultdict(list)
        for f, name in calls:
            r = recs.get((f, name))
            if r is None:
                missing += 1
                continue
            b = vlm_run.parse(r, scale)
            if b is None:
                unparsed += 1
                continue
            pts = [x for x in b if x[2] == 0 and x[3] == 0]
            n_box_answers += len(b) - len(pts)                 # model tra box du da hoi diem — bo, ghi dem
            n_pts += len(pts)
            cid = name_to_id[name]
            if not any(a["class_id"] == cid for a in ctx.ann.get(f, [])):
                absent += 1
                absent_with_pt += bool(pts)
            pts_by[(f, cid)] += [(p[0], p[1]) for p in pts]
            if pts:
                per_cls_items[cid].append({"image_id": f, "path": ctx.path(f), "predictions":
                                           [{"prediction_id": f"{f}#{i}", "box": [p[0], p[1], 0, 0]} for i, p in enumerate(pts)]})
        rid = f"exp008_{key}"
        drafts, sam_status, point_in_mask, rejected = [], Counter(), Counter(), Counter()
        for cid in classes:
            items = per_cls_items.get(cid, [])
            seg = exp003._seg(ctx, fake)
            p = ctx.out.path("preds", f"{cid}/{seg.file_prefix}_{rid}.jsonl")
            if items and not p.exists():
                print(f"{key} {cid}: {sum(len(i['predictions']) for i in items)} diem / {len(items)} anh -> SAM 3", flush=True)
                sam3_run.run(ctx.out, ctx.raw, seg_cfg, class_id=cid, definition_version=1, prompt_source="vlm",
                             items=items, run_id=rid, segmenter=seg)
            if p.exists():
                for r in [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()][1:-1]:
                    sam_status[r["mask_status"]] += 1
                    point_in_mask[str(r.get("point_in_mask"))] += 1
                    if r.get("invalid_reason") in ("bad_point", "bad_box"):
                        rejected[r["invalid_reason"]] += 1          # cong adapter tu choi (khong goi model, khong co toa do) -> khong thanh nhap
                        continue
                    m = geometry.decode_rle(r["mask_rle"]) if r["mask_status"] == "valid" else None
                    box = tuple(r["mask_aabb"]) if m is not None and r.get("mask_aabb") else None
                    if box is None:
                        x0, y0 = r["prompt_point"][:2]           # mask rong: giu vi tri diem (se thanh DELETE / EDIT)
                        box = (x0, y0, 1.0, 1.0)
                    drafts.append({"frame_id": r["image_id"], "class_id": cid, "box": box, "mask": m})
        tot = {c: Counter() for c in classes}
        per_frame, hits = [], 0
        n_gold = 0
        for f in dev:
            golds = [{"class_id": a["class_id"], "bbox": tuple(a["bbox"]),
                      "mask": masks.decode(a["mask"], *a["mask"]["size"]) if a["mask"] else None} for a in ctx.ann.get(f, [])]
            n_gold += len(golds)
            for g in golds:
                hits += any(_inside(pt, g["bbox"]) for pt in pts_by.get((f, g["class_id"]), []))
            res, _ = exp005.ops([d for d in drafts if d["frame_id"] == f], golds, classes)
            n = 0
            for c in classes:
                tot[c].update(res[c])
                n += sum(res[c][k] for k in ("ADD", "DELETE", "EDIT_any", "EDIT_class"))
            per_frame.append({"frame": f, "clean": not golds, "operations": n})
        all_ = sum(tot.values(), Counter())
        summary["models"][key] = {
            "coord_scale": scale, "calls": len(calls), "missing_calls": missing, "unparsed": unparsed,
            "qwen_points": n_pts, "qwen_box_answers_ignored": n_box_answers,
            "absent_class_calls": absent, "absent_class_calls_with_point": absent_with_pt,
            "gold_with_point_inside_box": hits, "n_gold": n_gold,
            "sam3_prompts": sum(sam_status.values()), "sam3_mask_status": dict(sam_status), "point_in_mask": dict(point_in_mask),
            "sam3_rejected_by_gate": dict(rejected),
            "n_drafts": len(drafts), "totals": dict(all_),
            "operations_total": sum(all_[k] for k in ("ADD", "DELETE", "EDIT_any", "EDIT_class")),
            "operations_per_frame_median": statistics.median([x["operations"] for x in per_frame]),
            "per_class": {c: dict(tot[c]) for c in classes}, "per_frame": per_frame}
    summary["limit"] = ("20 khung DEV da dung o EXP-002 / 004 B4 (chon thang toa do) — mo ta; box nhap = box suy tu mask SAM 3; "
                        "luat chon mask cho diem = FID-004 §3.2 ('iou_scores' cao nhat), khong doi trong EXP nay")
    _write("ops_fake.json" if fake else "ops.json", summary)
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    run(ap.parse_args().fake)
