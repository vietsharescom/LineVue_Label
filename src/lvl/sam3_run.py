"""Box / diem -> mask -> OBB qua giao dien segmenter chung (slide 1 o 4 "SAM 3 makes masks — Box prompt -> mask -> OBB").
LVL-FID-004 v1.0: §3.1 cong licence theo tung model + so dung · §3.2a giao dien segmenter (adapter dau tien SAM 3,
`Sam3TrackerModel`) · §3.2 chay theo pha, mot–mot prompt <-> mask, khong bo lang le · §3.5 schema dau ra.
Hinh hoc / so kiem: lvl.geometry. Moi doc / ghi qua ProjectStore (FID-002); KHONG co duong doc gold (FID-003 §3.5).

Hop dong voi API that cua SAM 3 (dang mask, thu tu, iou_scores) CHOT THEO SPIKE S0 (FID-004 T0) — S0 chua chay;
adapter duoi day viet theo ma nguon transformers 5.14.1 + cach Auto_Label goi (scripts/exp063_sam3_sanity.py, V1).

Chay that (sau S0, khi README EXP APPROVED):
  python -m lvl.sam3_run s0 --model-dir D:/Auto_Label/models/sam3 --image <anh> --box x y w h
@req SRS-CS-007 SRS-ST1-003"""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import geometry
from .gold import dataset_manifest_hash
from .store import ProjectStore, StoreError, _Lock, sha256_file

PROMPT_SOURCES = ("vlm", "reference")            # khong co "gold": gold chi FID-005 doc (FID-003 §3.5)
LICENCE_FIELDS = ("accepted_by", "date", "license_name", "license_date", "license_file_sha256", "model_revision",
                  "end_use_checked")
POSTPROCESS = {"mask_threshold": 0.0, "binarize": True, "resize": "processor.post_process_masks -> kich thuoc anh goc"}
USAGE_FILE = "segmenter_usage.jsonl"             # FID-004 §3.2a (doi ten tu sam3_usage.jsonl)


class LicenceError(RuntimeError):
    pass


class SegmenterError(RuntimeError):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ----------------------------------------------------------------------------- cong licence (§3.1) — truoc khi tai / nap
def model_revision(model_dir) -> str:
    """Revision Hugging Face cua trong so da tai: dong 1 cua .cache/huggingface/download/model.safetensors.metadata."""
    p = Path(model_dir) / ".cache" / "huggingface" / "download" / "model.safetensors.metadata"
    if not p.exists():
        raise LicenceError(f"khong xac dinh duoc revision model: thieu {p}")
    return p.read_text(encoding="utf-8").splitlines()[0].strip()


def check_licence(project_cfg: dict, licence_key: str, model_dir) -> dict:
    """Cong cung, khong co che do 'canh bao roi chay'. Dung (LicenceError) khi: thieu khoi / truong; end_use_checked != true;
    hash LICENSE hien co != license_file_sha256; revision model != model_revision. Tra ban chup khoi licence + bang chung.
    Co true KHONG phai ket luan phap ly — chi ghi ai da xac nhan, ban licence nao, cho du an nao."""
    if not model_dir:
        raise LicenceError("thieu segmenter.model_dir — khong kiem duoc LICENSE / revision")
    block = ((project_cfg.get("model_licences") or {}).get(licence_key))
    if not isinstance(block, dict):
        raise LicenceError(f"du an {project_cfg.get('project_id')!r} chua co khoi model_licences.{licence_key} — "
                           "Andy / James doc van ban goc roi dien (FID-004 §3.1, Q1)")
    missing = [k for k in LICENCE_FIELDS if block.get(k) in (None, "")]
    if missing:
        raise LicenceError(f"model_licences.{licence_key} thieu truong: {missing}")
    if block["end_use_checked"] is not True:
        raise LicenceError(f"model_licences.{licence_key}.end_use_checked phai la true (khoan 1.b.v)")
    lic = Path(block.get("license_file") or Path(model_dir) / "LICENSE")
    if not lic.exists():
        raise LicenceError(f"khong thay tep LICENSE: {lic}")
    sha = sha256_file(lic)
    if sha.lower() != str(block["license_file_sha256"]).lower():
        raise LicenceError(f"hash LICENSE {sha} khac license_file_sha256 da xac nhan — van ban licence da doi, xac nhan lai")
    rev = model_revision(model_dir)
    if rev != str(block["model_revision"]):
        raise LicenceError(f"revision model {rev} khac model_revision da xac nhan {block['model_revision']}")
    snap = {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in block.items()}   # YAML doc ngay -> date
    return {"licence_key": licence_key, **snap, "license_file_sha256_checked": sha, "model_revision_checked": rev}


# ----------------------------------------------------------------------------- giao dien segmenter (§3.2a)
class Segmenter:
    """Giao dien chung: load() · segment(image, prompts) -> [{mask, scores, chosen_index, note}] · unload().
    Adapter chi viet _embed + _predict; quy tac chon mask + kiem mot–mot nam o day -> giong nhau cho moi model."""
    name = "base"
    licence_key = None
    supports = frozenset()
    file_prefix = "seg"

    def __init__(self, cfg: dict):
        self.cfg = dict(cfg)

    def load(self):
        raise NotImplementedError

    def unload(self):
        pass

    def env(self) -> dict:
        return {}

    def vram_mb(self):
        """Dinh da cap phat (max_memory_allocated) tu lan dat lai gan nhat — KHONG phai muc hien tai."""
        return None

    def vram_now_mb(self):
        """Muc dang cap phat hien tai (memory_allocated) — dung cho 'sau nap' / 'sau giai phong' (EXP-003 §4.2)."""
        return None

    def reset_peak(self):
        pass

    def _embed(self, image):
        return image

    def _predict(self, state, kind: str, coords: list):
        """-> (masks, scores): masks[i] = mang (k, H, W) bool, scores[i] = k so, cho prompt thu i."""
        raise NotImplementedError

    def segment(self, image, prompts):
        """prompts: [{"type": "box", "xyxy": [...]}, {"type": "point", "xy": [...]},
        {"type": "combo", "points": [[x, y], ...], "labels": [1, 0, ...], "xyxy": [...] | None}] pixel anh goc.
        combo (FID-012 v1.3 §3.7): nhieu diem nhan 1 / 0 + box tuy chon trong MOT prompt; co box -> 1 mask,
        khong box -> nhieu mask, chon iou_scores cao nhat (cung luat point)."""
        for p in prompts:
            if p["type"] not in self.supports:
                raise SegmenterError(f"{self.name} khong ho tro prompt {p['type']!r}")
            if p["type"] == "combo":
                pts, lab = p.get("points") or [], p.get("labels") or []
                if len(pts) != len(lab) or not (pts or p.get("xyxy")) or any(v not in (0, 1) for v in lab):
                    raise SegmenterError(f"combo sai: {len(pts)} diem / {len(lab)} nhan, box {p.get('xyxy')}")
        state = self._embed(image)
        out = [None] * len(prompts)
        for kind, key in (("box", "xyxy"), ("point", "xy"), ("combo", None)):
            idx = [i for i, p in enumerate(prompts) if p["type"] == kind]
            if not idx:
                continue
            masks, scores = self._predict(state, kind, [prompts[i][key] if key else prompts[i] for i in idx])
            if len(masks) != len(idx) or len(scores) != len(idx):
                raise SegmenterError(f"{self.name}: {len(idx)} prompt {kind} nhung tra {len(masks)} mask / "
                                     f"{len(scores)} bo diem — khong doan thu tu")
            for i, mk, sc in zip(idx, masks, scores):
                mk, sc = np.asarray(mk), [float(s) for s in np.ravel(sc)]
                if mk.ndim == 2:
                    mk = mk[None]
                if len(mk) != len(sc) or not len(sc):
                    raise SegmenterError(f"{self.name}: so mask {len(mk)} != so diem {len(sc)} cho mot prompt")
                j = int(np.argmax(sc))                       # quy tac co dinh: iou_scores cao nhat (khong chon tren gold)
                note = None
                if kind == "box" and len(sc) > 1:
                    note = "api_tra_nhieu_mask_cho_box: chon iou_scores cao nhat"
                elif kind == "combo" and prompts[i].get("xyxy") and len(sc) > 1:
                    note = "api_tra_nhieu_mask_cho_combo_co_box: chon iou_scores cao nhat"
                out[i] = {"mask": mk[j].astype(bool), "scores": sc, "chosen_index": j, "note": note}
        return out


class Sam3TrackerSegmenter(Segmenter):
    """Adapter SAM 3 nhanh prompt hinh anh (`Sam3TrackerModel` + `Sam3TrackerProcessor`, transformers). FID-004 §3.2.
    Box: multimask_output=False (1 mask / box). Diem: multimask_output=True, nhan 1 (diem nam tren vat).
    Combo (FID-012 §3.7): moi prompt goi rieng (so diem khac nhau khong gop lo duoc); co box -> multimask False."""
    name = "sam3_tracker"
    licence_key = "sam3"
    supports = frozenset({"box", "point", "combo"})
    file_prefix = "sam3"

    def load(self):
        import torch
        from transformers import Sam3TrackerModel, Sam3TrackerProcessor
        self._torch = torch
        self.device = self.cfg.get("device", "cuda")
        self.dtype = {"fp16": torch.float16, "fp32": torch.float32}[self.cfg.get("precision", "fp16")]
        md = str(self.cfg["model_dir"])
        self.proc = Sam3TrackerProcessor.from_pretrained(md)
        self.model = Sam3TrackerModel.from_pretrained(md, dtype=self.dtype).to(self.device).eval()

    def unload(self):
        """Giai phong de pha sau (VLM / model khac) nap duoc — FID-004 §3.2 'theo pha'."""
        for k in ("model", "proc"):
            if hasattr(self, k):
                delattr(self, k)
        if getattr(self, "_torch", None) is not None and self._torch.cuda.is_available():
            self._torch.cuda.empty_cache()

    def env(self) -> dict:
        import torch
        import transformers
        return {"transformers": transformers.__version__, "torch": torch.__version__, "cuda": torch.version.cuda,
                "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}

    def vram_mb(self):
        t = getattr(self, "_torch", None)
        return round(t.cuda.max_memory_allocated() / 2**20, 1) if t is not None and t.cuda.is_available() else None

    def vram_now_mb(self):
        t = getattr(self, "_torch", None)
        return round(t.cuda.memory_allocated() / 2**20, 1) if t is not None and t.cuda.is_available() else None

    def reset_peak(self):
        t = getattr(self, "_torch", None)
        if t is not None and t.cuda.is_available():
            t.cuda.reset_peak_memory_stats()

    def _embed(self, image):
        torch = self._torch
        if isinstance(image, dict) and "pixels" in image:             # FID-017 F5 M4: tensor tu dung, khong qua resize
            pv = torch.as_tensor(image["pixels"])
            with torch.no_grad():
                emb = self.model.get_image_embeddings(pv.to(self.device, self.dtype))
            return {"emb": emb, "orig": [list(pv.shape[-2:])]}
        pv = self.proc(images=image, return_tensors="pt")
        with torch.no_grad():
            emb = self.model.get_image_embeddings(pv["pixel_values"].to(self.device, self.dtype))
        return {"emb": emb, "orig": pv["original_sizes"].tolist()}

    def _predict(self, state, kind, coords):
        torch = self._torch
        if kind == "combo":
            ms, ss = [], []
            for p in coords:
                args = {"original_sizes": state["orig"], "return_tensors": "pt"}
                if p.get("points"):
                    args["input_points"] = [[[list(map(float, q)) for q in p["points"]]]]
                    args["input_labels"] = [[[int(v) for v in p["labels"]]]]
                if p.get("xyxy"):
                    args["input_boxes"] = [[list(map(float, p["xyxy"]))]]
                inp = self.proc(**args)
                kw = {"multimask_output": not p.get("xyxy")}
                if p.get("points"):
                    kw["input_points"] = inp["input_points"].to(self.device, self.dtype)
                    kw["input_labels"] = inp["input_labels"].to(self.device)
                if p.get("xyxy"):
                    kw["input_boxes"] = inp["input_boxes"].to(self.device, self.dtype)
                with torch.no_grad():
                    out = self.model(image_embeddings=state["emb"], **kw)
                m = self.proc.post_process_masks(out.pred_masks.float().cpu(), state["orig"],
                                                 mask_threshold=POSTPROCESS["mask_threshold"],
                                                 binarize=POSTPROCESS["binarize"])[0]    # (1, k, H, W)
                ms.append(m[0].numpy().astype(bool))
                ss.append(out.iou_scores[0, 0].float().cpu().numpy())
            return ms, ss
        if kind == "box":
            inp = self.proc(input_boxes=[[list(map(float, b)) for b in coords]], original_sizes=state["orig"],
                            return_tensors="pt")
            kw = {"input_boxes": inp["input_boxes"].to(self.device, self.dtype),
                  "multimask_output": bool(self.cfg.get("box_multimask", False))}   # FID-017 F5: bien the chon theo iou_scores
        else:
            inp = self.proc(input_points=[[[list(map(float, p))] for p in coords]], input_labels=[[[1] for _ in coords]],
                            original_sizes=state["orig"], return_tensors="pt")
            kw = {"input_points": inp["input_points"].to(self.device, self.dtype),
                  "input_labels": inp["input_labels"].to(self.device), "multimask_output": True}
        with torch.no_grad():
            out = self.model(image_embeddings=state["emb"], **kw)
        masks = self.proc.post_process_masks(out.pred_masks.float().cpu(), state["orig"],
                                             mask_threshold=POSTPROCESS["mask_threshold"],
                                             binarize=POSTPROCESS["binarize"])[0]          # (n, k, H, W)
        scores = out.iou_scores[0].float().cpu().numpy()                                  # (n, k)
        return [m.numpy().astype(bool) for m in masks], [s for s in scores]


SEGMENTERS = {"sam3_tracker": Sam3TrackerSegmenter}


def build(seg_cfg: dict) -> Segmenter:
    """Chon model bang CAU HINH (`segmenter: {name, model_dir, precision, ...}`), khong sua code (quyet dinh 24)."""
    name = (seg_cfg or {}).get("name", "sam3_tracker")
    if name not in SEGMENTERS:
        raise SegmenterError(f"segmenter {name!r} chua co adapter (co: {sorted(SEGMENTERS)})")
    return SEGMENTERS[name](seg_cfg)


# ----------------------------------------------------------------------------- doc prompt (khong co duong gold)
def load_prompts(store: ProjectStore, kind: str, name: str):
    """Doc tep nhap / box reference qua ProjectStore. kind 'gold' -> IsolationError (FID-003 §3.5, FID-004 T6)."""
    return store.read_json(kind, name)


# ----------------------------------------------------------------------------- chay mot luot (§3.2, §3.5)
def run(store: ProjectStore, project_cfg: dict, seg_cfg: dict, *, class_id: str, definition_version: int,
        prompt_source: str, items, run_id: str, segmenter: Segmenter = None, image_loader=None) -> dict:
    """items: [{"image_id", "path", "predictions": [{"prediction_id", "box": [x, y, w, h]}]}] — box w = h = 0 la diem.
    Thu tu: kiem prompt_source + ho tro kieu prompt -> cong licence -> nap model -> chay -> giai phong -> ghi tep + so dung.
    -> {"path", "summary"}."""
    if prompt_source not in PROMPT_SOURCES:
        raise SegmenterError(f"prompt_source {prompt_source!r} khong hop le (chi {PROMPT_SOURCES}; gold khong la nguon prompt)")
    seg = segmenter or build(seg_cfg)
    known = {(c["class_id"], c.get("definition_version", 1)) for c in project_cfg.get("classes", [])}
    if (class_id, definition_version) not in known:
        raise SegmenterError(f"lop {class_id} v{definition_version} khong co trong khai bao du an")
    out_name = f"{class_id}/{seg.file_prefix}_{run_id}.jsonl"
    out_path = store.path("preds", out_name)
    if out_path.exists():
        raise SegmenterError(f"{out_path} da co — moi luot mot run_id, khong ghi de")
    kinds = {geometry.prompt_type(p["box"]) for it in items for p in it["predictions"]} - {"bad"}
    lacking = kinds - set(seg.supports)
    if lacking:
        raise SegmenterError(f"{seg.name} khong ho tro prompt {sorted(lacking)} ma lo co — dung truoc khi chay")
    licence = check_licence(project_cfg, seg.licence_key, seg_cfg.get("model_dir"))   # truoc khi nap
    loader = image_loader or _load_image
    shas = {it["image_id"]: sha256_file(it["path"]) for it in items}
    started = _now()
    t0 = time.perf_counter()
    seg.load()
    load_ms = (time.perf_counter() - t0) * 1000
    vram_after_load = seg.vram_mb()
    rows, peak = [], vram_after_load
    try:
        for it in items:
            image = loader(it["path"])
            W, H = image.size
            seg.reset_peak()
            rows_it, prompts, owners = [], [], []
            for p in it["predictions"]:
                r = _row_base(it, shas, p, run_id, len(rows) + len(rows_it))
                t = geometry.prompt_type(p["box"])
                if t == "box":
                    xyxy, bad = geometry.normalize_box(p["box"], W, H)
                    r.update(prompt_type="box", prompt_box_original=list(p["box"]), prompt_box_xyxy=xyxy)
                    q = {"type": "box", "xyxy": xyxy}
                elif t == "point":
                    xy, bad = geometry.normalize_point(p["box"], W, H)
                    r.update(prompt_type="point", prompt_point=xy)
                    q = {"type": "point", "xy": xy}
                else:
                    bad = "bad_box"
                    r.update(prompt_type="box", prompt_box_original=_safe_list(p["box"]))
                if bad:
                    r.update(mask_status="invalid", invalid_reason=bad)   # khong goi model cho prompt nay
                else:
                    prompts.append(q)
                    owners.append(r)
                rows_it.append(r)
            if prompts:
                t1 = time.perf_counter()
                res = seg.segment(image, prompts)
                inf_ms = (time.perf_counter() - t1) * 1000 / len(prompts)
                for r, q, o in zip(owners, prompts, res):
                    t2 = time.perf_counter()
                    _fill_mask(r, q, o, H, W)
                    r.update(inference_ms=round(inf_ms, 2), postprocess_ms=round((time.perf_counter() - t2) * 1000, 2))
            v = seg.vram_mb()
            for r in rows_it:
                r["peak_vram_mb"] = v
            if v is not None:
                peak = max(peak or 0, v)
            rows.extend(rows_it)
    finally:
        seg.unload()
    vram_after_unload = seg.vram_mb()
    header = {"type": "header", "run_id": run_id, "project_id": store.project_id, "class_id": class_id,
              "definition_version": definition_version, "prompt_source": prompt_source, "segmenter": seg.name,
              "model_id": seg_cfg.get("model_id"), "model_revision": licence["model_revision_checked"],
              "precision": seg_cfg.get("precision", "fp16"), **seg.env(), "postprocess": POSTPROCESS,
              "postprocess_hash": _h(POSTPROCESS), "geometry_version": geometry.GEOMETRY_VERSION,
              "reference_point_rule": geometry.REFERENCE_POINT_RULE, "licence": licence,
              "dataset_manifest_hash": dataset_manifest_hash(shas), "n_images": len(items), "load_ms": round(load_ms, 1)}
    summary = _summary(rows, class_id)
    summary.update(type="summary", started=started, finished=_now(), seconds=round(time.perf_counter() - t0, 2),
                   vram_after_load_mb=vram_after_load, peak_vram_mb=peak, vram_after_unload_mb=vram_after_unload)
    lines = [header] + rows + [summary]
    store.write_bytes("preds", out_name, ("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n").encode("utf-8"))
    _log_usage(store, {"run_id": run_id, "project_id": store.project_id, "class_id": class_id,
                       "definition_version": definition_version, "prompt_source": prompt_source, "segmenter": seg.name,
                       "model_id": seg_cfg.get("model_id"), "model_revision": licence["model_revision_checked"],
                       "dataset_manifest_hash": header["dataset_manifest_hash"], "n_images": len(items),
                       "started": started, "finished": summary["finished"], "accepted_by": licence["accepted_by"],
                       "date": str(licence["date"]), "output": f"preds/{out_name}"})
    return {"path": out_path, "summary": summary}


def _load_image(path):
    from PIL import Image
    return Image.open(path).convert("RGB")


def _safe_list(v):
    try:
        return [float(x) for x in v]
    except (TypeError, ValueError):
        return None


def _row_base(it, shas, p, run_id, n):
    return {"type": "mask", "image_id": it["image_id"], "input_image_hash": shas[it["image_id"]],
            "prediction_id": f"{run_id}:{n}", "source_prediction_id": p.get("prediction_id"),
            "prompt_type": None, "prompt_box_original": None, "prompt_box_xyxy": None, "prompt_point": None,
            "multimask_scores": None, "chosen_mask_index": None, "selection_note": None,
            "mask_status": None, "invalid_reason": None, "mask_rle": None, "mask_height": None, "mask_width": None,
            "mask_aabb": None, "mask_obb": None, "angle_unstable": None, "obb_multi_part": None,
            "fill_ratio": None, "outside_ratio": None, "touches_edge": None, "n_parts": None, "sam3_iou_score": None,
            "point_in_mask": None, "mask_area_px": None, "inference_ms": None, "postprocess_ms": None}


def _fill_mask(r, q, o, H, W):
    m = o["mask"]
    r.update(chosen_mask_index=o["chosen_index"], sam3_iou_score=o["scores"][o["chosen_index"]], selection_note=o["note"])
    if q["type"] == "point":
        r["multimask_scores"] = o["scores"]
    if m.shape != (H, W):
        r.update(mask_status="invalid", invalid_reason="bad_size")
        return
    if not m.any():
        r.update(mask_status="invalid", invalid_reason="empty_mask")
        return
    obb = geometry.mask_obb(m)
    r.update(mask_status="valid", mask_rle=geometry.encode_rle(m), mask_height=H, mask_width=W,
             mask_aabb=geometry.mask_aabb(m), mask_obb=obb, angle_unstable=obb["angle_unstable"],
             obb_multi_part=obb["obb_multi_part"])
    if q["type"] == "box":
        x1, y1, x2, y2 = q["xyxy"]
        r.update(geometry.box_checks(m, [x1, y1, x2 - x1, y2 - y1]))
    else:
        r.update(geometry.point_checks(m, q["xy"]))


def _summary(rows, class_id):
    by_reason = {}
    for r in rows:
        if r["mask_status"] == "invalid":
            by_reason[r["invalid_reason"]] = by_reason.get(r["invalid_reason"], 0) + 1
    n_valid = sum(r["mask_status"] == "valid" for r in rows)
    return {"n_prompts": len(rows), "by_class": {class_id: {"valid": n_valid, "invalid": len(rows) - n_valid,
                                                            "invalid_by_reason": by_reason}}}


def _log_usage(store: ProjectStore, rec: dict):
    """Them dung 1 dong vao logs/segmenter_usage.jsonl (khoa tep, ghi nguyen tu)."""
    p = store.path("logs", USAGE_FILE)
    with _Lock(store.path("logs", USAGE_FILE + ".lock")):
        old = p.read_text(encoding="utf-8") if p.exists() else ""
        store.write_bytes("logs", USAGE_FILE, (old + json.dumps(rec, ensure_ascii=False) + "\n").encode("utf-8"))


# ----------------------------------------------------------------------------- spike S0 (T0) — chay tay tren GPU
def spike(model_dir, image_path, boxes, points=(), precision="fp16"):
    """In cau truc dau ra that (so mask moi prompt, iou_scores, kich thuoc), VRAM, thoi gian — ghi vao EXP (FID-004 §3.2 S0).
    Khong ghi tep du an; khong qua cong licence vi khong tao nhap — chi xac minh API."""
    seg = Sam3TrackerSegmenter({"model_dir": model_dir, "precision": precision})
    t0 = time.perf_counter()
    seg.load()
    out = {"env": seg.env(), "load_s": round(time.perf_counter() - t0, 2), "vram_after_load_mb": seg.vram_mb()}
    image = _load_image(image_path)
    state = seg._embed(image)
    for kind, coords in (("box", [[b[0], b[1], b[0] + b[2], b[1] + b[3]] for b in boxes]), ("point", list(points))):
        if not coords:
            continue
        t1 = time.perf_counter()
        masks, scores = seg._predict(state, kind, coords)
        out[kind] = {"n_prompts": len(coords), "n_returned": len(masks),
                     "per_prompt": [{"mask_shape": list(np.asarray(m).shape), "scores": [round(float(s), 4) for s in sc],
                                     "fg_px": [int(np.asarray(x).sum()) for x in np.asarray(m)]}
                                    for m, sc in zip(masks, scores)],
                     "seconds": round(time.perf_counter() - t1, 3)}
    out["image_size_wh"] = list(image.size)
    out["peak_vram_mb"] = seg.vram_mb()
    seg.unload()
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["s0"])
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--box", nargs=4, type=float, action="append", default=[])
    ap.add_argument("--point", nargs=2, type=float, action="append", default=[])
    a = ap.parse_args()
    print(json.dumps(spike(a.model_dir, a.image, a.box, a.point), indent=1))
