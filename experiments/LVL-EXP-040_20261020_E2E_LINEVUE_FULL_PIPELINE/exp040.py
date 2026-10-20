"""LVL-EXP-040 (README v1.0 APPROVED, QD 77 / 78) — phan GOI MODEL THAT cua chay thong suot LineVue. Dung lai cach goi
model cua EXP-036 (vlm_run.ask / sam3_run.build — QD 76). Ghi dan, chay tiep khi dut. Moi luot ghi gio goi + VRAM.
  cold_qwen : o 3 — Qwen3-VL-4B hoi TUNG LOP (dinh nghia chuyen gia) tren 50 anh Gold LineVue -> box
  cold_sam  : o 4 — SAM 3 box Qwen -> mask
  cold_score: o 3-5 — cham so Gold LineVue (E10: P / R / F1 @ IoU 0,5; 0,3 phu; KTC theo anh) + luat o 5 -> results/cold_score.json
  python scripts/run_exp.py LVL-EXP-040 -- python experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/exp040.py cold_qwen"""
import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-040"
RES = HERE / "results"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _jl(p, key):
    out = {}
    if p.exists():
        for x in p.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                out[key(r)] = r
    return out


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


def manifest():
    return {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}


def gold():
    gd = ROOT / C["data"]["gold_dir"]
    man = json.loads((gd / "gold_manifest.json").read_text(encoding="utf-8"))
    if man["annotation_hash"] != C["data"]["gold_hash"]:
        raise SystemExit("Gold LineVue hash khac config — dung")
    ann = json.loads((gd / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    return man["images"], ann


def gold_classes(ann):
    from collections import Counter
    n = Counter(a["class_id"] for a in ann)
    return {c: n.get(c, 0) for c in C["classes"]}


SFX = ""                     # "" = nguyen khung (v1.0 / v1.1) · "_crop" = cat dai cap + phong x2 (QD 80, --crop)
ZOOM, PAD = 2, 0.10


def _cable(recs, W, H):
    """Dai cap = hop bao cac box CA CAP (cao >= 90 % khung) Qwen da tra o luot nguyen khung (moi lop), noi 10 %; khong co -> None."""
    bx = [b for r in recs for b in (r.get("boxes_xywh") or []) if b[3] >= 0.9 * H]
    if not bx:
        return None
    x0, x1 = min(b[0] for b in bx), max(b[0] + b[2] for b in bx)
    p = PAD * (x1 - x0)
    return int(max(0, x0 - p)), int(min(W, x1 + p))


def _ask(vlm_run, model, proc, path, text, xr, tmp):
    """Hoi Qwen tren nguyen khung (xr None) hoac dai cap [x0, x1) phong ZOOM; box tra ve quy ve toa do anh goc."""
    from PIL import Image
    if xr is None:
        rec = vlm_run.ask(model, proc, path, text, C["generation"])
        return rec, vlm_run.parse(rec, C["scale"]), None
    im = Image.open(path).convert("RGB")
    W, H = im.size
    x0, x1 = xr
    im.crop((x0, 0, x1, H)).resize(((x1 - x0) * ZOOM, H * ZOOM)).save(tmp)
    rec = vlm_run.ask(model, proc, tmp, text, C["generation"])
    bx = vlm_run.parse(rec, C["scale"])
    if bx is not None:
        bx = [[x0 + b[0] / ZOOM, b[1] / ZOOM, b[2] / ZOOM, b[3] / ZOOM] for b in bx]
    return rec, bx, {"x0": x0, "x1": x1, "zoom": ZOOM}


def cold_qwen():
    from collections import defaultdict

    from lvl import vlm_run
    imgs, ann = gold()
    mf = manifest()
    ncls = gold_classes(ann)
    cls = [c for c in C["classes"] if ncls[c] > 0]                 # lop khong co gold -> nhanh NO, khong hoi (README §2 D5)
    RUNS.mkdir(parents=True, exist_ok=True)
    out = RUNS / f"cold_qwen{SFX}.jsonl"
    base = defaultdict(list)
    if SFX:                                                        # dai cap tu luot nguyen khung (cold_qwen.jsonl)
        for r in _jl(RUNS / "cold_qwen.jsonl", lambda r: (r["image_id"], r["class_id"])).values():
            base[r["image_id"]].append(r)
    done = _jl(out, lambda r: (r["image_id"], r["class_id"]))
    todo = [(i, c) for i in imgs for c in cls if (i, c) not in done]
    print(f"o 3{SFX}: {len(imgs)} anh x {len(cls)} lop co gold {cls} = {len(imgs) * len(cls)} luot; con {len(todo)}", flush=True)
    if not todo:
        return
    model, proc, load_s = vlm_run.load(C, C["models"][0]["key"])
    tmp = RUNS / "tmp_crop.png"
    try:
        with out.open("a", encoding="utf-8") as fh:
            for k, (i, c) in enumerate(todo):
                d = C["classes"][c]
                text = " ".join(C["prompt_box"].format(name=d["name"], definition=d["definition"]).split())
                t0 = _now()
                xr = _cable(base[i], mf[i]["width"], mf[i]["height"]) if SFX else None
                rec, boxes, crop = _ask(vlm_run, model, proc, ROOT / C["data"]["root"] / mf[i]["path"], text, xr, tmp)
                rec.update(image_id=i, class_id=c, called_at=t0, model=C["models"][0]["hf_id"], load_sec=round(load_s, 1), crop=crop,
                           boxes_xywh=None if boxes is None else [[round(v, 1) for v in b] for b in boxes])
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                if k % 25 == 0:
                    print(f"({k + 1}/{len(todo)}) {c:<14} {rec['sec']}s {rec['vram_peak_mb']}MB boxes={len(boxes or [])}", flush=True)
    finally:
        del model, proc
        vlm_run.release()


def cold_sam():
    import numpy as np
    from PIL import Image

    from lvl import sam3_run
    from lvl.geometry import encode_rle
    mf = manifest()
    q = _jl(RUNS / f"cold_qwen{SFX}.jsonl", lambda r: (r["image_id"], r["class_id"]))
    out = RUNS / f"cold_sam{SFX}.jsonl"
    done = _jl(out, lambda r: (r["image_id"], r["class_id"]))
    todo = [k for k in q if k not in done and q[k].get("boxes_xywh")]
    print(f"o 4: {len(todo)} cap anh-lop co box", flush=True)
    if not todo:
        return
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with out.open("a", encoding="utf-8") as fh:
        for i, c in todo:
            img = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            W, H = img.size
            t0, dets = _now(), []
            for b in q[(i, c)]["boxes_xywh"]:
                x, y, w, h = b
                if w <= 0 or h <= 0:
                    continue
                o = seg.segment(img, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                ys, xs = np.nonzero(m)
                dets.append({"box_xywh": b, "mask_rle": encode_rle(m) if m.any() else None,
                             "mask_box_w_frac": round(float(xs.max() - xs.min() + 1) / W, 4) if m.any() else 0.0,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4)})
            fh.write(json.dumps({"image_id": i, "class_id": c, "size": [W, H], "called_at": t0, "dets": dets}, ensure_ascii=False) + "\n")
            fh.flush()


def _iou_mask(a, b):
    inter = (a & b).sum()
    u = (a | b).sum()
    return float(inter / u) if u else 0.0


def cold_score():
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    from lvl import score
    from lvl.data import Gt
    from lvl.geometry import decode_rle
    imgs, ann = gold()
    ncls = gold_classes(ann)
    q = _jl(RUNS / f"cold_qwen{SFX}.jsonl", lambda r: (r["image_id"], r["class_id"]))
    s = _jl(RUNS / f"cold_sam{SFX}.jsonl", lambda r: (r["image_id"], r["class_id"]))
    S = C["score"]
    fr = {i: i for i in imgs}                                       # don vi bootstrap = anh (Gold LineVue khong co don vi loi)
    out = {"gold_hash": C["data"]["gold_hash"], "n_images": len(imgs), "unit": "anh (bootstrap theo anh)", "classes": {},
           "qwen_sec_median": None, "decide": {}, "input": "cat dai cap + phong x2 (QD 80)" if SFX else "nguyen khung (~1 MP)",
           "crop_fallback_full_frame": sum(1 for r in q.values() if SFX and r.get("crop") is None)}
    secs = [r["sec"] for r in q.values() if r.get("sec") is not None]
    out["qwen_sec_median"] = float(np.median(secs)) if secs else None
    out["qwen_calls"] = len(q)
    out["qwen_parse_fail"] = sum(1 for r in q.values() if r.get("boxes_xywh") is None)
    tot = {0.5: [0, 0, 0], 0.3: [0, 0, 0]}
    for c in C["classes"]:
        g = [a for a in ann if a["class_id"] == c]
        row = {"n_gold": len(g), "asked": any(k[1] == c for k in q)}
        if row["asked"]:
            P = [score.Pred(i, tuple(b), c) for (i, cc), r in q.items() if cc == c for b in (r.get("boxes_xywh") or [])]
            G = [Gt(a["image_id"], tuple(a["bbox"]), c, a["image_id"]) for a in g]
            row["n_pred"] = len(P)
            for thr in (S["iou_main"], S["iou_aux"]):
                cnt = score.per_frame(fr, P, G, thr)
                t = [int(sum(v[k] for v in cnt.values())) for k in range(3)]
                tot[thr] = [tot[thr][k] + t[k] for k in range(3)]
                row[f"iou_{thr}"] = {**score.prf(*t), "f1_ci95": score.bootstrap_f1(cnt, score.units_of(fr, G), S["n_boot"], S["seed"])}
            # o 4: mask SAM 3 tren cap trung (IoU box >= 0,5, ghep 1-1) + ti le mask "ca cap"
            mi, wide, nm = [], 0, 0
            for i in imgs:
                pr = [d for d in (s.get((i, c)) or {}).get("dets", [])]
                gg = [a for a in g if a["image_id"] == i]
                nm += len(pr)
                for d in pr:                                       # "ca cap": mask phu >= 90 % theo CHIEU DAI cap (doc hoac ngang)
                    if d["mask_rle"]:
                        mm = decode_rle(d["mask_rle"]).astype(bool)
                        ys, xs = np.nonzero(mm)
                        Hh, Ww = mm.shape
                        if len(xs) and max((xs.max() - xs.min() + 1) / Ww, (ys.max() - ys.min() + 1) / Hh) >= S["whole_cable_frac"]:
                            wide += 1
                if not pr or not gg:
                    continue
                M = np.array([[score.iou(tuple(d["box_xywh"]), tuple(a["bbox"])) for a in gg] for d in pr])
                r_, c_ = linear_sum_assignment(-M)
                for a_, b_ in zip(r_, c_):
                    if M[a_, b_] >= S["iou_main"] and pr[a_]["mask_rle"] and gg[b_].get("mask"):
                        mi.append(_iou_mask(decode_rle(pr[a_]["mask_rle"]).astype(bool), decode_rle(gg[b_]["mask"]).astype(bool)))
            row["sam3"] = {"n_masks": nm, "whole_cable_frac": round(wide / nm, 3) if nm else None,
                           "mask_iou_median_on_matched": round(float(np.median(mi)), 3) if mi else None, "n_matched": len(mi)}
        p05 = (row.get(f"iou_{S['iou_main']}") or {}).get("precision")
        rule = C["decide_rule"]
        if not row["asked"]:
            dec = ("NO", "khong co gold lop nay -> nhanh NO (FID-003)")
        elif row["n_gold"] < rule["min_gold_defects"]:
            dec = ("NO", f"chi {row['n_gold']} vet gold < {rule['min_gold_defects']}")
        elif p05 is None or p05 < rule["min_precision_at_05"]:
            dec = ("NO", f"precision @0,5 = {p05} < {rule['min_precision_at_05']}")
        else:
            dec = ("YES", f"precision @0,5 = {p05:.3f} >= {rule['min_precision_at_05']}")
        out["classes"][c] = row
        out["decide"][c] = {"proposal": dec[0], "why": dec[1]}
    out["aggregate"] = {str(k): score.prf(*v) for k, v in tot.items()}
    out["inputs_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in (RUNS / f"cold_qwen{SFX}.jsonl", RUNS / f"cold_sam{SFX}.jsonl") if p.exists()}
    _write(f"cold_score{SFX}.json", out)
    for c, r in out["classes"].items():
        m = r.get(f"iou_{S['iou_main']}") or {}
        print(f"{c:<14} gold {r['n_gold']:>3} pred {r.get('n_pred', '-'):>4}  P {m.get('precision')}  R {m.get('recall')}  F1 {m.get('f1')}  "
              f"-> {out['decide'][c]['proposal']} ({out['decide'][c]['why']})", flush=True)


BATCH = "s1b001"


def s1_select():
    """o 7: chon 20 anh train_fit (10 anomaly + 10 good nhan khach, seed 40), bo 50 anh ban giao; ghi tham so `pipeline batch`
    (protected = sha256 Gold LineVue + moi anh hold / test + ban giao) -> runs/LVL-EXP-040/s1_batch.json (DONG BANG)."""
    import random
    out = RUNS / "s1_batch.json"
    if out.exists():
        print("lo da chon — giu nguyen", out, flush=True)
        return
    mf = manifest()
    gimgs, _ = gold()
    hand = ROOT / "projects/linevue/handover/handover50_v1.json"
    banned = {i["image_id"] for i in json.loads(hand.read_text(encoding="utf-8"))["items"]} if hand.exists() else set()
    rng = random.Random(C["seed"])
    pick = []
    for lab in ("anomaly", "good"):
        pool = sorted(i for i, r in mf.items() if r["role"] == C["data"]["batch_role"] and r["label"] == lab and i not in banned)
        pick += rng.sample(pool, C["data"]["batch_n_per_label"])
    images = {i: {"sha256": mf[i]["sha256"], "split": mf[i]["split"], "units": [mf[i]["physical_unit_id"]]} for i in sorted(pick)}
    prot_ids = set(gimgs) | {i for i, r in mf.items() if r["split"] in C["data"]["banned"]} | banned
    protected = {"image_sha256": sorted(mf[i]["sha256"] for i in prot_ids if i in mf),
                 "units": sorted({mf[i]["physical_unit_id"] for i in prot_ids if i in mf})}
    RUNS.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"batch_id": BATCH, "images": images, "protected": protected,
                               "paths": {i: str(ROOT / C["data"]["root"] / mf[i]["path"]) for i in images},
                               "sizes": {i: [mf[i]["width"], mf[i]["height"]] for i in images},
                               "client_label": {i: mf[i]["label"] for i in images}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"o 7: {len(images)} anh ({BATCH}) -> {out}; protected {len(protected['image_sha256'])} anh", flush=True)


def s1_models():
    """o 8-9: GOI THAT Qwen (hoi tung lop YES) -> SAM 3 tren 20 anh lo; ghi moi lop 1 tep dinh dang StoredSam3Source
    (header run_id + input_image_hash / mask_status / mask_aabb / mask_rle / sam3_iou_score) cho `pipeline draft`."""
    import numpy as np
    from PIL import Image

    from lvl import sam3_run, vlm_run
    from lvl.geometry import encode_rle
    from collections import defaultdict
    b = json.loads((RUNS / "s1_batch.json").read_text(encoding="utf-8"))
    batch = BATCH2 if SFX else BATCH
    sc = json.loads((HERE / "results/cold_score.json").read_text(encoding="utf-8"))   # quyet dinh o 5 da ghi so (QD 79) — giu nguyen
    yes = [c for c, d in sc["decide"].items() if d["proposal"] == "YES"]
    qf = RUNS / f"s1_qwen{SFX}.jsonl"
    base = defaultdict(list)
    if SFX:
        for r in _jl(RUNS / "s1_qwen.jsonl", lambda r: (r["image_id"], r["class_id"])).values():
            base[r["image_id"]].append(r)
    done = _jl(qf, lambda r: (r["image_id"], r["class_id"]))
    todo = [(i, c) for i in sorted(b["images"]) for c in yes if (i, c) not in done]
    print(f"o 8{SFX}: {len(b['images'])} anh x {len(yes)} lop YES {yes}; con {len(todo)} luot", flush=True)
    if todo:
        model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        tmp = RUNS / "tmp_crop.png"
        try:
            with qf.open("a", encoding="utf-8") as fh:
                for i, c in todo:
                    d = C["classes"][c]
                    t0 = _now()
                    W, H = b["sizes"][i]
                    xr = _cable(base[i], W, H) if SFX else None
                    rec, bx, crop = _ask(vlm_run, model, proc, b["paths"][i],
                                         " ".join(C["prompt_box"].format(name=d["name"], definition=d["definition"]).split()), xr, tmp)
                    rec.update(image_id=i, class_id=c, called_at=t0, crop=crop,
                               boxes_xywh=None if bx is None else [[round(v, 1) for v in x] for x in bx])
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fh.flush()
        finally:
            del model, proc
            vlm_run.release()
    q = _jl(qf, lambda r: (r["image_id"], r["class_id"]))
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    run_id = f"exp040_{batch}_qwen3vl_4b_sam3{SFX}"
    for c in yes:
        rows = [{"type": "header", "run_id": run_id, "model_id": C["models"][0]["hf_id"] + " + facebook/sam3", "called_at": _now()}]
        for i in sorted(b["images"]):
            img = Image.open(b["paths"][i]).convert("RGB")
            for bx in (q.get((i, c)) or {}).get("boxes_xywh") or []:
                x, y, w, h = bx
                if w <= 0 or h <= 0:
                    continue
                o = seg.segment(img, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                ys, xs = np.nonzero(m)
                rows.append({"image_id": i, "input_image_hash": b["images"][i]["sha256"], "mask_status": "valid" if m.any() else "invalid",
                             "mask_aabb": str([float(xs.min()), float(ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1)])
                             if m.any() else "[0, 0, 1, 1]",
                             "mask_rle": str(encode_rle(m)) if m.any() else "None",
                             "sam3_iou_score": str(float(o["scores"][o["chosen_index"]])), "qwen_box": bx})
        p = RUNS / f"s1_preds{SFX}_{c}.jsonl"
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        print(f"o 9: {c}: {len(rows) - 1} mask -> {p}", flush=True)
    files = {c: str(RUNS / f"s1_preds{SFX}_{c}.jsonl") for c in yes}
    (RUNS / f"s1{SFX}_draft.json").write_text(json.dumps({
        "batch_id": batch, "source": {"type": "stored_sam3", "files": files,
                                      "meta": {"model": C["models"][0]["hf_id"] + (" (box, hoi theo lop, cat dai cap + phong x2)" if SFX else
                                                                                     " (box, hoi theo lop)") + " — goi that EXP-040",
                                               "revision": "hf cache",
                                               "prompt_version": "EXP-040 prompt_box (dinh nghia chuyen gia)", "config_hash": hashlib.sha256(
                                                   (HERE / "config.yaml").read_bytes()).hexdigest(), "sam_version": "facebook/sam3"}},
        "inject_rate": 0.10, "inject_kinds": ["shift", "whole_cable", "wrong_class", "fake_negative"], "seed": C["seed"], "trial": False,
        "sizes": b["sizes"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    (RUNS / f"s1{SFX}_push.json").write_text(json.dumps({"batch_id": batch, "image_paths": b["paths"],
                                                          "classes": [x["class_id"] for x in yaml.safe_load(
                                                              (ROOT / "configs/projects/linevue.project.yaml").read_text(encoding="utf-8"))["classes"]]},
                                                         ensure_ascii=False, indent=1), encoding="utf-8")
    (RUNS / f"s1{SFX}_batch_args.json").write_text(json.dumps({"batch_id": batch, "images": b["images"], "protected": b["protected"]},
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tham so: s1{SFX}_batch_args.json, s1{SFX}_draft.json, s1{SFX}_push.json (lo {batch})", flush=True)


BATCH2 = "s1b002"                    # QD 80: cung 20 anh, dau vao cat / phong


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["cold_qwen", "cold_sam", "cold_score", "s1_select", "s1_models"])
    ap.add_argument("--crop", action="store_true", help="QD 80: cat dai cap + phong x2 (tep hau to _crop)")
    a = ap.parse_args()
    if a.crop:
        SFX = "_crop"
    t = time.time()
    {"cold_qwen": cold_qwen, "cold_sam": cold_sam, "cold_score": cold_score, "s1_select": s1_select, "s1_models": s1_models}[a.step]()
    print(f"[{a.step}] {time.time() - t:.0f}s", flush=True)
