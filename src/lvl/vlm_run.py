"""VLM zero-shot tai cho, TUNG LOP (slide 1 o 3 "VLM finds items") — LVL-FID-001 §3.3 vlm/qwen + bench.
Luu cau tra loi tho + thoi gian + VRAM sau MOI luot (chay lai bo qua luot da co). Thang toa do kiem tren khung DEV (T3).
@req SRS-P1-002 SRS-P1-003"""
import json
import statistics
import time
from pathlib import Path

from .data import load_cableinspect, read_ids
from .score import Pred, evaluate, evaluate_per_class, nms

ROOT = Path(__file__).resolve().parents[2]
SCALES = ("rel1000", "pixel_resized", "pixel_orig")


def _model_cfg(c, key):
    for m in c["models"]:
        if m["key"] == key:
            return m
    raise SystemExit(f"khong co model {key} trong config")


def load(c, key):
    import torch
    from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig
    m = _model_cfg(c, key)
    cache = str(ROOT / "models" / "hf")
    t = time.time()
    kw = {"dtype": torch.float16, "device_map": "cuda:0", "cache_dir": cache}
    if m.get("quant") == "nf4_4bit":
        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForImageTextToText.from_pretrained(m["hf_id"], **kw).eval()
    proc = AutoProcessor.from_pretrained(m["hf_id"], cache_dir=cache)
    mp = c.get("max_pixels")
    if mp:
        proc.image_processor.size = {"shortest_edge": proc.image_processor.size.get("shortest_edge", 65536), "longest_edge": int(mp)}
    return model, proc, time.time() - t


def prompt_for(c, cls):
    return c["prompt_template"].replace("{prompt}", c["class_prompts"][cls]).replace("{name}", cls)


def ask(model, proc, image_path, text, gen):
    import torch
    from PIL import Image
    img = Image.open(image_path).convert("RGB")
    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": text}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt").to(model.device)
    ps = getattr(proc.image_processor, "patch_size", 16)
    _, gh, gw = (int(x) for x in inp["image_grid_thw"][0])
    torch.cuda.reset_peak_memory_stats()
    t = time.time()
    with torch.inference_mode():
        out = model.generate(**inp, do_sample=gen.get("do_sample", False), max_new_tokens=gen.get("max_new_tokens", 512))
    torch.cuda.synchronize()
    raw = proc.decode(out[0][inp["input_ids"].shape[1]:], skip_special_tokens=True)
    rec = {"raw": raw, "sec": round(time.time() - t, 3), "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2**20),
           "resized_wh": [gw * ps, gh * ps], "img_wh": list(img.size)}
    del inp, out
    torch.cuda.empty_cache()
    return rec


def parse(rec, scale):
    """-> [(x, y, w, h)] pixel anh goc; None neu khong doc duoc (khac voi [] = model noi khong co)."""
    raw = rec["raw"]
    s, e = raw.find("["), raw.rfind("]") + 1
    if s < 0 or e <= s:
        return [] if "none" in raw.lower() or raw.strip() in ("", "[]") else None
    try:
        items = json.loads(raw[s:e])
    except Exception:
        return None
    W, H = rec["img_wh"]
    rw, rh = rec["resized_wh"]

    def _sx(v):
        return v * W / 1000 if scale == "rel1000" else (v * W / rw if scale == "pixel_resized" else v)

    def _sy(v):
        return v * H / 1000 if scale == "rel1000" else (v * H / rh if scale == "pixel_resized" else v)

    out = []
    for it in items if isinstance(items, list) else []:
        b = it.get("bbox_2d") if isinstance(it, dict) else None
        pt = it.get("point_2d") if isinstance(it, dict) else None
        if not b and pt and len(pt) == 2:
            # DIEM (type = point, SL1-3 "Boxes or points"; Andy #268): luu dang box w = h = 0 (FID-001 §3.4)
            try:
                x, y = _sx(float(pt[0])), _sy(float(pt[1]))
            except (TypeError, ValueError):
                continue
            if 0 <= x <= W and 0 <= y <= H:
                out.append((x, y, 0.0, 0.0))
            continue
        if not b or len(b) != 4:
            continue
        x1, y1, x2, y2 = (float(v) for v in b)
        if scale == "rel1000":
            x1, x2, y1, y2 = x1 * W / 1000, x2 * W / 1000, y1 * H / 1000, y2 * H / 1000
        elif scale == "pixel_resized":
            x1, x2, y1, y2 = x1 * W / rw, x2 * W / rw, y1 * H / rh, y2 * H / rh
        x1, y1, x2, y2 = max(0, x1), max(0, y1), min(W, x2), min(H, y2)
        if x2 > x1 and y2 > y1:
            out.append((x1, y1, x2 - x1, y2 - y1))
    return out


def _jsonl(p):
    if not p.exists():
        return {}
    d = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            d[(r["frame_id"], r["cls"])] = r
    return d


def _run_calls(c, key, calls, out_path, ds):
    done = _jsonl(out_path)
    todo = [x for x in calls if x not in done]
    print(f"{key}: {len(calls)} luot, da co {len(done)}, con {len(todo)}", flush=True)
    if not todo:
        return done
    model, proc, load_s = load(c, key)
    print(f"nap model {load_s:.1f}s", flush=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out_path, "a", encoding="utf-8") as f:
            for i, (fid, cls) in enumerate(todo):
                rec = ask(model, proc, ds.frames[fid].path, prompt_for(c, cls), c.get("generation", {}))
                rec.update({"frame_id": fid, "cls": cls, "model": key, "load_sec": round(load_s, 1)})
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                done[(fid, cls)] = rec
                if i % 25 == 0 or i == len(todo) - 1:
                    print(f"({i + 1}/{len(todo)}) {fid} {cls} {rec['sec']}s {rec['vram_peak_mb']}MB :: {rec['raw'][:100]!r}", flush=True)
    finally:
        del model, proc
        release()                       # CA-012: buoc sau (vd B4 -> B5) khong duoc nap them ban thu hai khi ban cu con tren GPU
    return done


def release():
    """Giai phong bo nho GPU sau khi xoa model (gc + empty_cache) — moi buoc nap model xong phai goi (CA-012, EXP-002 4B)."""
    import gc
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


def coordcheck(c, key, limit=0):
    """B4 / T3: chi khung DEV (train). Moi khung co loi x moi lop co tren khung -> chon thang toa do cho IoU trung vi cao nhat."""
    from .score import _hit as iou                 # box: IoU · diem (w = h = 0): 1 neu nam trong box gold (FID-001 §3.4)
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(read_ids(c["_dir"] / c.get("dev", {}).get("frames", "frames_train20.txt")))
    calls = sorted({(g.frame_id, g.label) for g in ds.gts if g.label in c["class_prompts"]})
    calls = calls[:limit] if limit else calls
    recs = _run_calls(c, key, calls, _runs(c) / f"dev_{key}.jsonl", ds)
    res = {"model": key, "calls": len(calls), "scales": {}}
    for sc in SCALES:
        best = []
        for (fid, cls) in calls:
            boxes = parse(recs[(fid, cls)], sc) or []
            for g in [g for g in ds.gts if g.frame_id == fid and g.label == cls]:
                best.append(max((iou(b, g.box) for b in boxes), default=0.0))
        res["scales"][sc] = {"median_best_iou": statistics.median(best) if best else 0.0, "n_gt": len(best),
                             "hit_iou03": sum(1 for x in best if x >= 0.3)}
    res["chosen"], res["t3_ok"] = t3_choose(res["scales"])
    res["unparsed"] = sum(1 for k in calls if parse(recs[k], "rel1000") is None)
    print(json.dumps({k: v for k, v in res.items()}, indent=1))
    d = c["_dir"] / "results"
    d.mkdir(exist_ok=True)
    (d / f"coord_check_{key}.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


def t3_choose(scales):
    """FID-001 v2.0 T3 (CA-005): chon cach doc toa do co SO BOX TRUNG (IoU >= 0,3) nhieu nhat; dat khi >= 3 lan cach thu hai
    (cach thu hai = 0 -> can >= 1 trung). T3 kiem doc dung thang, khong kiem model gioi. Tra ve (cach_chon, dat)."""
    order = sorted(scales, key=lambda s: (scales[s]["hit_iou03"], scales[s]["median_best_iou"]), reverse=True)
    best, second = scales[order[0]]["hit_iou03"], scales[order[1]]["hit_iou03"] if len(order) > 1 else 0
    return order[0], (best >= 1 if second == 0 else best >= 3 * second)


def _gold_sets(c):
    """Tap gold khai trong config `gold:` -> {ten: [frame_id]} (EXP-001: G579 + G_bal; EXP-002: VAL v0.3-LVL)."""
    return {name: read_ids(c["_dir"] / g["frames"]) for name, g in c["gold"].items()}


def _runs(c):
    return ROOT / "runs" / c.get("exp", "LVL-EXP-001")


def run(c, key, limit=0):
    """B5: moi lop x moi khung cua moi tap gold trong config (hop cac tap)."""
    ds = load_cableinspect(ROOT / c["data"]["root"])
    ids = sorted({f for v in _gold_sets(c).values() for f in v})
    calls = [(f, cls) for f in ids for cls in sorted(c["class_prompts"])]
    calls = calls[:limit] if limit else calls
    out = _runs(c) / f"pred_{key}.jsonl"
    src = next((m.get("reuse_raw_from") for m in c["models"] if m["key"] == key), None)
    if src and not out.exists():
        # du lieu tho cung loi goi (cung prompt / anh / max_pixels) -> dung lai, khong chay lai (CA-007)
        keep = set(calls)
        lines = [ln for ln in (ROOT / src).read_text(encoding="utf-8-sig").splitlines()
                 if ln.strip() and (json.loads(ln)["frame_id"], json.loads(ln)["cls"]) in keep]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        print(f"{key}: dung lai {len(lines)} luot tu {src}", flush=True)
    _run_calls(c, key, calls, out, ds)


def score(c, key, limit=0):
    """B6: cham TUNG LOP (G-can, G579) + GOP (G579). Thang toa do tu results/coord_check_<key>.json."""
    cc = json.loads((c["_dir"] / "results" / f"coord_check_{key}.json").read_text(encoding="utf-8"))
    sc = cc["chosen"]
    ds = load_cableinspect(ROOT / c["data"]["root"])
    sets = _gold_sets(c)
    ids = sorted({f for v in sets.values() for f in v})
    recs = {k: v for k, v in _jsonl(_runs(c) / f"pred_{key}.jsonl").items() if k[0] in set(ids)}
    classes = sorted(c["class_prompts"])
    preds, unparsed = [], 0
    for (fid, cls), r in recs.items():
        b = parse(r, sc)
        if b is None:
            unparsed += 1
            continue
        preds += [Pred(fid, x, cls, 0.5) for x in b]
    secs = sorted(r["sec"] for r in recs.values())
    perf = {"calls": len(recs), "expected_calls": len(ids) * len(classes), "load_sec": max((r.get("load_sec", 0) for r in recs.values()), default=0),
            "sec_median": statistics.median(secs) if secs else None, "sec_p90": secs[int(0.9 * (len(secs) - 1))] if secs else None,
            "vram_peak_mb": max((r["vram_peak_mb"] for r in recs.values()), default=None), "unparsed": unparsed,
            "unparsed_frac": unparsed / len(recs) if recs else None, "coord_scale": sc, **_versions(c, key)}
    out = {"model": key, "perf": perf}
    gs = c.get("gold_store")
    if gs:
        # gold DA DONG BANG, doc qua read_for_scoring (FID-003 §3.5) — khong doc nhan tho tu du lieu
        from .score_mask import gold_box_gts
        from .store import ProjectStore
        g_all, fr_all, metas = gold_box_gts(ProjectStore(ROOT / gs["root"], gs["project_id"]), gs["versions"],
                                            f"{c.get('exp', 'EXP')} cham {key}", "lvl.vlm_run")
        name_of = {cid: cid.replace("_", " ") for cid in gs["versions"]}          # class_id -> ten lop trong class_prompts
        g_all = [g.__class__(g.frame_id, g.box, name_of[g.label], g.unit) for g in g_all]
        out["gold_meta"] = metas
    for name, fids in sets.items():
        if gs:
            fr = {f: fr_all[f] for f in fids}
            gts = [g for g in g_all if g.frame_id in fr]
        else:
            sub = ds.subset(fids)
            fr = {k: v.group for k, v in sub.frames.items()}
            gts = sub.gts
        out[name] = {"per_class": {k: _b(v) for k, v in evaluate_per_class(fr, preds, gts, classes).items()}}
        if c["gold"][name].get("aggregate", name == "G579"):
            agg = nms([Pred(p.frame_id, p.box, "defect", p.score) for p in preds])
            agg_gts = [g.__class__(g.frame_id, g.box, "defect", g.unit) for g in gts]
            out[name]["aggregate"] = _b(evaluate(fr, agg, agg_gts))
            out[name]["aggregate_by_group"] = {grp: evaluate({k: v for k, v in fr.items() if v == grp}, agg, agg_gts, n_boot=200)["f1"]
                                               for grp in sorted(set(fr.values()))}
    d = c["_dir"] / "results"
    (d / f"metrics_{key}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(perf, indent=1))
    for name in sets:
        for k, v in out[name]["per_class"].items():
            print(f"{name} {k:15s} F1 {100 * (v['f1'] or 0):5.1f} P {100 * (v['precision'] or 0):5.1f} R {100 * (v['recall'] or 0):5.1f} n_gt {v['n_gt']}")
        if "aggregate" in out[name]:
            print(name, "gop F1", out[name]["aggregate"]["f1"])


def _versions(c, key):
    """Ban model / thu vien thuc te (LVL-CONS-002 §4): revision snapshot HF, transformers, torch, luong tu."""
    import torch
    import transformers
    from huggingface_hub import snapshot_download
    m = _model_cfg(c, key)
    try:
        rev = Path(snapshot_download(m["hf_id"], cache_dir=str(ROOT / "models" / "hf"), local_files_only=True)).name
    except Exception as e:
        rev = f"? ({type(e).__name__})"
    return {"hf_id": m["hf_id"], "revision": rev, "quant": m.get("quant"), "dtype": m.get("dtype"), "max_pixels": c.get("max_pixels"),
            "transformers": transformers.__version__, "torch": torch.__version__}


AGG_CLS = "__defect__"


def parse_gpt_style(rec, order="ymin_xmin"):
    """Dau ra theo schema GPT {"detections": [{"box_2d": [ymin, xmin, ymax, xmax], "confidence": c}]}, 0-1000.
    -> [((x, y, w, h), conf)] pixel anh goc; None neu khong doc duoc. order='xmin_ymin' = cach doc thu de chan doan."""
    raw = rec["raw"]
    s, e = raw.find("{"), raw.rfind("}") + 1
    try:
        dets = json.loads(raw[s:e]).get("detections", []) if s >= 0 and e > s else None
    except Exception:
        dets = None
    if dets is None:
        return None
    W, H = rec["img_wh"]
    out = []
    for d in dets if isinstance(dets, list) else []:
        b = d.get("box_2d") if isinstance(d, dict) else None
        if not b or len(b) != 4:
            continue
        a0, a1, a2, a3 = (float(v) for v in b)
        y1, x1, y2, x2 = (a0, a1, a2, a3) if order == "ymin_xmin" else (a1, a0, a3, a2)
        x1, x2, y1, y2 = max(0, x1 * W / 1000), min(W, x2 * W / 1000), max(0, y1 * H / 1000), min(H, y2 * H / 1000)
        if x2 > x1 and y2 > y1:
            out.append(((x1, y1, x2 - x1, y2 - y1), float(d.get("confidence", 0.5) or 0.5)))
    return out


def run_agg(c, key, limit=0):
    """Andy #75 (A): 1 luot / khung tren G-579 voi DUNG prompt 'defect' cua GPT -> so gop dung cach hoi."""
    ds = load_cableinspect(ROOT / c["data"]["root"])
    ids = read_ids(c["_dir"] / "frames_val579.txt")
    calls = [(f, AGG_CLS) for f in ids][: limit or None]
    c2 = dict(c, prompt_template="{prompt}", class_prompts={AGG_CLS: c["agg_run"]["prompt"]})
    _run_calls(c2, key, calls, _runs(c) / f"pred_agg_{key}.jsonl", ds)


def score_agg(c, key, limit=0):
    ds = load_cableinspect(ROOT / c["data"]["root"]).subset(read_ids(c["_dir"] / "frames_val579.txt"))
    recs = _jsonl(_runs(c) / f"pred_agg_{key}.jsonl")
    fr = {k: v.group for k, v in ds.frames.items()}
    gts = [g.__class__(g.frame_id, g.box, "defect", g.unit) for g in ds.gts]
    out = {"model": key, "protocol": "GPT prompt 'defect' (1 luot / khung)", "n_calls": len(recs)}
    for order in ("ymin_xmin", "xmin_ymin"):
        preds, bad = [], 0
        for (fid, _), r in recs.items():
            b = parse_gpt_style(r, order)
            if b is None:
                bad += 1
                continue
            preds += [Pred(fid, box, "defect", conf) for box, conf in b]
        out[order] = {**_b(evaluate(fr, preds, gts)), "unparsed": bad, "n_scores": len({p.score for p in preds})}
    secs = sorted(r["sec"] for r in recs.values())
    out["perf"] = {"sec_median": statistics.median(secs) if secs else None,
                   "vram_peak_mb": max((r["vram_peak_mb"] for r in recs.values()), default=None), **_versions(c, key)}
    (c["_dir"] / "results" / f"metrics_agg_{key}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n",
                                                                    encoding="utf-8", newline="\n")
    m = out["ymin_xmin"]
    print(f"[A] {key} gop prompt GPT: F1 {100 * (m['f1'] or 0):.1f} (doc xmin-truoc: {100 * (out['xmin_ymin']['f1'] or 0):.1f}) "
          f"unparsed {m['unparsed']} n_scores {m['n_scores']}")


def _b(r):
    return {k: r[k] for k in ("cutoff", "tp", "fp", "fn", "precision", "recall", "f1", "f1_ci95", "f1_iou0.5", "f1_iou0.7",
                              "n_frames", "n_gt", "n_pred", "image", "units_found", "n_units", "f1_crossfit")}
