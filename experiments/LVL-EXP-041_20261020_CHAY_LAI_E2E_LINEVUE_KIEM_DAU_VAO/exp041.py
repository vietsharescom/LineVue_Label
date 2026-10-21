"""LVL-EXP-041 (README v1.0 APPROVED, QD 85) — chay lai co kiem dau vao. Chang 1 (toi diem dung 1, README §7 buoc 2):
  roles_dev : ghi vai tro gold_dev cho gold_andy vao so linevue (FID-008 Q11 = su kien ngoai le tren phep chia v4)   [CPU]
  audit_set : chon bo audit K9 co dinh tu gold_andy (5-7 anh) + ke hoach o cat (prep.plan, K5 truoc)                [CPU]
  qwen      : Qwen3-VL-4B, 1 cau hoi mo / o cat (GP1 + GP2), phong 1 lan toi co thiet ke, K5 tren resized_wh that   [GPU]
  sam       : region.postprocess (loc ca cap, NMS, merged_from) -> SAM 3 tren O CAT (box quy ve toa do o)          [GPU]
  k9        : day task CVAT thu (local) -> doc lai -> audit.check (box <= 2 px, mask IoU >= 0,99) + hinh chong lop  [CPU+CVAT]
  python scripts/run_exp.py LVL-EXP-041 -- python experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/exp041.py <buoc>"""
import argparse
import csv
import hashlib
import json
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-041"
RES, FIGS = HERE / "results", HERE / "figs"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", p, flush=True)


def _jl(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def manifest():
    return {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}


def gold_dev():
    gd = ROOT / C["data"]["gold_dev"]["dir"]
    man = json.loads((gd / "gold_manifest.json").read_text(encoding="utf-8"))
    if man["annotation_hash"] != C["data"]["gold_dev"]["hash"]:
        raise SystemExit("gold_andy hash khac config — dung")
    ann = json.loads((gd / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    imgs = json.loads((gd / "images.json").read_text(encoding="utf-8"))
    imgs = imgs if isinstance(imgs, dict) else {x["image_id"]: x for x in imgs}
    return man, ann, {k: v.get("andy_label") for k, v in imgs.items()}


def cable_boxes():
    out = {}
    with (ROOT / C["data"]["cable_map"]).open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["image_id"]] = (json.loads(r["crop_xyxy"]) if r["crop_xyxy"] else None, r["flags"])
    return out


def plan_of(iid, mf, cb):
    from lvl import prep
    box, flags = cb.get(iid, (None, "khong co trong cable_map"))
    return prep.plan((mf[iid]["width"], mf[iid]["height"]), C["prep"], mask_xyxy=box, mask_flags=flags)


# ------------------------------------------------------------------ CPU
def roles_dev():
    from lvl.pipeline import open_project
    pl = open_project(C["project"])
    man, ann, _ = gold_dev()
    mf = manifest()
    r = pl.set_roles("gold_dev", C["data"]["gold_dev"]["version"], {i: mf[i]["sha256"] for i in man["images"]},
                     {i: mf[i]["physical_unit_id"] for i in man["images"]}, C["by"],
                     "gold_andy = gold_dev (QD 82 Q11: su kien ngoai le tren phep chia v4; EXP-041)",
                     split_version=C["data"]["split_version"])
    print(json.dumps(r, ensure_ascii=False), flush=True)


def audit_set():
    from lvl import audit
    man, ann, labels = gold_dev()
    mf, cb = manifest(), cable_boxes()
    plans = {i: plan_of(i, mf, cb) for i in man["images"]}
    s = audit.select_set([{"image_id": a["image_id"], "bbox": a["bbox"]} for a in ann], labels,
                         lambda i: [tuple(t["tile"]) for t in plans[i]["tiles"]])
    s["plans"] = {p["image_id"]: plans[p["image_id"]] for p in s["images"]}
    s["prep"] = C["prep"]
    _write(RUNS / "audit_set.json", s)
    for p in s["images"]:
        t = s["plans"][p["image_id"]]["tiles"]
        print(f"{p['kind']:<10} {p['image_id'][-45:]}  {len(t)} o, px/token {[x['px_per_token'] for x in t]}", flush=True)
    if s["missing"]:
        print("THIEU loai:", s["missing"], flush=True)


# ------------------------------------------------------------------ GPU
def qwen():
    from PIL import Image

    from lvl import prep, region, vlm_run
    s = json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))
    mf = manifest()
    out = RUNS / "qwen_audit.jsonl"
    done = {(r["image_id"], r["tile_index"]) for r in _jl(out)}
    prompt = region.build_prompt(C["negatives"])
    run_id = uuid.uuid4().hex[:12]
    model, proc, load_s = vlm_run.load(C, C["models"][0]["key"])
    tmp = RUNS / "tmp_tile.png"
    try:
        with out.open("a", encoding="utf-8") as fh:
            for p in s["images"]:
                iid = p["image_id"]
                im = Image.open(ROOT / C["data"]["root"] / mf[iid]["path"]).convert("RGB")
                for k, t in enumerate(s["plans"][iid]["tiles"]):
                    if (iid, k) in done:
                        continue
                    x0, y0, x1, y1 = t["tile"]
                    im.crop((x0, y0, x1, y1)).resize(tuple(t["design_wh"]), Image.BICUBIC).save(tmp)   # 1 lan noi suy
                    t0 = _now()
                    rec = vlm_run.ask(model, proc, tmp, prompt, C["generation"])
                    prep.check_k5(t["design_wh"], rec["resized_wh"])                                    # cong K5 that
                    fh.write(json.dumps({"image_id": iid, "tile_index": k, "tile": t["tile"], "design_wh": t["design_wh"],
                                         "rec": rec, "run_id": run_id, "called_at": t0, "model": C["models"][0]["hf_id"],
                                         "prompt_sha256": _sha(prompt), "prep_sha256": s["plans"][iid]["prep_hash"]},
                                        ensure_ascii=False) + "\n")
                    fh.flush()
                    print(f"{iid[-30:]} o{k} {rec['resized_wh']} {rec['sec']}s {rec['vram_peak_mb']}MB -> {rec['raw'][:80]!r}",
                          flush=True)
    finally:
        del model, proc
        vlm_run.release()


def sam():
    import numpy as np
    from PIL import Image

    from lvl import prep, region, sam3_run
    from lvl.geometry import encode_rle
    s = json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))
    mf = manifest()
    rows = _jl(RUNS / "qwen_audit.jsonl")
    by = {}
    for r in rows:
        by.setdefault(r["image_id"], []).append(r)
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    out = []
    for p in s["images"]:
        iid = p["image_id"]
        im = Image.open(ROOT / C["data"]["root"] / mf[iid]["path"]).convert("RGB")
        W, H = im.size
        tiles = [r for r in sorted(by.get(iid, []), key=lambda r: r["tile_index"])]
        pp = region.postprocess(iid, [{"tile": r["tile"], "design_wh": r["design_wh"], "rec": r["rec"], "run_id": r["run_id"]}
                                      for r in tiles], whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"])
        dets = []
        for b in pp["boxes"]:
            t = tiles[b["merged_from"][0]["tile"]]["tile"]
            xyxy = prep.image_to_tile(b["box"], t)
            crop = im.crop(tuple(t))
            o = seg.segment(crop, [{"type": "box", "xyxy": xyxy}])[0]
            full = region.paste_tile_mask(np.asarray(o["mask"], bool), tuple(t), W, H)
            dets.append({"box": b["box"], "merged_from": b["merged_from"], "sam_input": [t, xyxy],
                         "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4),
                         "squash_ratio": round((1008 / (t[2] - t[0])) / (1008 / (t[3] - t[1])), 3),
                         "mask_rle": encode_rle(full) if full.any() else None})
        out.append({"image_id": iid, "counts": pp["counts"], "filtered": [f["box"] for f in pp["filtered"]], "dets": dets})
        print(f"{iid[-30:]} {pp['counts']} -> {len(dets)} mask", flush=True)
    _write(RUNS / "sam_audit.json", {"segmenter": C["segmenter"], "images": out, "at": _now()})


# ------------------------------------------------------------------ K9
def k9():
    import numpy as np
    from PIL import Image

    from lvl import audit, stage1
    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    s = json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))
    sa = json.loads((RUNS / "sam_audit.json").read_text(encoding="utf-8"))
    mf = manifest()
    _, ann, _ = gold_dev()
    order = [p["image_id"] for p in s["images"]]
    frame_of = {i: k for k, i in enumerate(order)}
    drafts = [{"image_id": im["image_id"], "class_id": stage1.REGION, "box": d["box"], "mask_rle": d["mask_rle"],
               "annotation_id": f"k9-{im['image_id'][-12:]}-{k}"}
              for im in sa["images"] for k, d in enumerate(im["dets"]) if d["mask_rle"]]
    shapes = stage1.cvat_shapes(drafts, frame_of)
    client, org, ver = connect()
    name = f"{C['audit']['cvat_task']}-{time.strftime('%H%M%S')}"
    rec = stage1.push_task(client, name, [ROOT / C["data"]["root"] / mf[i]["path"] for i in order], [], shapes)
    got = stage1.pull_task(client, rec["task_id"])
    back = {}
    for sh in got["shapes"]:
        aid = sh["attributes"].get("annotation_id")
        iid = order[sh["frame"]]
        back[aid] = stage1.cvat_points_mask(sh["points"], mf[iid]["height"], mf[iid]["width"]) if sh["type"] == "mask" else None
    res = {}
    FIGS.mkdir(exist_ok=True)
    for im in sa["images"]:
        iid = im["image_id"]
        ds = [d for d in im["dets"] if d["mask_rle"]]
        aids = [f"k9-{iid[-12:]}-{k}" for k, d in enumerate(im["dets"]) if d["mask_rle"]]
        layers = {"qwen_raw": [d["box"] for d in im["dets"]] + im["filtered"], "after_filter": [d["box"] for d in ds],
                  "sam_input": [tuple(d["sam_input"]) for d in ds],
                  "sam_mask": [decode_rle(d["mask_rle"]).astype(bool) for d in ds],
                  "cvat_readback": [back.get(a) if back.get(a) is not None else np.zeros(1, bool) for a in aids],
                  "tiles": [t["tile"] for t in s["plans"][iid]["tiles"]]}
        try:
            chk = audit.check({k: [(tuple(x[0]), x[1]) for x in v] if k == "sam_input" else v for k, v in layers.items()}, None)
            res[iid] = {"ok": True, **chk}
        except audit.AuditError as e:
            res[iid] = {"ok": False, "error": str(e)}
        img = np.asarray(Image.open(ROOT / C["data"]["root"] / mf[iid]["path"]).convert("RGB"))
        kind = next(p["kind"] for p in s["images"] if p["image_id"] == iid)
        audit.render(img, layers, [a["bbox"] for a in ann if a["image_id"] == iid], FIGS / f"k9_{kind}_{iid[-20:]}.png",
                     title=f"K9 {kind} · {iid[-40:]} · {res[iid]}")
    _write(RES / "k9.json", {"cvat_task_id": rec["task_id"], "cvat_task": name, "cvat_server": ver, "org": org,
                             "audit_set_sha256": s["set_sha256"], "results": res,
                             "all_ok": all(v["ok"] for v in res.values()), "at": _now()})


def k9_fig():
    """CT-051 (Andy #1300 "chon a"): ve lai hinh K9 du lop, phong vao dai cap — KHONG GPU, KHONG push CVAT. Doc lai
    qwen_audit.jsonl (box tho TRUOC NMS = moi merged_from) + sam_audit.json + task CVAT trong k9.json (chi pull).
    Hinh moi figs/k9v2_*.png (giu hinh cu); kiem lai audit.check, so phai trung k9.json."""
    import numpy as np
    from PIL import Image

    from lvl import audit, prep, region, stage1
    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    s = json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))
    sa = json.loads((RUNS / "sam_audit.json").read_text(encoding="utf-8"))
    k9r = json.loads((RES / "k9.json").read_text(encoding="utf-8"))
    mf = manifest()
    _, ann, _ = gold_dev()
    order = [p["image_id"] for p in s["images"]]
    by = {}
    for r in _jl(RUNS / "qwen_audit.jsonl"):
        by.setdefault(r["image_id"], []).append(r)
    client, _, _ = connect()
    got = stage1.pull_task(client, k9r["cvat_task_id"])
    back = {}
    for sh in got["shapes"]:
        iid = order[sh["frame"]]
        if sh["type"] == "mask":
            back[sh["attributes"].get("annotation_id")] = stage1.cvat_points_mask(sh["points"], mf[iid]["height"],
                                                                                 mf[iid]["width"])
    out = {}
    for im in sa["images"]:
        iid = im["image_id"]
        tiles = sorted(by.get(iid, []), key=lambda r: r["tile_index"])
        pp = region.postprocess(iid, [{"tile": r["tile"], "design_wh": r["design_wh"], "rec": r["rec"], "run_id": r["run_id"]}
                                      for r in tiles], whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"])
        raw = []
        for b in pp["boxes"]:
            for src in b["merged_from"]:
                g = prep.tile_to_image(src["tile_box_rel1000"], tiles[src["tile"]]["tile"])
                raw.append([round(v, 2) for v in g])
        ds = [d for d in im["dets"] if d["mask_rle"]]
        aids = [f"k9-{iid[-12:]}-{k}" for k, d in enumerate(im["dets"]) if d["mask_rle"]]
        layers = {"qwen_raw": raw, "filtered": [f["box"] for f in pp["filtered"]], "after_filter": [d["box"] for d in ds],
                  "sam_input": [(tuple(d["sam_input"][0]), d["sam_input"][1]) for d in ds],
                  "sam_mask": [decode_rle(d["mask_rle"]).astype(bool) for d in ds],
                  "cvat_readback": [back[a] if a in back else np.zeros(1, bool) for a in aids],
                  "tiles": [t["tile"] for t in s["plans"][iid]["tiles"]]}
        try:
            chk = {"ok": True, **audit.check(layers, None)}
        except audit.AuditError as e:
            chk = {"ok": False, "error": str(e)}
        gold = [(a["bbox"], f"{a['class_id']} ({a['code']})" + (" ?" if a.get("uncertain") else ""))
                for a in ann if a["image_id"] == iid]
        img = np.asarray(Image.open(ROOT / C["data"]["root"] / mf[iid]["path"]).convert("RGB"))
        kind = next(p["kind"] for p in s["images"] if p["image_id"] == iid)
        H, W = img.shape[:2]
        c = pp["counts"]
        title = (f"K9 {kind} · {iid[-40:]} · Qwen thô {c['raw']} (box cả ô lọc {c['filtered_whole']}, không đọc được "
                 f"{c['unreadable']} ô) → sau NMS {c['after_nms']} · SAM 3 {len(ds)} mask · CVAT {sum(a in back for a in aids)}"
                 f" · gold {len(gold)} · lệch box {chk.get('max_box_dev_px')} px · IoU mask CVAT {chk.get('min_mask_iou')}")
        audit.render_panels(img, layers, gold, FIGS / f"k9v2_{kind}_{iid[-20:]}.png", title=title,
                            view=audit.view_box(layers["tiles"], W, H), region_name="vung_nghi")
        out[iid] = {"kind": kind, **chk, "counts": c, "raw_pre_nms": len(raw), "gold": len(gold)}
        print(f"{kind:<10} {iid[-30:]} {out[iid]}", flush=True)
    same = all(out[i]["ok"] == k9r["results"][i]["ok"] and out[i].get("max_box_dev_px") == k9r["results"][i]["max_box_dev_px"]
               and out[i].get("min_mask_iou") == k9r["results"][i]["min_mask_iou"] for i in out)
    print("trung k9.json:", same, flush=True)
    if not same:
        raise SystemExit("so kiem lai KHAC k9.json — dung, bao Andy")


# ------------------------------------------------------------------ Thang A0-A4 (README §7 buoc 3 -> diem dung 2)
# Moi bac chi doi 1 yeu to; cung 50 anh gold_dev, cung gold_andy v1 nguyen trang (QD 86), cung region_score.score.
#   A0 EXP-040 nguyen khung, hoi 5 lop, SAM 3 ca khung        (du doan da luu: cold_qwen / cold_sam)
#   A1 EXP-040 cat hop bao box Qwen + "x2" (thuc ~x1,6)      (du doan da luu: cold_qwen_crop / cold_sam_crop)
#   A2 = A1 nhung 1 cau hoi mo + loc ca cap + NMS            [GPU] SAM 3 ca khung
#   A3 = A2 nhung cat theo mask cap + 3 o + zoom thiet ke    [GPU] SAM 3 ca khung
#   A4 = A3 nhung SAM 3 tren o cat                           [GPU]
E40 = ROOT / "runs" / "LVL-EXP-040"
A2_ZOOM = 2                                    # nhu exp040.ZOOM (cat cu)


class _LazyMask:
    """Mask RLE giai ma khi region_score goi np.asarray (tranh giu ~400 mask 1080x1920 trong RAM)."""

    def __init__(self, rle):
        self.rle = rle

    def __array__(self, dtype=None, copy=None):
        from lvl.geometry import decode_rle
        m = decode_rle(self.rle).astype(bool)
        return m if dtype is None else m.astype(dtype)


def _a2_tile(iid, mf, crop_rows):
    """Dai cap cu cua EXP-040 (cung x0 / x1 moi lop, tu cold_qwen_crop); khong co -> nguyen khung, khong phong."""
    W, H = mf[iid]["width"], mf[iid]["height"]
    cr = next((r["crop"] for r in crop_rows.get(iid, []) if r.get("crop")), None)
    if cr is None:
        return (0, 0, W, H), (W, H)
    return (cr["x0"], 0, cr["x1"], H), ((cr["x1"] - cr["x0"]) * A2_ZOOM, H * A2_ZOOM)


def ladder_gpu():
    """A2 / A3 Qwen (1 cau hoi mo) -> SAM 3 (A2, A3 ca khung; A4 tren o). Ghi tiep duoc (resume)."""
    import numpy as np
    from PIL import Image

    from lvl import prep, region, sam3_run, vlm_run
    from lvl.geometry import encode_rle
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    crop_rows = {}
    for r in _jl(E40 / "cold_qwen_crop.jsonl"):
        crop_rows.setdefault(r["image_id"], []).append(r)
    prompt = region.build_prompt(C["negatives"])
    q2, q3, sm = RUNS / "ladder_a2_qwen.jsonl", RUNS / "ladder_a3_qwen.jsonl", RUNS / "ladder_sam.jsonl"
    d2 = {r["image_id"] for r in _jl(q2)}
    d3 = {(r["image_id"], r["tile_index"]) for r in _jl(q3)}
    plans = {i: plan_of(i, mf, cb) for i in ims}
    todo2 = [i for i in ims if i not in d2]
    todo3 = [(i, k) for i in ims for k in range(len(plans[i]["tiles"])) if (i, k) not in d3]
    print(f"ladder Qwen: A2 con {len(todo2)} / {len(ims)} anh · A3 con {len(todo3)} o", flush=True)
    if todo2 or todo3:
        run_id = uuid.uuid4().hex[:12]
        model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        tmp = RUNS / "tmp_tile.png"
        try:
            with q2.open("a", encoding="utf-8") as fh:
                for n, i in enumerate(todo2):
                    tile, dwh = _a2_tile(i, mf, crop_rows)
                    im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
                    im.crop(tile).resize(dwh).save(tmp)                # nhu exp040._ask (resize mac dinh)
                    t0 = _now()
                    rec = vlm_run.ask(model, proc, tmp, prompt, C["generation"])
                    fh.write(json.dumps({"image_id": i, "tile_index": 0, "tile": list(tile), "design_wh": list(dwh), "rec": rec,
                                         "run_id": run_id, "called_at": t0, "prompt_sha256": _sha(prompt)},
                                        ensure_ascii=False) + "\n")
                    fh.flush()
                    if n % 10 == 0:
                        print(f"A2 ({n + 1}/{len(todo2)}) {rec['resized_wh']} {rec['sec']}s", flush=True)
            with q3.open("a", encoding="utf-8") as fh:
                for n, (i, k) in enumerate(todo3):
                    t = plans[i]["tiles"][k]
                    x0, y0, x1, y1 = t["tile"]
                    im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
                    im.crop((x0, y0, x1, y1)).resize(tuple(t["design_wh"]), Image.BICUBIC).save(tmp)
                    t0 = _now()
                    rec = vlm_run.ask(model, proc, tmp, prompt, C["generation"])
                    prep.check_k5(t["design_wh"], rec["resized_wh"])
                    fh.write(json.dumps({"image_id": i, "tile_index": k, "tile": t["tile"], "design_wh": t["design_wh"],
                                         "rec": rec, "run_id": run_id, "called_at": t0, "prompt_sha256": _sha(prompt),
                                         "prep_sha256": plans[i]["prep_hash"]}, ensure_ascii=False) + "\n")
                    fh.flush()
                    if n % 25 == 0:
                        print(f"A3 ({n + 1}/{len(todo3)}) {rec['resized_wh']} {rec['sec']}s", flush=True)
        finally:
            del model, proc
            vlm_run.release()
    pp = _ladder_pp()
    done = {(r["bac"], r["image_id"]) for r in _jl(sm)}
    todo = [(b, i) for b in ("A2", "A3", "A4") for i in ims if (b, i) not in done]
    print(f"ladder SAM 3: con {len(todo)} cap (bac, anh)", flush=True)
    if not todo:
        return
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with sm.open("a", encoding="utf-8") as fh:
        for b, i in todo:
            src = pp["A2" if b == "A2" else "A3"][i]
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            W, H = im.size
            dets = []
            for d in src["boxes"]:
                x, y, w, h = d["box"]
                if w <= 0 or h <= 0:
                    dets.append({"box": d["box"], "mask_rle": None})
                    continue
                if b == "A4":                                          # SAM 3 tren o cat (K6), box quy ve toa do o
                    t = src["tiles"][d["merged_from"][0]["tile"]]
                    o = seg.segment(im.crop(tuple(t)), [{"type": "box", "xyxy": prep.image_to_tile(d["box"], t)}])[0]
                    m = region.paste_tile_mask(np.asarray(o["mask"], bool), tuple(t), W, H)
                else:
                    o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                    m = np.asarray(o["mask"], bool)
                dets.append({"box": d["box"], "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4)})
            fh.write(json.dumps({"bac": b, "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("ladder SAM 3 xong", flush=True)


# A5 (QD 88, Andy #1307 / #1308 "A5 = exploratory"): = A3, CHI doi cau hoi — cho nhieu box (Qwen <= 1 box / luot o A2 / A3)
PROMPT_A5 = ("This is a close-up crop of an overhead power-line cable (stranded conductor). Find every visible defect or damage "
             "on the cable surface (for example dents, broken or separated strands, scratches, deposits, corrosion, burn marks). "
             "Ignore the background, clamps, bolts and support hardware. {negatives}There may be several defects: list each "
             "defect as a separate item with its own tight bounding box (up to 5 items). Coordinates are integers on a 0-1000 "
             "scale relative to this image. Output only a JSON list, for example: "
             "[{{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"defect\"}}, {{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"defect\"}}]. "
             "If there is no defect, output [].")


def _prompt_a5():
    neg = "".join(f"{n.rstrip('.')}. " for n in C["negatives"])
    return PROMPT_A5.format(negatives=neg[0].upper() + neg[1:] if neg else "")


def a5_gpu():
    """A5 exploratory: Qwen tren cung o cat A3 voi PROMPT_A5 -> postprocess (K5) -> SAM 3 ca khung. Ghi tiep duoc."""
    import numpy as np
    from PIL import Image

    from lvl import prep, sam3_run, vlm_run
    from lvl.geometry import encode_rle
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    prompt = _prompt_a5()
    q5, sm = RUNS / "ladder_a5_qwen.jsonl", RUNS / "ladder_sam.jsonl"
    d5 = {(r["image_id"], r["tile_index"]) for r in _jl(q5)}
    plans = {i: plan_of(i, mf, cb) for i in ims}
    todo = [(i, k) for i in ims for k in range(len(plans[i]["tiles"])) if (i, k) not in d5]
    print(f"A5 Qwen: con {len(todo)} o · prompt_sha256 {_sha(prompt)[:12]}", flush=True)
    if todo:
        run_id = uuid.uuid4().hex[:12]
        model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        tmp = RUNS / "tmp_tile.png"
        try:
            with q5.open("a", encoding="utf-8") as fh:
                for n, (i, k) in enumerate(todo):
                    t = plans[i]["tiles"][k]
                    x0, y0, x1, y1 = t["tile"]
                    im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
                    im.crop((x0, y0, x1, y1)).resize(tuple(t["design_wh"]), Image.BICUBIC).save(tmp)
                    t0 = _now()
                    rec = vlm_run.ask(model, proc, tmp, prompt, C["generation"])
                    prep.check_k5(t["design_wh"], rec["resized_wh"])
                    fh.write(json.dumps({"image_id": i, "tile_index": k, "tile": t["tile"], "design_wh": t["design_wh"],
                                         "rec": rec, "run_id": run_id, "called_at": t0, "prompt": prompt,
                                         "prompt_sha256": _sha(prompt), "prep_sha256": plans[i]["prep_hash"],
                                         "label": "exploratory"}, ensure_ascii=False) + "\n")
                    fh.flush()
                    if n % 25 == 0:
                        print(f"A5 ({n + 1}/{len(todo)}) {rec['resized_wh']} {rec['sec']}s -> {rec['raw'][:70]!r}", flush=True)
        finally:
            del model, proc
            vlm_run.release()
    src = _ladder_pp()["A5"]
    done = {(r["bac"], r["image_id"]) for r in _jl(sm)}
    todo = [i for i in ims if ("A5", i) not in done]
    print(f"A5 SAM 3 (ca khung): con {len(todo)} anh", flush=True)
    if not todo:
        return
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with sm.open("a", encoding="utf-8") as fh:
        for i in todo:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            dets = []
            for d in src[i]["boxes"]:
                x, y, w, h = d["box"]
                if w <= 0 or h <= 0:
                    dets.append({"box": d["box"], "mask_rle": None})
                    continue
                o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                dets.append({"box": d["box"], "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4)})
            fh.write(json.dumps({"bac": "A5", "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("A5 SAM 3 xong", flush=True)


# ------------------------------------------------------------------ A6-A8 exploratory (QD 89, Andy #1310)
#   A6 = A3 + diem tin cay (xac suat token) · A7 = A6 + phong tiep o bi khoanh ca o (2x2, zoom 5) · A8 = A7 + lat ngang / doc
XQ = "ladder_x_qwen.jsonl"
KINDS = {"A6": ("a6",), "A7": ("a6", "sub"), "A8": ("a6", "sub", "hf", "vf")}


def _ask_scored(model, proc, image_path, text, gen):
    """Nhu vlm_run.ask + output_scores: score = TB hinh hoc xac suat cac token co chu so (toa do); score_all = moi token."""
    import math

    import torch
    from PIL import Image
    img = Image.open(image_path).convert("RGB")
    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": text}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    ps = getattr(proc.image_processor, "patch_size", 16)
    _, gh, gw = (int(x) for x in inp["image_grid_thw"][0])
    t = time.time()
    with torch.inference_mode():
        out = model.generate(**inp, do_sample=gen.get("do_sample", False), max_new_tokens=gen.get("max_new_tokens", 512),
                             output_scores=True, return_dict_in_generate=True)
    seq = out.sequences[0][inp["input_ids"].shape[1]:]
    lps, dig = [], []
    for s, tok in zip(out.scores, seq):
        lp = float(torch.log_softmax(s[0].float(), -1)[tok])
        piece = proc.tokenizer.decode([int(tok)])
        if int(tok) in (proc.tokenizer.eos_token_id, getattr(proc.tokenizer, "pad_token_id", None)) or not piece.strip():
            continue
        lps.append(lp)
        if any(ch.isdigit() for ch in piece):
            dig.append(lp)
    raw = proc.decode(seq, skip_special_tokens=True)
    rec = {"raw": raw, "sec": round(time.time() - t, 3), "resized_wh": [gw * ps, gh * ps], "img_wh": list(img.size),
           "score": round(math.exp(sum(dig) / len(dig)), 5) if dig else None,
           "score_all": round(math.exp(sum(lps) / len(lps)), 5) if lps else None, "n_tokens": len(lps)}
    del inp, out
    torch.cuda.empty_cache()
    return rec


def _split4(t, ov=0.1):
    x0, y0, x1, y1 = t
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = ov * (x1 - x0) / 2, ov * (y1 - y0) / 2
    q = [(x0, y0, xm + dx, ym + dy), (xm - dx, y0, x1, ym + dy), (x0, ym - dy, xm + dx, y1), (xm - dx, ym - dy, x1, y1)]
    return [tuple(int(round(v)) for v in b) for b in q]


def _unflip(rec, kind):
    """Box tren o da lat (thang 0-1000) -> o goc; tra rec moi voi raw = JSON box da quy (de region.postprocess doc)."""
    from lvl import vlm_run
    bx = vlm_run.parse({**rec, "img_wh": [1000, 1000]}, "rel1000")
    if bx is None:
        return rec
    items = []
    for x, y, w, h in bx:
        a, b, c, d = x, y, x + w, y + h
        if kind == "hf":
            a, c = 1000 - c, 1000 - a
        else:
            b, d = 1000 - d, 1000 - b
        items.append({"bbox_2d": [round(a, 1), round(b, 1), round(c, 1), round(d, 1)], "label": "defect"})
    return {**rec, "raw": json.dumps(items), "raw_flipped": rec["raw"]}


def _pp_x(kinds):
    """region.postprocess tren cac cau tra loi XQ thuoc `kinds` (K5 that) -> {image_id: pp} + diem moi box gop (max nguon)."""
    from lvl import region
    by = {}
    for r in _jl(RUNS / XQ):
        if r["kind"] in kinds:
            by.setdefault(r["image_id"], []).append(r)
    out = {}
    for i, rows in by.items():
        rows = sorted(rows, key=lambda r: r["key"])
        ans = [{"tile": r["tile"], "design_wh": r["design_wh"],
                "rec": _unflip(r["rec"], r["kind"]) if r["kind"] in ("hf", "vf") else r["rec"], "run_id": r["run_id"]}
               for r in rows]
        p = region.postprocess(i, ans, whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"], k5=True)
        for b in p["boxes"]:
            sc = [rows[s["tile"]]["rec"].get("score") for s in b["merged_from"]]
            sc = [s for s in sc if s is not None]
            b["score"] = max(sc) if sc else None
            b["n_votes"] = len(b["merged_from"])
        p["rows"] = rows
        out[i] = p
    return out


def a678_gpu():
    """A6 (o A3 + diem) -> A7 (o con 2x2 cua o bi khoanh ca o) -> A8 (lat ngang / doc o A3) -> SAM 3 ca khung. Ghi tiep duoc."""
    import numpy as np
    from PIL import Image, ImageOps

    from lvl import prep, sam3_run, vlm_run
    from lvl.geometry import encode_rle
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    prompt = region_prompt()
    plans = {i: plan_of(i, mf, cb) for i in ims}
    xq = RUNS / XQ
    done = {(r["image_id"], r["key"]) for r in _jl(xq)}
    model = proc = None
    run_id = uuid.uuid4().hex[:12]
    tmp = RUNS / "tmp_tile.png"

    def ask(fh, i, kind, key, tile, dwh, img_tf=None, parent=None):
        nonlocal model, proc
        if (i, key) in done:
            return
        if model is None:
            model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB").crop(tuple(tile)).resize(tuple(dwh), Image.BICUBIC)
        (img_tf(im) if img_tf else im).save(tmp)
        t0 = _now()
        rec = _ask_scored(model, proc, tmp, prompt, C["generation"])
        prep.check_k5(dwh, rec["resized_wh"])
        fh.write(json.dumps({"image_id": i, "kind": kind, "key": key, "tile": list(tile), "design_wh": list(dwh), "rec": rec,
                             "parent_tile": parent, "run_id": run_id, "called_at": t0, "prompt_sha256": _sha(prompt),
                             "label": "exploratory"}, ensure_ascii=False) + "\n")
        fh.flush()
        done.add((i, key))

    try:
        with xq.open("a", encoding="utf-8") as fh:
            for n, i in enumerate(ims):                                         # A6
                for k, t in enumerate(plans[i]["tiles"]):
                    ask(fh, i, "a6", f"a6:{k}", t["tile"], t["design_wh"], parent=k)
                if n % 10 == 0:
                    print(f"A6 anh {n + 1}/{len(ims)}", flush=True)
            a6 = _pp_x(KINDS["A6"])
            nsub = 0
            for i in ims:                                                       # A7: o bi khoanh ca o -> 2x2
                rows = a6[i]["rows"]
                for k in sorted({f["src"]["tile"] for f in a6[i]["filtered"]}):
                    parent = rows[k]["tile"]
                    for j, s in enumerate(_split4(parent)):
                        ask(fh, i, "sub", f"sub:{rows[k]['parent_tile']}:{j}", s,
                            prep.design_size(s, 2 * C["prep"]["zoom"], C["max_pixels"]), parent=rows[k]["parent_tile"])
                        nsub += 1
            print(f"A7: {nsub} o con", flush=True)
            for n, i in enumerate(ims):                                         # A8: lat ngang / doc o A3
                for k, t in enumerate(plans[i]["tiles"]):
                    ask(fh, i, "hf", f"hf:{k}", t["tile"], t["design_wh"], ImageOps.mirror, parent=k)
                    ask(fh, i, "vf", f"vf:{k}", t["tile"], t["design_wh"], ImageOps.flip, parent=k)
                if n % 10 == 0:
                    print(f"A8 anh {n + 1}/{len(ims)}", flush=True)
    finally:
        if model is not None:
            del model, proc
            vlm_run.release()
    sm = RUNS / "ladder_sam.jsonl"
    sdone = {(r["bac"], r["image_id"]) for r in _jl(sm)}
    todo = [(b, i) for b in KINDS for i in ims if (b, i) not in sdone]
    print(f"A6-A8 SAM 3 (ca khung): con {len(todo)} cap", flush=True)
    if not todo:
        return
    pps = {b: _pp_x(k) for b, k in KINDS.items()}
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    cache = {}
    with sm.open("a", encoding="utf-8") as fh:
        for b, i in todo:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            dets = []
            for d in pps[b][i]["boxes"]:
                x, y, w, h = d["box"]
                key = (i, tuple(d["box"]))
                if key not in cache:
                    if w <= 0 or h <= 0:
                        cache[key] = (None, None)
                    else:
                        o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                        m = np.asarray(o["mask"], bool)
                        cache[key] = (encode_rle(m) if m.any() else None, round(float(o["scores"][o["chosen_index"]]), 4))
                dets.append({"box": d["box"], "mask_rle": cache[key][0], "sam3_score": cache[key][1], "score": d["score"],
                             "n_votes": d["n_votes"]})
            fh.write(json.dumps({"bac": b, "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("A6-A8 SAM 3 xong", flush=True)


# ------------------------------------------------------------------ A9 multi-pass che vung (QD 90, Andy #1313)
A9Q, A9_K, A9_OVERLAP, A9_DILATE, A9_INPAINT_R = "ladder_a9_qwen.jsonl", 4, 0.5, 4, 5


def _whole(b_rel, tile):
    """Box thang 0-1000 tren o phu >= whole_frac theo truc dai cua o (cung luat region.postprocess)."""
    vertical = (tile[3] - tile[1]) >= (tile[2] - tile[0])
    return ((b_rel[3] - b_rel[1]) if vertical else (b_rel[2] - b_rel[0])) / 1000 >= C["region"]["whole_frac"]


def a9_gpu(which="audit"):
    """A9: moi o A3 hoi toi da K luot; sau moi box cuc bo -> mask SAM 3 tren o da phong -> inpaint -> hoi lai.
    which = audit (7 anh K9, ve hinh tung luot) | dev (50 anh gold_dev). Ghi tiep duoc (khoa image, o, luot)."""
    import cv2
    import numpy as np
    from PIL import Image

    from lvl import prep, sam3_run, vlm_run
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = ([p["image_id"] for p in json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))["images"]]
           if which == "audit" else sorted(man["images"]))
    prompt = region_prompt()
    out = RUNS / A9Q
    rows = _jl(out)
    done_tiles = {(r["image_id"], r["tile_index"]) for r in rows if r.get("stop")}
    plans = {i: plan_of(i, mf, cb) for i in ims}
    todo = [(i, k) for i in ims for k in range(len(plans[i]["tiles"])) if (i, k) not in done_tiles]
    print(f"A9 ({which}): con {len(todo)} o", flush=True)
    if todo:
        import torch
        run_id = uuid.uuid4().hex[:12]
        model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        seg = sam3_run.build(C["segmenter"])
        try:
            seg.load()                                                          # Qwen + SAM 3 cung luc tren 6 GB
        except torch.cuda.OutOfMemoryError as e:
            del model, proc
            vlm_run.release()
            raise SystemExit(f"A9: TRAN VRAM khi nap SAM 3 canh Qwen ({e}) — dung, bao Andy (khong tu doi cach che)")
        tmp = RUNS / "tmp_tile.png"
        try:
            with out.open("a", encoding="utf-8") as fh:
                for n, (i, k) in enumerate(todo):
                    rows_t = [r for r in rows if r["image_id"] == i and r["tile_index"] == k]
                    if rows_t:                                                  # o do dang: lam lai tu dau cho sach
                        print(f"  o do dang {i[-20:]} o{k}: lam lai", flush=True)
                    t = plans[i]["tiles"][k]
                    dw, dh = t["design_wh"]
                    cur = np.asarray(Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
                                     .crop(tuple(t["tile"])).resize((dw, dh), Image.BICUBIC)).copy()
                    covered = np.zeros((dh, dw), bool)
                    for p in range(1, A9_K + 1):
                        Image.fromarray(cur).save(tmp)
                        t0 = _now()
                        rec = _ask_scored(model, proc, tmp, prompt, C["generation"])
                        prep.check_k5((dw, dh), rec["resized_wh"])
                        bx = vlm_run.parse({**rec, "img_wh": [1000, 1000]}, "rel1000")
                        row = {"image_id": i, "tile_index": k, "pass": p, "tile": t["tile"], "design_wh": [dw, dh], "rec": rec,
                               "run_id": run_id, "called_at": t0, "prompt_sha256": _sha(prompt), "label": "exploratory",
                               "accepted": [], "stop": None}
                        if not bx:
                            row["stop"] = "empty" if bx == [] else "unreadable"
                        else:
                            for x, y, w, h in bx:
                                b = [x, y, x + w, y + h]
                                if _whole(b, t["tile"]):
                                    row["stop"] = "whole_tile"
                                    continue
                                px = [int(b[0] * dw / 1000), int(b[1] * dh / 1000), int(np.ceil(b[2] * dw / 1000)),
                                      int(np.ceil(b[3] * dh / 1000))]
                                area = max(1, (px[2] - px[0]) * (px[3] - px[1]))
                                ov = covered[px[1]:px[3], px[0]:px[2]].sum() / area
                                if ov > A9_OVERLAP:
                                    row["stop"] = "overlap_masked"
                                    row["overlap"] = round(float(ov), 3)
                                    continue
                                o = seg.segment(Image.fromarray(cur), [{"type": "box", "xyxy": px}])[0]
                                m = np.asarray(o["mask"], bool)
                                if not m.any():                                   # SAM 3 rong -> che theo box
                                    m = np.zeros_like(covered)
                                    m[px[1]:px[3], px[0]:px[2]] = True
                                m = cv2.dilate(m.astype(np.uint8), np.ones((2 * A9_DILATE + 1,) * 2, np.uint8)) > 0
                                cur = cv2.inpaint(cur, m.astype(np.uint8) * 255, A9_INPAINT_R, cv2.INPAINT_TELEA)
                                covered |= m
                                row["accepted"].append([round(v, 1) for v in b])
                            if not row["accepted"] and row["stop"] is None:
                                row["stop"] = "no_box"
                        if p == A9_K and row["stop"] is None:
                            row["stop"] = "k_max"
                        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                        fh.flush()
                        if which == "audit":
                            Image.fromarray(cur).save(RUNS / f"a9_cur_{i[-20:]}_o{k}_p{p}.png")
                        if row["stop"]:
                            break
                    if n % 10 == 0:
                        print(f"A9 o {n + 1}/{len(todo)} {i[-20:]} o{k}: {p} luot, dung {row['stop']}", flush=True)
        finally:
            del model, proc
            seg.unload()
            vlm_run.release()
    _a9_stats(ims)
    if which == "audit":
        _a9_figs(ims, plans, mf)
    else:
        _a9_sam(ims, mf)


def _a9_rows(ims):
    """Moi o lay cac luot cua lan chay MOI NHAT co dong cho o do (bo dong cua lan lam do dang truoc)."""
    by = {}
    for r in _jl(RUNS / A9Q):
        if r["image_id"] in ims:
            by.setdefault((r["image_id"], r["tile_index"]), []).append(r)
    last = {}
    for (i, k), rs_ in by.items():
        rid = rs_[-1]["run_id"]
        for r in rs_:
            if r["run_id"] == rid:
                last[(i, k, r["pass"])] = r
    return last


def _pp_a9(ims):
    """Box nhan moi luot (+ box ca o de bo loc dem nhu A3) -> region.postprocess (K5) -> {image_id: pp}."""
    from lvl import region, vlm_run
    last = _a9_rows(set(ims))
    out = {}
    for i in ims:
        rows = sorted((r for (ii, _, _), r in last.items() if ii == i), key=lambda r: (r["tile_index"], r["pass"]))
        ans = []
        for r in rows:
            items = [{"bbox_2d": b, "label": "defect"} for b in r["accepted"]]
            for x, y, w, h in vlm_run.parse({**r["rec"], "img_wh": [1000, 1000]}, "rel1000") or []:
                if _whole([x, y, x + w, y + h], r["tile"]):
                    items.append({"bbox_2d": [x, y, x + w, y + h], "label": "defect"})
            ans.append({"tile": r["tile"], "design_wh": r["design_wh"], "rec": {**r["rec"], "raw": json.dumps(items)},
                        "run_id": r["run_id"]})
        p = region.postprocess(i, ans, whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"], k5=True)
        p["n_calls"] = len(rows)
        out[i] = p
    return out


def _a9_sam(ims, mf):
    """SAM 3 ca khung tren box A9 sau loc + NMS -> ladder_sam.jsonl bac A9."""
    import numpy as np
    from PIL import Image

    from lvl import sam3_run
    from lvl.geometry import encode_rle
    sm = RUNS / "ladder_sam.jsonl"
    done = {r["image_id"] for r in _jl(sm) if r["bac"] == "A9"}
    todo = [i for i in ims if i not in done]
    if not todo:
        return
    pp = _pp_a9(todo)
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with sm.open("a", encoding="utf-8") as fh:
        for i in todo:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            dets = []
            for d in pp[i]["boxes"]:
                x, y, w, h = d["box"]
                if w <= 0 or h <= 0:
                    dets.append({"box": d["box"], "mask_rle": None})
                    continue
                o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                dets.append({"box": d["box"], "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4)})
            fh.write(json.dumps({"bac": "A9", "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("A9 SAM 3 ca khung xong", flush=True)


def _a9_stats(ims):
    import collections
    last = _a9_rows(set(ims))
    stops = collections.Counter(r["stop"] for r in last.values() if r["stop"])
    passes = collections.Counter(max(p for (i, k, p) in last if (i, k) == key) for key in {(i, k) for i, k, _ in last})
    acc = sum(len(r["accepted"]) for r in last.values())
    print(f"A9 thong ke: {len(last)} luot · box nhan {acc} · dung {dict(stops)} · so luot / o {dict(sorted(passes.items()))}",
          flush=True)


def _a9_figs(ims, plans, mf):
    """Hinh tung luot cho anh audit: hang = o, cot = luot (anh Qwen thay o luot do + box + ly do dung)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    from PIL import Image
    last = _a9_rows(set(ims))
    kinds = {p["image_id"]: p["kind"] for p in json.loads((RUNS / "audit_set.json").read_text(encoding="utf-8"))["images"]}
    FIGS.mkdir(exist_ok=True)
    for i in ims:
        nt = len(plans[i]["tiles"])
        fig, axes = plt.subplots(nt, A9_K, figsize=(3.2 * A9_K, 3.4 * nt), squeeze=False)
        for k in range(nt):
            dw, dh = plans[i]["tiles"][k]["design_wh"]
            for p in range(1, A9_K + 1):
                ax = axes[k][p - 1]
                ax.axis("off")
                r = last.get((i, k, p))
                if r is None:
                    continue
                prev = RUNS / f"a9_cur_{i[-20:]}_o{k}_p{p - 1}.png"           # anh Qwen thay o luot p = anh sau luot p-1
                if p == 1:
                    t = plans[i]["tiles"][k]["tile"]
                    img = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB").crop(tuple(t)).resize((dw, dh))
                else:
                    img = Image.open(prev) if prev.exists() else None
                if img is not None:
                    ax.imshow(img)
                from lvl import vlm_run
                for x, y, w, h in vlm_run.parse({**r["rec"], "img_wh": [1000, 1000]}, "rel1000") or []:
                    col = "orange" if [round(x, 1), round(y, 1), round(x + w, 1), round(y + h, 1)] in r["accepted"] else "red"
                    ax.add_patch(Rectangle((x * dw / 1000, y * dh / 1000), w * dw / 1000, h * dh / 1000, fill=False, ec=col,
                                           lw=1.5, ls="-" if col == "orange" else "--"))
                ax.set_title(f"o{k} luot {p}: nhan {len(r['accepted'])}" + (f" · dung {r['stop']}" if r["stop"] else ""),
                             fontsize=7)
        fig.suptitle(f"A9 thu · {kinds.get(i, '')} · {i[-40:]} — cam = box nhan (che lai o luot sau) · do = box bo", fontsize=8)
        fig.tight_layout()
        fig.savefig(FIGS / f"a9_pilot_{kinds.get(i, 'x')}_{i[-20:]}.png", dpi=90)
        plt.close(fig)
    print(f"-> {len(ims)} hinh figs/a9_pilot_*.png", flush=True)


# ------------------------------------------------------------------ A10 hoi theo nhom hien tuong (QD 91, Andy #1315)
A10Q = "ladder_a10_qwen.jsonl"
A10_GROUPS = {
    "G1": "thin scratch or scrape marks: fine lines or grooves running across or along the strands",
    "G2": "dents or crushed spots: places where a strand surface is flattened, pressed in or deformed",
    "G3": "broken, separated or lifted strands: a strand that is cut, frayed, sticking out, or a visible gap between "
          "neighbouring strands",
    "G4": "foreign material, deposits or burn marks: lumps, coatings or blackened areas sitting on the strand surface",
}
PROMPT_A10 = ("This is a close-up crop of an overhead power-line cable (stranded conductor). Find every visible {group} on "
              "the cable surface. Ignore the background, clamps, bolts and support hardware. {negatives}Give a tight bounding "
              "box for each one. Coordinates are integers on a 0-1000 scale relative to this image. Output only a JSON list: "
              "[{{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"defect\"}}]. If there is none, output [].")


def _prompt_a10(g):
    neg = "".join(f"{n.rstrip('.')}. " for n in C["negatives"])
    return PROMPT_A10.format(group=A10_GROUPS[g], negatives=neg[0].upper() + neg[1:] if neg else "")


def a10_gpu():
    """A10: o A3 x 4 cau hoi nhom -> gop (loc + NMS) -> SAM 3 ca khung. Ghi tiep duoc."""
    import numpy as np
    from PIL import Image

    from lvl import prep, sam3_run, vlm_run
    from lvl.geometry import encode_rle
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    plans = {i: plan_of(i, mf, cb) for i in ims}
    q = RUNS / A10Q
    done = {(r["image_id"], r["tile_index"], r["group"]) for r in _jl(q)}
    todo = [(i, k, g) for i in ims for k in range(len(plans[i]["tiles"])) for g in A10_GROUPS if (i, k, g) not in done]
    print(f"A10 Qwen: con {len(todo)} luot", flush=True)
    if todo:
        run_id = uuid.uuid4().hex[:12]
        model, proc, _ = vlm_run.load(C, C["models"][0]["key"])
        tmp = RUNS / "tmp_tile.png"
        last = None
        try:
            with q.open("a", encoding="utf-8") as fh:
                for n, (i, k, g) in enumerate(todo):
                    t = plans[i]["tiles"][k]
                    if last != (i, k):
                        x0, y0, x1, y1 = t["tile"]
                        Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB").crop((x0, y0, x1, y1)) \
                            .resize(tuple(t["design_wh"]), Image.BICUBIC).save(tmp)
                        last = (i, k)
                    prompt = _prompt_a10(g)
                    t0 = _now()
                    rec = _ask_scored(model, proc, tmp, prompt, C["generation"])
                    prep.check_k5(t["design_wh"], rec["resized_wh"])
                    fh.write(json.dumps({"image_id": i, "tile_index": k, "group": g, "tile": t["tile"],
                                         "design_wh": t["design_wh"], "rec": rec, "run_id": run_id, "called_at": t0,
                                         "prompt_sha256": _sha(prompt), "label": "exploratory"}, ensure_ascii=False) + "\n")
                    fh.flush()
                    if n % 50 == 0:
                        print(f"A10 ({n + 1}/{len(todo)}) {g} {rec['sec']}s -> {rec['raw'][:60]!r}", flush=True)
        finally:
            del model, proc
            vlm_run.release()
    src = _pp_a10(ims)
    sm = RUNS / "ladder_sam.jsonl"
    sdone = {r["image_id"] for r in _jl(sm) if r["bac"] == "A10"}
    todo = [i for i in ims if i not in sdone]
    print(f"A10 SAM 3 (ca khung): con {len(todo)} anh", flush=True)
    if not todo:
        return
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with sm.open("a", encoding="utf-8") as fh:
        for i in todo:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            dets = []
            for d in src[i]["boxes"]:
                x, y, w, h = d["box"]
                if w <= 0 or h <= 0:
                    dets.append({"box": d["box"], "mask_rle": None})
                    continue
                o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                dets.append({"box": d["box"], "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4), "score": d.get("score"),
                             "groups": d.get("groups")})
            fh.write(json.dumps({"bac": "A10", "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("A10 SAM 3 xong", flush=True)


def _pp_a10(ims):
    """Gop 4 nhom x 3 o moi anh bang region.postprocess (K5) + diem (max nguon) + nhom nguon."""
    from lvl import region
    by = {}
    for r in _jl(RUNS / A10Q):
        if r["image_id"] in ims:
            by.setdefault(r["image_id"], {})[(r["tile_index"], r["group"])] = r          # lay dong moi nhat
    out = {}
    for i in ims:
        rows = [by.get(i, {})[k] for k in sorted(by.get(i, {}))]
        p = region.postprocess(i, [{"tile": r["tile"], "design_wh": r["design_wh"], "rec": r["rec"], "run_id": r["run_id"]}
                                   for r in rows], whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"], k5=True)
        for b in p["boxes"]:
            sc = [rows[s["tile"]]["rec"].get("score") for s in b["merged_from"]]
            sc = [s for s in sc if s is not None]
            b["score"] = max(sc) if sc else None
            b["groups"] = sorted({rows[s["tile"]]["group"] for s in b["merged_from"]})
        p["n_calls"] = len(rows)
        out[i] = p
    return out


# ------------------------------------------------------------------ CT-050: GPT cung duong A3 (G3) — CHI tren gold_dev
G3Q = "ct050_gpt.jsonl"
G3_BUDGET_USD = 2.0
G3_PRICE = {"in": 2.0, "out": 10.0, "src": "V2, EXP-037 README §2e (USD / 1 M token)"}


def _exp037():
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH"))
    import exp037
    return exp037


def ct050_gpt(mode="check"):
    """GPT (model EXP-037) tren CUNG o A3 (cat mask cap, 3 o, phong toi co thiet ke) + CUNG cau hoi A3. mode = check (1 o,
    in token + chi phi uoc) | run (150 o, dung khi chi phi uoc > G3_BUDGET_USD). Khoa doc trong exp037.load_key (khong in)."""
    from PIL import Image
    E37 = _exp037()
    E37.load_key()
    from openai import OpenAI
    client = OpenAI()
    model = E37.C["api"]["model"]
    man, _, _ = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    plans = {i: plan_of(i, mf, cb) for i in ims}
    prompt = region_prompt()
    q = RUNS / G3Q
    rows = _jl(q)
    done = {(r["image_id"], r["tile_index"]) for r in rows}
    spent = sum(r["tokens_in"] * G3_PRICE["in"] + r["tokens_out"] * G3_PRICE["out"] for r in rows) / 1e6
    todo = [(i, k) for i in ims for k in range(len(plans[i]["tiles"])) if (i, k) not in done]
    if mode == "check":
        todo = todo[:1]
    print(f"CT-050 {mode}: model {model} · con {len(todo)} o · da chi ~{spent:.3f} USD", flush=True)
    tmp = RUNS / "tmp_tile_gpt.png"
    with q.open("a", encoding="utf-8") as fh:
        for n, (i, k) in enumerate(todo):
            if spent > G3_BUDGET_USD:
                print(f"DUNG: chi phi uoc {spent:.2f} USD > {G3_BUDGET_USD}", flush=True)
                break
            t = plans[i]["tiles"][k]
            x0, y0, x1, y1 = t["tile"]
            Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB").crop((x0, y0, x1, y1)) \
                .resize(tuple(t["design_wh"]), Image.BICUBIC).save(tmp)
            t0 = _now()
            res = E37.ask(client, model, tmp, prompt)
            spent += (res["tokens_in"] * G3_PRICE["in"] + res["tokens_out"] * G3_PRICE["out"]) / 1e6
            rec = {"raw": res["raw"], "img_wh": list(t["design_wh"]), "resized_wh": list(t["design_wh"]), "sec": res.get("s")}
            fh.write(json.dumps({"image_id": i, "tile_index": k, "tile": t["tile"], "design_wh": t["design_wh"], "rec": rec,
                                 "model": res.get("model", model), "tokens_in": res["tokens_in"], "tokens_out": res["tokens_out"],
                                 "called_at": t0, "prompt_sha256": _sha(prompt), "run_id": "ct050",
                                 "label": "CT-050 gold_dev only"}, ensure_ascii=False) + "\n")
            fh.flush()
            if mode == "check" or n % 25 == 0:
                print(f"G3 ({n + 1}/{len(todo)}) {res['tokens_in']} in / {res['tokens_out']} out · ~{spent:.3f} USD -> "
                      f"{res['raw'][:80]!r}", flush=True)
    if mode == "check":
        r = _jl(q)[-1]
        per = (r["tokens_in"] * G3_PRICE["in"] + r["tokens_out"] * G3_PRICE["out"]) / 1e6
        print(f"UOC 150 o: ~{per * 150:.2f} USD ({G3_PRICE['src']}) — chua chay du; cho Andy", flush=True)


def _pp_g3(ims):
    """GPT o A3 -> region.postprocess (k5=False: K5 la kiem bo xu ly Qwen, khong ap cho GPT)."""
    from lvl import region
    by = {}
    for r in _jl(RUNS / G3Q):
        if r["image_id"] in ims:
            by.setdefault(r["image_id"], {})[r["tile_index"]] = r
    out = {}
    for i in ims:
        rows = [by.get(i, {})[k] for k in sorted(by.get(i, {}))]
        p = region.postprocess(i, [{"tile": r["tile"], "design_wh": r["design_wh"], "rec": r["rec"], "run_id": r["run_id"]}
                                   for r in rows], whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"],
                               k5=False)
        p["n_calls"] = len(rows)
        out[i] = p
    return out


def ct050_sam():
    """SAM 3 ca khung tren box G3 -> ladder_sam.jsonl bac G3 (GPU, mien phi)."""
    import numpy as np
    from PIL import Image

    from lvl import sam3_run
    from lvl.geometry import encode_rle
    man, _, _ = gold_dev()
    mf = manifest()
    ims = sorted(man["images"])
    src = _pp_g3(ims)
    if sum(p["n_calls"] for p in src.values()) < sum(len(plan_of(i, mf, cable_boxes())["tiles"]) for i in ims):
        raise SystemExit("CT-050 chua du 150 o — chay ct050_gpt run truoc")
    sm = RUNS / "ladder_sam.jsonl"
    sdone = {r["image_id"] for r in _jl(sm) if r["bac"] == "G3"}
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with sm.open("a", encoding="utf-8") as fh:
        for i in [i for i in ims if i not in sdone]:
            im = Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("RGB")
            dets = []
            for d in src[i]["boxes"]:
                x, y, w, h = d["box"]
                if w <= 0 or h <= 0:
                    dets.append({"box": d["box"], "mask_rle": None})
                    continue
                o = seg.segment(im, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                dets.append({"box": d["box"], "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4)})
            fh.write(json.dumps({"bac": "G3", "image_id": i, "dets": dets, "called_at": _now()}, ensure_ascii=False) + "\n")
            fh.flush()
    print("CT-050 SAM 3 xong", flush=True)


# ------------------------------------------------------------------ Dot sang loc CPU cuoi (QD 94, Andy #1328 / #1329)
E38 = ROOT / "runs" / "LVL-EXP-038"
HEAT = ("S3", "S4", "S5")


def _s2_preds(ims):
    out = {i: [] for i in ims}
    for r in _jl(E38 / "gpt_crop.jsonl"):
        if r["image_id"] in out:
            out[r["image_id"]].extend({"box": b} for b in r.get("boxes_xywh") or [])
    return out


def _heat_preds(ims):
    """S3-S5 tho (raw_proposals.json, co diem) qua CUNG bo loc EXP-038 (tam trong mask cap noi + dai <= max_len_frac x nhip
    cap) -> {src: {image_id: [{box, score, rank_pct}]}}; rank_pct = thu hang diem trong nguon (de gop cac thang diem khac)."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    c38 = yaml.safe_load((ROOT / "experiments" / "LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50" / "config.yaml")
                         .read_text(encoding="utf-8"))["merge"]
    raw = json.loads((E38 / "raw_proposals.json").read_text(encoding="utf-8"))
    mdir = ROOT / "data" / "clean" / "LineVue_v1_cable" / "mask"
    out = {s: {i: [] for i in ims} for s in HEAT}
    for i in ims:
        mp = next(mdir.glob(f"*/{i}.png"))
        cab = np.asarray(Image.open(mp).convert("L")) > 127
        dil = ndimage.binary_dilation(cab, iterations=c38["dilate_px"])
        ys, xs = np.nonzero(cab)
        span = max(xs.max() - xs.min(), ys.max() - ys.min()) if len(xs) else 1
        H, W = cab.shape
        for p in raw.get(i, []):
            if p["src"] not in HEAT:
                continue
            x, y, w, h = p["box"]
            cx, cy = int(min(W - 1, max(0, x + w / 2))), int(min(H - 1, max(0, y + h / 2)))
            if dil[cy, cx] and max(w, h) <= c38["max_len_frac"] * span:
                out[p["src"]][i].append({"box": p["box"], "score": p["score"]})
    for s in HEAT:
        sc = sorted(p["score"] for v in out[s].values() for p in v)
        for v in out[s].values():
            for p in v:
                p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
    return out


def _nms(boxes, thr=0.5, key=None):
    from lvl import region_score as rs
    keep = []
    for p in sorted(boxes, key=key or (lambda p: p["box"][2] * p["box"][3])):
        if not any(rs.iou(p["box"], k["box"]) >= thr for k in keep):
            keep.append(p)
    return keep


def _add_nonoverlap(base, extra, k_cap, thr=0.3, key=None):
    """Giu base; them box extra khong trung base (IoU < thr), toi da k_cap / anh theo thu tu `key`."""
    from lvl import region_score as rs
    out = {}
    for i, B in base.items():
        add = [p for p in sorted(extra.get(i, []), key=key or (lambda p: p["box"][2] * p["box"][3]))
               if not any(rs.iou(p["box"], b["box"]) >= thr for b in B)]
        out[i] = list(B) + add[:k_cap]
    return out


def screen():
    """F0-F3 (S2 + G3) + E1 (S3-S5) + spaced_strand — CPU, khong goi model. -> results/screen.json + screen.md."""
    import numpy as np
    from PIL import Image

    from lvl import region_score as rs
    man, ann, labels = gold_dev()
    mf, cb = manifest(), cable_boxes()
    ims = sorted(man["images"])
    units = {i: mf[i]["physical_unit_id"] for i in ims}
    gold = {}
    for a in ann:
        gold.setdefault(a["image_id"], []).append({"bbox": a["bbox"], "class_id": a["class_id"]})
    good = [i for i in ims if not gold.get(i)]
    s2 = _s2_preds(ims)
    g3 = {i: [{"box": b["box"]} for b in p["boxes"]] for i, p in _pp_g3(ims).items()}

    def f3_ok(i, p):                                                         # luat hinh hoc chot truoc (README §4d)
        crop, _ = cb.get(i, (None, ""))
        if not crop:
            return False
        x0, y0, x1, y1 = crop
        x, y, w, h = p["box"]
        cx, cy = x + w / 2, y + h / 2
        vertical = (y1 - y0) >= (x1 - x0)
        along = (h / (y1 - y0)) if vertical else (w / (x1 - x0))
        return x0 <= cx <= x1 and y0 <= cy <= y1 and along <= 0.5

    cfg = {"F0 S2": s2,
           "F1 S2+G3 NMS": {i: _nms(s2[i] + g3[i]) for i in ims},
           "F2 S2&G3": {i: [p for p in s2[i] if any(rs.iou(p["box"], q["box"]) >= 0.3 for q in g3[i])] for i in ims},
           "F3 S2+G3 chon loc": _add_nonoverlap(s2, {i: [p for p in g3[i] if f3_ok(i, p)] for i in ims}, 2)}
    heat = _heat_preds(ims)
    byscore = lambda p: -p["rank_pct"]                                        # noqa: E731
    for s in HEAT:
        cfg[f"E1 {s} tat ca"] = heat[s]
    hu = {i: _nms([p for s in HEAT for p in heat[s][i]], key=byscore) for i in ims}
    cfg["E1 S3+S4+S5 tat ca"] = hu
    for k in (1, 3, 5, 10):
        cfg[f"E1 hop top{k}"] = {i: hu[i][:k] for i in ims}
    for k in (1, 3, 5):
        cfg[f"S2 + nong top{k}"] = _add_nonoverlap(s2, hu, k, key=byscore)
    ss_ids = {(i, j) for i in ims for j, a in enumerate(gold.get(i, [])) if a["class_id"] == "spaced_strand"}

    def hits(P_):
        h = set()
        for i in ims:
            for _, j, _ in rs._match(P_.get(i, []), gold.get(i, []), rs.IOU_MAIN):
                h.add((i, j))
        return h

    H0 = hits(s2)
    res = {}
    for name, P_ in cfg.items():
        c = rs._counts(P_, gold, ims, rs.IOU_MAIN)
        tp, fp, fn = (sum(v[k] for v in c.values()) for k in range(3))
        Pp = tp / (tp + fp) if tp + fp else 0.0
        R = tp / (tp + fn) if tp + fn else 0.0
        h = hits(P_)
        c5 = rs._counts(P_, gold, ims, rs.IOU_AUX)
        tp5, fp5, fn5 = (sum(v[k] for v in c5.values()) for k in range(3))
        res[name] = {"n_pred": tp + fp, "per_image": round((tp + fp) / len(ims), 2), "tp": tp, "fp": fp,
                     "p": round(Pp, 4), "r": round(R, 4), "f1": round(2 * Pp * R / (Pp + R), 4) if Pp + R else 0.0,
                     "f1_iou05": round(2 * tp5 / (2 * tp5 + fp5 + fn5), 4) if tp5 else 0.0,
                     "fp_good": sum(len(P_.get(i, [])) for i in good),
                     "spaced_strand": f"{len(h & ss_ids)}/{len(ss_ids)}",
                     "tp_new_vs_s2": len(h - H0), "tp_lost_vs_s2": len(H0 - h)}
        if name != "F0 S2":
            res[name]["delta_vs_s2"] = _paired_delta(s2, P_, gold, ims, units)
    pair = {"s2_boxes": sum(len(v) for v in s2.values()), "g3_boxes": sum(len(v) for v in g3.values()),
            "pairs_iou03": sum(len(rs._match(s2[i], [{"bbox": q["box"]} for q in g3[i]], 0.3)) for i in ims),
            "pairs_iou05": sum(len(rs._match(s2[i], [{"bbox": q["box"]} for q in g3[i]], 0.5)) for i in ims)}
    # spaced_strand: dac diem vet + nguon nao cham (IoU >= 0,1)
    srcs = {"S2": s2, "G3": g3, **{s: heat[s] for s in HEAT}}
    ss = []
    for i in ims:
        img = None
        for j, a in enumerate(gold.get(i, [])):
            if a["class_id"] != "spaced_strand":
                continue
            if img is None:
                img = np.asarray(Image.open(ROOT / C["data"]["root"] / mf[i]["path"]).convert("L"), float)
            x, y, w, h = (int(round(v)) for v in a["bbox"])
            inner = img[max(0, y):y + h, max(0, x):x + w]
            m = max(4, min(w, h) // 2)
            outer = img[max(0, y - m):y + h + m, max(0, x - m):x + w + m]
            ring = (outer.sum() - inner.sum()) / max(1, outer.size - inner.size)
            ss.append({"image_id": i, "short": min(w, h), "long": max(w, h), "aspect": round(max(w, h) / max(1, min(w, h)), 2),
                       "contrast": round(abs(float(inner.mean()) - ring) / 255, 4),
                       "touched_by": [s for s, P_ in srcs.items() if any(rs.iou(p["box"], a["bbox"]) >= 0.1
                                                                          for p in P_.get(i, []))]})
    other = [a for a in ann if a["class_id"] != "spaced_strand"]
    ss_sum = {"n": len(ss), "short_median": float(np.median([s["short"] for s in ss])),
              "long_median": float(np.median([s["long"] for s in ss])),
              "aspect_median": float(np.median([s["aspect"] for s in ss])),
              "contrast_median": float(np.median([s["contrast"] for s in ss])),
              "other_classes_short_median": float(np.median([min(a["bbox"][2:]) for a in other])),
              "touched_iou01": {s: sum(s in x["touched_by"] for x in ss) for s in srcs},
              "touched_by_none": sum(not x["touched_by"] for x in ss)}
    out = {"exp": C["exp"], "label": "exploratory — dot sang loc CPU cuoi (QD 94); E1 uu ai nguon tao gold (126 / 188 vet tu S3-S5)",
           "n_images": len(ims), "n_gold": sum(len(v) for v in gold.values()), "configs": res, "s2_g3_box_pairs": pair,
           "spaced_strand": ss_sum, "spaced_strand_items": ss, "at": _now()}
    _write(RES / "screen.json", out)
    L = ["| Cấu hình | Nháp | Nháp / ảnh | TP | P | R | F1 @0,3 | F1 @0,5 | Nháp / 5 ảnh Good | spaced_strand | TP mới so S2 | TP mất so S2 | ΔF1 so S2 [KTC] |",
         "|" + "---|" * 13]
    for name, r in res.items():
        d = r.get("delta_vs_s2", {}).get("dF1")
        L.append(f"| {name} | {r['n_pred']} | {r['per_image']} | {r['tp']} | {r['p']} | {r['r']} | {r['f1']} | {r['f1_iou05']} | "
                 f"{r['fp_good']} | {r['spaced_strand']} | {r['tp_new_vs_s2']} | {r['tp_lost_vs_s2']} | "
                 + (f"{d['obs']:+.3f} [{d['ci95'][0]:+.3f}; {d['ci95'][1]:+.3f}]" if d else "—") + " |")
    L += ["", f"Box S2 ↔ G3 trực tiếp: {pair}", "", f"spaced_strand: {json.dumps(ss_sum, ensure_ascii=False)}"]
    (RES / "screen.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def region_prompt():
    from lvl import region
    return region.build_prompt(C["negatives"])


def _ladder_pp():
    """region.postprocess cho A2 (k5=False — cat cu co chu y giu loi phong), A3 va A5 (K5 that)."""
    from lvl import region
    out = {}
    for b, f, k5 in (("A2", "ladder_a2_qwen.jsonl", False), ("A3", "ladder_a3_qwen.jsonl", True),
                     ("A5", "ladder_a5_qwen.jsonl", True)):
        by = {}
        for r in _jl(RUNS / f):
            by.setdefault(r["image_id"], []).append(r)
        out[b] = {}
        for i, rows in by.items():
            rows = sorted(rows, key=lambda r: r["tile_index"])
            p = region.postprocess(i, [{"tile": r["tile"], "design_wh": r["design_wh"], "rec": r["rec"], "run_id": r["run_id"]}
                                       for r in rows], whole_frac=C["region"]["whole_frac"], nms_iou=C["region"]["nms_iou"],
                                   k5=k5)
            p["tiles"] = [r["tile"] for r in rows]
            p["zoom_real"] = [round(r["rec"]["resized_wh"][0] / (r["tile"][2] - r["tile"][0]), 3) for r in rows]
            out[b][i] = p
    return out


def ladder():
    """Cham A0-A4 bang region_score.score (2 thuoc + pheu + mau so + KTC theo don vi) -> results/ladder.json + ladder.md."""
    import numpy as np

    from lvl import region_score as rs
    man, ann, labels = gold_dev()
    mf = manifest()
    ims = sorted(man["images"])
    images = {i: labels.get(i) or ("Good" if not any(a["image_id"] == i for a in ann) else "Anomaly") for i in ims}
    units = {i: mf[i]["physical_unit_id"] for i in ims}
    gold = {}
    for a in ann:
        gold.setdefault(a["image_id"], []).append({"bbox": a["bbox"], "class_id": a["class_id"], "unit": units[a["image_id"]],
                                                   "mask": _LazyMask(a["mask"]) if a.get("mask") else None})
    bacs = {}
    for b, qf, sf in (("A0", "cold_qwen.jsonl", "cold_sam.jsonl"), ("A1", "cold_qwen_crop.jsonl", "cold_sam_crop.jsonl")):
        q, s = _jl(E40 / qf), {(r["image_id"], r["class_id"]): r for r in _jl(E40 / sf)}
        preds, raw, unread = {}, 0, 0
        for r in q:
            if r["image_id"] not in images:
                continue
            if r.get("boxes_xywh") is None:
                unread += 1
                continue
            dm = {tuple(d["box_xywh"]): d["mask_rle"] for d in (s.get((r["image_id"], r["class_id"])) or {}).get("dets", [])}
            for bx in r["boxes_xywh"]:
                raw += 1
                m = dm.get(tuple(bx))
                preds.setdefault(r["image_id"], []).append({"box": bx, "class_id": r["class_id"],
                                                            "mask": _LazyMask(m) if m else None})
        bacs[b] = {"preds": preds, "counts_src": {"raw": raw, "unreadable": unread, "filtered_whole": 0, "after_nms": raw},
                   "filtered": None, "calls": len([r for r in q if r["image_id"] in images])}
    pp = _ladder_pp()
    sam = {(r["bac"], r["image_id"]): r for r in _jl(RUNS / "ladder_sam.jsonl")}
    for b in ("A2", "A3", "A4", "A5"):
        src = pp[{"A2": "A2", "A5": "A5"}.get(b, "A3")]
        if not src or not any(k[0] == b for k in sam):
            print(f"{b}: chua chay ladder_gpu — bo qua", flush=True)
            continue
        preds, cnt = {}, {"raw": 0, "unreadable": 0, "filtered_whole": 0, "after_nms": 0}
        for i in ims:
            p = src.get(i)
            if p is None:
                raise SystemExit(f"{b}: thieu du doan Qwen cho {i} — chay ladder_gpu truoc")
            for k in cnt:
                cnt[k] += p["counts"][k]
            dets = (sam.get((b, i)) or {}).get("dets")
            if dets is None:
                raise SystemExit(f"{b}: thieu SAM 3 cho {i} — chay ladder_gpu truoc")
            preds[i] = [{"box": d["box"], "class_id": "_region", "mask": _LazyMask(d["mask_rle"]) if d["mask_rle"] else None}
                        for d in dets]
        zr = [z for p in src.values() for z in p["zoom_real"]]
        bacs[b] = {"preds": preds, "counts_src": cnt, "filtered": {i: [f["box"] for f in src[i]["filtered"]] for i in ims},
                   "calls": sum(len(p["tiles"]) for p in src.values()),
                   "zoom_real_median": round(float(np.median(zr)), 3) if zr else None}
    if (RUNS / XQ).exists():                                               # A6-A8 exploratory (QD 89)
        for b, kinds in KINDS.items():
            src = _pp_x(kinds)
            if len(src) < len(ims) or not all((b, i) in sam for i in ims):
                print(f"{b}: chua du — chay a678_gpu", flush=True)
                continue
            cnt = {"raw": 0, "unreadable": 0, "filtered_whole": 0, "after_nms": 0}
            for i in ims:
                for k in cnt:
                    cnt[k] += src[i]["counts"][k]
            preds = {i: [{"box": d["box"], "class_id": "_region", "score": d.get("score"),
                          "mask": _LazyMask(d["mask_rle"]) if d["mask_rle"] else None} for d in sam[(b, i)]["dets"]] for i in ims}
            bacs[b] = {"preds": preds, "counts_src": cnt, "filtered": {i: [f["box"] for f in src[i]["filtered"]] for i in ims},
                       "calls": sum(len(p["rows"]) for p in src.values())}
    if all(("A10", i) in sam for i in ims):                                 # A10 exploratory (QD 91)
        src = _pp_a10(ims)
        cnt = {"raw": 0, "unreadable": 0, "filtered_whole": 0, "after_nms": 0}
        for i in ims:
            for k in cnt:
                cnt[k] += src[i]["counts"][k]
        bacs["A10"] = {"preds": {i: [{"box": d["box"], "class_id": "_region", "score": d.get("score"),
                                      "mask": _LazyMask(d["mask_rle"]) if d["mask_rle"] else None}
                                     for d in sam[("A10", i)]["dets"]] for i in ims},
                       "counts_src": cnt, "filtered": {i: [f["box"] for f in src[i]["filtered"]] for i in ims},
                       "calls": sum(p["n_calls"] for p in src.values())}
    if all(("A9", i) in sam for i in ims):                                  # A9 exploratory (QD 90)
        src = _pp_a9(ims)
        cnt = {"raw": 0, "unreadable": 0, "filtered_whole": 0, "after_nms": 0}
        for i in ims:
            for k in cnt:
                cnt[k] += src[i]["counts"][k]
        bacs["A9"] = {"preds": {i: [{"box": d["box"], "class_id": "_region",
                                     "mask": _LazyMask(d["mask_rle"]) if d["mask_rle"] else None}
                                    for d in sam[("A9", i)]["dets"]] for i in ims},
                      "counts_src": cnt, "filtered": {i: [f["box"] for f in src[i]["filtered"]] for i in ims},
                      "calls": sum(p["n_calls"] for p in src.values())}
    if all(("G3", i) in sam for i in ims):                                  # CT-050 GPT cung duong A3
        src = _pp_g3(ims)
        cnt = {"raw": 0, "unreadable": 0, "filtered_whole": 0, "after_nms": 0}
        for i in ims:
            for k in cnt:
                cnt[k] += src[i]["counts"][k]
        bacs["G3"] = {"preds": {i: [{"box": d["box"], "class_id": "_region",
                                     "mask": _LazyMask(d["mask_rle"]) if d["mask_rle"] else None}
                                    for d in sam[("G3", i)]["dets"]] for i in ims},
                      "counts_src": cnt, "filtered": {i: [f["box"] for f in src[i]["filtered"]] for i in ims},
                      "calls": sum(p["n_calls"] for p in src.values())}
    if all(b in bacs for b in A11_SRC):                                     # A11 gop (QD 92)
        bacs["A11"], bacs["A11_vote2"] = _union(bacs, ims)
    out = {"exp": C["exp"], "gold": {**C["data"]["gold_dev"], "note": "gold_andy v1 nguyen trang (QD 86)"},
           "n_images": len(ims), "unit": "physical_unit_id (bootstrap)", "gate_ref": C["gate"], "bacs": {}, "at": _now()}
    for b, d in bacs.items():
        r = rs.score(d["preds"], gold, images, units, counts_src=d["counts_src"], filtered=d["filtered"], n_boot=2000, seed=C["seed"])
        good = [i for i in ims if str(images[i]).lower() == "good"]
        r["fp_on_good_images"] = sum(len(d["preds"].get(i, [])) for i in good)
        r["images_with_zero_pred"] = sum(1 for i in ims if not d["preds"].get(i))
        r["recall_by_gold_class_iou03"] = _recall_by_class(d["preds"], gold, ims)
        r["gate_dev_only"] = rs.gate(r["region"], C["gate"]["p_min"], C["gate"]["r_min"])
        r["calls"] = d["calls"]
        if d.get("zoom_real_median") is not None:
            r["zoom_real_median"] = d["zoom_real_median"]
        if b == "A5":
            r["label"] = "exploratory (QD 88, Andy #1308)"
        if b in KINDS:
            r["label"] = "exploratory (QD 89, Andy #1310)"
            r["score_sweep"] = _sweep(d["preds"], gold, ims)
        out["bacs"][b] = r
        g = r["region"]["0.3"]
        print(f"{b}: P {g['precision']} R {g['recall']} F1 {g['f1']} (tp {g['tp']} fp {g['fp']} fn {g['fn']}) "
              f"pred {r['denominators']['n_pred']} · {r['gate_dev_only']['outcome']}", flush=True)
    if "A5" in bacs:
        out["delta_A5_minus_A3"] = _paired_delta(bacs["A3"]["preds"], bacs["A5"]["preds"], gold, ims, units)
        out["delta_A5_minus_A3"]["boxes_per_call"] = _boxes_per_call("ladder_a5_qwen.jsonl")
        out["delta_A5_minus_A3"]["boxes_per_call_A3"] = _boxes_per_call("ladder_a3_qwen.jsonl")
        print("A5 - A3:", json.dumps(out["delta_A5_minus_A3"], ensure_ascii=False), flush=True)
    if "A9" in bacs:
        out["bacs"]["A9"]["label"] = "exploratory (QD 90, Andy #1313)"
    if "A10" in bacs:
        out["bacs"]["A10"]["label"] = "exploratory (QD 91, Andy #1315; ngoai le FID-008 P19 chi tren dev)"
        out["bacs"]["A10"]["score_sweep"] = _sweep(bacs["A10"]["preds"], gold, ims)
        out["a10_boxes_per_call"] = _boxes_per_call(A10Q)
    for b in ("A11", "A11_vote2"):
        if b in bacs:
            out["bacs"][b]["label"] = "exploratory (QD 92, Andy #1318)" + (" — bien the phu: >= 2 nguon dong y" if "vote" in b else "")
    if "G3" in bacs:
        out["bacs"]["G3"]["label"] = "CT-050: GPT cung o + cung cau hoi A3, chi gold_dev (gold thien GPT)"
        out["g3_boxes_per_call"] = _boxes_per_call(G3Q)
        g3 = sum(r["tokens_in"] for r in _jl(RUNS / G3Q)), sum(r["tokens_out"] for r in _jl(RUNS / G3Q))
        out["g3_cost"] = {"tokens_in": g3[0], "tokens_out": g3[1],
                          "usd_est": round((g3[0] * G3_PRICE["in"] + g3[1] * G3_PRICE["out"]) / 1e6, 3), "price": G3_PRICE}
    for b in (*KINDS, "A9", "A10", "A11", "A11_vote2", "G3"):
        if b in bacs:
            out[f"delta_{b}_minus_A3"] = _paired_delta(bacs["A3"]["preds"], bacs[b]["preds"], gold, ims, units)
            print(f"{b} - A3:", json.dumps(out[f"delta_{b}_minus_A3"], ensure_ascii=False), flush=True)
    if "A6" in bacs:
        out["a6_same_boxes_as_a3"] = _same_a6_a3()
        print("A6 box trung A3:", out["a6_same_boxes_as_a3"], flush=True)
    _write(RES / "ladder.json", out)
    _ladder_md(out)


A11_SRC = ("A3", "A8", "A10", "A9")


def _union(bacs, ims, nms_iou=None):
    """A11: gop nhap sau loc cua A3 + A8 + A10 + A9; NMS giu box nho truoc (nhu region.postprocess), dem so NGUON (bac)
    dong y. Mask = mask SAM 3 ca khung co san cua box duoc giu. -> (A11 tat ca, A11_vote2 chi box >= 2 nguon)."""
    from lvl import region_score as rs
    thr = nms_iou or C["region"]["nms_iou"]
    allp, v2p, raw = {}, {}, 0
    for i in ims:
        pool = [(p, b) for b in A11_SRC for p in bacs[b]["preds"].get(i, [])]
        raw += len(pool)
        keep = []
        for p, b in sorted(pool, key=lambda t: t[0]["box"][2] * t[0]["box"][3]):
            hit = next((k for k in keep if rs.iou(p["box"], k["box"]) >= thr), None)
            if hit is None:
                keep.append({"box": p["box"], "class_id": "_region", "mask": p.get("mask"), "sources": {b}})
            else:
                hit["sources"].add(b)
        for k in keep:
            k["n_sources"] = len(k["sources"])
            k["sources"] = sorted(k["sources"])
        allp[i] = keep
        v2p[i] = [k for k in keep if k["n_sources"] >= 2]
    mk = lambda P: {"preds": P, "counts_src": {"raw": raw, "unreadable": 0, "filtered_whole": 0,  # noqa: E731
                                                "after_nms": sum(len(v) for v in P.values()),
                                                "note": "raw = tong nhap sau loc cua 4 bac nguon"},
                    "filtered": None, "calls": sum(bacs[b]["calls"] for b in A11_SRC)}
    return mk(allp), mk(v2p)


def _paired_delta(pa, pb, gold, ims, units, n_boot=2000):
    """Hieu (b - a) P / R / F1 @0,3, bootstrap CAP theo don vi (cung mau lai cho 2 bac)."""
    import numpy as np

    from lvl import region_score as rs
    ca, cb = rs._counts(pa, gold, ims, rs.IOU_MAIN), rs._counts(pb, gold, ims, rs.IOU_MAIN)

    def prf(c, idx):
        tp, fp, fn = (sum(c[i][k] for i in idx) for k in range(3))
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        return p, r, (2 * p * r / (p + r) if p + r else 0.0)

    U = sorted({units[i] for i in ims})
    by_u = {u: [i for i in ims if units[i] == u] for u in U}
    rng = np.random.default_rng(C["seed"])
    d = []
    for _ in range(n_boot):
        s = [i for u in rng.choice(U, len(U)) for i in by_u[u]]
        d.append([x - y for x, y in zip(prf(cb, s), prf(ca, s))])
    d = np.array(d)
    obs = [x - y for x, y in zip(prf(cb, ims), prf(ca, ims))]
    return {n: {"obs": round(o, 4), "ci95": [round(float(np.percentile(d[:, k], 2.5)), 4),
                                             round(float(np.percentile(d[:, k], 97.5)), 4)]}
            for k, (n, o) in enumerate(zip(("dP", "dR", "dF1"), obs))}


def _sweep(preds, gold, ims):
    """Quet nguong diem (phu, lac quan — chon tren dev): diem P / R / F1 @0,3 moi nguong + AP (bao P, bac thang)."""
    from lvl import region_score as rs
    sc = sorted({p["score"] for i in ims for p in preds.get(i, []) if p.get("score") is not None}, reverse=True)
    if not sc:
        return None
    pts = []
    for t in sc:
        sub = {i: [p for p in preds.get(i, []) if p.get("score") is not None and p["score"] >= t] for i in ims}
        c = rs._counts(sub, gold, ims, rs.IOU_MAIN)
        tp, fp, fn = (sum(v[k] for v in c.values()) for k in range(3))
        P = tp / (tp + fp) if tp + fp else 0.0
        R = tp / (tp + fn) if tp + fn else 0.0
        pts.append({"thr": t, "n": tp + fp, "tp": tp, "p": round(P, 4), "r": round(R, 4),
                    "f1": round(2 * P * R / (P + R), 4) if P + R else 0.0})
    ap, prev_r = 0.0, 0.0
    for k, q in enumerate(pts):
        pmax = max(x["p"] for x in pts[k:])
        ap += (q["r"] - prev_r) * pmax
        prev_r = q["r"]
    best = max(pts, key=lambda q: q["f1"])
    return {"ap_iou03": round(ap, 4), "best_f1": best, "n_thresholds": len(pts),
            "points": pts[:: max(1, len(pts) // 25)] + [pts[-1]]}


def _same_a6_a3():
    """A6 = A3 chay lai tham lam: box tho tung o phai trung (kiem tai lap)."""
    from lvl import vlm_run
    a3 = {(r["image_id"], r["tile_index"]): r["rec"] for r in _jl(RUNS / "ladder_a3_qwen.jsonl")}
    same = diff = 0
    for r in _jl(RUNS / XQ):
        if r["kind"] != "a6":
            continue
        a = vlm_run.parse({**a3[(r["image_id"], r["parent_tile"])], "img_wh": [1000, 1000]}, "rel1000")
        b = vlm_run.parse({**r["rec"], "img_wh": [1000, 1000]}, "rel1000")
        if a == b:
            same += 1
        else:
            diff += 1
    return {"same": same, "diff": diff}


def _boxes_per_call(fname):
    import collections

    from lvl import vlm_run
    c = collections.Counter()
    for r in _jl(RUNS / fname):
        bx = vlm_run.parse({**r["rec"], "img_wh": [1000, 1000]}, "rel1000")
        c["none" if bx is None else str(len(bx))] += 1
    return dict(sorted(c.items()))


def _recall_by_class(preds, gold, ims):
    from lvl import region_score as rs
    hit, tot = {}, {}
    for i in ims:
        G = gold.get(i, [])
        for g in G:
            tot[g["class_id"]] = tot.get(g["class_id"], 0) + 1
        for _, j, _ in rs._match(preds.get(i, []), G, rs.IOU_MAIN):
            hit[G[j]["class_id"]] = hit.get(G[j]["class_id"], 0) + 1
    return {c: f"{hit.get(c, 0)}/{n}" for c, n in sorted(tot.items())}


def _ladder_md(out):
    L = ["| Bậc | Lượt hỏi | Box thô | Lọc cả ô | Sau NMS | Nháp chấm | P @0,3 [KTC] | R @0,3 [KTC] | F1 @0,3 | F1 @0,5 | "
         "Nháp trên ảnh Good | Ảnh 0 nháp | Box lọc chạm gold | mIoU mask (cặp khớp) | GP5 (dev) |", "|" + "---|" * 15]
    for b, r in out["bacs"].items():
        d, g, g5 = r["denominators"], r["region"]["0.3"], r["region"]["0.5"]
        L.append(f"| {b} | {r['calls']} | {d.get('raw')} | {d.get('filtered_whole')} | {d.get('after_nms')} | {d['n_pred']} | "
                 f"{g['precision']} {g['precision_ci95']} | {g['recall']} {g['recall_ci95']} | {g['f1']} | {g5['f1']} | "
                 f"{r['fp_on_good_images']} | {r['images_with_zero_pred']} | {d.get('filtered_touching_gold', '—')} | "
                 f"{r['masks']['miou_on_matched']} | {r['gate_dev_only']['outcome']} |")
    L += ["", "Phễu (tích luỹ, cặp khớp tầng 1):", ""]
    for b, r in out["bacs"].items():
        L.append(f"- {b}: " + " → ".join(f"{f['tang']} {f['n']}" for f in r["funnel"][:4]) +
                 (f" · E10 có lớp @0,5 F1 {r['e10_class_aware']['f1']}" if r["e10_class_aware"] else ""))
    L += ["", "Recall theo lớp gold @0,3 (không xét lớp nháp):", ""]
    for b, r in out["bacs"].items():
        L.append(f"- {b}: " + " · ".join(f"{c} {v}" for c, v in r["recall_by_gold_class_iou03"].items()))
    (RES / "ladder.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


def lock_config_a3():
    """QD 87 (Andy #1303 "Khoa A3"): CONFIG_LOCKED cau hinh A3 + nguong GP5 (chot TRUOC khi cham gold_final)."""
    from lvl import prep, region
    from lvl.pipeline import open_project
    prompt = region.build_prompt(C["negatives"])
    m = C["models"][0]
    config = {"source": {"kind": "region_open_question", "bac": "A3", "whole_frac": C["region"]["whole_frac"],
                         "nms_iou": C["region"]["nms_iou"], "class_in_prompt": False},
              "prep": {**C["prep"], "prep_hash": prep.prep_hash(C["prep"])},
              "prompt": {"text": prompt, "sha256": _sha(prompt), "negatives": C["negatives"], "generation": C["generation"]},
              "model": {"hf_id": m["hf_id"], "dtype": m["dtype"], "quant": m["quant"], "max_pixels": C["max_pixels"]},
              "revision": m["revision"],
              "sam3": {**C["segmenter"], "run_on": "full_frame"},
              "dev_evidence": {"ladder": str((RES / "ladder.json").relative_to(ROOT)).replace("\\", "/"), "f1_iou03": 0.1318,
                               "gold_dev": C["data"]["gold_dev"]["version"]}}
    pl = open_project(C["project"])
    r = pl.lock_config(config, C["gate"], "gold_final_v1", C["by"],
                       "QD 87: khoa A3 sau thang A0-A4 tren gold_dev (EXP-041 README §4c); SAM 3 ca khung")
    print(json.dumps(r, ensure_ascii=False), flush=True)
    _write(RES / "config_locked.json", {"result": r, "config": config, "gate": C["gate"], "gold_version": "gold_final_v1",
                                        "at": _now()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["roles_dev", "audit_set", "qwen", "sam", "k9", "k9_fig", "ladder_gpu", "ladder",
                                     "lock_config_a3", "a5_gpu", "a678_gpu", "a9_gpu", "a10_gpu", "ct050_gpt", "ct050_sam", "screen"])
    ap.add_argument("--set", default="audit", choices=["audit", "dev"], help="a9_gpu: audit (7 anh K9 + hinh) | dev (50 anh)")
    ap.add_argument("--mode", default="check", choices=["check", "run"], help="ct050_gpt: check (1 o) | run (150 o, <= 2 USD)")
    a = ap.parse_args()
    if a.step == "a9_gpu":
        a9_gpu(a.set)
    elif a.step == "ct050_gpt":
        ct050_gpt(a.mode)
    else:
        globals()[a.step]()
