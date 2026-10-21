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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["roles_dev", "audit_set", "qwen", "sam", "k9"])
    globals()[ap.parse_args().step]()
