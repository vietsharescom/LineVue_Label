"""LVL-EXP-006 — SAM 3 tang (a) tren DU mask chuyen gia TRAIN v3 (644 mask / 454 khung) thay cho mau <= 60 / lop cua EXP-003.
Cung 3 dieu kien (box chuyen gia · box bao sat mask · 1 diem oracle), cung luat cham / bootstrap cum theo loi vat ly, cung
segmenter + cong licence (EXP-003). run_id rieng `exp006_a_*` -> KHONG dung lai nhap 60 / lop cua EXP-003. Khong gold, khong TEST.
Chay tu goc repo ($env:PYTHONPATH='src'):
  python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/exp006.py --fake
  python scripts/run_exp.py LVL-EXP-006 -- python experiments/LVL-EXP-006_20261013_SAM3_TIER_A_ALL_MASKS/exp006.py
@req SRS-CS-007"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
sys.path[:0] = [str(ROOT / "src"), str(E3)]
import exp003  # noqa: E402
from lvl import geometry, masks, sam3_run  # noqa: E402
from lvl.score import iou as box_iou  # noqa: E402
from lvl.store import ProjectStore  # noqa: E402

RES = HERE / "results"
CAP = 10 ** 6                                                       # = moi mask TRAIN co mask


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def run(fake=False):
    ctx = exp003.Ctx(exp003.cfg_load(), fake=fake)
    if fake:
        ctx.out = ProjectStore(ROOT / "runs" / "LVL-EXP-006" / "fake" / "projects", ctx.pc["project_id"])
    sel = exp003.select_reference(ctx, CAP, ctx.c["seed"])
    seg_cfg = ctx.seg_cfg()
    prompts = ctx.c["tier_a"]["prompts"]
    paths = {}
    for c, picks in sel.items():
        for ptype in prompts:
            by_f = defaultdict(list)
            for f, k in picks:
                by_f[f].append({"prediction_id": f"{f}#{k}", "box": exp003._prompt_box(ctx.ann[f][k], ptype)})
            items = [{"image_id": f, "path": ctx.path(f), "predictions": p} for f, p in sorted(by_f.items())]
            rid = f"exp006_a_{ptype}"
            seg = exp003._seg(ctx, fake)
            p = ctx.out.path("preds", f"{c}/{seg.file_prefix}_{rid}.jsonl")
            if not p.exists():
                print(f"tang a (du) {c} {ptype}: {len(picks)} prompt / {len(items)} anh", flush=True)
                sam3_run.run(ctx.out, ctx.raw, seg_cfg, class_id=c, definition_version=1, prompt_source="reference",
                             items=items, run_id=rid, segmenter=seg)
            paths[(c, ptype)] = p
    res = {"selection": {c: {"n_masks": len(v), "n_units": len({ctx.ann[f][k]["unit"] for f, k in v}),
                             "n_frames": len({f for f, _ in v})} for c, v in sel.items()},
           "compare_to": "EXP-003 tang (a) <= 60 mask / lop (379 mask) — cung luat",
           "point_note": "diem ORACLE lay tu mask chuyen gia — khong ket luan 'diem kem box trong thuc te'",
           "geometry_reference_train": exp003.box_ceiling(ctx, sel, [ctx.c["scoring"]["iou_main"], *ctx.c["scoring"]["iou_extra"]]),
           "per_class": {}}
    n_boot, seed = ctx.c["scoring"]["bootstrap"]["n"], ctx.c["scoring"]["bootstrap"]["seed"]
    for c in sorted(sel):
        res["per_class"][c] = {}
        vals = {}
        for ptype in prompts:
            rows = [json.loads(x) for x in paths[(c, ptype)].read_text(encoding="utf-8").splitlines()][1:-1]
            ious, obbs, boxes, units, base = [], [], [], [], []
            for r in rows:
                f, k = r["source_prediction_id"].split("#")
                a = ctx.ann[f][int(k)]
                g = masks.decode(a["mask"], *a["mask"]["size"])
                if ptype in ("box", "tight_box"):
                    x, y, w, h = (int(round(v)) for v in exp003._prompt_box(a, ptype))
                    rect = np.zeros_like(g)
                    rect[y:y + h, x:x + w] = 1
                    base.append(masks.mask_iou(rect, g))
                if r["mask_status"] == "valid":
                    m = geometry.decode_rle(r["mask_rle"])
                    ious.append(masks.mask_iou(m, g))
                    obbs.append(masks.obb_iou(r["mask_obb"]["points"], geometry.mask_obb(g)["points"]))
                    boxes.append(box_iou(tuple(r["mask_aabb"]), tuple(a["bbox"])))
                else:
                    ious.append(0.0); obbs.append(0.0); boxes.append(0.0)
                units.append(a["unit"])
                vals.setdefault(ptype, {})[r["source_prediction_id"]] = ious[-1]
            res["per_class"][c][ptype] = {**exp003._dist(ious, units, n_boot, seed, "mask_iou"),
                                          "obb_iou_median": exp003._med(obbs), "box_from_mask_iou_median": exp003._med(boxes),
                                          "invalid": sum(r["mask_status"] != "valid" for r in rows)}
            if base:
                d = defaultdict(list)
                for v, b0, u in zip(ious, base, units):
                    d[u].append(v - b0)
                res["per_class"][c][ptype]["baseline_box_fill"] = exp003._dist(base, units, n_boot, seed, "mask_iou")
                res["per_class"][c][ptype]["sam_minus_box_fill"] = exp003._unit_mean_ci(d, n_boot, seed)
        for other in exp003.PAIR_WITH_BOX:
            if {"box", other} <= set(vals):
                pud = defaultdict(list)
                for pid, v in vals["box"].items():
                    if pid in vals[other]:
                        f, k = pid.split("#")
                        pud[ctx.ann[f][int(k)]["unit"]].append(vals[other][pid] - v)
                res["per_class"][c][f"{other}_minus_box"] = exp003._unit_mean_ci(pud, n_boot, seed)
    _write("tier_a_fake.json" if fake else "tier_a_all.json", res)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    run(ap.parse_args().fake)
