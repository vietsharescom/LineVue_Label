"""Nguon nhap LineVue "tim vung truoc, gan lop sau" — LVL-FID-008 v1.2 §3.10c (QD 82 / 83; RPT-021 GP1 + GP2). Phan
KHONG GPU (test duoc): cau hoi mo · xu ly sau Qwen tren cac o cat (K5 voi co thuc nhan, quy toa do ve anh goc, loc box ca cap,
gop trung NMS giu `merged_from`, dem mau so) · dan mask SAM 3 tu o cat ve anh goc · tao nhap `_region`.
Phan goi model (Qwen tren o, SAM 3 tren o) nam o script EXP (EXP-041) — ghi .jsonl ma `StoredRegionSource` (pipeline) doc.
@req SRS-P1-005 SRS-P1-006"""
import numpy as np

from . import prep, vlm_run
from .stage1 import REGION

WHOLE_FRAC = 0.9                   # box dai >= 90 % chieu dai o (truc cap) = "ca cap" -> loc
NMS_IOU = 0.5
SCORE_KIND = "qwen_region"
PROMPT = ("This is a close-up crop of an overhead power-line cable (stranded conductor). Find every visible defect or damage "
          "on the cable surface (for example dents, broken or separated strands, scratches, deposits, corrosion, burn marks). "
          "Ignore the background, clamps, bolts and support hardware. {negatives}Give a tight bounding box for each defect. "
          "Coordinates are integers on a 0-1000 scale relative to this image. Output only a JSON list: "
          "[{{\"bbox_2d\": [x1, y1, x2, y2], \"label\": \"defect\"}}]. If there is no defect, output [].")


def build_prompt(negatives=()):
    """Cau hoi mo, KHONG ten lop (P19). negatives = am kho (vd 'shadows of trees or wires are not defects')."""
    neg = "".join(f"{n.rstrip('.')}. " for n in negatives)
    return PROMPT.format(negatives=neg[0].upper() + neg[1:] if neg else "")


def _iou(a, b):
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u else 0.0


def postprocess(image_id, tile_answers, *, whole_frac=WHOLE_FRAC, nms_iou=NMS_IOU, k5=True):
    """tile_answers: [{tile (x0,y0,x1,y1 anh goc), design_wh, rec (vlm_run.ask: raw, img_wh, resized_wh), run_id}].
    -> {boxes: [{box xywh anh goc, merged_from: [...]}], counts: {raw, unreadable, filtered_whole, after_nms}, filtered: [...]}."""
    raw, filtered, unreadable = [], [], 0
    for k, t in enumerate(tile_answers):
        if k5:
            prep.check_k5(t["design_wh"], t["rec"]["resized_wh"])
        rec = {**t["rec"], "img_wh": [1000, 1000]}                     # doc thang 0-1000 nguyen ban (khong doi pixel)
        bx = vlm_run.parse(rec, "rel1000")
        if bx is None:
            unreadable += 1
            continue
        tile = t["tile"]
        vertical = (tile[3] - tile[1]) >= (tile[2] - tile[0])
        for b in bx:                                                    # b = xywh tren thang 0-1000 cua o
            x1, y1, x2, y2 = b[0], b[1], b[0] + b[2], b[1] + b[3]
            g = prep.tile_to_image([x1, y1, x2, y2], tile)
            src = {"tile": k, "tile_box_rel1000": [round(v, 1) for v in (x1, y1, x2, y2)], "run_id": t.get("run_id")}
            frac = (y2 - y1) / 1000 if vertical else (x2 - x1) / 1000
            (filtered if frac >= whole_frac else raw).append({"box": [round(v, 2) for v in g], "src": src})
    keep = []
    for c in sorted(raw, key=lambda c: c["box"][2] * c["box"][3]):     # NMS: giu box nho truoc (vet cuc bo), gop box trung
        hit = next((kb for kb in keep if _iou(c["box"], kb["box"]) >= nms_iou), None)
        if hit is None:
            keep.append({"box": c["box"], "merged_from": [c["src"]]})
        else:
            hit["merged_from"].append(c["src"])
    return {"image_id": image_id, "boxes": keep, "filtered": filtered,
            "counts": {"raw": len(raw) + len(filtered), "unreadable": unreadable, "filtered_whole": len(filtered),
                       "after_nms": len(keep)}}


def paste_tile_mask(mask_tile, tile, W, H):
    """Mask SAM 3 tren o cat (h_o x w_o) -> mask anh goc (H x W)."""
    out = np.zeros((H, W), bool)
    x0, y0, x1, y1 = tile
    m = np.asarray(mask_tile, bool)
    if m.shape != (y1 - y0, x1 - x0):
        raise prep.PrepError(f"mask o {m.shape} khac co o {(y1 - y0, x1 - x0)}")
    out[y0:y1, x0:x1] = m
    return out


def to_drafts(image_id, image_sha256, boxes, *, masks_rle=None, prep_hash, degraded, model, source_run_id):
    """-> nhap `_region` (khong lop) cho stage1.prepare_drafts; score = None (Qwen khong tra diem tin cay)."""
    masks_rle = masks_rle or [None] * len(boxes)
    return [{"image_id": image_id, "image_sha256": image_sha256, "class_id": REGION, "box": b["box"], "mask_rle": m,
             "score": None, "score_kind": SCORE_KIND, "source_run_id": source_run_id, "merged_from": b["merged_from"],
             "prep_hash": prep_hash, "degraded": degraded, "model": model}
            for b, m in zip(boxes, masks_rle)]


__all__ = ["WHOLE_FRAC", "NMS_IOU", "SCORE_KIND", "build_prompt", "postprocess", "paste_tile_mask", "to_drafts"]
