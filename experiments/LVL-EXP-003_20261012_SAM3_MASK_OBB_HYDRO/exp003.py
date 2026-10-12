"""LVL-EXP-003 — SAM 3 box / diem -> mask -> OBB tren hydro_sim (FID-004 T0, T4, T5 + EXP chat luong §5; cham FID-005).
Buoc (README §2.1): s0 · t4 · t5 · a (tang reference, TRAIN) · b (tang vlm, gold v1) · all. Chay tu goc repo:
  $env:PYTHONPATH='src'; python scripts/run_exp.py LVL-EXP-003 -- python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/exp003.py all
--fake: segmenter gia lap (khong GPU) — chi de kiem duong ong, KHONG phai ket qua.
@req SRS-CS-007 SRS-ST1-003 SRS-CS-008"""
import argparse
import gc
import json
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lvl import geometry, hydro_gold, masks, sam3_run, score_mask, vlm_run  # noqa: E402
from lvl.data import read_ids  # noqa: E402
from lvl.score import iou as box_iou  # noqa: E402
from lvl.store import ProjectStore  # noqa: E402

RES = HERE / "results"


def cfg_load():
    return yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))


class Ctx:
    """Du an hydro_sim (FID-002) + nhan TRAIN (chi khung TRAIN / dev — gold chi doc qua lvl.score_mask)."""

    def __init__(self, c, fake=False):
        self.c, self.fake = c, fake
        self.raw, self.pc, self.scfg, self.store, self.sp = hydro_gold._load(ROOT / c["project"]["config"], ROOT / c["project"]["root"])
        # noi GHI nhap mask + so dung: du an that; --fake -> du an tam ngoai git (khong lam ban kho that)
        self.out = ProjectStore(ROOT / "runs" / "LVL-EXP-003" / "fake" / "projects", self.pc["project_id"]) if fake else self.store
        self.class_map = {x["name"]: x["class_id"] for x in self.pc["classes"]}
        self.ann, self.meta = hydro_gold._labels(ROOT / c["data"]["root"], self.class_map)
        s = self.sp.s
        self.train = {i for i, spl in s.image_split.items() if spl == "train" and i not in s.excluded}

    def seg_cfg(self):
        return dict(self.c["segmenter"])

    def path(self, f):
        return self.meta[f][2]


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


class FakeSam(sam3_run.Segmenter):
    """Gia lap cung giao dien + cung khoa licence sam3 (cong van kiem tep that): box -> lap day box, diem -> dia r = 8.
    CHI de kiem duong ong (--fake), khong phai ket qua."""
    name, licence_key, supports, file_prefix = "fake_sam", "sam3", frozenset({"box", "point"}), "fake"

    def load(self):
        pass

    def _embed(self, image):
        return image.size

    def _predict(self, wh, kind, coords):
        W, H = wh
        ms, sc = [], []
        for c in coords:
            m = np.zeros((1, H, W), bool)
            if kind == "box":
                x1, y1, x2, y2 = (int(round(v)) for v in c)
                m[0, y1:y2, x1:x2] = True
                sc.append([0.9])
            else:
                yy, xx = np.ogrid[:H, :W]
                m[0] = (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= 64
                sc.append([0.8])
            ms.append(m)
        return ms, sc


def _seg(ctx, fake):
    """Moi duong nap segmenter (S0 / T4 / T5 / tang a / b) qua CONG LICENCE truoc (FID-004 §3.1; CONS-020 GPT §7)."""
    seg = FakeSam(ctx.seg_cfg()) if fake else sam3_run.build(ctx.seg_cfg())
    sam3_run.check_licence(ctx.raw, seg.licence_key, ctx.c["segmenter"]["model_dir"])
    return seg


def _dev_frames(ctx):
    fs = read_ids((HERE / ctx.c["dev_frames"]).resolve())
    bad = [f for f in fs if f not in ctx.train]
    if bad:
        raise SystemExit(f"dev khong thuoc TRAIN v3: {bad[:3]}")
    return fs


def _nvsmi_mb():
    import subprocess
    try:
        return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                  capture_output=True, text=True).stdout.strip().splitlines()[0])
    except Exception:
        return None


# ----------------------------------------------------------------------------- S0 (T0)
def s0(ctx, fake=False):
    """Cau truc dau ra that: so mask / prompt, iou_scores, kich thuoc, box hong, 2 kich thuoc anh, diem 1 / nhieu, mask rong."""
    from PIL import Image
    dev = _dev_frames(ctx)
    f = next(x for x in dev if any(a["mask"] is not None for a in ctx.ann.get(x, []))) if any(
        a["mask"] is not None for x in dev for a in ctx.ann.get(x, [])) else next(x for x in dev if ctx.ann.get(x))
    anns = ctx.ann[f][:ctx.c["s0"]["n_boxes"]]
    boxes = [a["bbox"] for a in anns]
    pts = [geometry.reference_point(masks.decode(a["mask"], *a["mask"]["size"])) for a in anns if a["mask"]] or \
        [[b[0] + b[2] / 2, b[1] + b[3] / 2] for b in boxes]
    seg = _seg(ctx, fake)
    out = {"frame": f, "boxes_xywh": boxes, "points": pts, "nvidia_smi_before_mb": _nvsmi_mb()}
    t = time.perf_counter()
    seg.load()
    out.update(env=seg.env(), load_s=round(time.perf_counter() - t, 2), vram_after_load_mb=seg.vram_mb())

    def probe(img, kind, coords):
        try:
            st = seg._embed(img)
            t1 = time.perf_counter()
            ms, sc = seg._predict(st, kind, coords)
            return {"n_prompts": len(coords), "n_returned": len(ms), "seconds": round(time.perf_counter() - t1, 3),
                    "per_prompt": [{"masks_shape": list(np.asarray(m).shape), "iou_scores": [round(float(v), 4) for v in np.ravel(s)],
                                    "fg_px": [int(np.asarray(x).sum()) for x in (np.asarray(m) if np.asarray(m).ndim == 3 else [m])]}
                                   for m, s in zip(ms, sc)]}
        except Exception as e:                                   # S0 ghi hanh vi that, ke ca loi
            return {"error": f"{type(e).__name__}: {e}"}

    img = Image.open(ctx.path(f)).convert("RGB")
    xyxy = [[b[0], b[1], b[0] + b[2], b[1] + b[3]] for b in boxes]
    out["box_1"] = probe(img, "box", xyxy[:1])
    out["box_many"] = probe(img, "box", xyxy)
    out["box_zero_area_raw"] = probe(img, "box", [[100, 100, 100, 100]])
    out["box_outside_raw"] = probe(img, "box", [[img.size[0] + 10, 10, img.size[0] + 50, 50]])
    out["box_tiny_2px"] = probe(img, "box", [[5, 5, 7, 7]])
    out["point_1"] = probe(img, "point", pts[:1])
    out["point_many"] = probe(img, "point", pts)
    half = img.resize((img.size[0] // 2, img.size[1] // 2))
    out["half_size_box_1"] = probe(half, "box", [[v / 2 for v in xyxy[0]]])
    out["image_size_wh"], out["half_size_wh"] = list(img.size), list(half.size)
    out["peak_vram_mb"] = seg.vram_mb()
    seg.unload()
    out["nvidia_smi_after_unload_mb"] = _nvsmi_mb()
    _write("s0.json", out)
    return out


# ----------------------------------------------------------------------------- T4 theo pha
def t4(ctx, fake=False):
    """VLM (pha 1) -> giai phong -> SAM 3 (pha 2): 1 anh roi 20 khung dev; VRAM moi moc; 0 OOM; khong nap dong thoi."""
    out = {"phases": [], "oom": False, "nvidia_smi_start_mb": _nvsmi_mb()}
    dev = _dev_frames(ctx)
    if not fake:
        import torch
        from lvl.bench import cfg_load
        c2 = cfg_load(ROOT / ctx.c["t4"]["vlm_config"])
        torch.cuda.reset_peak_memory_stats()
        model, proc, load_s = vlm_run.load(c2, ctx.c["t4"]["vlm_key"])
        after_load = round(torch.cuda.memory_allocated() / 2**20, 1)
        rec = vlm_run.ask(model, proc, ctx.path(dev[0]), vlm_run.prompt_for(c2, "deposit"), c2.get("generation", {}))
        del model, proc
        gc.collect()
        torch.cuda.empty_cache()
        out["phases"].append({"phase": "vlm", "key": ctx.c["t4"]["vlm_key"], "load_s": round(load_s, 1),
                              "vram_after_load_mb": after_load, "vram_peak_mb": rec["vram_peak_mb"],
                              "vram_after_unload_mb": round(torch.cuda.memory_allocated() / 2**20, 1),
                              "nvidia_smi_after_unload_mb": _nvsmi_mb()})
    seg = _seg(ctx, fake)
    ph = {"phase": "segmenter", "name": seg.name}
    try:
        t = time.perf_counter()
        seg.load()
        ph.update(load_s=round(time.perf_counter() - t, 2), vram_after_load_mb=seg.vram_mb())
        from PIL import Image
        frames = [f for f in dev if ctx.ann.get(f)]
        for tag, fs in (("warmup", frames[:1]), ("one_image", frames[:1]), ("dev20", frames)):
            seg.reset_peak()
            secs = []
            for f in fs:
                img = Image.open(ctx.path(f)).convert("RGB")
                pr = [{"type": "box", "xyxy": [a["bbox"][0], a["bbox"][1], a["bbox"][0] + a["bbox"][2], a["bbox"][1] + a["bbox"][3]]}
                      for a in ctx.ann[f]]
                t1 = time.perf_counter()
                seg.segment(img, pr)
                secs.append(time.perf_counter() - t1)
            ph[tag] = {"n_images": len(fs), "n_boxes": sum(len(ctx.ann[f]) for f in fs), "peak_vram_mb": seg.vram_mb(),
                       "sec_per_image_median": round(statistics.median(secs), 3) if secs else None}
    except Exception as e:
        out["oom"] = "OutOfMemory" in type(e).__name__
        ph["error"] = f"{type(e).__name__}: {e}"
    finally:
        seg.unload()
        ph["vram_after_unload_mb"] = seg.vram_mb()
        ph["nvidia_smi_after_unload_mb"] = _nvsmi_mb()
    out["phases"].append(ph)
    lim = ctx.c["t4"]["vram_peak_gb_max"] * 1024
    peaks = [p.get("vram_peak_mb") for p in out["phases"] if p.get("vram_peak_mb")] + \
            [ph.get(k, {}).get("peak_vram_mb") for k in ("one_image", "dev20") if isinstance(ph.get(k), dict)]
    out["t4_ok"] = (not out["oom"]) and "error" not in ph and all(p is not None and p <= lim for p in peaks)
    _write("t4.json", out)
    return out


# ----------------------------------------------------------------------------- T5a tat dinh
def t5(ctx, fake=False):
    from PIL import Image
    frames = [f for f in _dev_frames(ctx) if ctx.ann.get(f)]
    runs = []
    for _ in range(ctx.c["t5"]["repeats"]):
        seg = _seg(ctx, fake)
        seg.load()
        res = {}
        try:
            for f in frames:
                img = Image.open(ctx.path(f)).convert("RGB")
                pr = [{"type": "box", "xyxy": [a["bbox"][0], a["bbox"][1], a["bbox"][0] + a["bbox"][2], a["bbox"][1] + a["bbox"][3]]}
                      for a in ctx.ann[f]]
                res[f] = [o["mask"] for o in seg.segment(img, pr)]
        finally:
            seg.unload()
        runs.append(res)
    diff = {f: [int(np.logical_xor(a, b).sum()) for a, b in zip(runs[0][f], runs[1][f])] for f in frames}
    n_masks = sum(len(v) for v in diff.values())
    out = {"n_images": len(frames), "n_masks": n_masks, "masks_identical": sum(d == 0 for v in diff.values() for d in v),
           "pixels_differ_total": int(sum(sum(v) for v in diff.values())), "per_image": diff}
    out["t5a_ok"] = out["masks_identical"] == n_masks
    if not out["t5a_ok"]:
        out["note"] = "KHONG tu noi nguong — bao Andy so pixel khac + nguyen nhan (FID-004 T5)"
    _write("t5.json", out)
    return out


# ----------------------------------------------------------------------------- tang (a): reference tren TRAIN
def select_reference(ctx, cap, seed):
    """Moi lop: anotation TRAIN co mask, lay vong qua loi vat ly (thu tu xao theo seed) toi da `cap` (nhu gold)."""
    rng = random.Random(seed)
    by_cls = defaultdict(lambda: defaultdict(list))
    for f in sorted(ctx.train):
        for k, a in enumerate(ctx.ann.get(f, [])):
            if a["mask"] is not None:
                by_cls[a["class_id"]][a["unit"]].append((f, k))
    out = {}
    for c in sorted(by_cls):
        units = sorted(by_cls[c])
        rng.shuffle(units)
        pools = {u: sorted(by_cls[c][u]) for u in units}
        for u in units:
            rng.shuffle(pools[u])
        pick = []
        while len(pick) < cap and any(pools.values()):
            for u in units:
                if pools[u] and len(pick) < cap:
                    pick.append(pools[u].pop())
        out[c] = sorted(pick)
    return out


def tier_a(ctx, fake=False):
    sel = select_reference(ctx, ctx.c["tier_a"]["cap_per_class"], ctx.c["seed"])
    seg_cfg = ctx.seg_cfg()
    paths = {}
    for c, picks in sel.items():
        for ptype in ctx.c["tier_a"]["prompts"]:
            by_f = defaultdict(list)
            for f, k in picks:
                a = ctx.ann[f][k]
                box = a["bbox"] if ptype == "box" else geometry.reference_point(masks.decode(a["mask"], *a["mask"]["size"])) + [0, 0]
                by_f[f].append({"prediction_id": f"{f}#{k}", "box": box})
            items = [{"image_id": f, "path": ctx.path(f), "predictions": p} for f, p in sorted(by_f.items())]
            rid = f"exp003_a_{ptype}"
            p = ctx.out.path("preds", f"{c}/{_seg(ctx, fake).file_prefix}_{rid}.jsonl")
            if not p.exists():
                print(f"tang a {c} {ptype}: {len(picks)} prompt / {len(items)} anh", flush=True)
                sam3_run.run(ctx.out, ctx.raw, seg_cfg, class_id=c, definition_version=1, prompt_source="reference",
                             items=items, run_id=rid, segmenter=_seg(ctx, fake))
            paths[(c, ptype)] = p
    res = {"selection": {c: {"n_masks": len(v), "n_units": len({ctx.ann[f][k]["unit"] for f, k in v}),
                             "n_frames": len({f for f, _ in v})} for c, v in sel.items()},
           "box_source": "box chuyen gia doc lap (box xoay -> khung thang M2), KHONG suy tu mask",
           "per_class": {}}
    n_boot, seed = ctx.c["scoring"]["bootstrap"]["n"], ctx.c["scoring"]["bootstrap"]["seed"]
    for c in sorted(sel):
        res["per_class"][c] = {}
        per_unit_diff = defaultdict(list)
        vals = {}
        for ptype in ctx.c["tier_a"]["prompts"]:
            rows = [json.loads(x) for x in paths[(c, ptype)].read_text(encoding="utf-8").splitlines()][1:-1]
            ious, obbs, boxes, units, fills, outs, base = [], [], [], [], [], [], []
            for r in rows:
                f, k = r["source_prediction_id"].split("#")
                a = ctx.ann[f][int(k)]
                g = masks.decode(a["mask"], *a["mask"]["size"])
                if ptype == "box":                                   # moc so sanh: mask = lap day box chuyen gia (khong SAM)
                    x, y, w, h = (int(round(v)) for v in a["bbox"])
                    rect = np.zeros_like(g)
                    rect[y:y + h, x:x + w] = 1
                    base.append(masks.mask_iou(rect, g))
                if r["mask_status"] == "valid":
                    m = geometry.decode_rle(r["mask_rle"])
                    ious.append(masks.mask_iou(m, g))
                    go = geometry.mask_obb(g)
                    obbs.append(masks.obb_iou(r["mask_obb"]["points"], go["points"]))
                    boxes.append(box_iou(tuple(r["mask_aabb"]), tuple(a["bbox"])))
                    if r.get("fill_ratio") is not None:
                        fills.append(r["fill_ratio"])
                        outs.append(r["outside_ratio"])
                else:
                    ious.append(0.0); obbs.append(0.0); boxes.append(0.0)         # invalid tinh 0, dem rieng
                units.append(a["unit"])
                vals.setdefault(ptype, {})[r["source_prediction_id"]] = ious[-1]
            res["per_class"][c][ptype] = {**_dist(ious, units, n_boot, seed, "mask_iou"),
                                          "obb_iou_median": _med(obbs), "box_from_mask_iou_median": _med(boxes),
                                          "invalid": sum(r["mask_status"] != "valid" for r in rows),
                                          "fill_ratio_median": _med(fills), "outside_ratio_median": _med(outs)}
            if base:
                res["per_class"][c][ptype]["baseline_box_fill"] = _dist(base, units, n_boot, seed, "mask_iou")
                d = defaultdict(list)
                for v, b0, u in zip(ious, base, units):
                    d[u].append(v - b0)
                res["per_class"][c][ptype]["sam_minus_box_fill"] = _unit_mean_ci(d, n_boot, seed)
        if {"box", "point"} <= set(vals):
            for pid, v in vals["box"].items():
                if pid in vals["point"]:
                    f, k = pid.split("#")
                    per_unit_diff[ctx.ann[f][int(k)]["unit"]].append(vals["point"][pid] - v)
            res["per_class"][c]["point_minus_box"] = _unit_mean_ci(per_unit_diff, n_boot, seed)
    _write("tier_a.json", res)
    return res


def _med(v):
    return float(statistics.median(v)) if v else None


def _unit_mean_ci(per_unit, n, seed):
    keys = sorted(per_unit)
    if not keys:
        return None
    sums = np.array([[sum(per_unit[k]), len(per_unit[k])] for k in keys], float)
    rng = np.random.default_rng(seed)
    bs = [(lambda s: s[0] / s[1])(sums[rng.integers(0, len(sums), len(sums))].sum(0)) for _ in range(n)]
    tot = sums.sum(0)
    return {"mean": float(tot[0] / tot[1]), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "n_units": len(keys), "n": int(tot[1])}


def _dist(vals, units, n, seed, name):
    pu = defaultdict(list)
    for v, u in zip(vals, units):
        pu[u].append(v)
    ci = _unit_mean_ci(pu, n, seed)
    return {f"{name}_median": _med(vals), f"{name}_mean": ci and ci["mean"], f"{name}_mean_ci95": ci and ci["ci95"],
            f"{name}_ge_0.5": (sum(v >= 0.5 for v in vals) / len(vals)) if vals else None, "n": len(vals),
            "n_units": len(pu)}


# ----------------------------------------------------------------------------- tang (b): box VLM tren gold, cham FID-005
def tier_b(ctx, fake=False):
    tb = ctx.c["tier_b"]
    e2 = ROOT / tb["exp002_dir"]
    frames = read_ids(e2 / tb["gold_frames"])
    seg_cfg = ctx.seg_cfg()
    name_to_id = {n: cid for n, cid in ctx.class_map.items()}
    out = {}
    for key in tb["models"]:
        cc = e2 / "results" / f"coord_check_{key}.json"
        pred = ROOT / tb["runs"] / f"pred_{key}.jsonl"
        if not cc.exists() or not pred.exists():
            out[key] = {"skipped": f"chua co {cc.name if not cc.exists() else pred.name} cua EXP-002"}
            continue
        sc = json.loads(cc.read_text(encoding="utf-8"))["chosen"]
        recs = vlm_run._jsonl(pred)
        res = {"coord_scale": sc, "per_class": {}}
        for name, cid in sorted(name_to_id.items()):
            items, unparsed = [], 0
            for f in frames:
                r = recs.get((f, name))
                b = vlm_run.parse(r, sc) if r else []
                if b is None:
                    unparsed += 1
                    continue
                if b:
                    items.append({"image_id": f, "path": ctx.path(f),
                                  "predictions": [{"prediction_id": f"{f}#{i}", "box": list(x)} for i, x in enumerate(b)]})
            rid = f"exp003_b_{key}"
            p = ctx.out.path("preds", f"{cid}/{_seg(ctx, fake).file_prefix}_{rid}.jsonl")
            if not p.exists() and items:
                print(f"tang b {key} {cid}: {sum(len(i['predictions']) for i in items)} box / {len(items)} anh", flush=True)
                sam3_run.run(ctx.out, ctx.raw, seg_cfg, class_id=cid, definition_version=1, prompt_source="vlm",
                             items=items, run_id=rid, segmenter=_seg(ctx, fake))
            res["per_class"][cid] = score_tier_b(ctx, cid, tb["gold_versions"][cid], p if p.exists() else None, key)
            res["per_class"][cid]["vlm_unparsed"] = unparsed
        out[key] = res
    _write("tier_b.json", out)
    return out


def score_tier_b(ctx, cid, version, pred_path, key):
    """Gold qua score_mask.load_gold (read_for_scoring). Mask / OBB: chi khung ma MOI gold cua lop co mask (Q1, cho Andy);
    box-tu-mask vs box VLM ('SAM 3 giup hay hai'): moi khung gold. Vat VLM bo sot tinh FN (FID-005 §3.2)."""
    sc = ctx.c["scoring"]
    golds, meta = score_mask.load_gold(ctx.store, cid, version, f"LVL-EXP-003 tang b {key}" + (" — KIEM DUONG ONG (--fake), khong phai ket qua" if ctx.fake else ""), "exp003")
    frames_all = {f: meta["frame_units"].get(f, f"frame:{f}") for f in meta["images"]}
    box_only = {g.frame_id for g in golds if g.mask is None}
    frames_mask = {f: u for f, u in frames_all.items() if f not in box_only}
    preds = []
    if pred_path:
        for r in [json.loads(x) for x in pred_path.read_text(encoding="utf-8").splitlines()][1:-1]:
            m = geometry.decode_rle(r["mask_rle"]) if r["mask_status"] == "valid" else None
            preds.append(score_mask.MaskPred(r["image_id"], cid, m, tuple(r["prompt_box_original"] or ()) or None))
    g_mask = [g for g in golds if g.frame_id in frames_mask]
    out = {"gold_meta": {k: meta[k] for k in ("annotation_hash", "dataset_manifest_hash", "gold_version", "manifest_sha256")},
           "frames_all": len(frames_all), "frames_mask_subset": len(frames_mask), "gold_boxes": len(golds),
           "gold_masks_scored": len(g_mask),
           "mask_rule": ctx.c["tier_b"]["mask_frames_rule"]}
    if g_mask:
        out["mask_obb"] = score_mask.score_masks(frames_mask, preds, g_mask, thr=sc["iou_main"], extra=tuple(sc["iou_extra"]),
                                                 n_boot=sc["bootstrap"]["n"], seed=sc["bootstrap"]["seed"])
    else:
        out["mask_obb"] = "khong co khung gold co mask cho lop nay"
    out["sam_helps"] = score_mask.sam_helps(frames_all, preds, [(g.frame_id, g.box) for g in golds], thr=sc["iou_main"],
                                            n_boot=sc["bootstrap"]["n"], seed=sc["bootstrap"]["seed"])
    return out


STEPS = {"s0": s0, "t4": t4, "t5": t5, "a": tier_a, "b": tier_b}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=[*STEPS, "all"])
    ap.add_argument("--fake", action="store_true", help="segmenter gia lap — chi kiem duong ong, khong phai ket qua")
    a = ap.parse_args()
    if a.fake:
        RES = ROOT / "runs" / "LVL-EXP-003" / "fake" / "results"
    ctx = Ctx(cfg_load(), a.fake)
    for name in (STEPS if a.step == "all" else [a.step]):
        print(f"=== {name} ===", flush=True)
        STEPS[name](ctx, a.fake)
