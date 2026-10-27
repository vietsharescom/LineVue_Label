"""LVL-EXP-056 v0.2 APPROVED (QD 135 / 141-144) — RF-DETR Small 2 x 2 {1 lop, nhieu lop} x {ca anh 512, o dai cap ~x1}.
Truoc task 44 = LOW-DATA PILOT (45 anh train) — ket qua kem KHONG la bang chung RF-DETR khong hop (GPT r5).
Buoc (README §3):
  preflight [CPU] dem anh / box / lop / video train + VALID · annotation_complete · train <-> VALID khong chung video · khung cap
                  cho nhanh tile · cung mot tap cho ca 4 nhanh -> results/preflight.json; KHONG DAT -> dung
  data      [CPU] --arm A: COCO full (anh goc) hoac tile (o vuong 512 px do phan giai goc doc khung cap, box giu khi >= 50 %
                  dien tich trong o, cat theo o); 1 lop `defect` hoac 6 lop; lap anh lop hiem; [--frac 0.5] duong hoc
  train     [GPU] --arm A [--frac 0.5]: cong thuc EXP-051 (15 epoch, batch 2, accum 8, lr 1e-4, seed 0)
  predict   [GPU] --arm A --set valid|gt3: (tile: du doan tung o -> quy ve anh goc -> NMS 0,5) -> xep theo diem -> top 10
  score     [CPU] --set valid: ghep tam 1-1, R@K, luat 2b so moc (N3 tren VALID tu EXP-054 khi co; truoc do so R0-full)
  python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/exp056.py <buoc> ..."""
import argparse
import csv
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-056"
RES = HERE / "results"
# --run <ten>: ghi vao thu muc con rieng (vd. chinh_thuc sau task 44) — khong ghi de ban thu 45 anh (#1936)
if "--run" in sys.argv:
    _r = sys.argv[sys.argv.index("--run") + 1]
    RUNS, RES = RUNS / _r, RES / _r

from lvl import region  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _write(p, o):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def project():
    return yaml.safe_load((ROOT / C["project_config"]).read_text(encoding="utf-8"))


def manifest():
    return {r["image_id"]: r for r in _read(ROOT / C["data"]["manifest"])}


def valid():
    p = ROOT / C["valid"]["file"]
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if not sha.startswith(C["valid"]["sha256"]):
        raise SystemExit(f"DUNG: manifest VALID sha {sha[:16]} khac khoa")
    import valid_selection as vs
    return vs.load()


def crops():
    out = {}
    own = RUNS / "cable" / "cable_map_full.csv"                     # khung cap anh moi (buoc `cable` cua lan chay nay)
    for f in [own] + list(reversed(C["data"]["cable_maps"])):
        p = ROOT / f
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if r.get("crop_xyxy"):
                    out[r["image_id"]] = json.loads(r["crop_xyxy"])
    return out


def labels():
    lab = dict(_read(ROOT / C["data"]["labels_train"])["labels"])
    ra = ROOT / C["data"]["labels_ra54"]
    if ra.exists():
        r = _read(ra)
        lab.update({i: r["labels"][i] for i, ok in r["annotation_complete"].items() if ok})
    return lab


def gt_of(ids, lab):
    return s0.gt_from_labels({i: lab[i] for i in ids}, project(), images=ids)


# ----------------------------------------------------------------------------- o dai cap
def square_tiles(crop_xyxy, W, H, size=512, overlap=0.10):
    """O vuong `size` px (do phan giai goc) doc truc dai khung cap, chong `overlap`, nam trong anh; truc ngang dat giua khung."""
    x0, y0, x1, y1 = crop_xyxy
    vertical = (y1 - y0) >= (x1 - x0)
    a, b = (y0, y1) if vertical else (x0, x1)
    c = ((x0 + x1) / 2) if vertical else ((y0 + y1) / 2)
    L = b - a
    n = max(1, math.ceil((L - size * overlap) / (size * (1 - overlap)))) if L > size else 1
    step = (L - size) / (n - 1) if n > 1 else 0
    lim_c = W if vertical else H
    lim_a = H if vertical else W
    cs = min(max(0, c - size / 2), max(0, lim_c - size))
    out = []
    for k in range(n):
        s = min(max(0, a + k * step), max(0, lim_a - size))
        out.append((cs, s, cs + size, s + size) if vertical else (s, cs, s + size, cs + size))
    return [tuple(round(v, 1) for v in t) for t in out]


def boxes_in_tile(boxes, tile, min_frac=0.5):
    """box xywh anh goc -> box cat theo o (toa do o), giu khi >= min_frac dien tich nam trong o."""
    tx0, ty0, tx1, ty1 = tile
    out = []
    for b in boxes:
        x, y, w, h = b["bbox"]
        ix0, iy0, ix1, iy1 = max(x, tx0), max(y, ty0), min(x + w, tx1), min(y + h, ty1)
        if ix1 <= ix0 or iy1 <= iy0 or (ix1 - ix0) * (iy1 - iy0) < min_frac * w * h:
            continue
        out.append({**b, "bbox": [ix0 - tx0, iy0 - ty0, ix1 - ix0, iy1 - iy0]})
    return out


# ----------------------------------------------------------------------------- preflight [CPU]
def preflight():
    v = valid()
    mf, lab, cr = manifest(), labels(), crops()
    gt = gt_of(v["train"] + v["valid"], lab)
    vt = {u for i, u in v["units"].items() if i in set(v["valid"])}
    tt = {u for i, u in v["units"].items() if i in set(v["train"])}

    def cnt(ids):
        c = Counter(b["lop"] for i in ids for b in gt["boxes"][i] if b["kind"] == "defect")
        return dict(sorted(c.items()))
    tr_c, va_c = cnt(v["train"]), cnt(v["valid"])
    checks = {"train_va_valid_khong_chung_video": not (vt & tt),
              "moi_anh_train_annotation_complete": all(i in lab for i in v["train"]),
              "moi_anh_valid_annotation_complete": all(i in lab for i in v["valid"]),
              "du_anh_train": len(v["train"]) >= C["preflight"]["min_train_images"],
              "khung_cap_cho_tile": all(i in cr for i in v["train"] + v["valid"])}
    rare = [k for k in C["classes_multi"] if tr_c.get(k, 0) < C["preflight"]["min_box_per_class_report"]]
    out = {"at": _now(), "valid_sha256": C["valid"]["sha256"], "n_train": len(v["train"]), "n_valid": len(v["valid"]),
           "video_train": sorted(tt), "video_valid": sorted(vt), "box_train": tr_c, "box_valid": va_c,
           "lop_chi_mo_ta_train_lt10": rare, "thieu_khung_cap": sorted(i for i in v["train"] + v["valid"] if i not in cr),
           "checks": checks, "dat": all(checks.values()),
           "ghi_chu": ("CHINH THUC sau task 44 (ra54_v1_5 + valid_selection_v1_ext)" if (ROOT / C["data"]["labels_ra54"]).exists()
                       else "LOW-DATA PILOT truoc task 44 (GPT r5) — khong ket luan RF-DETR khong hop / bao hoa tu duong hoc")}
    _write(RES / "preflight.json", out)
    print(json.dumps({k: out[k] for k in ("n_train", "n_valid", "box_train", "box_valid", "checks", "dat")}, ensure_ascii=False))
    if out["thieu_khung_cap"]:
        print(f"thieu khung cap {len(out['thieu_khung_cap'])} anh -> chay EXP-054 `cable` (GPU) truoc nhanh tile")
    return out


# ----------------------------------------------------------------------------- cable [GPU]
def cable():
    """Khung cap cho anh train / VALID con thieu (nhu EXP-054 `cable`) -> RUNS/cable (khong ghi de tep cable cua EXP-054)."""
    import importlib.util
    v, have = valid(), crops()
    ids = sorted(i for i in set(v["valid"]) | set(v["train"]) if i not in have)
    if not ids:
        print("du khung cap — khong can chay")
        return
    sp = importlib.util.spec_from_file_location("lc", ROOT / "scripts" / "linevue_cable_mask.py")
    lc = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(lc)
    rows = [r for r in json.loads(lc.MANIFEST.read_text(encoding="utf-8")) if r["image_id"] in set(ids)]
    if len(rows) != len(ids):
        raise SystemExit(f"DUNG: {len(ids) - len(rows)} anh khong co trong manifest cable")
    lc.OUT = RUNS / "cable"
    # 27/10 (V0): nap Qwen thang device_map="cuda:0" -> access violation trong transformers core_model_loading (ca tien trinh
    # sach, ca HF_DEACTIVATE_ASYNC_LOAD); nap cpu roi .to(cuda) chay duoc -> boc rieng o day, khong sua lvl.vlm_run dung chung
    _load0 = lc.vlm_run.load

    def _load_cpu_then_cuda(c, key):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        m = lc.vlm_run._model_cfg(c, key)
        if m.get("quant") not in (None, "none"):
            return _load0(c, key)
        cache = str(ROOT / "models" / "hf")
        t = time.time()
        model = AutoModelForImageTextToText.from_pretrained(m["hf_id"], dtype=torch.float16, device_map="cpu", cache_dir=cache)
        model = model.to("cuda:0").eval()
        proc = AutoProcessor.from_pretrained(m["hf_id"], cache_dir=cache)
        mp = c.get("max_pixels")
        if mp:
            proc.image_processor.size = {"shortest_edge": proc.image_processor.size.get("shortest_edge", 65536), "longest_edge": int(mp)}
        return model, proc, time.time() - t
    lc.vlm_run.load = _load_cpu_then_cuda
    if (lc.OUT / "cable_map_full.csv").exists():
        raise SystemExit(f"DUNG: {lc.OUT / 'cable_map_full.csv'} da co ma van thieu {len(ids)} anh — kiem tay, khong ghi de")
    lc.rows_for = lambda a: rows
    lc.main([])


# ----------------------------------------------------------------------------- data [CPU]
def _arm(arm):
    single = arm.startswith("R0")
    return ["defect"] if single else list(C["classes_multi"]), arm.endswith("tile"), single


def data(arm, frac=1.0):
    from PIL import Image

    from lvl.stage2_rfdetr import coco_dataset
    pf = preflight()
    classes, tile, single = _arm(arm)
    if not pf["checks"]["train_va_valid_khong_chung_video"] or not pf["checks"]["moi_anh_train_annotation_complete"]:
        raise SystemExit("DUNG: preflight khong dat (ro du lieu / nhan chua day du)")
    if tile and not pf["checks"]["khung_cap_cho_tile"]:
        raise SystemExit("DUNG: thieu khung cap — chay EXP-054 `cable`")
    v, mf, lab, cr = valid(), manifest(), labels(), crops()
    train = list(v["train"])
    if frac < 1.0:
        vids = sorted({v["units"][i] for i in train})
        keep = set(random.Random(C["seed"]).sample(vids, max(1, round(frac * len(vids)))))
        train = [i for i in train if v["units"][i] in keep]
    gt = gt_of(train + v["valid"], lab)

    def lbl(i):
        out = []
        for b in gt["boxes"][i]:
            if b["kind"] != "defect":
                continue
            cid = "defect" if single else b["lop"]
            if cid in classes:
                out.append({"bbox": b["bbox"], "class_id": cid})
        return out
    # lap anh lop hiem (chi nhanh nhieu lop)
    rep = []
    if not single:
        tot = Counter(b["class_id"] for i in train for b in lbl(i))
        rare = {k for k in classes if tot.get(k, 0) < C["rare_repeat"]["min_box"]}
        rep = [i for i in train if any(b["class_id"] in rare for b in lbl(i))] * (C["rare_repeat"]["times"] - 1)
    tag = f"{arm}" + ("" if frac >= 1.0 else f"_f{int(frac * 100)}")
    ds = RUNS / f"dataset_{tag}"
    if not tile:
        paths = {i: str(ROOT / C["data"]["root"] / mf[i]["path"]) for i in set(train) | set(v["valid"])}
        sizes = {i: (mf[i]["width"], mf[i]["height"]) for i in paths}
        L = {i: lbl(i) for i in paths}
        tr_ids = sorted(set(train))
        extra = {f"{i}__rep{k}": i for k, i in enumerate(rep)}          # lap = ban sao ten khac, GHI CUNG MOT LAN (coco_dataset ghi de tep)
        for e, i in extra.items():
            L[e], paths[e], sizes[e] = L[i], paths[i], sizes[i]
        cnt = {"train": coco_dataset(ds / "train", tr_ids + list(extra), L, paths, sizes, classes),
               "valid": coco_dataset(ds / "valid", v["valid"], L, paths, sizes, classes), "train_rep_images": len(extra)}
    else:
        T = C["tile"]
        tiles_dir = RUNS / "tiles"
        tiles_dir.mkdir(parents=True, exist_ok=True)
        paths, sizes, L = {}, {}, {}
        for i in sorted(set(train) | set(v["valid"]) | set(rep)):
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            W, H = im.size
            for k, t in enumerate(square_tiles(cr[i], W, H, T["size"], T["overlap"])):
                tid = f"{i}__t{k}"
                p = tiles_dir / f"{tid}.jpg"
                if not p.exists():
                    im.crop(tuple(int(round(x)) for x in t)).save(p, "JPEG", quality=95)
                paths[tid], sizes[tid] = str(p), (T["size"], T["size"])
                L[tid] = [{"bbox": b["bbox"], "class_id": b["class_id"]}
                          for b in boxes_in_tile([{"bbox": x["bbox"], "class_id": x["class_id"]} for x in lbl(i)], t, T["min_box_frac"])]
        tr_t = sorted(t for t in paths if t.split("__t")[0] in set(train))
        va_t = sorted(t for t in paths if t.split("__t")[0] in set(v["valid"]))
        extra = {f"{t}__rep{k}": t for k, i in enumerate(rep) for t in tr_t if t.split("__t")[0] == i}
        for e, t in extra.items():
            L[e], paths[e], sizes[e] = L[t], paths[t], sizes[t]
        cnt = {"train": coco_dataset(ds / "train", tr_t + list(extra), L, paths, sizes, classes),
               "valid": coco_dataset(ds / "valid", va_t, L, paths, sizes, classes), "train_rep_images": len(extra)}
    info = {"at": _now(), "arm": arm, "frac": frac, "classes": classes, "tile": tile, "n_train_images": len(set(train)),
            "train_videos": sorted({v["units"][i] for i in train}), "counts": cnt, "rare_repeat_images": len(rep)}
    _write(RES / f"data_{tag}.json", info)
    print(json.dumps(info, ensure_ascii=False))


# ----------------------------------------------------------------------------- train [GPU]
def train(arm, frac=1.0):
    import rfdetr
    import torch
    tag = f"{arm}" + ("" if frac >= 1.0 else f"_f{int(frac * 100)}")
    out = RUNS / "models" / tag
    out.mkdir(parents=True, exist_ok=True)
    b = C["box"]
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    m = getattr(rfdetr, C["model"]["cls"])(pretrain_weights=str(ROOT / C["model"]["pretrain_weights"]))
    m.train(dataset_dir=str(RUNS / f"dataset_{tag}"), output_dir=str(out), epochs=b["epochs"], batch_size=b["batch_size"],
            grad_accum_steps=b["grad_accum_steps"], lr=b["lr"], num_workers=b["num_workers"], tensorboard=False, seed=C["seed"])
    best = out / "checkpoint_best_total.pth"
    if not best.exists():
        best = sorted(out.glob("checkpoint*.pth"))[-1]
    last = out / "last.ckpt"                                   # checkpoint cuoi (CT-080 / FID-019 H3) — cham ca hai, chi mo ta
    info = {"at": _now(), "arm": tag, "weights": str(best.relative_to(ROOT)),
            "weights_last": str(last.relative_to(ROOT)) if last.exists() else None, "seconds": round(time.time() - t0, 1),
            "vram_peak_mb": round(torch.cuda.max_memory_reserved() / 2 ** 20), "rfdetr": getattr(rfdetr, "__version__", "?")}
    _write(out / "train_info.json", info)
    _write(RES / f"train_{tag}.json", info)
    print(json.dumps(info))


# ----------------------------------------------------------------------------- predict [GPU]
def nms_keep(boxes, thr):
    keep = []
    for b in sorted(boxes, key=lambda b: -b["score"]):
        if all(region._iou(b["box"], k["box"]) < thr for k in keep):
            keep.append(b)
    return keep


def predict(arm, sset, frac=1.0, ckpt="best"):
    from PIL import Image

    from lvl.stage2_models import RFDetrBox, load_rgb
    import numpy as np
    tag = f"{arm}" + ("" if frac >= 1.0 else f"_f{int(frac * 100)}")
    info = _read(RUNS / "models" / tag / "train_info.json")
    det = RFDetrBox(ROOT / info["weights" if ckpt == "best" else "weights_last"], threshold=C["predict"]["min_score"])
    model_tag = tag
    tag = tag + ("" if ckpt == "best" else "_last")
    classes, tile, _ = _arm(arm)
    v, mf, cr = valid(), manifest(), crops()
    ids = v["valid"] if sset == "valid" else sorted(_read(ROOT / C["thuoc_gt3"]["file"])["gt3"])
    out = {}
    for i in ids:
        p = ROOT / C["data"]["root"] / mf[i]["path"]
        if not tile:
            got = [{"box": list(b), "score": sc, "cls": classes[c] if c < len(classes) else c} for b, sc, c in det(load_rgb(p))]
        else:
            im = Image.open(p).convert("RGB")
            W, H = im.size
            got = []
            for t in square_tiles(cr[i], W, H, C["tile"]["size"], C["tile"]["overlap"]):
                sub = np.asarray(im.crop(tuple(int(round(x)) for x in t)))
                for b, sc, c in det(sub):
                    got.append({"box": [b[0] + t[0], b[1] + t[1], b[2], b[3]], "score": sc, "cls": classes[c] if c < len(classes) else c})
        kept = nms_keep(got, C["predict"]["nms_iou"])
        out[i] = s0.rank_by_score(kept)[:C["predict"]["k"]]
    _write(RUNS / f"preds_{tag}_{sset}.json", {"at": _now(), "arm": tag, "model": model_tag, "ckpt": ckpt, "set": sset, "preds": out})
    print(f"{tag} {sset}: {sum(len(x) for x in out.values())} box / {len(out)} anh")


# ----------------------------------------------------------------------------- score [CPU]
SELECT = {"arm": "R1-tile", "ckpt": "last", "moc": ["R0-full"], "chon_boi": "Andy #1938 'ok R1-tile' (27/10) — CT-080",
          "ly_do": "checkpoint cuoi khong chon tren VALID (FID-019 H3); nhieu lop cho ten goi y; pipeline D9 xay tren nhanh nay"}


def gt3():
    """README §2.6: khoa selection.json -> du doan GT3 nhanh chon + moc R0-full (checkpoint cuoi) -> cham MOT lan.
    Da co score_gt3.json -> dung (khong cham lai)."""
    sel_p, out_p = RES / "selection.json", RES / "score_gt3.json"
    if out_p.exists():
        raise SystemExit(f"DA CHAM GT3 ({out_p.relative_to(ROOT)}) — khong cham lai")
    arms = [SELECT["arm"]] + SELECT["moc"]
    w = {a: _read(RUNS / "models" / a / "train_info.json")["weights_last"] for a in arms}
    sel = {**SELECT, "at": _now(), "valid_sha256": C["valid"]["sha256"],
           "weights": {a: {"path": p, "sha256": hashlib.sha256((ROOT / p).read_bytes()).hexdigest()} for a, p in w.items()},
           "score_valid_sha256": hashlib.sha256((RES / "score_valid.json").read_bytes()).hexdigest()}
    if sel_p.exists():
        old = _read(sel_p)
        if old["weights"] != sel["weights"] or old["arm"] != sel["arm"]:
            raise SystemExit("selection.json da khoa voi lua chon khac — dung")
    else:
        _write(sel_p, sel)
    for a in arms:
        if not (RUNS / f"preds_{a}_last_gt3.json").exists():
            predict(a, "gt3", ckpt="last")
    g = _read(ROOT / C["thuoc_gt3"]["file"])
    ren = g.get("label_renames", {})
    lab = {i: [{**b, "lop": ren.get(b["lop"], b["lop"])} for b in L] for i, L in g["gt3"].items()}
    ids = sorted(lab)
    gt = s0.gt_from_labels(lab, project(), images=ids)
    mf = manifest()
    units = {i: str(mf[i]["run"]) for i in ids}
    nb, rule = C["cham"]["n_boot"], C["cham"]["rule_2b"]
    sc = {a: s0.score_at_k(_read(RUNS / f"preds_{a}_last_gt3.json")["preds"], gt, units, n_boot=nb, seed=C["seed"]) for a in arms}
    rules = {a: s0.rule_2b(sc[a], sc[SELECT["moc"][0]], units, rule=rule, n_boot=nb, seed=C["seed"]) for a in arms[:1]}
    out = {"at": _now(), "selection_sha256": hashlib.sha256(sel_p.read_bytes()).hexdigest(), "n_images": len(ids),
           "n_gt": sum(len(gt["boxes"][i]) for i in ids), "units": "run (video)", "n_units": len(set(units.values())),
           "canh_bao": "train_fit chung video GT3 (README §2.6) — so co the lac quan; GT3 cham MOT lan",
           "score": {a: {x: y for x, y in r.items() if x != "per_image"} for a, r in sc.items()}, "rule_2b_vs_moc": rules}
    _write(out_p, out)
    for a, r in sc.items():
        print(a, json.dumps(r["main"], ensure_ascii=False))
    for a, r in rules.items():
        print(a, "vs", SELECT["moc"][0], r["label"], r["checks"], r["d_recall"], r["units_better"])


def score(sset="valid"):
    if sset != "valid":
        raise SystemExit("GT3: dung buoc `gt3` (khoa selection + cham MOT lan)")
    v, lab = valid(), labels()
    gt = gt_of(v["valid"], lab)
    units = {i: v["units"][i] for i in v["valid"]}
    nb, rule = C["cham"]["n_boot"], C["cham"]["rule_2b"]
    sc = {}
    for p in sorted(RUNS.glob("preds_*_valid.json")):
        d = _read(p)
        sc[d["arm"]] = s0.score_at_k(d["preds"], gt, units, n_boot=nb, seed=C["seed"])
    if not sc:
        raise SystemExit("chua co du doan VALID")
    base = "N3@VALID" if (ROOT / "runs" / "LVL-EXP-054" / "n3_valid.json").exists() else "R0-full"
    if base == "N3@VALID":
        sc[base] = s0.score_at_k(_read(ROOT / "runs" / "LVL-EXP-054" / "n3_valid.json")["preds"], gt, units, n_boot=nb, seed=C["seed"])
    rules = {a: s0.rule_2b(r, sc[base], units, rule=rule, n_boot=nb, seed=C["seed"]) for a, r in sc.items() if a != base} if base in sc else {}
    out = {"at": _now(), "base": base, "low_data_pilot": not (ROOT / C["data"]["labels_ra54"]).exists(),
           "score": {a: {x: y for x, y in r.items() if x != "per_image"} for a, r in sc.items()}, "rule_2b": rules,
           "productivity": "PRODUCTIVITY_NOT_VERIFIED"}
    _write(RES / "score_valid.json", out)
    for a, r in sc.items():
        print(a, json.dumps(r["main"], ensure_ascii=False))
    for a, r in rules.items():
        print(a, r["label"], r["checks"], r["d_recall"], r["units_better"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("buoc", choices=["preflight", "cable", "data", "train", "predict", "score", "gt3"])
    ap.add_argument("--arm", choices=C["arms"])
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--set", default="valid", choices=["valid", "gt3"])
    ap.add_argument("--ckpt", default="best", choices=["best", "last"])
    ap.add_argument("--run", default="")
    A = ap.parse_args()
    if A.buoc in ("data", "train", "predict") and not A.arm:
        raise SystemExit("can --arm")
    {"preflight": preflight, "cable": cable, "data": lambda: data(A.arm, A.frac), "train": lambda: train(A.arm, A.frac),
     "predict": lambda: predict(A.arm, A.set, A.frac, A.ckpt), "score": lambda: score(A.set), "gt3": gt3}[A.buoc]()
