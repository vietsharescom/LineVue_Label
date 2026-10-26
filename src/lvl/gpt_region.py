"""Nguon nhap GPT S2 cho lo moi — LVL-FID-017 v1.2 §3.2 F2, test T2. KHONG tu goi API: ham goi duoc truyen vao (test dung
gia), khoa API do script lo doc (exp037.load_key), module nay khong doc .env.
  - Cau hinh S2 lay tu BAN GHI lan chay EXP-038 (gpt_crop.jsonl: model 50 / 50 luot, temperature) + config EXP-037 (prompt
    A-box nguyen van, detail, max_output_tokens) + config EXP-038 (zoom) — khong suy tu ten. Doi bat ky truong nao ->
    config_hash moi -> phai dat ten phien ban moi (S2.v2 ...), khong goi la S2.
  - prep S2 (V0 exp038.py dong 77–82): cat crop_xyxy dai cap (cable_map_full.csv) -> phong x zoom LANCZOS -> JPEG q95; KHONG xoay
    (CA-043).
  - Cau tra loi: JSON list {bbox_2d 0–1000 tren anh cat, label}. proposal_rank = thu tu trong cau tra loi (1 = dau). Khong co
    diem tin cay -> score = None, score_kind = "gpt_rank".
  - Xu ly sau: loc "ca cap" (dai >= WHOLE_FRAC truc dai dai cap) + NMS (cung nguong / luat region.py), rank cua box gop = rank nho.
  - Cache theo khoa (image_sha256 + config_hash): chay lai khong goi API. Tran tien cost_cap_usd moi lo: truoc moi luot goi,
    da tieu + uoc luot toi > tran -> dung (CostCapReached), khong goi. Model tra ve khac cau hinh -> ModelMismatch (P25).
  - Quyen chay (§3.0, split_audit.permission): TRAIN_DRAFT chi train_fit; anh bi chan -> khong goi, ghi ly do.
@req SRS-P1-005 SRS-P1-006"""
import hashlib
import io
import json
from pathlib import Path

from . import region, split_audit
from .stage1 import REGION

SCORE_KIND = "gpt_rank"
VERSION = "S2.v1"
CFG_KEYS = ("version", "model", "temperature", "image_detail", "max_output_tokens", "prompt_sha256", "prep")
PREP_KEYS = ("crop", "zoom", "resample", "format", "jpeg_quality", "rotate")


class GptRegionError(ValueError):
    pass


class CostCapReached(RuntimeError):
    pass


class ModelMismatch(RuntimeError):
    pass


def _sha(b) -> str:
    return hashlib.sha256(b if isinstance(b, bytes) else json.dumps(b, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ----------------------------------------------------------------------------- cau hinh tu ban ghi lan chay
def config_from_run(run_rows, exp037_cfg, exp038_cfg):
    """run_rows = dong gpt_crop.jsonl EXP-038 · exp037_cfg / exp038_cfg = config.yaml da doc. -> cau hinh S2 (dict, co config_hash).
    Ban ghi khong dong nhat (nhieu model / temperature / zoom) -> GptRegionError (khong doan)."""
    if not run_rows:
        raise GptRegionError("khong co ban ghi lan chay S2")
    models = {r.get("model") for r in run_rows}
    temps = {r.get("temperature") for r in run_rows}
    zooms = {int(r.get("zoom")) for r in run_rows}
    if len(models) != 1 or len(temps) != 1 or len(zooms) != 1:
        raise GptRegionError(f"ban ghi S2 khong dong nhat: model {models} · temperature {temps} · zoom {zooms}")
    zoom = zooms.pop()
    if exp038_cfg["s2"]["zoom"] != zoom:
        raise GptRegionError(f"zoom ban ghi {zoom} != config EXP-038 {exp038_cfg['s2']['zoom']}")
    api = exp037_cfg["api"]
    prompt = exp037_cfg["prompts"]["A_box"].format(context=exp037_cfg["context"].strip(), cls="")
    cfg = {"version": VERSION, "model": models.pop(), "temperature": temps.pop(), "image_detail": api["image_detail"],
           "max_output_tokens": api["max_output_tokens"], "prompt": prompt, "prompt_sha256": _sha(prompt.encode()),
           "prep": {"crop": "cable_map_full.crop_xyxy", "zoom": zoom, "resample": "LANCZOS", "format": "JPEG",
                    "jpeg_quality": 95, "rotate": False},
           "source": {"run_rows": len(run_rows), "note": "EXP-038 gpt_crop.jsonl + EXP-037 / EXP-038 config.yaml"}}
    cfg["config_hash"] = config_hash(cfg)
    return cfg


def config_hash(cfg) -> str:
    miss = [k for k in CFG_KEYS if k not in cfg] + [f"prep.{k}" for k in PREP_KEYS if k not in cfg.get("prep", {})]
    if miss:
        raise GptRegionError(f"cau hinh thieu {miss}")
    return _sha({k: cfg[k] for k in CFG_KEYS})


# ----------------------------------------------------------------------------- anh vao
def prepare_image(image, crop_xyxy, prep):
    """Anh PIL goc -> (JPEG bytes, (cw, ch) co anh cat TRUOC phong). Dung nhu exp038.step_gpt_crop."""
    from PIL import Image
    if prep.get("rotate"):
        raise GptRegionError("S2.v1 khong xoay (CA-043) — xoay = cau hinh moi")
    x1, y1, x2, y2 = (int(v) for v in crop_xyxy)
    im = image.convert("RGB").crop((x1, y1, x2, y2))
    cw, ch = im.size
    im = im.resize((cw * prep["zoom"], ch * prep["zoom"]), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=prep["jpeg_quality"])
    return buf.getvalue(), (cw, ch)


# ----------------------------------------------------------------------------- cau tra loi -> box
def parse_answer(raw):
    """-> [{rank, label, rel1000 [x1, y1, x2, y2]}] theo thu tu cau tra loi; khong doc duoc -> None. [] = 'khong co vet'."""
    if raw is None:
        return None
    s, e = raw.find("["), raw.rfind("]") + 1
    try:
        its = json.loads(raw[s:e]) if 0 <= s < e else None
    except ValueError:
        return None
    if not isinstance(its, list) or (its and not any(isinstance(it, dict) for it in its)):
        return None                                  # vd '{"bbox_2d": [..]}' -> '[' bat nham list so: khong doc duoc, khong phai "khong vet"
    out = []
    for it in its:
        if not isinstance(it, dict):
            continue
        b = it.get("bbox_2d")
        if isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in b):
            out.append({"rank": len(out) + 1, "label": str(it.get("label", "")).strip(), "rel1000": [float(v) for v in b]})
    return out


def to_image(items, crop_xyxy):
    """rel1000 tren anh cat -> xywh anh goc (kep trong vung cat, sap lai goc, bo box < 1 px) — cung luat analyze037.parse."""
    x0, y0, x1, y1 = crop_xyxy
    cw, ch = x1 - x0, y1 - y0
    out = []
    for it in items:
        a, b, c, d = it["rel1000"]
        xa, xb = sorted((max(0.0, a * cw / 1000), min(cw, c * cw / 1000)))
        ya, yb = sorted((max(0.0, b * ch / 1000), min(ch, d * ch / 1000)))
        if xb - xa >= 1 and yb - ya >= 1:
            out.append({**it, "box": [xa + x0, ya + y0, xb - xa, yb - ya]})
    return out


def postprocess(boxes, crop_xyxy, *, whole_frac=region.WHOLE_FRAC, nms_iou=region.NMS_IOU):
    """Loc 'ca cap' theo truc dai dai cap + NMS (giu box nho truoc nhu region.postprocess). -> {boxes, filtered}."""
    x0, y0, x1, y1 = crop_xyxy
    vertical = (y1 - y0) >= (x1 - x0)
    L = (y1 - y0) if vertical else (x1 - x0)
    raw, filtered = [], []
    for b in boxes:
        (filtered if (b["box"][3] if vertical else b["box"][2]) / L >= whole_frac else raw).append(b)
    keep = []
    for c in sorted(raw, key=lambda c: (c["box"][2] * c["box"][3], c["rank"])):
        hit = next((k for k in keep if region._iou(c["box"], k["box"]) >= nms_iou), None)
        if hit is None:
            keep.append({"box": c["box"], "proposal_rank": c["rank"], "label": c["label"], "merged_ranks": [c["rank"]]})
        else:
            hit["merged_ranks"].append(c["rank"])
            if c["rank"] < hit["proposal_rank"]:
                hit["proposal_rank"], hit["label"] = c["rank"], c["label"]
    keep.sort(key=lambda k: k["proposal_rank"])
    return {"boxes": keep, "filtered": filtered}


# ----------------------------------------------------------------------------- goi API (ham do script lo truyen vao)
def call_openai(client, cfg, jpeg_bytes):
    """Cung tham so exp037.ask (max_completion_tokens, detail; temperature None -> khong gui). -> {raw, model, tokens_in, tokens_out}."""
    import base64
    b64 = base64.b64encode(jpeg_bytes).decode()
    kw = {"model": cfg["model"], "max_completion_tokens": cfg["max_output_tokens"],
          "messages": [{"role": "user", "content": [
              {"type": "text", "text": cfg["prompt"]},
              {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}", "detail": cfg["image_detail"]}}]}]}
    if cfg["temperature"] is not None:
        kw["temperature"] = cfg["temperature"]
    r = client.chat.completions.create(**kw)
    return {"raw": r.choices[0].message.content, "model": r.model, "tokens_in": r.usage.prompt_tokens,
            "tokens_out": r.usage.completion_tokens}


class Runner:
    """Mot lo S2. caller(jpeg_bytes) -> {raw, model, tokens_in, tokens_out} · price = {in_per_mtok, out_per_mtok} USD (bat buoc,
    khong mac dinh) · est_call_usd = uoc luot dau (vd V0 EXP-038 ~0,30 / 50). Cache .jsonl theo key."""

    def __init__(self, cfg, cache_path, caller, *, price, est_call_usd, cost_cap_usd):
        if not price or "in_per_mtok" not in price or "out_per_mtok" not in price:
            raise GptRegionError("can price {in_per_mtok, out_per_mtok} — khong doan gia")
        if cost_cap_usd is None or cost_cap_usd <= 0:
            raise GptRegionError("can cost_cap_usd > 0 (Andy duyet tung lo)")
        if cfg.get("config_hash") != config_hash(cfg):
            raise GptRegionError("config_hash khong khop noi dung cau hinh")
        self.cfg, self.cache_path, self.caller = cfg, Path(cache_path), caller
        self.price, self.est, self.cap = price, float(est_call_usd), float(cost_cap_usd)
        self.cache = {}
        if self.cache_path.exists():
            for ln in self.cache_path.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    self.cache[r["key"]] = r
        self.spent, self.n_api, self._costs = 0.0, 0, []

    def key(self, image_sha256):
        return _sha(f"{image_sha256}:{self.cfg['config_hash']}".encode())

    def cost(self, tin, tout):
        return tin / 1e6 * self.price["in_per_mtok"] + tout / 1e6 * self.price["out_per_mtok"]

    def ask(self, image_sha256, jpeg_fn, meta=None):
        """jpeg_fn() -> JPEG bytes (chi goi khi cache truot). -> ban ghi cache (raw, model, token, cost_usd, cached)."""
        k = self.key(image_sha256)
        if k in self.cache:
            return {**self.cache[k], "cached": True}
        nxt = max([self.est] + self._costs)                          # uoc luot toi = lon nhat da gap (than trong)
        if self.spent + nxt > self.cap:
            raise CostCapReached(f"da tieu {self.spent:.4f} + uoc {nxt:.4f} > tran {self.cap:.4f} USD — dung truoc luot goi")
        res = self.caller(jpeg_fn())
        self.n_api += 1
        if res.get("model") != self.cfg["model"]:
            raise ModelMismatch(f"API tra model {res.get('model')!r} != cau hinh {self.cfg['model']!r} (P25)")
        c = self.cost(res["tokens_in"], res["tokens_out"])
        self.spent += c
        self._costs.append(c)
        rec = {"key": k, "image_sha256": image_sha256, "config_hash": self.cfg["config_hash"], "raw": res["raw"],
               "model": res["model"], "tokens_in": res["tokens_in"], "tokens_out": res["tokens_out"],
               "cost_usd": round(c, 6), **(meta or {})}
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with self.cache_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.cache[k] = rec
        return {**rec, "cached": False}


CABLE_ROI = "Only consider the cable itself; ignore the background, clamps, bolts and support hardware."   # QD 134 — bat buoc


def check_prompt(prompt, *, arm=None, approved_arms=None):
    """FID-018 v1.4 §3.4.2 (4): cau gioi han doi tuong (CABLE_ROI) BAT BUOC moi nhanh; cau loc ngu nghia (bong / natural wear /
    may need repair) bat / tat — chi nhanh trong danh sach duyet. -> prompt_sha256. Sai -> GptRegionError."""
    if CABLE_ROI not in prompt:
        raise GptRegionError(f"prompt nhanh {arm!r} thieu cau chi xet cap (QD 134)")
    if approved_arms is not None and arm not in approved_arms:
        raise GptRegionError(f"nhanh {arm!r} khong co trong danh sach duyet {sorted(approved_arms)}")
    return _sha(prompt.encode())


def tile_crops(crop_xyxy, n=1, overlap=0.10):
    """QD 138 (R4): chia dai cap thanh n doan doc truc dai, chong `overlap` (ti le chieu dai doan). n = 1 -> [crop] (nhu cu).
    -> [crop_xyxy doan] tat dinh, phu kin dai."""
    if n <= 1:
        return [tuple(crop_xyxy)]
    x0, y0, x1, y1 = crop_xyxy
    vertical = (y1 - y0) >= (x1 - x0)
    a, b = (y0, y1) if vertical else (x0, x1)
    L = b - a
    seg = L / (n - (n - 1) * overlap)
    step = seg * (1 - overlap)
    out = []
    for k in range(n):
        s = a + k * step
        e = b if k == n - 1 else s + seg
        out.append((x0, s, x1, e) if vertical else (s, y0, e, y1))
    return [tuple(round(v, 2) for v in c) for c in out]


def run_batch(runner, items, *, mode, roles, load_image, prep_hash=None):
    """items: [{image_id, image_sha256, path, crop_xyxy}] · roles {image_id: vai tro} · mode TRAIN_DRAFT / EVAL_LOCKED / DEV_EXPLORE.
    prep.tiles > 1 (QD 138): moi doan mot luot (khoa cache image_sha256:tK/N), box quy ve anh goc, xep hang xen ke theo doan
    (hang 1 moi doan truoc), loc "ca cap" + NMS tren CA dai (gop trung mep doan). tiles vang / 1 = nhu cu.
    -> {drafts: [...], blocked: [{image_id, reason}], counts}. Anh bi chan -> khong goi API."""
    drafts, blocked = [], []
    n = {"images": len(items), "api_calls": 0, "cached": 0, "unreadable": 0, "raw": 0, "filtered_whole": 0, "after_nms": 0}
    nt = int(runner.cfg["prep"].get("tiles", 1))
    ov = float(runner.cfg["prep"].get("tile_overlap", 0.10))
    for it in items:
        lock = runner.cfg["config_hash"] if mode == "EVAL_LOCKED" else None
        if split_audit.permission(mode, roles.get(it["image_id"]), lock, it.get("locked_hash")) != "allowed":
            blocked.append({"image_id": it["image_id"], "reason": f"{mode} khong cho vai tro {roles.get(it['image_id'])!r}"})
            continue
        if nt > 1:
            got, bad = [], 0
            for t, tc in enumerate(tile_crops(it["crop_xyxy"], nt, ov)):
                rec = runner.ask(f"{it['image_sha256']}:t{t}/{nt}",
                                 lambda tc=tc, it=it: prepare_image(load_image(it["path"]), tc, runner.cfg["prep"])[0],
                                 meta={"image_id": it["image_id"], "crop_xyxy": list(tc), "tile": t})
                n["cached" if rec["cached"] else "api_calls"] += 1
                its = parse_answer(rec["raw"])
                if its is None:
                    bad += 1
                    continue
                got += [{**b, "_t": t} for b in to_image(its, tc)]
            if bad == nt:
                n["unreadable"] += 1
                continue
            got.sort(key=lambda b: (b["rank"], b["_t"]))                  # xen ke: hang 1 moi doan truoc
            boxes = [{**b, "rank": r + 1, "tile_rank": b["rank"], "tile": b.pop("_t")} for r, b in enumerate(got)]
        else:
            rec = runner.ask(it["image_sha256"], lambda it=it: prepare_image(load_image(it["path"]), it["crop_xyxy"],
                                                                             runner.cfg["prep"])[0],
                             meta={"image_id": it["image_id"], "crop_xyxy": list(it["crop_xyxy"])})
            n["cached" if rec["cached"] else "api_calls"] += 1
            items_ = parse_answer(rec["raw"])
            if items_ is None:
                n["unreadable"] += 1
                continue
            boxes = to_image(items_, it["crop_xyxy"])
        pp = postprocess(boxes, it["crop_xyxy"])
        n["raw"] += len(boxes)
        n["filtered_whole"] += len(pp["filtered"])
        n["after_nms"] += len(pp["boxes"])
        drafts.extend(to_drafts(it["image_id"], it["image_sha256"], pp["boxes"], cfg=runner.cfg, prep_hash=prep_hash))
    n["spent_usd"] = round(runner.spent, 6)
    return {"drafts": drafts, "blocked": blocked, "counts": n}


def to_drafts(image_id, image_sha256, boxes, *, cfg, prep_hash=None):
    """-> nhap `_region` (khuon region.to_drafts) + proposal_rank + label GPT (tham khao, khong phai lop)."""
    return [{"image_id": image_id, "image_sha256": image_sha256, "class_id": REGION, "box": [round(v, 2) for v in b["box"]],
             "mask_rle": None, "score": None, "score_kind": SCORE_KIND, "proposal_rank": b["proposal_rank"],
             "gpt_label": b["label"], "merged_ranks": b["merged_ranks"], "source_run_id": cfg["config_hash"][:12],
             "config_version": cfg["version"], "config_hash": cfg["config_hash"], "prep_hash": prep_hash or _sha(cfg["prep"]),
             "degraded": False, "model": cfg["model"]} for b in boxes]


__all__ = ["SCORE_KIND", "VERSION", "GptRegionError", "CostCapReached", "ModelMismatch", "config_from_run", "config_hash",
           "prepare_image", "parse_answer", "to_image", "postprocess", "call_openai", "Runner", "run_batch", "to_drafts",
           "CABLE_ROI", "check_prompt", "tile_crops"]
