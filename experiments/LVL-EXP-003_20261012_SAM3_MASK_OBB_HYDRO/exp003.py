"""LVL-EXP-003 — SAM 3 box / diem -> mask -> OBB tren hydro_sim (FID-004 T0, T4, T5 + EXP chat luong §5; cham FID-005).
Buoc (README §2.1): s0 · t4 · t5 · a (tang reference, TRAIN) · b (tang vlm, gold v1) · all. Chay tu goc repo:
  $env:PYTHONPATH='src'; python scripts/run_exp.py LVL-EXP-003 -- python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/exp003.py all
--fake: segmenter gia lap (khong GPU) — chi de kiem duong ong, KHONG phai ket qua.
@req SRS-CS-007 SRS-ST1-003 SRS-CS-008"""
import argparse
import gc
import json
import math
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
    # khung dev NHIEU box nhat (uu tien box co mask de co diem) — S0 phai thu "nhieu box / anh" va "nhieu diem" (FID-004 T0;
    # luot 1 ban dau chon khung 1 box -> thieu 2 truong hop, EXP-003 §4.1)
    f = max(dev, key=lambda x: (len(ctx.ann.get(x, [])), sum(a["mask"] is not None for a in ctx.ann.get(x, [])), x))
    anns = ctx.ann[f][:ctx.c["s0"]["n_boxes"]]
    if len(anns) < 2:
        raise SystemExit(f"S0 can khung >= 2 box, khung tot nhat {f} chi co {len(anns)}")
    boxes = [a["bbox"] for a in anns]
    pts = [geometry.reference_point(masks.decode(a["mask"], *a["mask"]["size"])) for a in anns if a["mask"]] or \
        [[b[0] + b[2] / 2, b[1] + b[3] / 2] for b in boxes]
    seg = _seg(ctx, fake)
    out = {"frame": f, "boxes_xywh": boxes, "points": pts, "nvidia_smi_before_mb": _nvsmi_mb()}
    t = time.perf_counter()
    seg.load()
    out.update(env=seg.env(), load_s=round(time.perf_counter() - t, 2), vram_after_load_mb=seg.vram_now_mb())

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


def _reserved_mb(fake):
    """VRAM PyTorch GIU LAI (dinh) — tach voi 'da cap phat' (peak_vram_mb) va muc GPU nvidia-smi (CONS-020 GPT T4)."""
    if fake:
        return None
    import torch
    return round(torch.cuda.max_memory_reserved() / 2**20, 1) if torch.cuda.is_available() else None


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
        before = seg.vram_now_mb() if not fake else None
        seg.load()
        # 'sau nap' = muc HIEN TAI (memory_allocated); dinh tich luy (max_memory_allocated) ghi rieng — luot 1 ban dau nham 2 so
        ph.update(load_s=round(time.perf_counter() - t, 2), vram_before_load_mb=before, vram_after_load_mb=seg.vram_now_mb(),
                  vram_peak_since_process_start_mb=seg.vram_mb())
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
            ph[tag] = {"n_images": len(fs), "n_boxes": sum(len(ctx.ann[f]) for f in fs),
                       "peak_vram_mb": seg.vram_mb(), "peak_reserved_mb": _reserved_mb(fake), "nvidia_smi_mb": _nvsmi_mb(),
                       "seconds_total": round(sum(secs), 3),
                       "sec_per_image_median": round(statistics.median(secs), 3) if secs else None}
    except Exception as e:
        out["oom"] = "OutOfMemory" in type(e).__name__
        ph["error"] = f"{type(e).__name__}: {e}"
    finally:
        seg.unload()
        ph["vram_after_unload_mb"] = seg.vram_now_mb()
        ph["nvidia_smi_after_unload_mb"] = _nvsmi_mb()
    out["phases"].append(ph)
    lim = ctx.c["t4"]["vram_peak_gb_max"] * 1024
    peaks = [p.get("vram_peak_mb") for p in out["phases"] if p.get("vram_peak_mb")] + \
            [ph.get(k, {}).get("peak_vram_mb") for k in ("one_image", "dev20") if isinstance(ph.get(k), dict)]
    out["t4_ok"] = (not out["oom"]) and "error" not in ph and all(p is not None and p <= lim for p in peaks)
    _write("t4.json", out)
    return out


# ----------------------------------------------------------------------------- T5a tat dinh
def _det_flags():
    try:
        import torch
        return {"use_deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
                "cudnn_deterministic": torch.backends.cudnn.deterministic, "cudnn_benchmark": torch.backends.cudnn.benchmark}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


def _boundary_share(a, b):
    """Ti le pixel khac nam o dai bien (1 px quanh vien mask cua bat ky lan nao) — sai khac o bien hay ben trong."""
    import cv2
    k = np.ones((3, 3), np.uint8)
    band = np.zeros(a.shape, bool)
    for m in (a, b):
        m8 = m.astype(np.uint8)
        band |= (cv2.dilate(m8, k) - cv2.erode(m8, k)).astype(bool)
    d = np.logical_xor(a, b)
    return float((d & band).sum() / d.sum()) if d.any() else None


def t5(ctx, fake=False):
    """T5a (FID-004 v1.0): 2 lan NAP RIENG, cung dau vao, DUNG cau hinh luot that (khong bat che do tat dinh rieng cho T5) ->
    PASS (moi mask trung 100 %) / FAIL (khac) / BLOCKED (loi moi truong). KHONG tu noi nguong — bao Andy (CONS-020 E6)."""
    from PIL import Image
    frames = [f for f in _dev_frames(ctx) if ctx.ann.get(f)]
    out = {"criterion": "moi mask trung 100 % pixel (FID-004 T5a) — FAIL thi bao so, Andy chon", "flags": _det_flags()}
    runs = []
    try:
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
    except Exception as e:
        out.update(status="BLOCKED", error=f"{type(e).__name__}: {e}")
        _write("t5.json", out)
        return out
    per = []
    for f in frames:
        for i, (a, b) in enumerate(zip(runs[0][f], runs[1][f])):
            d = int(np.logical_xor(a, b).sum())
            per.append({"frame": f, "k": i, "pixels_differ": d, "iou_between_runs": masks.mask_iou(a, b) if (a.any() or b.any()) else 1.0,
                        "boundary_share_of_diff": _boundary_share(a, b)})
    same = sum(p["pixels_differ"] == 0 for p in per)
    out.update(n_images=len(frames), n_masks=len(per), masks_identical=same,
               pixels_differ_total=sum(p["pixels_differ"] for p in per),
               iou_between_runs_min=min((p["iou_between_runs"] for p in per), default=None), per_mask=per,
               status="PASS" if same == len(per) else "FAIL")
    if out["status"] == "FAIL":
        out["note"] = "KHONG tu noi nguong — bao Andy so pixel khac + vi tri (bien / trong) + nguyen nhan (FID-004 T5)"
    _write("t5.json", out)
    return out


# ----------------------------------------------------------------------------- kiem goc OBB bang box xoay chuyen gia (E7)
def angle_check(ctx, fake=False):
    """OBB-tu-mask (geometry) vs box XOAY chuyen gia tren cung vat, khung TRAIN co ca hai (khong SAM, khong gold).
    Kiem QUY UOC goc / tam / kich thuoc — bao rieng, khong phai cham chat luong (FID-004 §3.3; CONS-020 E7)."""
    from lvl.data import rotated_aabb
    root = ROOT / ctx.c["data"]["root"]
    rows = []
    for n in (1, 2, 3):
        d = json.loads((root / f"cable_{n}.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        ims = {im["id"]: (Path(im["file_name"]).stem, im["width"], im["height"]) for im in d["images"]}
        for a in d["annotations"]:
            rot = float((a.get("attributes") or {}).get("rotation") or 0.0)
            f, W, H = ims[a["image_id"]]
            if not rot or f not in ctx.train:
                continue
            unit, cid = f"C{n:02d}:{(a.get('attributes') or {}).get('anomaly_id', '')}", ctx.class_map[cat[a["category_id"]]]
            conv = rotated_aabb(*a["bbox"], rot, W, H)
            hit = [e for e in ctx.ann.get(f, []) if e["unit"] == unit and e["class_id"] == cid and e["mask"] is not None
                   and np.allclose(e["bbox"], conv, atol=1e-6)]
            if not hit:
                continue
            x, y, w, h = a["bbox"]
            t = math.radians(rot)
            c_, s_ = math.cos(t), math.sin(t)
            cx, cy = x + w / 2, y + h / 2
            pts = [[cx + dx * c_ - dy * s_, cy + dx * s_ + dy * c_] for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
            th_exp = (rot if w >= h else rot + 90.0) % 180.0
            o = geometry.mask_obb(masks.decode(hit[0]["mask"], *hit[0]["mask"]["size"]))
            why = [r for r, bad in (("mask_" + (o["angle_unstable_reason"] or ""), o["angle_unstable"]),
                                    ("mask_obb_multi_part", o["obb_multi_part"]),
                                    ("box_xoay_gan_vuong", max(w, h) / max(min(w, h), 1e-9) < geometry.ASPECT_UNSTABLE)) if bad]
            stable = not why
            rows.append({"frame": f, "unit": unit, "class_id": cid, "angle_excluded_reason": why or None,
                         "obb_iou": masks.obb_iou(o["points"], pts),
                         "angle_err_deg": masks.angle_diff(o["theta"], th_exp) if stable else None,
                         "center_err_px": float(math.hypot(o["cx"] - cx, o["cy"] - cy)),
                         "long_side_ratio": o["w"] / max(w, h), "short_side_ratio": o["h"] / max(min(w, h), 1e-9)})
    ang = [r["angle_err_deg"] for r in rows if r["angle_err_deg"] is not None]
    excl = defaultdict(int)
    for r in rows:
        for w_ in r["angle_excluded_reason"] or []:
            excl[w_] += 1
    out = {"convention_check": "quy uoc goc kiem bang HINH TONG HOP goc biet truoc = tests/test_lvl_geometry.py T2 (PASS khi pytest xanh);"
                               " 19 cap duoi day CHI MO TA doi chieu nhan chuyen gia (CONS-020 GPT r2 §2.3)",
           "n_pairs": len(rows), "n_angle_pairs": len(ang), "angle_excluded_by_reason": dict(excl),
           "angle_err_deg_median": _med(ang),
           "obb_iou_median": _med([r["obb_iou"] for r in rows]), "center_err_px_median": _med([r["center_err_px"] for r in rows]),
           "long_side_ratio_median": _med([r["long_side_ratio"] for r in rows]),
           "note": "box xoay va mask chuyen gia VE RIENG -> lech gom ca khac biet nhan; chi doc quy uoc (goc lech ~90 do = sai quy uoc)",
           "rows": rows}
    _write("angle_check.json", out)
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


PAIR_WITH_BOX = ("tight_box", "point")      # hieu ghep cap (cung mask chuyen gia) so voi box chuyen gia


def _prompt_box(a, ptype):
    """box = box chuyen gia ve rieng (M2) · tight_box = box bao sat mask chuyen gia (tran hinh hoc, CONS-020 E2) ·
    point = DIEM ORACLE (pixel mask chuyen gia gan tam khoi — khong phai diem Qwen se dua, CONS-020 GPT Q6), dang w = h = 0."""
    if ptype == "box":
        return list(a["bbox"])
    g = masks.decode(a["mask"], *a["mask"]["size"])
    if ptype == "tight_box":
        return list(masks.bbox_from_mask(g))
    if ptype == "point":
        return geometry.reference_point(g) + [0, 0]
    raise SystemExit(f"kieu prompt khong biet: {ptype}")


def box_ceiling(ctx, sel, thrs):
    """MOC THAM CHIEU HINH HOC tren TRAIN (CONS-020 E5, doi ten theo GPT r2 §2.1 — khong phai 'tran' da xac nhan cho gold):
    box bao sat mask chuyen gia trung box chuyen gia (ve rieng) o nguong t bao nhieu %, tren 379 mask tang (a). Khong can SAM."""
    out = {}
    for c, picks in sel.items():
        v = [box_iou(tuple(ctx.ann[f][k]["bbox"]), tuple(_prompt_box(ctx.ann[f][k], "tight_box"))) for f, k in picks]
        out[c] = {f"hit_iou{t}": sum(x >= t for x in v) / len(v) for t in thrs} | {"n": len(v)}
    return out


def tier_a(ctx, fake=False):
    sel = select_reference(ctx, ctx.c["tier_a"]["cap_per_class"], ctx.c["seed"])
    seg_cfg = ctx.seg_cfg()
    paths = {}
    for c, picks in sel.items():
        for ptype in ctx.c["tier_a"]["prompts"]:
            by_f = defaultdict(list)
            for f, k in picks:
                by_f[f].append({"prediction_id": f"{f}#{k}", "box": _prompt_box(ctx.ann[f][k], ptype)})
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
           "box_source": "box chuyen gia ve RIENG voi mask (M2; 11 / 379 co xoay), KHONG suy tu mask",
           "point_note": "diem ORACLE lay tu mask chuyen gia — khong ket luan 'diem kem box trong thuc te'",
           "geometry_reference_train": box_ceiling(ctx, sel, [ctx.c["scoring"]["iou_main"], *ctx.c["scoring"]["iou_extra"]]),
           "per_class": {}}
    n_boot, seed = ctx.c["scoring"]["bootstrap"]["n"], ctx.c["scoring"]["bootstrap"]["seed"]
    for c in sorted(sel):
        res["per_class"][c] = {}
        vals = {}
        for ptype in ctx.c["tier_a"]["prompts"]:
            rows = [json.loads(x) for x in paths[(c, ptype)].read_text(encoding="utf-8").splitlines()][1:-1]
            ious, obbs, boxes, units, fills, outs, base = [], [], [], [], [], [], []
            for r in rows:
                f, k = r["source_prediction_id"].split("#")
                a = ctx.ann[f][int(k)]
                g = masks.decode(a["mask"], *a["mask"]["size"])
                if ptype in ("box", "tight_box"):                    # moc so sanh: mask = lap day CHINH box prompt (khong SAM)
                    x, y, w, h = (int(round(v)) for v in _prompt_box(a, ptype))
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
        for other in PAIR_WITH_BOX:
            if {"box", other} <= set(vals):
                per_unit_diff = defaultdict(list)
                for pid, v in vals["box"].items():
                    if pid in vals[other]:
                        f, k = pid.split("#")
                        per_unit_diff[ctx.ann[f][int(k)]["unit"]].append(vals[other][pid] - v)
                res["per_class"][c][f"{other}_minus_box"] = _unit_mean_ci(per_unit_diff, n_boot, seed)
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
    # mean = trung binh THEO MASK (moi mask nang nhu nhau); KTC = bootstrap cum theo loi vat ly (giu moi quan sat cua loi duoc
    # lay mau). mean_per_unit = trung binh THEO LOI (moi loi nang nhu nhau) — thong ke phu (CONS-020 GPT r2 §2.4)
    return {"mean": float(tot[0] / tot[1]), "mean_per_unit": float(np.mean(sums[:, 0] / sums[:, 1])),
            "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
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
    # Q1 = A — kiem bat buoc (CONS-020 GPT r2 §2.5): moi gold trong subset co mask; khong khung subset nao con gold thieu mask;
    # "khong co mask" KHONG duoc hieu la "khong co vat" (khung do bi loai, khong thanh am tinh)
    assert all(g.mask is not None for g in g_mask), "subset mask con gold khong co mask"
    assert not (set(frames_mask) & box_only), "khung co gold thieu mask lot vao subset mask"
    units_all = {g.unit for g in golds}
    units_mask = {g.unit for g in g_mask}
    out = {"gold_meta": {k: meta[k] for k in ("annotation_hash", "dataset_manifest_hash", "gold_version", "manifest_sha256")},
           "mask_rule": ctx.c["tier_b"]["mask_frames_rule"],
           "assumption": "khung khong co gold cua lop = am tinh hop le vi nhan chuyen gia Hydro day du theo khung (D4, RPT-006 v1.1)",
           "frames": {"all": len(frames_all), "mask_subset": len(frames_mask),
                      "excluded_box_only_gold": len(box_only), "reason_excluded": "co gold cua lop nhung khong co mask (khung ngoai luot quay 1)"},
           "gold": {"boxes": len(golds), "masks_scored": len(g_mask), "units_all": len(units_all), "units_with_mask": len(units_mask)}}
    if g_mask:
        thr_all = [sc["iou_main"], *sc["iou_extra"]]
        gi = [box_iou(tuple(masks.bbox_from_mask(g.mask)), tuple(g.box)) for g in g_mask]
        out["geometry_reference_gold_subset"] = {          # mo ta, 1–4 don vi — KHONG phai tran da xac nhan
            "what": "box bao sat MASK GOLD vs BOX GOLD tren cung instance (subset co mask)",
            **{f"hit_iou{t}": sum(x >= t for x in gi) / len(gi) for t in thr_all}, "n": len(gi)}
        # BANG MO TA (CONS-020 E4): moi instance mask gold -> IoU mask tot nhat voi du doan cung khung + don vi; KHONG F1 + KTC
        by_f = defaultdict(list)
        for p in preds:
            if p.mask is not None:
                by_f[p.frame_id].append(p.mask)
        out["mask_descriptive"] = [{"frame": g.frame_id, "unit": g.unit,
                                    "best_mask_iou": max((masks.mask_iou(m, g.mask) for m in by_f.get(g.frame_id, [])), default=0.0)}
                                   for g in g_mask]
        raw = score_mask.score_masks(frames_mask, preds, g_mask, thr=sc["iou_main"], extra=tuple(sc["iou_extra"]),
                                     n_boot=sc["bootstrap"]["n"], seed=sc["bootstrap"]["seed"])
        out["mask_obb_fid005_raw"] = dict(raw, report_rule="CHI MO TA — khong trinh F1 / KTC khi < 5 don vi (CONS-020 E4)")
    else:
        out["mask_descriptive"] = "khong co khung gold co mask cho lop nay"
    # "giup / hai" = PHEP DO BOX (tuong thich nhan box gold), khong phai chat luong mask — 3 nguong (CONS-020 E5)
    gb = [(g.frame_id, g.box) for g in golds]
    out["sam_helps_box"] = {f"iou{t}": score_mask.sam_helps(frames_all, preds, gb, thr=t, n_boot=sc["bootstrap"]["n"],
                                                            seed=sc["bootstrap"]["seed"])
                            for t in [sc["iou_main"], *sc["iou_extra"]]}
    return out


STEPS = {"s0": s0, "t4": t4, "t5": t5, "angle": angle_check, "a": tier_a, "b": tier_b}
GROUPS = {"all": ["s0", "t4", "t5", "angle"],      # DUNG sau T5: ghi uoc tinh gio GPU vao README §4, Andy cho chay tiep (E8)
          "heavy": ["a", "b"]}

def _identity(ctx):
    """Nhan dien luot: hash config, commit + co sua chua commit, revision trong so (CONS-020 GPT r2 §3.1, §6.6)."""
    import hashlib
    import subprocess
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
    return {"config_sha256": hashlib.sha256((HERE / "config.yaml").read_bytes()).hexdigest(),
            "exp003_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "git_commit": git("rev-parse", "HEAD"), "git_dirty": bool(git("status", "--porcelain", "--", "src", str(HERE))),
            "model_revision": sam3_run.model_revision(ctx.c["segmenter"]["model_dir"])}


def write_run1_manifest(ctx, results):
    s0r, t4r, t5r, ang = (results.get(k) or {} for k in ("s0", "t4", "t5", "angle"))
    man = {**_identity(ctx), "licence_gate": "PASS",               # moi buoc da qua _seg -> check_licence, neu khong da dung
           "s0": {"ran": bool(s0r), "errors": sorted(k for k, v in s0r.items() if isinstance(v, dict) and "error" in v)},
           "t4": {"ok": t4r.get("t4_ok"), "oom": t4r.get("oom")},
           "t5": {"status": t5r.get("status")}, "angle": {"n_pairs": ang.get("n_pairs"), "n_angle_pairs": ang.get("n_angle_pairs")},
           "fake": ctx.fake}
    _write("run1_manifest.json", man)
    return man


def check_heavy_allowed(ctx, andy_ok, accept_t5):
    """Luot 2 chi chay khi: co manifest luot 1 · cung config + exp003.py + trong so · Andy cho phep (ghi nguyen loi) ·
    T5 PASS hoac Andy chap nhan rieng trang thai T5 (CONS-020 GPT r2 §3.1, §3.2)."""
    p = RES / "run1_manifest.json"
    if not p.exists():
        raise SystemExit("chua co run1_manifest.json — chay 'all' (luot 1) truoc")
    man = json.loads(p.read_text(encoding="utf-8"))
    now = _identity(ctx)
    changed = [k for k in ("config_sha256", "exp003_sha256", "model_revision") if man.get(k) != now[k]]
    if changed:
        raise SystemExit(f"cau hinh doi sau luot 1 ({changed}) — do lai luot 1 truoc khi chay heavy")
    if not (andy_ok or "").strip():
        raise SystemExit("heavy can --andy-ok \"<loi Andy cho chay luot 2>\" (sau khi doc uoc tinh gio GPU)")
    if man["t5"]["status"] != "PASS" and not accept_t5:
        raise SystemExit(f"T5a = {man['t5']['status']} — dung, Andy quyet; chay tiep can them --accept-t5")
    _write("heavy_permit.json", {**now, "andy_ok": andy_ok, "t5_status": man["t5"]["status"], "accept_t5": bool(accept_t5)})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=[*STEPS, *GROUPS])
    ap.add_argument("--fake", action="store_true", help="segmenter gia lap — chi kiem duong ong, khong phai ket qua")
    ap.add_argument("--andy-ok", default="", help="heavy: nguyen loi Andy cho chay luot 2")
    ap.add_argument("--accept-t5", action="store_true", help="heavy: Andy chap nhan chay tiep du T5a khong PASS")
    a = ap.parse_args()
    if a.fake:
        RES = ROOT / "runs" / "LVL-EXP-003" / "fake" / "results"
    ctx = Ctx(cfg_load(), a.fake)
    if a.step == "heavy" or a.step in GROUPS["heavy"]:
        check_heavy_allowed(ctx, a.andy_ok, a.accept_t5)
    results = {}
    for name in GROUPS.get(a.step, [a.step]):
        print(f"=== {name} ===", flush=True)
        results[name] = STEPS[name](ctx, a.fake)
    if a.step == "all":
        write_run1_manifest(ctx, results)
        print("DUNG sau S0 / T4 / T5 / kiem goc — ghi uoc tinh gio GPU vao README §4.2; Andy cho moi chay "
              "'heavy --andy-ok \"...\"' (tang a / b)")
