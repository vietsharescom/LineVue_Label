"""LVL-EXP-038 — LineVue gold-dev50 (QD 67): nhieu nguon de xuat vet -> SAM 3 mask -> CVAT cho Andy xac minh.
  python scripts/run_exp.py LVL-EXP-038 -- python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/exp038.py --step gpt_crop|proposals|push1
S1 GPT A-box (EXP-037 luu) · S2 GPT tren anh cat cap phong to x2 (moi) · S3-S5 vung nong DINOv2 / PatchCore / AnomalyCLIP (map EXP-031)
· S6 RF-DETR Small (EXP-010 box_s0) · S7 Mask2Former (EXP-010 m2f_s0). Gop (IoU >= 0,5), loc tren cap, toi da 10 / anh.
Dap an = quyet dinh cua Andy; nguon chi la ho so. Khong bao gio train tren 50 anh nay.
@req SRS-CS-002 SRS-CS-004"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E37 = ROOT / "experiments" / "LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH"
sys.path[:0] = [str(ROOT / "src"), str(E37)]
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-038"
PRIO = ["S1", "S2", "S6", "S7", "S3", "S4", "S5"]


def items():
    import exp037
    cm = {}
    for f in ("full", "missing"):
        p = ROOT / f"data/clean/LineVue_v1_cable/cable_map_{f}.csv"
        if p.exists():
            cm.update({r["image_id"]: r for r in csv.DictReader(p.open(encoding="utf-8"))})
    out = []
    for r in exp037.l50():
        c = cm[r["image_id"]]
        out.append({"image_id": r["image_id"], "label": r["label"], "path": str(ROOT / C["data"]["root"] / r["path"]),
                    "crop": json.loads(c["crop_xyxy"]),
                    "mask": str(ROOT / "data/clean/LineVue_v1_cable/mask" / r["label"] / f"{r['image_id']}.png")})
    return out


def cable_mask(it):
    from PIL import Image
    return np.asarray(Image.open(it["mask"]).convert("L")) > 127


def iou(a, b):
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw, ih = min(ax2, bx2) - max(a[0], b[0]), min(ay2, by2) - max(a[1], b[1])
    return 0.0 if iw <= 0 or ih <= 0 else iw * ih / (a[2] * a[3] + b[2] * b[3] - iw * ih)


def _jl(p, key="image_id"):
    return {json.loads(x)[key]: json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()} if p.exists() else {}


# ----------------------------------------------------------------------------- S2 GPT cat cap
def step_gpt_crop(its):
    import base64
    import io
    import time

    from PIL import Image

    import exp037
    import analyze037 as A
    exp037.load_key()
    from openai import OpenAI
    client = OpenAI()
    out = RUNS / "gpt_crop.jsonl"
    done = _jl(out)
    text = exp037.prompt("A-box")
    z = C["s2"]["zoom"]
    with out.open("a", encoding="utf-8") as fh:
        for it in its:
            if it["image_id"] in done:
                continue
            x1, y1, x2, y2 = it["crop"]
            im = Image.open(it["path"]).convert("RGB").crop((x1, y1, x2, y2))
            cw, ch = im.size
            im = im.resize((cw * z, ch * z), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=95)
            tmp = RUNS / "_crop.jpg"
            tmp.write_bytes(buf.getvalue())
            t0 = time.time()
            res = exp037.ask(client, C["s2"]["model"], tmp, text)
            dets = A.parse(res["raw"], cw, ch) or []
            boxes = [[d["box"][0] + x1, d["box"][1] + y1, d["box"][2], d["box"][3]] for d in dets if d["box"]]
            rec = {"image_id": it["image_id"], "crop_xyxy": it["crop"], "zoom": z, **res, "boxes_xywh": boxes,
                   "names": [d["label"] for d in dets if d["box"]], "sec_total": round(time.time() - t0, 2)}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            print(f"S2 {it['image_id'][-26:]} {it['label']:<7} {len(boxes)} box {res['tokens_in']} tok", flush=True)


# ----------------------------------------------------------------------------- S3-S5 vung nong
def map_boxes(m, cab, W, H):
    """map luoi (gh, gw) -> box px: trong cap, o >= phan vi q cua o tren cap, noi vung, toi da k vung theo dinh."""
    from scipy import ndimage

    from lvl import stage0 as s0
    gh, gw = m.shape
    cg = s0.mask_on_grid(cab, (gh, gw)) > C["s35"]["cable_cell_frac"]
    if cg.sum() < 3:
        return []
    thr = np.percentile(m[cg], C["s35"]["percentile"])
    lab, n = ndimage.label((m >= thr) & cg)
    regs = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        regs.append((float(m[ys, xs].max()), xs.min(), ys.min(), xs.max(), ys.max()))
    regs.sort(key=lambda r: -r[0])
    cw, ch = W / gw, H / gh
    return [{"box": [x0 * cw, y0 * ch, (x1 - x0 + 1) * cw, (y1 - y0 + 1) * ch], "score": s} for s, x0, y0, x1, y1 in regs[:C["s35"]["max_regions"]]]


# ----------------------------------------------------------------------------- de xuat + gop + SAM 3
def step_proposals(its):
    import gc

    import torch
    from PIL import Image

    from lvl import sam3_run, stage2_models as sm
    from lvl.geometry import decode_rle, encode_rle
    RUNS.mkdir(parents=True, exist_ok=True)
    raw = {it["image_id"]: [] for it in its}
    # S1
    s37 = _jl(ROOT / "runs/LVL-EXP-037/sam.jsonl", key="key")
    for it in its:
        for d in s37.get(f"L50|{it['image_id']}|A-box|", {"dets": []})["dets"]:
            if d.get("box"):
                raw[it["image_id"]].append({"src": "S1", "box": d["box"], "name": d["label"]})
    # S2
    for i, r in _jl(RUNS / "gpt_crop.jsonl").items():
        for b, n in zip(r["boxes_xywh"], r["names"]):
            raw[i].append({"src": "S2", "box": b, "name": n})
    # S3-S5
    for src, br in (("S3", "dinov2_full"), ("S4", "patchcore"), ("S5", "anomalyclip")):
        z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{br}.npz", allow_pickle=True)
        mp = dict(zip(list(z["ids"]), z["maps"]))
        for it in its:
            cab = cable_mask(it)
            for p in map_boxes(mp[it["image_id"]], cab, cab.shape[1], cab.shape[0]):
                raw[it["image_id"]].append({"src": src, "box": p["box"], "score": round(p["score"], 4)})
    # S6 RF-DETR
    det = sm.RFDetrBox(ROOT / C["s6"]["ckpt"], threshold=C["s6"]["threshold"])
    import rfdetr
    names = list(rfdetr.RFDETR.from_checkpoint(str(ROOT / C["s6"]["ckpt"])).class_names)
    for it in its:
        for b, s, k in sm.nms_boxes(det(sm.load_rgb(it["path"])), 0.5):
            raw[it["image_id"]].append({"src": "S6", "box": list(b), "score": round(s, 4), "name": names[k] if k < len(names) else str(k)})
    del det
    gc.collect(); torch.cuda.empty_cache()                                       # noqa: E702
    # S7 Mask2Former
    mk = sm.Mask2FormerMasks(ROOT / C["s7"]["dir"], input_size=tuple(C["s7"]["size"]), min_score=C["s7"]["min_score"])
    from lvl.masks import bbox_from_mask
    for it in its:
        for s, m in mk(sm.load_rgb(it["path"]))[:C["s7"]["max_per_image"]]:
            b = bbox_from_mask(m)
            if b:
                raw[it["image_id"]].append({"src": "S7", "box": list(b), "score": round(s, 4), "mask_rle": encode_rle(m)})
    del mk
    gc.collect(); torch.cuda.empty_cache()                                       # noqa: E702
    (RUNS / "raw_proposals.json").write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    # gop + loc
    from scipy import ndimage
    merged, stats = {}, {"raw": 0, "off_cable": 0, "too_long": 0, "kept": 0}
    for it in its:
        cab = cable_mask(it)
        dil = ndimage.binary_dilation(cab, iterations=C["merge"]["dilate_px"])
        ys, xs = np.nonzero(cab)
        span = max(xs.max() - xs.min(), ys.max() - ys.min()) if len(xs) else 1
        cands = []
        for p in sorted(raw[it["image_id"]], key=lambda p: PRIO.index(p["src"])):
            stats["raw"] += 1
            x, y, w, h = p["box"]
            H, W = cab.shape
            cx, cy = int(min(W - 1, max(0, x + w / 2))), int(min(H - 1, max(0, y + h / 2)))
            if not dil[cy, cx]:
                stats["off_cable"] += 1
                continue
            if max(w, h) > C["merge"]["max_len_frac"] * span:
                stats["too_long"] += 1
                continue
            for c in cands:
                if iou(c["box"], p["box"]) >= C["merge"]["iou"]:
                    c["sources"].append(p["src"])
                    c["names"] += [p["name"]] if p.get("name") else []
                    break
            else:
                cands.append({"box": p["box"], "rep": p["src"], "sources": [p["src"]], "names": [p["name"]] if p.get("name") else [],
                              "mask_rle": p.get("mask_rle")})
        cands.sort(key=lambda c: (-len(set(c["sources"])), PRIO.index(c["rep"])))
        merged[it["image_id"]] = cands[:C["merge"]["max_per_image"]]
        stats["kept"] += len(merged[it["image_id"]])
    # SAM 3 (box -> mask) cho ung vien khong phai S7
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    out = RUNS / "proposals.jsonl"
    with out.open("w", encoding="utf-8") as fh:
        for it in its:
            img = Image.open(it["path"]).convert("RGB")
            for c in merged[it["image_id"]]:
                if c["rep"] != "S7" or not c["mask_rle"]:
                    x, y, w, h = c["box"]
                    o = seg.segment(img, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                    m = np.asarray(o["mask"], bool)
                    c["mask_rle"] = encode_rle(m) if m.any() else None
                    c["mask_by"] = "sam3"
                else:
                    c["mask_by"] = "m2f"
            fh.write(json.dumps({"image_id": it["image_id"], "label": it["label"], "cands": merged[it["image_id"]]}, ensure_ascii=False) + "\n")
    seg.unload()
    from collections import Counter
    stats["by_rep"] = dict(Counter(c["rep"] for v in merged.values() for c in v))
    stats["by_source_any"] = dict(Counter(s for v in merged.values() for c in v for s in set(c["sources"])))
    stats["raw_by_source"] = dict(Counter(p["src"] for v in raw.values() for p in v))
    stats["images_with_cands"] = sum(1 for v in merged.values() if v)
    (RUNS / "proposals_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))


# ----------------------------------------------------------------------------- CVAT vong 1
def step_push1(its):
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    from lvl.stage1 import cvat_mask_points
    rec_p = RUNS / "cvat_round1.json"
    if rec_p.exists():
        print("task da tao:", json.loads(rec_p.read_text(encoding="utf-8"))["task_id"])
        return
    P = _jl(RUNS / "proposals.jsonl")
    order = sorted(its, key=lambda r: r["image_id"])
    client, org, ver = connect()
    av = [models.AttributeRequest(name="uncertain", mutable=True, input_type="checkbox", default_value="false", values=["false"]),
          models.AttributeRequest(name="so_nguon", mutable=False, input_type="number", default_value="1", values=["1", "10", "1"])]
    labs = [models.PatchedLabelRequest(name="vet", type="any", attributes=av),
            models.PatchedLabelRequest(name="vet_sot", type="rectangle"),
            models.PatchedLabelRequest(name="da_xem", type="tag")]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=C["cvat"]["task_round1"], labels=labs),
                                         resource_type=ResourceType.LOCAL, resources=[r["path"] for r in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    lab = {l.name: l for l in task.get_labels()}
    aid = {a.name: a.id for a in lab["vet"].attributes}
    shapes, prov = [], []
    for f, r in enumerate(order):
        for c in P[r["image_id"]]["cands"]:
            if not c.get("mask_rle"):
                continue
            n = len(set(c["sources"]))
            shapes.append(models.LabeledShapeRequest(type="mask", frame=f, label_id=lab["vet"].id,
                                                     points=cvat_mask_points(decode_rle(c["mask_rle"])),
                                                     attributes=[models.AttributeValRequest(spec_id=aid["uncertain"], value="false"),
                                                                 models.AttributeValRequest(spec_id=aid["so_nguon"], value=str(n))]))
            prov.append({"frame": f, "image_id": r["image_id"], "sources": c["sources"], "rep": c["rep"], "box": c["box"]})
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    rec = {"task_id": task.id, "task_name": task.name, "org": org, "server_version": ver, "frames": [r["image_id"] for r in order],
           "n_shapes": len(shapes), "provenance": prov}
    rec_p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CVAT vong 1:", {k: v for k, v in rec.items() if k not in ("frames", "provenance")})


# ----------------------------------------------------------------------------- CVAT tieng Anh + ma anh trung tinh (Andy #1101, QD 68)
DEFECT_TYPE = ["not_set", "1_strand_break", "2_strand_lifted", "3_strand_gap", "4_dark_bright_streak", "5_foreign_material",
               "6_deformation", "7_pit_hole", "8_raised_rough", "light_dirt", "light_scratch", "discoloration", "other"]   # = rubric r2a LOAI_VET, dich + 7_pit_hole (Andy #1105) + 8_raised_rough (#1106)


def step_push_en(its):
    """Task CVAT tieng Anh: anh doi ten G001.. (khong lo nhan khach qua ten tep, FID-014 R6), bang anh xa ngoai CVAT."""
    import shutil

    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType
    from PIL import Image

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    from lvl.stage1 import cvat_mask_points
    rec_p = RUNS / "cvat_gold_en.json"
    if rec_p.exists():
        print("task da tao:", json.loads(rec_p.read_text(encoding="utf-8"))["task_id"])
        return
    P = _jl(RUNS / "proposals.jsonl")
    rng = np.random.default_rng(C["seed"])
    order = [its[k] for k in rng.permutation(len(its))]          # xao (khong theo nhan / ten)
    d = RUNS / "gold_en_images"
    d.mkdir(parents=True, exist_ok=True)
    rows, paths = [], []
    for k, r in enumerate(order, 1):
        code = f"G{k:03d}"
        dst = d / f"{code}.jpg"
        Image.open(r["path"]).convert("RGB").save(dst, quality=100)   # luu lai -> khong EXIF, khong ten goc
        rows.append({"code": code, "image_id": r["image_id"], "client_label": r["label"]})
        paths.append(str(dst))
    client, org, ver = connect()
    A = lambda n, t, v: models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=v[0], values=v)  # noqa: E731
    labs = [models.PatchedLabelRequest(name="defect", type="any", attributes=[
                A("defect_type", "select", DEFECT_TYPE), A("uncertain", "checkbox", ["false"]), A("note", "text", [""]),
                models.AttributeRequest(name="n_sources", mutable=False, input_type="number", default_value="1", values=["1", "10", "1"])]),
            models.PatchedLabelRequest(name="missed_defect", type="rectangle", attributes=[
                A("defect_type", "select", DEFECT_TYPE), A("note", "text", [""])]),
            models.PatchedLabelRequest(name="verdict", type="tag", attributes=[
                A("decision", "select", ["not_set", "Good", "Anomaly", "Uncertain"]),
                A("uncertain_code", "select", ["-", "U1_blurry", "U2_borderline", "U3_too_small", "U5_other"]),
                A("reason", "text", [""])])]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=C["cvat"]["task_gold_en"], labels=labs),
                                         resource_type=ResourceType.LOCAL, resources=paths,
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    lab = {l.name: l for l in task.get_labels()}
    aid = {a.name: a.id for a in lab["defect"].attributes}
    shapes, prov = [], []
    for f, r in enumerate(order):
        for c in P[r["image_id"]]["cands"]:
            if not c.get("mask_rle"):
                continue
            shapes.append(models.LabeledShapeRequest(type="mask", frame=f, label_id=lab["defect"].id,
                                                     points=cvat_mask_points(decode_rle(c["mask_rle"])),
                                                     attributes=[models.AttributeValRequest(spec_id=aid["defect_type"], value="not_set"),
                                                                 models.AttributeValRequest(spec_id=aid["uncertain"], value="false"),
                                                                 models.AttributeValRequest(spec_id=aid["n_sources"], value=str(len(set(c["sources"]))))]))
            prov.append({"frame": f, "code": rows[f]["code"], "image_id": r["image_id"], "sources": c["sources"], "rep": c["rep"], "box": c["box"]})
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    with (RUNS / "gold_en_map.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["frame", "code", "image_id", "client_label"])
        w.writeheader()
        for f, r in enumerate(rows):
            w.writerow({"frame": f, **r})
    rec = {"task_id": task.id, "task_name": task.name, "org": org, "server_version": ver, "n_frames": len(order), "n_shapes": len(shapes),
           "map": "runs/LVL-EXP-038/gold_en_map.csv", "provenance": prov}
    rec_p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CVAT gold EN:", {k: v for k, v in rec.items() if k != "provenance"})


# ----------------------------------------------------------------------------- dong bang Gold LineVue (QD 68 / 69)
GOLD_DIR = ROOT / "projects/linevue/gold_linevue"
HYDRO7 = ["spaced_strand", "deposit", "broken_strand", "long_scratch", "crushed", "welded_strand", "bent_strand", "other"]


def _gold_from_cvat(its):
    """Doc task 33 -> (anns, verdicts). Vet = moi shape khong phai candidate / tag; mask tu CVAT (mask / polygon / rectangle)."""
    from PIL import Image, ImageDraw

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    from lvl.masks import bbox_from_mask, canonical_rle
    from lvl.stage1 import cvat_points_mask
    rec = json.loads((RUNS / "cvat_gold_en.json").read_text(encoding="utf-8"))
    mp = {int(r["frame"]): r for r in csv.DictReader((RUNS / "gold_en_map.csv").open(encoding="utf-8"))}
    byid = {it["image_id"]: it for it in its}
    P = _jl(RUNS / "proposals.jsonl")
    client, _, _ = connect()
    task = client.tasks.retrieve(rec["task_id"])
    labs = {l.id: l for l in task.get_labels()}
    spec = {a.id: a.name for l in labs.values() for a in l.attributes}
    ann = task.get_annotations()
    anns, verdict = [], {}
    for g in ann.tags:
        if labs[g.label_id].name == "verdict":
            av = {spec.get(a.spec_id): a.value for a in g.attributes}
            verdict[g.frame] = {"decision": av.get("decision"), "uncertain_code": av.get("uncertain_code"), "reason": av.get("reason", "")}
    bad = []
    for s in ann.shapes:
        name = labs[s.label_id].name
        f = s.frame
        iid = mp[f]["image_id"]
        W, H = Image.open(byid[iid]["path"]).size
        if name == "candidate":
            bad.append((mp[f]["code"], "candidate con"))
            continue
        t = str(s.type).split(".")[-1].lower()
        if t == "mask":
            m = cvat_points_mask(s.points, H, W).astype(bool)
        else:
            im = Image.new("L", (W, H), 0)
            pts = list(s.points)
            if t == "rectangle":
                ImageDraw.Draw(im).rectangle(pts[:4], fill=1)
            else:
                ImageDraw.Draw(im).polygon(list(zip(pts[0::2], pts[1::2])), fill=1)
            m = np.asarray(im, bool)
        if not m.any():
            bad.append((mp[f]["code"], f"{name} mask rong"))
            continue
        av = {spec.get(a.spec_id): a.value for a in s.attributes}
        best, src = 0.0, None
        for c in P[iid]["cands"]:
            if c.get("mask_rle"):
                cm = decode_rle(c["mask_rle"]).astype(bool)
                u = (m | cm).sum()
                v = (m & cm).sum() / u if u else 0.0
                if v > best:
                    best, src = v, c
        anns.append({"image_id": iid, "code": mp[f]["code"], "class_id": "missed_defect" if name == "missed_defect" else name,
                     "bbox": list(bbox_from_mask(m)), "box_source": "derived_from_mask", "mask": canonical_rle(m),
                     "uncertain": av.get("uncertain") == "true", "note": av.get("note", ""), "shape_type": t,
                     "provenance": {"from_candidate": bool(best >= 0.5), "candidate_iou": round(float(best), 3),
                                    "candidate_sources": sorted(set(src["sources"])) if src and best >= 0.5 else [],
                                    "added_by_reviewer": bool(best < 0.5)}})
    return anns, verdict, bad, mp


def step_freeze(its):
    import datetime

    from lvl import gold
    from lvl.store import sha256_file
    anns, verdict, bad, mp = _gold_from_cvat(its)
    if bad:
        raise SystemExit(f"chua dong bang duoc: {bad}")
    byid = {it["image_id"]: it for it in its}
    with_def = {a["image_id"] for a in anns}
    images, rows = {}, []
    for f, r in sorted(mp.items()):
        iid = r["image_id"]
        v = verdict.get(f, {})
        if v.get("decision") in ("Good", "Uncertain"):
            andy = v["decision"]
        elif iid in with_def:
            andy = "Anomaly"                          # luat Andy #1121: co vet = Anomaly
        else:
            raise SystemExit(f"{r['code']}: khong vet, khong verdict — chua xem")
        if andy == "Good" and iid in with_def:
            raise SystemExit(f"{r['code']}: verdict Good nhung con vet")
        images[iid] = sha256_file(byid[iid]["path"])
        rows.append({"image_id": iid, "code": r["code"], "client_label": r["client_label"], "andy_label": andy,
                     "verdict_tag": v.get("decision"), "n_defects": sum(1 for a in anns if a["image_id"] == iid)})
    base = GOLD_DIR
    n = 1 + max([int(p.name[1:]) for p in base.glob("v*") if p.name[1:].isdigit()] or [0])
    vdir = base / f"v{n}"
    json.dumps(anns)                                   # kiem serialize truoc khi tao thu muc
    vdir.mkdir(parents=True, exist_ok=False)
    from collections import Counter
    (vdir / "annotations.json").write_text(json.dumps({"annotations": anns}, ensure_ascii=False), encoding="utf-8")
    (vdir / "images.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    man = {"name": "Gold LineVue", "gold_version": n, "gold_role": "validation (FID-009 ②)", "decisions": ["QD 67", "QD 68", "QD 69"],
           "source": "AI de xuat (GPT S1 / S2, vung nong DINOv2 / PatchCore / AnomalyCLIP) + SAM 3 mask; Andy xac minh (CVAT task 33)",
           "annotator": "Andy Phan", "frozen_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "do_not_train": True, "classes": HYDRO7 + ["missed_defect"],
           "class_definitions": "7 lop Hydro = dinh nghia chuyen gia CableInspect-AD Table S1 (EXP-037 §2b); other = vet dac biet LineVue, xem note",
           "verdict_rule": "tag Good cho anh sach; anh co >= 1 vet = Anomaly (Andy #1121); Uncertain neu tag",
           "annotation_hash": gold.annotation_hash(anns), "dataset_manifest_hash": gold.dataset_manifest_hash(images), "images": images,
           "n_images": len(rows), "n_annotations": len(anns), "by_class": dict(Counter(a["class_id"] for a in anns)),
           "andy_label": dict(Counter(r["andy_label"] for r in rows)),
           "client_vs_andy": dict(Counter(f"{r['client_label']}->{r['andy_label']}" for r in rows)),
           "provenance": {"from_candidate": sum(a["provenance"]["from_candidate"] for a in anns),
                          "added_by_reviewer": sum(a["provenance"]["added_by_reviewer"] for a in anns)},
           "review": "chua xem lai 15 % (Andy #1124 'ok' dong bang ngay)",
           "limitations": ["50 anh train_dev da qua GPT / Qwen (EXP-017 / 036 / 037) va len hinh bao cao",
                           "1 nguoi xac minh, chua xem lai 15 %", "mask phan lon tu SAM 3 theo box ung vien (Andy #1110: chua bo sat)"]}
    (vdir / "gold_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: man[k] for k in ("gold_version", "n_images", "n_annotations", "by_class", "andy_label", "client_vs_andy",
                                           "provenance", "annotation_hash")}, ensure_ascii=False))


def step_score(its):
    """Cham nguoc tren Gold LineVue v moi nhat: cap anh (nhan Andy) + theo vet (box IoU 0,3 tu mask; mask IoU)."""
    from scipy.optimize import linear_sum_assignment

    import analyze037 as A
    from lvl.geometry import decode_rle
    from lvl.masks import bbox_from_mask
    vd = sorted(GOLD_DIR.glob("v*"), key=lambda p: int(p.name[1:]))[-1]
    G = json.loads((vd / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    rows = {r["image_id"]: r for r in json.loads((vd / "images.json").read_text(encoding="utf-8"))}
    gold_by = {}
    for a in G:
        gold_by.setdefault(a["image_id"], []).append({"box": a["bbox"], "mask": decode_rle(a["mask"]).astype(bool)})
    byid = {it["image_id"]: it for it in its}
    g37 = A.gpt_rows()
    s37 = _jl(ROOT / "runs/LVL-EXP-037/sam.jsonl", key="key")
    q36 = _jl(ROOT / "runs/LVL-EXP-036/sam.jsonl")
    s2 = _jl(RUNS / "gpt_crop.jsonl")

    def preds(src, iid):
        if src in ("GPT A-box", "GPT A-point"):
            arm = src.split()[1]
            return [{"box": d.get("box") or (list(bbox_from_mask(decode_rle(d["mask_rle"]))) if d.get("mask_rle") else None),
                     "mask": decode_rle(d["mask_rle"]).astype(bool) if d.get("mask_rle") else None}
                    for d in s37.get(f"L50|{iid}|{arm}|", {"dets": []})["dets"]]
        if src == "GPT R (lap A-box, khong mask)":
            W, H = A.img_size(byid[iid]["path"])
            r = g37.get(f"L50|{iid}|R|")
            return [{"box": d["box"], "mask": None} for d in (A.parse(r["raw"], W, H) or []) if d.get("box")] if r else []
        if src == "GPT cat cap x2 (S2, khong mask)":
            return [{"box": b, "mask": None} for b in s2.get(iid, {}).get("boxes_xywh", [])]
        if src == "Qwen3-VL-4B (EXP-036, 20 anh)":
            if iid not in q36:
                return None
            return [{"box": d["box_xywh"], "mask": decode_rle(d["mask_rle"]).astype(bool) if d.get("mask_rle") else None} for d in q36[iid]["dets"]]

    out = {}
    for src in ("GPT A-box", "GPT A-point", "GPT R (lap A-box, khong mask)", "GPT cat cap x2 (S2, khong mask)", "Qwen3-VL-4B (EXP-036, 20 anh)"):
        tp = fp = fn = 0
        img = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
        mious, n_img = [], 0
        for iid, row in rows.items():
            P = preds(src, iid)
            if P is None:
                continue
            P = [p for p in P if p["box"]]
            n_img += 1
            gs = gold_by.get(iid, [])
            pos, flag = row["andy_label"] == "Anomaly", bool(P)
            img["TP" if pos and flag else "FP" if flag else "FN" if pos else "TN"] += 1
            if P and gs:
                M = np.array([[A.iou(p["box"], g["box"]) for g in gs] for p in P])
                ri, ci = linear_sum_assignment(-M)
                hit = [(i, j) for i, j in zip(ri, ci) if M[i, j] >= 0.3]
            else:
                hit = []
            tp += len(hit)
            fp += len(P) - len(hit)
            fn += len(gs) - len(hit)
            for g in gs:
                cand = [p["mask"] for p in P if p["mask"] is not None]
                if any(p["mask"] is not None for p in P) or not P:
                    mious.append(max([float((g["mask"] & m).sum() / max(1, (g["mask"] | m).sum())) for m in cand] or [0.0]))
        Pp = tp / (tp + fp) if tp + fp else 0.0
        Rr = tp / (tp + fn) if tp + fn else 0.0
        out[src] = {"n_images": n_img, "image_level_vs_andy": img,
                    "image_P": round(img["TP"] / max(1, img["TP"] + img["FP"]), 3), "image_R": round(img["TP"] / max(1, img["TP"] + img["FN"]), 3),
                    "defect_TP": tp, "defect_FP": fp, "defect_FN": fn, "defect_P": round(Pp, 3), "defect_R": round(Rr, 3),
                    "defect_F1": round(2 * Pp * Rr / (Pp + Rr), 3) if Pp + Rr else 0.0,
                    "mask_mIoU_gold": round(float(np.mean(mious)), 3) if mious and "khong mask" not in src else None}
    res = {"gold": str(vd.relative_to(ROOT)), "iou_box": 0.3, "note": "vet Gold phan lon tu ung vien S1–S5 -> GPT duoc loi (vong tron); xem provenance",
           "scores": out}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "score_gold_v1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in out.items():
        print(k, v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", required=True, choices=["gpt_crop", "proposals", "push1", "push_en", "freeze", "score"])
    a = ap.parse_args()
    RUNS.mkdir(parents=True, exist_ok=True)
    its = items()
    print(f"{len(its)} anh", flush=True)
    {"gpt_crop": step_gpt_crop, "proposals": step_proposals, "push1": step_push1, "push_en": step_push_en,
     "freeze": step_freeze, "score": step_score}[a.step](its)


if __name__ == "__main__":
    main()
