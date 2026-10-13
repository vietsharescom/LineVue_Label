"""LVL-EXP-009 v1.1 — moc tham khao: checkpoint Auto_Label (box EXP-081 small_s0 nhan M2 · Mask2Former run_B_e20 · co
RF-DETR-Seg) -> nhap theo hop dong FID-007 v1.2 T6 (box + point + mask G1 + OBB + co) tren 44 khung gold v1 SACH (+ 8 co
dieu kien, bao tach). C1: tai lap production Auto_Label tren val 579 (expA + chia diem anh doc quyen) truoc khi cham gold.
Chay tu goc repo:
  python experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/exp009.py --fake   # CPU: model gia, kiem duong ong
  python scripts/run_exp.py LVL-EXP-009 -- python experiments/LVL-EXP-009_20261013_AUTOLABEL_CKPT_BASELINE_CLEAN_GOLD/exp009.py
@req SRS-ST2-002"""
import argparse
import ast
import csv  # noqa: F401
import hashlib
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import geometry, hydro_gold, masks, score, score_mask, stage2  # noqa: E402
from lvl import stage2_models as sm  # noqa: E402
from lvl.data import Gt  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
AL = Path(C["auto_label"])
RES = HERE / "results"
FR = re.compile(r"^(C\d{2}_\w+?)_frame_(\d+)$")


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def _ids(p):
    return (HERE / p).resolve().read_text(encoding="utf-8").split()


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- C0
def c0(raw):
    out = {}
    for k, c in C["checkpoints"].items():
        p = AL / c["path"]
        got = sm.dir_sha256(p) if c.get("dir") else _sha(p)
        out[k] = {"path": str(p), "sha256": got, "ok": got == c["sha256"]}
    out["licence_mask2former"] = bool((raw.get("model_licences") or {}).get("mask2former"))
    if not all(v["ok"] for v in out.values() if isinstance(v, dict)) or not out["licence_mask2former"]:
        raise SystemExit(f"C0 HONG: {out}")
    return out


def _coco_frames(d):
    c = json.loads((AL / d / "_annotations.coco.json").read_text(encoding="utf-8"))
    return {Path(im["file_name"]).stem for im in c["images"]}


def clean_frames(ann, gold):
    """REF-003 §4: loai khung / don vi trong train hoac valid checkpoint, cach <= buffer khung, gan trung DINOv2 >= 0,99."""
    cc = C["clean"]
    train = set().union(*(_coco_frames(d) for d in cc["train_dirs"]))
    valid = set().union(*(_coco_frames(d) for d in cc["valid_dirs"]))
    tu = {a["unit"] for f in train for a in ann.get(f, [])}
    vu = {a["unit"] for f in valid for a in ann.get(f, [])}
    vid = defaultdict(list)
    for f in train | valid:
        m = FR.match(f)
        vid[m.group(1)].append(int(m.group(2)))
    nd = json.loads((AL / cc["near_dup"]).read_text(encoding="utf-8"))
    emb = set()
    nbr = defaultdict(set)
    for p in nd["pairs"]:
        emb |= {p["frame_id_a"], p["frame_id_b"]}
        if p["cosine"] >= cc["near_dup_min"]:
            nbr[p["frame_id_a"]].add(p["frame_id_b"])
            nbr[p["frame_id_b"]].add(p["frame_id_a"])
    rows = []
    for f in gold:
        m = FR.match(f)
        units = {a["unit"] for a in ann.get(f, [])}
        gap = min((abs(int(m.group(2)) - j) for j in vid.get(m.group(1), [])), default=None)
        why = [k for k, v in (("in_train", f in train), ("in_valid", f in valid), ("unit_in_train", units & tu),
                              ("unit_in_valid", units & vu)) if v]
        if gap is not None and gap <= cc["buffer_frames"] and f not in train and f not in valid:
            why.append("gap")
        if nbr[f] & (train | valid):
            why.append("near_dup")
        rows.append({"frame": f, "defect": bool(units), "why": why, "gap": gap})
    ok = [r for r in rows if not r["why"]]
    # co dieu kien = sach theo moi luat nhung khong co loi va lay tu khung dem (excluded) cua Auto_Label -> gan trung khong kiem duoc
    old = {}
    import csv as _csv
    for r in _csv.DictReader(open(ROOT / "data/share/LVL-DS-001_hydro_split_v1/hydro_split_seed0.csv", encoding="utf-8")):
        old[r["frame_id"]] = r["split"]
    cond = sorted(r["frame"] for r in ok if old.get(r["frame"]) == "excluded")
    strict = sorted(r["frame"] for r in ok if r["frame"] not in cond)
    exp = cc["expect"]
    if (len(strict), len(cond)) != (exp["strict"], exp["conditional"]):
        raise SystemExit(f"C0: danh sach sach {len(strict)} + {len(cond)} khac {exp} — dung, bao Andy")
    return strict, cond, {"reasons": dict(Counter(x for r in rows for x in r["why"])), "strict": strict, "conditional": cond}


# ----------------------------------------------------------------------------- suy luan
class _Fake:
    """Model gia cho --fake: box = 1 hop giua anh, mask = hinh chu nhat giua anh."""

    def __init__(self, kind):
        self.kind = kind

    def __call__(self, image):
        H, W = image.shape[:2]
        if self.kind == "box":
            return [((W * 0.4, H * 0.4, W * 0.2, H * 0.2), 0.9, 0)]
        m = np.zeros((H, W), bool)
        m[int(H * 0.45):int(H * 0.55), int(W * 0.3):int(W * 0.7)] = True
        return [(0.8, m)]


def _gpu():
    try:
        import torch
        return {"torch_reserved_mb": round(torch.cuda.max_memory_reserved() / 2**20)} if torch.cuda.is_available() else {}
    except Exception:
        return {}


def _free():
    import gc
    gc.collect()
    try:
        import torch
        torch.cuda.empty_cache()
    except Exception:
        pass


def infer(frames, meta, box_key, fake, exclusive=False):
    """3 pha tuan tu (GPU 6 GB): box -> Mask2Former -> RF-DETR-Seg; roi combine_drafts (G1 + point + OBB + co)."""
    P = C["pipeline"]
    t0, timing = time.time(), {}
    img = (lambda f: np.zeros((meta[f][1], meta[f][0], 3), np.uint8)) if fake else (lambda f: sm.load_rgb(meta[f][2]))
    det = _Fake("box") if fake else sm.RFDetrBox(AL / C["checkpoints"][box_key]["path"], P["box_threshold"])
    boxes = []
    for f in frames:
        for b, s, _ in sm.nms_boxes(det(img(f)), P["nms_iou"]):
            boxes.append({"frame_id": f, "class_id": "defect", "box": list(b), "score": s})
    timing["box_s"] = round(time.time() - t0, 1)
    del det
    _free()
    t1 = time.time()
    m2f = _Fake("mask") if fake else sm.Mask2FormerMasks(AL / C["checkpoints"]["mask2former"]["path"], **{
        k: (tuple(v) if k == "input_size" else v) for k, v in P["m2f"].items()})
    need = sorted({b["frame_id"] for b in boxes})
    mpreds = [{"frame_id": f, "class_id": None, "mask_rle": masks.canonical_rle(m), "score": s} for f in need for s, m in m2f(img(f))]
    timing["m2f_s"] = round(time.time() - t1, 1)
    del m2f
    _free()
    t2 = time.time()
    rs = _Fake("mask") if fake else sm.RFDetrSegMasks(AL / C["checkpoints"]["rfdetr_seg"]["path"], P["rfseg_threshold"])
    second = [{"frame_id": f, "class_id": None, "mask_rle": masks.canonical_rle(m), "score": s} for f in need for s, m in rs(img(f))]
    timing["rfseg_s"] = round(time.time() - t2, 1)
    del rs
    _free()
    r = stage2.combine_drafts(boxes, mpreds, box_model_id=f"auto_label/{box_key}", mask_model_id="auto_label/mask2former",
                              min_px=P["min_px"], second_masks=second, disagree_thr=P["disagree_thr"])
    drafts = r["drafts"]
    if exclusive:                                   # chi de tai lap production (C1); LVL mac dinh khong chia
        byf = defaultdict(list)
        for d in drafts:
            byf[d["frame_id"]].append(d)
        for ds in byf.values():
            ms = [geometry.decode_rle(d["mask_rle"]).astype(bool) if d["mask_rle"] else None for d in ds]
            new = sm.exclusive_pixels([d["box"] for d in ds], [d["box_score"] for d in ds], ms)
            for d, m in zip(ds, new):
                d["mask_rle"] = masks.canonical_rle(m) if m is not None else None
    timing["total_s"] = round(time.time() - t0, 1)
    return drafts, {"timing": timing, "unmatched_masks": r["unmatched_masks"], "n_masks_m2f": len(mpreds),
                    "n_masks_rfseg": len(second), **_gpu()}


def _draft_masks(drafts):
    by = defaultdict(list)
    for d in drafts:
        if d["mask_rle"]:
            by[d["frame_id"]].append(geometry.decode_rle(d["mask_rle"]).astype(bool))
    return by


# ----------------------------------------------------------------------------- C1
def _rle(r):
    if isinstance(r, str):
        r = ast.literal_eval(r)
    if isinstance(r.get("counts"), list):
        from pycocotools import mask as mu
        r = mu.frPyObjects(r, *r["size"])
        return mu.decode(r).astype(bool)
    return geometry.decode_rle(r).astype(bool)


def c1(meta, fake):
    """GT = mask chuyen gia val cua CHINH Auto_Label (`data/processed/manifest/mask_annotations.jsonl`, box = box bao mask) —
    chi de tai lap so production; thuoc chinh 0,4962 = khop theo BOX (mask_metrics CAL-EXP-037); bao kem khop theo mask."""
    val = set(_ids(C["val579_frames"]))
    gt = defaultdict(list)
    for ln in (AL / "data/processed/manifest/mask_annotations.jsonl").read_text(encoding="utf-8").splitlines():
        a = json.loads(ln)
        if a["frame_id"] in val:
            gt[a["frame_id"]].append((tuple(a["box_xywh"]), _rle(a["rle"])))
    n_gt = sum(map(len, gt.values()))
    ref = json.loads((AL / C["c1"]["reference_run"]).read_text(encoding="utf-8"))
    img = {i["id"]: i["frame_id"] for i in ref["images"]}
    rp = defaultdict(list)
    for a in ref["annotations"]:
        if (a.get("attributes") or {}).get("tier") == "MAIN":
            rp[img[a["image_id"]]].append((tuple(a["bbox"]), float(a["score"]), _rle(a["segmentation"]) if a.get("segmentation") else None))
    E, T = C["c1"]["expected"], C["c1"]["tol"]
    ref_box = sm.e2e_box_matched(rp, gt)
    ref_mask = sm.e2e_mask_iou({f: [m for _, _, m in v if m is not None] for f, v in rp.items()}, {f: [m for _, m in v] for f, v in gt.items()})
    out = {"n_gt_masks": n_gt, "reference": {"box_matched": ref_box, "mask_matched": ref_mask, "n_main": sum(map(len, rp.values()))},
           "evaluator_ok": n_gt == E["n_gt_masks"] and abs(ref_box["e2e_iou"] - E["e2e_iou"]) <= T["evaluator"]}
    frames = sorted(val)[:6] if fake else sorted(val)
    drafts, info = infer(frames, meta, "box_expA", fake, exclusive=True)
    mp = defaultdict(list)
    for d in drafts:
        mp[d["frame_id"]].append((tuple(d["box"]), d["box_score"], geometry.decode_rle(d["mask_rle"]).astype(bool) if d["mask_rle"] else None))
    sub = {f: gt[f] for f in frames if f in gt}
    mine = {"box_matched": sm.e2e_box_matched(mp, sub),
            "mask_matched": sm.e2e_mask_iou({f: [m for _, _, m in v if m is not None] for f, v in mp.items()}, {f: [m for _, m in v] for f, v in sub.items()}),
            "n_main": len(drafts), "n_main_no_mask": sum(d["mask_rle"] is None for d in drafts), "info": info}
    out["lvl"] = mine
    out["note"] = ("LVL khong co SAM 2 du phong (FID-007 v1.2 'khong ap dung') -> box thieu mask Mask2Former = 0; production: "
                   "SAM 2 du phong 12 box, 1 mask gold tim duoc (production_lock expected_val src SAM2 = 1)")
    out["ok"] = bool(out["evaluator_ok"] and abs(mine["box_matched"]["e2e_iou"] - E["e2e_iou"]) <= T["e2e_iou"]
                     and abs(len(drafts) - E["n_main"]) <= T["n_main"]) if not fake else None
    return out


# ----------------------------------------------------------------------------- cham gold
def load_golds(store, fake):
    golds, units = [], {}
    for cid, ver in sorted(C["gold_versions"].items()):
        g, meta = score_mask.load_gold(store, cid, ver, "LVL-EXP-009 moc checkpoint Auto_Label" + (
            " — KIEM DUONG ONG (--fake), khong phai ket qua" if fake else ""), "exp009")
        golds += g
        units.update(meta["frame_units"])
    return golds, units


def score_set(frames, drafts, golds, units):
    S = C["score"]
    fr = {f: units.get(f, f"frame:{f}") for f in frames}
    G = [g for g in golds if g.frame_id in fr]
    D = [d for d in drafts if d["frame_id"] in fr]
    gts = [Gt(g.frame_id, tuple(g.box), "defect", g.unit) for g in G]
    U = score.units_of(fr, gts)
    out = {"n_frames": len(fr), "n_gold": len(gts), "n_gold_with_mask": sum(g.mask is not None for g in G), "n_drafts": len(D),
           "gold_per_class": dict(Counter(g.label for g in G))}
    bp = [score.Pred(d["frame_id"], tuple(d["box"]), "defect", d["box_score"]) for d in D]
    c = score.per_frame(fr, bp, gts, S["iou"])
    out["box_class_agnostic"] = {**(score.prf(*map(int, np.sum(list(c.values()), 0))) if c else {}),
                                 "f1_ci95": score.bootstrap_f1(c, U, S["n_boot"], C["seed"])}
    for src in ("all", "mask_ref", "box_center"):
        pp = [score.Pred(d["frame_id"], (d["point"][0], d["point"][1], 0, 0), "defect", d["box_score"]) for d in D
              if src == "all" or d["point_source"] == src]
        c = score.per_frame(fr, pp, gts, S["iou"])
        out[f"point_in_box_{src}"] = score.prf(*map(int, np.sum(list(c.values()), 0))) if c else {}
    hit = 0
    gm = [g for g in G if g.mask is not None]
    for g in gm:
        hit += any(g.mask[int(min(max(d["point"][1], 0), g.mask.shape[0] - 1)), int(min(max(d["point"][0], 0), g.mask.shape[1] - 1))]
                   for d in D if d["frame_id"] == g.frame_id)
    out["point_in_gold_mask"] = {"hit": hit, "n": len(gm), "rate": round(hit / len(gm), 4) if gm else None}
    full = {f for f in fr if any(g.frame_id == f for g in G) and all(g.mask is not None for g in G if g.frame_id == f)}
    full |= {f for f in fr if not any(g.frame_id == f for g in G)}                    # khung sach: bao FP mask
    mp = [score_mask.MaskPred(d["frame_id"], "defect", geometry.decode_rle(d["mask_rle"]).astype(bool), tuple(d["box"]))
          for d in D if d["mask_rle"] and d["frame_id"] in full]
    mg = [score_mask.MaskGold(g.frame_id, "defect", g.mask, g.unit, tuple(g.box)) for g in gm if g.frame_id in full]
    out["mask_obb_full_mask_frames"] = score_mask.score_masks({f: fr[f] for f in full}, mp, mg, thr=S["iou"], n_boot=S["n_boot"],
                                                              seed=C["seed"]) if mg else {"note": "khong co khung du mask"}
    poor = caught = 0
    for d in D:
        if not d["mask_rle"]:
            continue
        m = geometry.decode_rle(d["mask_rle"]).astype(bool)
        best = max((sm.mask_iou(m, g.mask) for g in gm if g.frame_id == d["frame_id"]), default=0.0)
        if 0 < best < S["poor_mask_iou"]:
            poor += 1
            caught += "MASK_DISAGREE" in d["flags"]
    out["flags"] = {"poor_masks": poor, "caught_by_MASK_DISAGREE": caught,
                    "n_flagged": sum("MASK_DISAGREE" in d["flags"] for d in D), "n_shared": sum("MASK_SHARED" in d["flags"] for d in D)}
    out["draft_contract"] = {"has_point": all("point" in d for d in D), "point_source": dict(Counter(d["point_source"] for d in D)),
                             "mask_status": dict(Counter(d["draft_mask_status"] for d in D)),
                             "obb": sum(d["obb"] is not None for d in D)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    raw, pc, scfg, store, sp = hydro_gold._load(ROOT / C["project"]["config"], ROOT / C["project"]["root"])
    ann, meta = hydro_gold._labels(ROOT / C["data"]["root"], {x["name"]: x["class_id"] for x in pc["classes"]})
    gold = _ids(C["gold_frames"])
    res = {"exp": C["exp"], "fake": a.fake, "c0": c0(raw)}
    strict, cond, cl = clean_frames(ann, gold)
    res["clean"] = cl
    res["c1"] = c1(meta, a.fake)
    print("C1", json.dumps({k: res["c1"][k] for k in ("evaluator_ok", "ok", "reference")}), "lvl", res["c1"]["lvl"]["box_matched"],
          res["c1"]["lvl"]["n_main"], flush=True)
    _write("exp009_fake.json" if a.fake else "exp009.json", res)
    if not a.fake and not res["c1"]["ok"]:
        raise SystemExit("C1 KHONG DAT — dung truoc khi cham gold, tim nguyen nhan")
    drafts, info = infer(strict + cond, meta, "box_main", a.fake)
    run = ROOT / "runs" / C["exp"] / ("fake" if a.fake else "")
    run.mkdir(parents=True, exist_ok=True)
    (run / "drafts_gold_clean.jsonl").write_text("\n".join(json.dumps(d) for d in drafts) + "\n", encoding="utf-8")
    golds, units = load_golds(store, a.fake)
    res["gold"] = {"info": info, "strict44": score_set(strict, drafts, golds, units), "conditional8": score_set(cond, drafts, golds, units)}
    res["c2_contract_ok"] = all(("point" in d and "point_source" in d and "obb" in d) for d in drafts)
    _write("exp009_fake.json" if a.fake else "exp009.json", res)


if __name__ == "__main__":
    main()
