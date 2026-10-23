"""LVL-EXP-042 (README phai APPROVED — run_exp.py tu choi neu chua) — FID-017 v1.2 §3.5 F5: SAM 3 che do cat M0–M4.
  check_inputs : K-F5a dem gold / S2 · K-F5b tai lap 0,71 / 0,62 tu ladder_sam.jsonl (cung anh / box / luat ghep?) ·
                 thong ke ke hoach cat moi che do (bi chan / dich)                                            [CPU]
  gpu_check    : T5 tang 2 — hinh chu nhat tong hop qua processor SAM 3 THAT, IoU >= 0,9 o M1–M4 ·
                 M0 tai lap 5 anh: 2 lan giong het + IoU >= 0,99 so mask A3 da luu                          [GPU, ~2 phut]
  run          : moi box (gold v1 + GPT S2) × M0–M4 × {1 mask, multimask chon iou_scores} -> runs/LVL-EXP-042/masks.jsonl
                 (ghi tiep duoc)                                                                               [GPU]
  score        : (a) co dieu kien tren box dung (box gold): mIoU / Dice theo lop + co, KTC theo don vi, Δ cap so M0 ·
                 (b) dau–cuoi tren box GPT S2: vet tim duoc sau mask (pheu tang 3)                            [CPU]
  python scripts/run_exp.py LVL-EXP-042 -- python experiments/LVL-EXP-042_20261023_SAM3_CHE_DO_CAT_M0_M4/exp042.py <buoc>"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

import exp041 as e41  # noqa: E402  (gold_dev, manifest, _ladder_ctx, _s2_preds — cung nguon so voi EXP-041)

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-042"
RES = HERE / "results"
MASKS = RUNS / "masks.jsonl"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _size_bucket(b):
    ls = max(b[2], b[3])
    return "nho_<43" if ls < 43 else ("vua_43-180" if ls <= 180 else "lon_>180")   # 6 × 43 ≈ 256 · 6 × 180 = 1080


def _boxes(ims):
    """-> {image_id: [{src, idx, box xywh, class_id?, gold_idx?}]} — box gold v1 + box GPT S2, thu tu co dinh."""
    _, ann, _ = e41.gold_dev()
    s2 = e41._s2_preds(ims)
    out = {i: [] for i in ims}
    g_by = {}
    for a in ann:
        g_by.setdefault(a["image_id"], []).append(a)
    for i in ims:
        for k, a in enumerate(g_by.get(i, [])):
            out[i].append({"src": "gold", "idx": k, "box": [float(v) for v in a["bbox"]], "class_id": a["class_id"]})
        for k, d in enumerate(s2.get(i, [])):
            out[i].append({"src": "s2", "idx": k, "box": [float(v) for v in d["box"]]})
    return out


def _xyxy(b):
    return [b[0], b[1], b[0] + b[2], b[1] + b[3]]


# ------------------------------------------------------------------ CPU
def check_inputs():
    from lvl import region_score as rs
    from lvl import sam3_mode as sm
    from lvl.geometry import decode_rle
    ims, images, units, gold = e41._ladder_ctx()
    bx = _boxes(ims)
    mf = e41.manifest()
    n_gold = sum(1 for i in ims for b in bx[i] if b["src"] == "gold")
    n_s2 = sum(1 for i in ims for b in bx[i] if b["src"] == "s2")
    plans = {}
    for m in C["modes"]:
        st = {"n": 0, "clamped": 0, "shifted": 0, "k_min": None, "k_max": None}
        for i in ims:
            for b in bx[i]:
                if b["box"][2] <= 0 or b["box"][3] <= 0:
                    continue
                p = sm.plan(m, _xyxy(b["box"]), mf[i]["width"], mf[i]["height"])
                st["n"] += 1
                st["clamped"] += bool(p["clamped"])
                st["shifted"] += bool(p["shifted"])
                k = min(p["kx"], p["ky"])
                st["k_min"] = k if st["k_min"] is None else min(st["k_min"], k)
                st["k_max"] = k if st["k_max"] is None else max(st["k_max"], k)
        plans[m] = {**st, "k_min": round(st["k_min"], 3), "k_max": round(st["k_max"], 3)}
    # K-F5b: A3 (ca khung) vs A4 (tren o Qwen) — cung box? tinh lai mIoU bang cung luat (region_score)
    rows = {(r["bac"], r["image_id"]): r for r in e41._jl(e41.RUNS / "ladder_sam.jsonl") if r["bac"] in ("A3", "A4")}
    same_boxes = all([d["box"] for d in rows[("A3", i)]["dets"]] == [d["box"] for d in rows[("A4", i)]["dets"]]
                     for i in ims if ("A3", i) in rows and ("A4", i) in rows)
    rec = {}
    for b in ("A3", "A4"):
        preds = {i: [{"box": d["box"], "mask": decode_rle(d["mask_rle"]) if d.get("mask_rle") else None}
                     for d in rows[(b, i)]["dets"] if d["box"][2] > 0 and d["box"][3] > 0] for i in ims if (b, i) in rows}
        rec[b] = rs.score(preds, gold, images, units, n_boot=200)["masks"]
    out = {"checked_at": _now(), "n_images": len(ims), "n_good": sum(str(images[i]).lower() == "good" for i in ims),
           "n_gold_boxes": n_gold, "n_gold_with_mask": sum(1 for i in ims for g in gold.get(i, []) if g["mask"] is not None),
           "n_s2_boxes": n_s2, "gold_by_size": _count_by(bx, ims, "gold", _size_bucket),
           "plans": plans, "kf5b_a3_a4_same_boxes": same_boxes, "kf5b_recomputed": rec,
           "kf5b_expected": {"A3": 0.71, "A4": 0.62}}
    out["kf5b_ok"] = bool(same_boxes and abs((rec["A3"]["miou_on_matched"] or 0) - 0.71) < 0.006
                          and abs((rec["A4"]["miou_on_matched"] or 0) - 0.62) < 0.006)
    e41._write(RES / "check_inputs.json", out)


def _count_by(bx, ims, src, f):
    c = {}
    for i in ims:
        for b in bx[i]:
            if b["src"] == src:
                c[f(b["box"])] = c.get(f(b["box"]), 0) + 1
    return dict(sorted(c.items()))


# ------------------------------------------------------------------ GPU
def _seg(multimask=False):
    from lvl import sam3_run
    from lvl.store import sha256_file
    proj = yaml.safe_load((ROOT / C["project_config"]).read_text(encoding="utf-8"))
    md = C["segmenter"]["model_dir"]
    if "sam3" in (proj.get("model_licences") or {}):
        lic = sam3_run.check_licence(proj, "sam3", md)                                  # cong licence truoc khi nap
    else:                                    # QD 78 (Andy #1201): thu nghiem noi bo LineVue, khong khoi model_licences.sam3
        lic = {"basis": "QD 78 — thu nghiem noi bo, allowed_for_client false", "model_revision_checked": sam3_run.model_revision(md),
               "license_file_sha256_checked": sha256_file(Path(md) / "LICENSE")}
    seg = sam3_run.build({**C["segmenter"], "box_multimask": multimask})
    seg.load()
    return seg, lic


def gpu_check():
    import numpy as np
    from PIL import Image

    from lvl import sam3_mode as sm
    from lvl.geometry import decode_rle
    seg, lic = _seg()
    out = {"checked_at": _now(), "env": seg.env(), "model_revision": lic["model_revision_checked"], "licence": lic,
           "synthetic": {}, "m0_repro": []}
    try:
        W, H = 1920, 1080
        for name, (x1, y1, x2, y2) in C["gpu_check"]["synthetic_rects"].items():
            im = Image.new("RGB", (W, H), (120, 120, 120))
            im.paste((235, 235, 235), (x1, y1, x2, y2))
            g = np.zeros((H, W), bool)
            g[y1:y2, x1:x2] = True
            for m in ("M1", "M2", "M3", "M4"):
                mk, o, meta = sm.segment_box(seg, im, [x1, y1, x2, y2], m)
                iou = float((mk & g).sum() / (mk | g).sum()) if (mk | g).any() else 0.0
                out["synthetic"][f"{name}:{m}"] = {"iou": round(iou, 4), "pass": iou >= C["gpu_check"]["iou_min"], "meta": meta}
        mf = e41.manifest()
        stored = {r["image_id"]: r for r in e41._jl(e41.RUNS / "ladder_sam.jsonl") if r["bac"] == "A3"}
        picked = [i for i in sorted(stored) if any(d.get("mask_rle") for d in stored[i]["dets"])][:C["gpu_check"]["m0_images"]]
        for i in picked:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            for d in stored[i]["dets"]:
                if not d.get("mask_rle"):
                    continue
                a, _, _ = sm.segment_box(seg, im, _xyxy(d["box"]), "M0")
                b, _, _ = sm.segment_box(seg, im, _xyxy(d["box"]), "M0")
                s = decode_rle(d["mask_rle"])
                iou = float((a & s).sum() / (a | s).sum()) if (a | s).any() else 1.0
                out["m0_repro"].append({"image_id": i, "box": d["box"], "identical_twice": bool((a == b).all()),
                                        "iou_vs_stored": round(iou, 4)})
    finally:
        seg.unload()
    out["synthetic_pass"] = all(v["pass"] for v in out["synthetic"].values())
    out["m0_pass"] = bool(out["m0_repro"]) and all(r["identical_twice"] and r["iou_vs_stored"] >= C["gpu_check"]["m0_iou_min"]
                                                   for r in out["m0_repro"])
    out["pass"] = out["synthetic_pass"] and out["m0_pass"]
    e41._write(RES / "gpu_check.json", out)
    if not out["pass"]:
        raise SystemExit("gpu_check FAIL — dung, khong chay `run` (README §2 K-F5c)")


def run():
    from PIL import Image

    from lvl import sam3_mode as sm
    from lvl.geometry import encode_rle
    gc = RES / "gpu_check.json"
    if not gc.exists() or not json.loads(gc.read_text(encoding="utf-8")).get("pass"):
        raise SystemExit("chua co gpu_check PASS — chay gpu_check truoc")
    ims = sorted(e41.gold_dev()[0]["images"])
    mf, bx = e41.manifest(), _boxes(ims)
    RUNS.mkdir(parents=True, exist_ok=True)
    done = {(r["variant"], r["image_id"], r["src"], r["idx"], r["mode"]) for r in e41._jl(MASKS)}
    for variant in C["variants"]:
        todo = [(i, b, m) for i in ims for b in bx[i] for m in C["modes"]
                if b["box"][2] > 0 and b["box"][3] > 0 and (variant, i, b["src"], b["idx"], m) not in done]
        print(f"{variant}: con {len(todo)} luot", flush=True)
        if not todo:
            continue
        seg, lic = _seg(multimask=(variant == "multimask"))
        try:
            with MASKS.open("a", encoding="utf-8") as fh:
                cur, im = None, None
                for n, (i, b, m) in enumerate(todo):
                    if i != cur:
                        im, cur = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB"), i
                    mk, o, meta = sm.segment_box(seg, im, _xyxy(b["box"]), m)
                    fh.write(json.dumps({"variant": variant, "image_id": i, "src": b["src"], "idx": b["idx"], "mode": m,
                                         "box": b["box"], "mask_rle": encode_rle(mk) if mk.any() else None,
                                         "scores": [round(s, 4) for s in o["scores"]], "chosen_index": o["chosen_index"],
                                         "meta": meta, "model_revision": lic["model_revision_checked"], "at": _now()},
                                        ensure_ascii=False) + "\n")
                    fh.flush()
                    if n % 100 == 0:
                        print(f"{variant} ({n + 1}/{len(todo)})", flush=True)
        finally:
            seg.unload()
    print("run xong", flush=True)


# ------------------------------------------------------------------ cham (CPU)
def _boot_mean(vals_by_unit, n_boot, seed):
    import numpy as np
    U = sorted(vals_by_unit)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        v = [x for u in rng.choice(U, len(U)) for x in vals_by_unit[u]]
        bs.append(np.mean(v) if v else 0.0)
    return [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]


def score():
    import numpy as np

    from lvl import region_score as rs
    from lvl.geometry import decode_rle
    ims, images, units, gold = e41._ladder_ctx()
    rows = e41._jl(MASKS)
    nb, seed = C["score"]["n_boot"], C["seed"]
    out = {"scored_at": _now(), "n_rows": len(rows), "conditional_gold_box": {}, "end_to_end_s2": {}, "paired_vs_M0": {}}
    per = {}                                                   # (variant, mode) -> [(unit, image, idx, iou, dice, cls, size)]
    for r in rows:
        if r["src"] != "gold":
            continue
        g = gold[r["image_id"]][r["idx"]]
        gm = np.asarray(g["mask"], bool)
        pm = decode_rle(r["mask_rle"]) if r["mask_rle"] else np.zeros_like(gm)
        u = (pm | gm).sum()
        iou = float((pm & gm).sum() / u) if u else 0.0
        s = pm.sum() + gm.sum()
        dice = float(2 * (pm & gm).sum() / s) if s else 0.0
        per.setdefault((r["variant"], r["mode"]), []).append((units[r["image_id"]], r["image_id"], r["idx"], iou, dice,
                                                              g["class_id"], _size_bucket(g["bbox"])))
    for (v, m), L in sorted(per.items()):
        byu = {}
        for x in L:
            byu.setdefault(x[0], []).append(x[3])
        cls = {}
        for x in L:
            cls.setdefault(x[5], []).append(x[3])
        siz = {}
        for x in L:
            siz.setdefault(x[6], []).append(x[3])
        out["conditional_gold_box"][f"{v}:{m}"] = {
            "n": len(L), "miou": round(float(np.mean([x[3] for x in L])), 4), "miou_ci95": _boot_mean(byu, nb, seed),
            "dice": round(float(np.mean([x[4] for x in L])), 4), "mask_ok_0.5": sum(x[3] >= rs.MASK_OK for x in L),
            "frac_iou_0.5": round(sum(x[3] >= 0.5 for x in L) / len(L), 4),
            "frac_iou_0.75": round(sum(x[3] >= 0.75 for x in L) / len(L), 4),          # E10: ty le vat IoU >= 0,5 / >= 0,75
            "by_class": {c: {"n": len(a), "miou": round(float(np.mean(a)), 4)} for c, a in sorted(cls.items())},
            "by_size": {c: {"n": len(a), "miou": round(float(np.mean(a)), 4)} for c, a in sorted(siz.items())}}
    base = {(x[1], x[2]): x for x in per.get(("single", "M0"), [])}
    rng = np.random.default_rng(seed)
    for (v, m), L in sorted(per.items()):
        if (v, m) == ("single", "M0"):
            continue
        d_by_u = {}
        for x in L:
            if (x[1], x[2]) in base:
                d_by_u.setdefault(x[0], []).append(x[3] - base[(x[1], x[2])][3])
        U = sorted(d_by_u)
        if not U:
            continue
        bs = [np.mean([d for u in rng.choice(U, len(U)) for d in d_by_u[u]]) for _ in range(nb)]
        obs = float(np.mean([d for u in U for d in d_by_u[u]]))
        out["paired_vs_M0"][f"{v}:{m}"] = {"d_miou": round(obs, 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4),
                                                                             round(float(np.percentile(bs, 97.5)), 4)]}
    # (b) dau–cuoi: box GPT S2 -> pheu region_score (tang 3 = vet tim duoc co mask dung)
    for v in C["variants"]:
        for m in C["modes"]:
            preds = {i: [] for i in ims}
            for r in rows:
                if r["src"] == "s2" and r["variant"] == v and r["mode"] == m:
                    preds[r["image_id"]].append({"box": r["box"], "mask": decode_rle(r["mask_rle"]) if r["mask_rle"] else None})
            if not any(preds.values()):
                continue
            sc = rs.score(preds, gold, images, units, n_boot=nb, seed=seed)
            out["end_to_end_s2"][f"{v}:{m}"] = {"funnel": sc["funnel"], "masks": sc["masks"],
                                                "region_0.3": {k: sc["region"]["0.3"][k] for k in ("tp", "fp", "fn", "f1")}}
    e41._write(RES / "f5.json", out)
    _md(out)


def diag():
    """Chan doan sau cham (them 2026-10-23, README §4): (1) nguon goc mask gold v1 so mask ung vien EXP-038 (SAM 3 ca khung)
    · (2) moi che do: ti le dien tich mask / gold, do chinh xac / do phu pixel, phan mask ngoai box (trung vi) · (3) mask gan
    rong (< 10 % dien tich box) — thuoc KHONG phu thuoc gold. -> results/diag.json"""
    import numpy as np

    from lvl.geometry import decode_rle
    ims, _, _, gold = e41._ladder_ctx()
    props = {r["image_id"]: r["cands"] for r in e41._jl(ROOT / "runs" / "LVL-EXP-038" / "proposals.jsonl")}
    prov = []
    for i in ims:
        for g in gold.get(i, []):
            gm = np.asarray(g["mask"], bool)
            best = 0.0
            for c in props.get(i, []):
                if c.get("mask_rle"):
                    cm = decode_rle(c["mask_rle"]).astype(bool)
                    u = (cm | gm).sum()
                    best = max(best, float((cm & gm).sum() / u) if u else 0.0)
            prov.append(best)
    p = np.array(prov)
    out = {"diag_at": _now(), "gold_vs_exp038_sam3_candidate": {"n": len(p), "median_iou": round(float(np.median(p)), 4),
                                                                 "n_iou_ge_0.99": int((p >= 0.99).sum()), "n_iou_lt_0.5": int((p < 0.5).sum())},
           "per_mode_gold_box": {}, "near_empty_lt10pct_box": {}}
    acc = {}
    for r in e41._jl(MASKS):
        k = f"{r['variant']}:{r['mode']}"
        pm_area = decode_rle(r["mask_rle"]).sum() if r["mask_rle"] else 0
        e_ = out["near_empty_lt10pct_box"].setdefault(k, [0, 0])
        e_[1] += 1
        e_[0] += int(pm_area < 0.10 * r["box"][2] * r["box"][3])
        if r["src"] != "gold" or r["variant"] != "single":
            continue
        g = gold[r["image_id"]][r["idx"]]
        gm = np.asarray(g["mask"], bool)
        pm = decode_rle(r["mask_rle"]).astype(bool) if r["mask_rle"] else np.zeros_like(gm)
        x, y, w, h = [int(round(v)) for v in g["bbox"]]
        inb = np.zeros_like(gm)
        inb[y:y + h, x:x + w] = True
        tp = (pm & gm).sum()
        a = acc.setdefault(r["mode"], {"area_ratio": [], "pixel_precision": [], "pixel_recall": [], "outside_box": []})
        a["area_ratio"].append(pm.sum() / max(1, gm.sum()))
        a["pixel_precision"].append(tp / max(1, pm.sum()))
        a["pixel_recall"].append(tp / max(1, gm.sum()))
        a["outside_box"].append((pm & ~inb).sum() / max(1, pm.sum()))
    out["per_mode_gold_box"] = {m: {k: round(float(np.median(v)), 4) for k, v in a.items()} for m, a in sorted(acc.items())}
    e41._write(RES / "diag.json", out)


def _md(out):
    L = ["| Biến thể : chế độ | n | mIoU [KTC] | Dice | mask ≥ 0,5 | Δ mIoU so M0 [KTC] | S2: tầng 2 → tầng 3 |", "|---|---|---|---|---|---|---|"]
    for k, r in out["conditional_gold_box"].items():
        d = out["paired_vs_M0"].get(k)
        e = out["end_to_end_s2"].get(k)
        f = f"{e['funnel'][1]['n']} → {e['funnel'][2]['n']}" if e else "—"
        L.append(f"| {k} | {r['n']} | {r['miou']} {r['miou_ci95']} | {r['dice']} | {r['mask_ok_0.5']} | "
                 f"{(str(d['d_miou']) + ' ' + str(d['ci95'])) if d else '(mốc)'} | {f} |")
    (RES / "f5.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["check_inputs", "gpu_check", "run", "score", "diag"])
    a = ap.parse_args()
    {"check_inputs": check_inputs, "gpu_check": gpu_check, "run": run, "score": score, "diag": diag}[a.step]()
