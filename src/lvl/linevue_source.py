"""LVL-FID-019 v1.1 §2 (2) / §3.4 `draft` — `LineVueDraftSource`: nguon nhap LineVue GOI MODEL THAT theo kien truc khoa o
FID-018 §3.5.2 (thay `StoredRegionSource` doc du doan luu — CA-035):
  anh -> khung cap (S0, do nguoi goi cung cap — thieu -> anh vao `needs_s0`, KHONG doan khung) -> RF-DETR o dai cap
  (rfdetr_tiles.tile_predict: quy ve anh goc + NMS + top K) -> luat 'box ca dai' (gia thuyet, tra ca ban tho) ->
  [masker: SAM 3 M0 box -> mask (+ OBB)] -> namer: anh mau top-3 -> nhap
Lop cua nhap = top-1 namer neu lop do dang o che do nhap; nguoc lai -> nhap KHONG LOP (`stage1.REGION`) + `needs_review` +
`ten_goi_y` (FID-019 H24: hien, khong an, khong ep lop). Ten RF-DETR KHONG dung (EXP-056 §4f) — chi giu `cls_detector` de do.
Moi thanh phan model duoc TIEM vao (callable) -> test khong GPU; ban chay that tao detector / masker / namer tu cau hinh khoa.
Nhap tho truoc loc ghi `raw_out` (.jsonl) de cham lai ca ban khong loc (FID-019 H2)."""
import json
from pathlib import Path

from . import stage1
from .rfdetr_tiles import FULL_STRIP_FRAC, tile_predict


class LineVueSourceError(ValueError):
    pass


class LineVueDraftSource:
    score_kind = "rfdetr_tile_conf"

    def __init__(self, *, detector, namer, image_paths: dict, crops: dict, meta: dict, masker=None, raw_out=None,
                 open_image=None, tile=None, nms_iou=0.5, k=10, full_strip=FULL_STRIP_FRAC, apply_full_strip=True,
                 detector_classes=("defect",), model_id=None):
        miss = [x for x in stage1.DRAFT_META if meta.get(x) in (None, "")]
        if miss:
            raise LineVueSourceError(f"meta thieu {miss} (truy vet nhap — FID-006 T3)")
        if not meta.get("provenance"):
            raise LineVueSourceError("meta thieu provenance (duong dan provenance.json cau hinh nguon — FID-019 §3.7)")
        self.det, self.namer, self.masker = detector, namer, masker
        self.paths, self.crops, self.meta = image_paths, crops, dict(meta)
        self.raw_out = Path(raw_out) if raw_out else None
        self.tile = {"size": 512, "overlap": 0.10, **(tile or {})}
        self.nms_iou, self.k, self.full_strip, self.apply = nms_iou, k, full_strip, apply_full_strip
        self.det_classes, self.model_id = list(detector_classes), model_id
        self.files = {"provenance": str(meta["provenance"])}            # pipeline.draft khoa noi dung tep (P3)
        if open_image is None:
            from PIL import Image

            def open_image(p):
                return Image.open(p).convert("RGB")
        self.open = open_image

    def drafts(self, batch, classes):
        out, raw_rows, needs_s0 = [], [], []
        allowed = set(classes)
        for img_id, sha in sorted(batch["images"].items()):
            crop = self.crops.get(img_id)
            if crop is None:
                needs_s0.append(img_id)
                continue
            im = self.open(self.paths[img_id])
            r = tile_predict(self.det, im, crop, classes=self.det_classes, size=self.tile["size"], overlap=self.tile["overlap"],
                             nms_iou=self.nms_iou, k=self.k, full_strip=self.full_strip)
            keep = r["kept"] if self.apply else r["ranked"]
            for p in r["ranked"]:
                raw_rows.append({"image_id": img_id, "box": p["box"], "score": p["score"], "cls_detector": p["cls"],
                                 "dropped_full_strip": p in r["dropped"]})
            for p in keep:
                top3 = [(str(c), float(s)) for c, s in list(self.namer(im, p["box"]))[:3]]
                top1 = top3[0][0] if top3 else None
                d = {"image_id": img_id, "image_sha256": sha, "box": [float(v) for v in p["box"]], "score": float(p["score"]),
                     "score_kind": self.score_kind, "source_run_id": self.model_id or self.meta.get("model"),
                     "ten_goi_y": [{"class_id": c, "p": s} for c, s in top3], "lop_goi_y_top1": top1,
                     "nguon": "rfdetr_tile"}
                if top1 in allowed:
                    d["class_id"] = top1
                else:
                    d["class_id"], d["needs_review"] = stage1.REGION, True     # H24: lop chua bat / khong chac -> khong an
                if self.masker is not None:
                    rle, obb = self.masker(im, p["box"])
                    d["mask_rle"], d["obb"] = rle, obb
                out.append(d)
        if self.raw_out is not None:
            self.raw_out.parent.mkdir(parents=True, exist_ok=True)
            with self.raw_out.open("w", encoding="utf-8") as f:
                f.write(json.dumps({"type": "header", "full_strip": self.full_strip, "applied": self.apply,
                                    "k": self.k, "batch_id": batch.get("batch_id")}) + "\n")
                for row in raw_rows:
                    f.write(json.dumps(row) + "\n")
        meta = {**self.meta, "source_status": "ready" if not needs_s0 else "partial_needs_s0",
                "proposal_method": "rfdetr cable-strip tiles -> full-strip rule -> sam3 M0 -> anchors top-3",
                "full_strip_rule": {"frac": self.full_strip, "applied": self.apply}, "needs_s0": needs_s0,
                "n_raw": len(raw_rows), "n_region_needs_review": sum(1 for d in out if d["class_id"] == stage1.REGION)}
        return out, meta


__all__ = ["LineVueDraftSource", "LineVueSourceError"]
