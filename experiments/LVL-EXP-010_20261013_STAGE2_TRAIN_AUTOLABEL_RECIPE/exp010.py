"""LVL-EXP-010 v1.1 — FID-007 §3.7 buoc 2: train lai theo cong thuc Auto_Label tren TRAIN v3 hydro_sim (box RF-DETR Small 7 lop ·
mask Mask2Former 1 lop · co RF-DETR-Seg) tu trong so COCO cong khai -> nhap T6 v1.2 (box + point + mask G1 + OBB + co) tren gold v1
289 khung -> cham box F1 CO XET LOP (cong o 16) + point + mask + OBB, so moc Stage 1 (box Qwen EXP-002, dong bang) bang Delta ghep cap.
Chay tu goc repo:
  python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/exp010.py --dry     # GPU nho: 1 epoch, vai chuc khung
  python scripts/run_exp.py LVL-EXP-010 -- python experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE/exp010.py
  (--stage data|box|m2f|rfseg|eval de chay lai tung phan; ket qua tung phan ghi results/, chay lai bo qua phan da xong)
@req SRS-ST2-001 SRS-ST2-002 SRS-ST2-005"""
import argparse
import json
import os
import random
import shutil
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import geometry, hydro_gold, masks, score, score_mask, stage2, vlm_run  # noqa: E402
from lvl import stage2_models as sm  # noqa: E402
from lvl.data import Gt  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES = HERE / "results"


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def _read(name):
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


class Ctx:
    def __init__(self, dry):
        self.dry = dry
        self.raw, self.pc, _, self.store, sp = hydro_gold._load(ROOT / C["project"]["config"], ROOT / C["project"]["root"])
        self.classes = sorted(x["class_id"] for x in self.pc["classes"])
        self.ann, self.meta = hydro_gold._labels(ROOT / C["data"]["root"], {x["name"]: x["class_id"] for x in self.pc["classes"]})
        s = sp.s
        self.split = {i: spl for i, spl in s.image_split.items() if i not in s.excluded}
        self.train = sorted(i for i, spl in self.split.items() if spl == "train")
        self.tag = "dry" if dry else "full"
        self.run = ROOT / "runs" / C["exp"] / self.tag
        self.cache = self.store.root / "cache" / C["exp"] / self.tag


# ----------------------------------------------------------------------------- 1. du lieu + kiem ro
def _vid(f):
    v, _, i = f.rpartition("_frame_")
    return v, int(i)


def stage_data(ctx):
    tv = C["trainval"]
    rng = random.Random(tv["seed"])
    ann = ctx.ann
    # nhom don vi lien thong (khung chung don vi -> cung nhom)
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for f in ctx.train:
        us = [a["unit"] for a in ann.get(f, [])]
        for u in us[1:]:
            parent[find(us[0])] = find(u)
    groups = defaultdict(list)
    clean = []
    for f in ctx.train:
        us = [a["unit"] for a in ann.get(f, [])]
        (groups[find(us[0])].append(f) if us else clean.append(f))
    gkeys = sorted(groups)
    rng.shuffle(gkeys)
    # chon nhom cho train-val: uu tien phu moi lop >= 1 nhom, roi toi ~frac so nhom
    cls_of = {g: {a["class_id"] for f in groups[g] for a in ann[f]} for g in gkeys}
    tv_groups, covered = [], set()
    for g in gkeys:
        if cls_of[g] - covered:
            tv_groups.append(g)
            covered |= cls_of[g]
        if covered >= set(ctx.classes):
            break
    for g in gkeys:
        if len(tv_groups) >= round(tv["frac"] * len(gkeys)):
            break
        if g not in tv_groups:
            tv_groups.append(g)
    tv_frames = {f for g in tv_groups for f in groups[g]} | set(rng.sample(sorted(clean), round(tv["frac"] * len(clean))))
    by_v = defaultdict(list)
    for f in tv_frames:
        v, i = _vid(f)
        by_v[v].append(i)
    near = lambda f: any(abs(_vid(f)[1] - j) <= tv["buffer_frames"] for j in by_v.get(_vid(f)[0], []))   # noqa: E731
    train = [f for f in ctx.train if f not in tv_frames and not near(f)]
    dropped = [f for f in ctx.train if f not in tv_frames and near(f)]
    trainval = sorted(tv_frames)
    gold = (HERE / C["gold_frames"]).resolve().read_text(encoding="utf-8").split()
    tu = {a["unit"] for f in train for a in ann.get(f, [])}
    vu = {a["unit"] for f in trainval for a in ann.get(f, [])}
    other_u = {a["unit"] for f, s in ctx.split.items() if s != "train" for a in ann.get(f, [])}
    leak = {"train_in_TRAINv3": all(ctx.split.get(f) == "train" for f in train + trainval),
            "gold_frames_in_train": len(set(gold) & set(train + trainval)),
            "units_train_x_trainval": len(tu & vu), "units_x_val_test": len((tu | vu) & other_u)}
    if not leak["train_in_TRAINv3"] or leak["gold_frames_in_train"] or leak["units_train_x_trainval"] or leak["units_x_val_test"]:
        raise SystemExit(f"KIEM RO HONG: {leak}")
    if ctx.dry:
        n = C["dry"]["frames"]
        train = sorted([f for f in train if ann.get(f)][:n // 2] + [f for f in train if not ann.get(f)][:n // 4])
        trainval = sorted([f for f in trainval if ann.get(f)][:n // 4] + [f for f in trainval if not ann.get(f)][:2])
    full = lambda fs: [f for f in fs if ann.get(f) and all(a["mask"] is not None for a in ann[f])]   # noqa: E731
    d = {"train": train, "trainval": trainval, "dropped_buffer": len(dropped), "leak": leak,
         "train_full_mask": full(train), "trainval_full_mask": full(trainval),
         "counts": {"train": len(train), "trainval": len(trainval), "train_full_mask": len(full(train)),
                    "trainval_full_mask": len(full(trainval)), "train_groups": len(gkeys) - len(tv_groups), "trainval_groups": len(tv_groups),
                    "train_boxes_per_class": dict(Counter(a["class_id"] for f in train for a in ann.get(f, []))),
                    "trainval_boxes_per_class": dict(Counter(a["class_id"] for f in trainval for a in ann.get(f, [])))}}
    # COCO kieu Roboflow: box 7 lop (moi khung) · rfseg 1 lop (khung du mask)
    cats7 = [{"id": i + 1, "name": c, "supercategory": "defect"} for i, c in enumerate(ctx.classes)]
    cid = {c: i + 1 for i, c in enumerate(ctx.classes)}
    for kind, sets in (("box", {"train": train, "valid": trainval}), ("rfseg", {"train": d["train_full_mask"], "valid": d["trainval_full_mask"]})):
        for split, fs in sets.items():
            out = ctx.cache / kind / split
            out.mkdir(parents=True, exist_ok=True)
            imgs, anns = [], []
            for k, f in enumerate(sorted(fs), 1):
                w, h, p = ctx.meta[f]
                name = f + Path(p).suffix
                if not (out / name).exists():
                    try:
                        os.link(p, out / name)
                    except OSError:
                        shutil.copyfile(p, out / name)
                imgs.append({"id": k, "file_name": name, "width": w, "height": h})
                for a in ann.get(f, []):
                    x, y, bw, bh = a["bbox"]
                    e = {"id": len(anns) + 1, "image_id": k, "category_id": cid[a["class_id"]] if kind == "box" else 1,
                         "bbox": [x, y, bw, bh], "area": bw * bh, "iscrowd": 0}
                    if kind == "rfseg":
                        e["segmentation"] = a["mask"]
                    anns.append(e)
            (out / "_annotations.coco.json").write_text(json.dumps({"images": imgs, "annotations": anns,
                "categories": cats7 if kind == "box" else [{"id": 1, "name": "defect", "supercategory": "defect"}]}), encoding="utf-8")
    _write(f"data_{ctx.tag}.json", d)
    return d


# ----------------------------------------------------------------------------- 2. train
def _pretrain(key):
    rec = json.loads((ROOT / C["pretrain"]["dir"] / C["pretrain"]["record"]).read_text(encoding="utf-8"))
    f, P = rec["files"][key], C["pretrain"]
    return {"weights": f"{P['dir']}/{f['filename']}", "source_url": f["url"], "version": f"rfdetr {rec['rfdetr_version']}",
            "sha256": f["sha256"], "license_file": rec["license_file"], "license_file_sha256": rec["license_file_sha256"],
            "license_code": P["license_code"], "license_weights": P["license_weights"], "allowed_for_client": P["allowed_for_client"],
            "accepted_by": P["accepted_by"], "date": str(P["date"])}


def _train_rfdetr(ctx, kind, cfg, seed):
    import rfdetr
    import torch
    out = ctx.run / f"{kind}_s{seed}"
    if (out / "checkpoint_best_total.pth").exists():
        return {"skipped": "da co", "output_dir": str(out)}
    blk = _pretrain(cfg["weights_key"])
    stage2.check_pretrain(ctx.store, blk, client_project=False)                   # cong T4
    out.mkdir(parents=True, exist_ok=True)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    m = getattr(rfdetr, cfg["cls"])(pretrain_weights=str(ROOT / blk["weights"]))
    m.train(dataset_dir=str(ctx.cache / kind), output_dir=str(out), epochs=C["dry"]["epochs"] if ctx.dry else cfg["epochs"],
            batch_size=cfg["batch_size"], grad_accum_steps=cfg["grad_accum_steps"], lr=cfg["lr"], num_workers=0,
            tensorboard=False, seed=seed)
    return {"output_dir": str(out.relative_to(ROOT)), "seconds": round(time.time() - t0, 1), "pretrain_sha256": blk["sha256"],
            "vram_reserved_mb": round(torch.cuda.max_memory_reserved() / 2**20)}


def _m2f_sample(ctx, f, size, flip):
    import cv2
    import torch
    img = sm.load_rgb(ctx.meta[f][2])
    x = cv2.resize(img, tuple(size), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    x = torch.from_numpy(((x - sm._MEAN) / sm._STD).transpose(2, 0, 1)).unsqueeze(0)
    ms = [cv2.resize(geometry.decode_rle(a["mask"]).astype(np.uint8), tuple(size), interpolation=cv2.INTER_NEAREST) for a in ctx.ann[f]]
    m = torch.from_numpy(np.stack(ms)).float()
    if flip:
        x, m = x.flip(-1), m.flip(-1)
    keep = m.flatten(1).sum(1) > 0
    return x, m[keep], torch.zeros(int(keep.sum()), dtype=torch.long)


def _m2f_eval(ctx, model, frames):
    """Chon epoch tren TRAIN-VAL: IoU mask TB khop theo mask, sot = 0 (khung du mask)."""
    import torch
    mk = sm.Mask2FormerMasks.__new__(sm.Mask2FormerMasks)
    mk.torch, mk.model, mk.device = torch, model, "cuda"
    mk.input_size = tuple(C["m2f"]["size"])
    mk.min_score, mk.mask_thr, mk.nms_iou = (C["m2f"]["infer"][k] for k in ("min_score", "mask_thr", "nms_iou"))
    model.eval()
    pred = {f: [m for _, m in mk(sm.load_rgb(ctx.meta[f][2]))] for f in frames}
    gt = {f: [geometry.decode_rle(a["mask"]).astype(bool) for a in ctx.ann[f]] for f in frames}
    return sm.e2e_mask_iou(pred, gt)


def _train_m2f(ctx, data, seed):
    import torch
    from transformers import Mask2FormerForUniversalSegmentation
    M = C["m2f"]
    out = ctx.run / f"m2f_s{seed}"
    if (out / "best" / "model.safetensors").exists():
        return {"skipped": "da co", "output_dir": str(out)}
    random.seed(seed)
    torch.manual_seed(seed)
    model = Mask2FormerForUniversalSegmentation.from_pretrained(M["hf_id"], revision=M["revision"], num_labels=1,
                                                                id2label={0: "defect"}, label2id={"defect": 0},
                                                                ignore_mismatched_sizes=True).to("cuda")
    bb = [p for n, p in model.named_parameters() if "encoder" in n and "pixel_level_module" in n]
    ids = {id(p) for p in bb}
    opt = torch.optim.AdamW([{"params": bb, "lr": M["lr_backbone"]}, {"params": [p for p in model.parameters() if id(p) not in ids],
                                                                      "lr": M["lr"]}], weight_decay=M["weight_decay"])
    items = list(data["train_full_mask"])
    val = data["trainval_full_mask"]
    if ctx.dry:
        items, val = items[:C["dry"]["m2f_frames"]], val[:4]
    epochs = C["dry"]["epochs"] if ctx.dry else M["epochs"]
    torch.cuda.reset_peak_memory_stats()
    t0, hist, best = time.time(), [], (-1.0, None)
    out.mkdir(parents=True, exist_ok=True)
    for ep in range(1, epochs + 1):
        model.train()
        random.shuffle(items)
        tot = n = 0
        opt.zero_grad()
        for i, f in enumerate(items, 1):
            x, mk, cl = _m2f_sample(ctx, f, M["size"], random.random() < 0.5)
            if len(cl):
                o = model(pixel_values=x.to("cuda"), mask_labels=[mk.to("cuda")], class_labels=[cl.to("cuda")])
                (o.loss / M["accum"]).backward()
                tot, n = tot + o.loss.item(), n + 1
            if i % M["accum"] == 0 or i == len(items):
                torch.nn.utils.clip_grad_norm_(model.parameters(), M["clip"])
                opt.step()
                opt.zero_grad()
        rec = {"epoch": ep, "train_loss": tot / max(n, 1), "elapsed_s": round(time.time() - t0, 1)}
        if ep % M["eval_every"] == 0 or ep == epochs:
            r = _m2f_eval(ctx, model, val)
            rec["trainval"] = r
            if r["e2e_iou"] is not None and r["e2e_iou"] > best[0]:
                best = (r["e2e_iou"], ep)
                model.save_pretrained(out / "best")
        hist.append(rec)
        print("m2f", seed, json.dumps(rec), flush=True)
    return {"output_dir": str(out.relative_to(ROOT)), "best_epoch": best[1], "best_trainval_e2e": best[0], "history": hist,
            "seconds": round(time.time() - t0, 1), "vram_reserved_mb": round(torch.cuda.max_memory_reserved() / 2**20)}


# ----------------------------------------------------------------------------- 3. nhap + cham
def _class_aware_counts(frames, preds, gts, classes, thr):
    tot = {}
    for f in frames:
        tp = fp = fn = 0
        for c in classes:
            r = score.match([p for p in preds if p.frame_id == f and p.label == c], [g for g in gts if g.frame_id == f and g.label == c], thr)
            tp, fp, fn = tp + r[0], fp + r[1], fn + r[2]
        tot[f] = (tp, fp, fn)
    return tot


def _f1_of(counts):
    return score.prf(*map(int, np.sum(list(counts.values()), 0))) if counts else score.prf(0, 0, 0)


def _box_preds(ctx, ckpt, frames, thr, names):
    det = sm.RFDetrBox(ckpt, threshold=thr)
    out = []
    for f in frames:
        dets = det(sm.load_rgb(ctx.meta[f][2]))
        for c in set(d[2] for d in dets):
            for b, s, k in sm.nms_boxes([d for d in dets if d[2] == c], C["box"]["nms_iou"]):
                out.append({"frame_id": f, "class_id": names[k], "box": list(b), "score": s})
    return out


def _names(ckpt):
    import rfdetr
    m = rfdetr.RFDETR.from_checkpoint(str(ckpt))
    cn = list(m.class_names)
    del m
    return cn


def choose_threshold(ctx, data, ckpt, names):
    """Nguong box chon tren TRAIN-VAL (FID-007 §3.4), box F1 co xet lop, khong tren gold."""
    fr = {f: f for f in data["trainval"]}
    gts = [Gt(f, tuple(a["bbox"]), a["class_id"], a["unit"]) for f in fr for a in ctx.ann.get(f, [])]
    raw = _box_preds(ctx, ckpt, list(fr), min(C["box"]["threshold_sweep"]), names)
    rows = []
    for t in C["box"]["threshold_sweep"]:
        P = [score.Pred(d["frame_id"], tuple(d["box"]), d["class_id"], d["score"]) for d in raw if d["score"] >= t]
        rows.append({"t": t, **_f1_of(_class_aware_counts(fr, P, gts, ctx.classes, C["score"]["iou"]))})
    best = max(rows, key=lambda r: (r["f1"] or 0, -r["t"]))
    return best["t"], rows


def make_drafts(ctx, frames, box_ckpt, thr, m2f_dir, rfseg_ckpt, names):
    import gc
    import torch
    boxes = _box_preds(ctx, box_ckpt, frames, thr, names)
    gc.collect(); torch.cuda.empty_cache()                                       # noqa: E702
    I = C["m2f"]["infer"]
    mk = sm.Mask2FormerMasks(m2f_dir, input_size=tuple(C["m2f"]["size"]), **I)
    need = sorted({b["frame_id"] for b in boxes})
    mp = [{"frame_id": f, "class_id": None, "mask_rle": masks.canonical_rle(m), "score": s} for f in need for s, m in mk(sm.load_rgb(ctx.meta[f][2]))]
    del mk
    gc.collect(); torch.cuda.empty_cache()                                       # noqa: E702
    second = None
    if rfseg_ckpt:
        rs = sm.RFDetrSegMasks(rfseg_ckpt, C["rfseg"]["threshold"])
        second = [{"frame_id": f, "class_id": None, "mask_rle": masks.canonical_rle(m), "score": s} for f in need for s, m in rs(sm.load_rgb(ctx.meta[f][2]))]
        del rs
        gc.collect(); torch.cuda.empty_cache()                                   # noqa: E702
    return stage2.combine_drafts(boxes, mp, box_model_id=str(box_ckpt), mask_model_id=str(m2f_dir), min_px=C["pipeline"]["min_px"],
                                 second_masks=second, disagree_thr=C["pipeline"]["disagree_thr"])["drafts"]


def load_golds(ctx):
    golds, units = [], {}
    for cid, ver in sorted(C["gold_versions"].items()):
        g, meta = score_mask.load_gold(ctx.store, cid, ver, "LVL-EXP-010 cham ung vien cuoi (Stage 2 v1, mo phong o 16)" + (
            " — THU KHO (--dry), khong phai ket qua" if ctx.dry else ""), "exp010")
        golds += g
        units.update({f: meta["frame_units"].get(f, f"frame:{f}") for f in meta["images"]})
    return golds, units


def score_drafts(ctx, drafts, golds, units, frames):
    S = C["score"]
    fr = {f: units.get(f, f"frame:{f}") for f in frames}
    G = [g for g in golds if g.frame_id in fr]
    D = [d for d in drafts if d["frame_id"] in fr]
    gts = [Gt(g.frame_id, tuple(g.box), g.label, g.unit) for g in G]
    U = score.units_of(fr, gts)
    bp = [score.Pred(d["frame_id"], tuple(d["box"]), d["class_id"], d["box_score"]) for d in D]
    ca = _class_aware_counts(fr, bp, gts, ctx.classes, S["iou"])
    out = {"n_frames": len(fr), "n_gold": len(gts), "n_drafts": len(D),
           "box_class_aware": {**_f1_of(ca), "f1_ci95": score.bootstrap_f1(ca, U, S["n_boot"], S["seed"])},
           "box_class_agnostic": _f1_of(score.per_frame(fr, [score.Pred(p.frame_id, p.box, "x", p.score) for p in bp],
                                                        [Gt(g.frame_id, g.box, "x", g.unit) for g in gts], S["iou"])),
           "point_class_aware": _f1_of(_class_aware_counts(fr, [score.Pred(d["frame_id"], (*d["point"], 0, 0), d["class_id"]) for d in D],
                                                           gts, ctx.classes, S["iou"])),
           "per_class": {}, "_counts": ca}
    for c in ctx.classes:
        g_c = [g for g in gts if g.label == c]
        pc = _class_aware_counts(fr, [p for p in bp if p.label == c], g_c, [c], S["iou"])
        pt = _class_aware_counts(fr, [score.Pred(d["frame_id"], (*d["point"], 0, 0), c) for d in D if d["class_id"] == c], g_c, [c], S["iou"])
        gm = [g for g in G if g.label == c and g.mask is not None]
        box_only = {g.frame_id for g in G if g.label == c and g.mask is None}
        fm = {f: u for f, u in fr.items() if f not in box_only}
        mp = [score_mask.MaskPred(d["frame_id"], c, geometry.decode_rle(d["mask_rle"]).astype(bool), tuple(d["box"]))
              for d in D if d["class_id"] == c and d["mask_rle"] and d["frame_id"] in fm]
        out["per_class"][c] = {"n_gold": len(g_c), "box": _f1_of(pc), "point": _f1_of(pt), "_counts": pc,
                               "mask_obb": score_mask.score_masks(fm, mp, [g for g in gm if g.frame_id in fm], thr=S["iou"],
                                                                  n_boot=S["n_boot"], seed=S["seed"]) if gm else None}
    out["flags"] = {"MASK_DISAGREE": sum("MASK_DISAGREE" in d["flags"] for d in D), "MASK_SHARED": sum("MASK_SHARED" in d["flags"] for d in D)}
    out["contract"] = {"point_source": dict(Counter(d["point_source"] for d in D)), "obb": sum(d["obb"] is not None for d in D)}
    return out


def stage1_counts(ctx, frames, units, golds):
    """Moc o 16: box Qwen EXP-002 da luu (dong bang), cham CUNG ham, co xet lop -> dem theo khung."""
    B = C["stage1_baseline"]
    e2 = (HERE / B["exp002_dir"]).resolve()
    name_of = {x["class_id"]: x["name"] for x in ctx.pc["classes"]}
    fr = {f: units.get(f, f"frame:{f}") for f in frames}
    gts = [Gt(g.frame_id, tuple(g.box), g.label, g.unit) for g in golds if g.frame_id in fr]
    out = {}
    for key in B["models"]:
        sc = json.loads((e2 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
        recs = vlm_run._jsonl(ROOT / B["runs"] / f"pred_{key}.jsonl")
        P = []
        for f in fr:
            for c in ctx.classes:
                r = recs.get((f, name_of[c]))
                b = vlm_run.parse(r, sc) if r else []
                P += [score.Pred(f, tuple(x), c) for x in (b or [])]
        out[key] = _class_aware_counts(fr, P, gts, ctx.classes, C["score"]["iou"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--stage", default="all", choices=["all", "data", "box", "m2f", "rfseg", "eval"])
    a = ap.parse_args()
    ctx = Ctx(a.dry)
    seeds = [0] if a.dry else C["seeds"]
    data = _read(f"data_{ctx.tag}.json")
    if a.stage in ("all", "data") or data is None:
        data = stage_data(ctx)
    tr = _read(f"train_{ctx.tag}.json") or {}
    if a.stage in ("all", "box"):
        for s in seeds:
            tr[f"box_s{s}"] = _train_rfdetr(ctx, "box", C["box"], s)
            _write(f"train_{ctx.tag}.json", tr)
    if a.stage in ("all", "m2f"):
        for s in seeds:
            tr[f"m2f_s{s}"] = _train_m2f(ctx, data, s)
            _write(f"train_{ctx.tag}.json", tr)
    if a.stage in ("all", "rfseg"):
        tr["rfseg_s0"] = _train_rfdetr(ctx, "rfseg", C["rfseg"], 0)
        _write(f"train_{ctx.tag}.json", tr)
    if a.stage not in ("all", "eval"):
        return
    gold = (HERE / C["gold_frames"]).resolve().read_text(encoding="utf-8").split()
    clean44 = json.loads((HERE / C["clean44"]).resolve().read_text(encoding="utf-8"))["clean"]["strict"]
    frames = gold[:12] if a.dry else gold
    golds, units = load_golds(ctx)
    ev = {"frames": len(frames), "seeds": {}}
    s1 = stage1_counts(ctx, frames, units, golds)
    ev["stage1_baseline_box_class_aware"] = {k: _f1_of(v) for k, v in s1.items()}
    rfseg = ctx.run / "rfseg_s0" / "checkpoint_best_total.pth"
    for s in seeds:
        box = ctx.run / f"box_s{s}" / "checkpoint_best_total.pth"
        names = _names(box)
        if names != ctx.classes:
            raise SystemExit(f"class_names checkpoint {names} khac {ctx.classes}")
        t, sweep = choose_threshold(ctx, data, box, names)
        d = make_drafts(ctx, sorted(set(frames) | set(clean44 if not a.dry else [])), box, t, ctx.run / f"m2f_s{s}" / "best",
                        rfseg if rfseg.exists() else None, names)
        (ctx.run / f"drafts_gold_s{s}.jsonl").write_text("\n".join(json.dumps(x) for x in d) + "\n", encoding="utf-8")
        r = score_drafts(ctx, d, golds, units, frames)
        r44 = score_drafts(ctx, d, golds, units, [f for f in clean44 if f in set(gold)]) if not a.dry else None
        fr = {f: units.get(f, f"frame:{f}") for f in frames}
        r["vs_stage1"] = {k: score_mask.paired_bootstrap(v, r["_counts"], fr, C["score"]["n_boot"], C["score"]["seed"]) for k, v in s1.items()}
        r["vs_stage1_per_class"] = {}
        for k in s1:
            for c in ctx.classes:
                gts_c = [Gt(g.frame_id, tuple(g.box), g.label, g.unit) for g in golds if g.label == c and g.frame_id in fr]
                n_units = len({g.unit for g in gts_c})
                base = {f: v for f, v in stage1_counts_class(s1, k, c, ctx, fr, golds).items()}
                cand = r["per_class"][c]["_counts"]
                r["vs_stage1_per_class"].setdefault(k, {})[c] = {**score_mask.paired_bootstrap(base, cand, fr, C["score"]["n_boot"], C["score"]["seed"]),
                                                                 "n_units": n_units, "status": "INSUFFICIENT_CLASS_EVIDENCE" if n_units < 5 else "ok"}
        for c in r["per_class"]:
            r["per_class"][c].pop("_counts")
        r.pop("_counts")
        if r44:
            r44.pop("_counts")
            for c in r44["per_class"]:
                r44["per_class"][c].pop("_counts")
        ev["seeds"][s] = {"threshold": t, "threshold_sweep_trainval": sweep, "gold289": r, "clean44": r44}
        _write(f"eval_{ctx.tag}.json", ev)


_S1_CACHE = {}


def stage1_counts_class(s1, key, c, ctx, fr, golds):
    """Dem moc Stage 1 rieng mot lop (cung ham _class_aware_counts, chi lop c)."""
    k = (key, c)
    if k not in _S1_CACHE:
        B = C["stage1_baseline"]
        e2 = (HERE / B["exp002_dir"]).resolve()
        name = {x["class_id"]: x["name"] for x in ctx.pc["classes"]}[c]
        sc = json.loads((e2 / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))["chosen"]
        recs = vlm_run._jsonl(ROOT / B["runs"] / f"pred_{key}.jsonl")
        P = []
        for f in fr:
            r = recs.get((f, name))
            b = vlm_run.parse(r, sc) if r else []
            P += [score.Pred(f, tuple(x), c) for x in (b or [])]
        gts = [Gt(g.frame_id, tuple(g.box), g.label, g.unit) for g in golds if g.label == c and g.frame_id in fr]
        _S1_CACHE[k] = _class_aware_counts(fr, P, gts, [c], C["score"]["iou"])
    return _S1_CACHE[k]


if __name__ == "__main__":
    main()
