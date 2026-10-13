"""Model Stage 2 that (LVL-FID-007 v1.2 §3.2b A1–A4, A8–A10): suy luan RF-DETR (box) · Mask2Former (mask, cach production
Auto_Label CAL-FID-211 v0.2 — doc lai code, VIET MOI, khong import Auto_Label) · RF-DETR-Seg (co). Kem ham thuan cho tai lap /
cham: NMS box, chia diem anh doc quyen (CAL-FID-211 §10, chi de tai lap production — LVL mac dinh KHONG chia, chi co
MASK_SHARED), IoU mask "khop theo mask, sot = 0" cua Auto_Label (evaluate/shape.py match_by_mask).
Thu vien mo hinh nap tre. @req SRS-ST2-002"""
import hashlib
from pathlib import Path

import numpy as np

from .score import iou

_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


# ----------------------------------------------------------------------------- ham thuan (co test, khong GPU)
def dir_sha256(path) -> str:
    """Bam checkpoint dang thu muc giong Auto_Label `dir_sha256` (ten tep tuong doi + noi dung, sap xep, bo .cache)."""
    path = Path(path)
    files = sorted(p for p in path.rglob("*") if p.is_file() and ".cache" not in p.relative_to(path).parts)
    if not files:
        raise FileNotFoundError(f"thu muc rong: {path}")
    h = hashlib.sha256()
    for f in files:
        h.update(str(f.relative_to(path)).replace("\\", "/").encode("utf-8"))
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def nms_boxes(dets, thr=0.5):
    """dets [(box xywh, score, ...)] mot khung -> giu theo diem giam dan, bo box IoU > thr voi box da giu (khong theo lop)."""
    keep = []
    for d in sorted(dets, key=lambda d: -d[1]):
        if all(iou(d[0], k[0]) <= thr for k in keep):
            keep.append(d)
    return keep


def _box_mask(box, h, w):
    x, y, bw, bh = box
    m = np.zeros((h, w), bool)
    m[max(0, int(np.floor(y))):min(h, int(np.ceil(y + bh))), max(0, int(np.floor(x))):min(w, int(np.ceil(x + bw)))] = True
    return m


def exclusive_pixels(boxes, scores, ms):
    """CAL-FID-211 §10.1 v0.2 (keep_remnant, min_keep_frac 0, mot loai): diem anh nam trong >= 2 mask -> giao cho de xuat co
    BOX chua no, hoa -> diem cao hon; phan khong tranh chap giu nguyen; mask con 0 diem -> None. Tra list mask moi."""
    idx = [k for k, m in enumerate(ms) if m is not None]
    out = list(ms)
    if len(idx) < 2:
        return out
    stack = np.stack([ms[k] for k in idx])
    contested = stack.sum(0) >= 2
    if not contested.any():
        return out
    h, w = stack.shape[1:]
    inbox = np.stack([_box_mask(boxes[k], h, w) for k in idx])
    sc = np.array([scores[k] for k in idx], dtype=float)[:, None, None]
    key = np.where(stack, inbox * 2.0 + sc / (sc.max() + 1e-9), -1.0)
    owner = key.argmax(0)
    for r, k in enumerate(idx):
        new = ms[k] & (~contested | (owner == r))
        out[k] = new if new.any() else None
    return out


def mask_iou(a, b) -> float:
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def match_by_mask(preds, gts) -> dict:
    """Ghep tham lam 1-1 theo IoU mask giam dan (chi cap > 0) -> {gt_idx: (pred_idx, iou)} (nhu Auto_Label shape.py)."""
    pairs = sorted(((mask_iou(p, g), k, i) for k, p in enumerate(preds) for i, g in enumerate(gts)), reverse=True)
    out, used = {}, set()
    for v, k, i in pairs:
        if v > 0 and k not in used and i not in out:
            out[i] = (k, v)
            used.add(k)
    return out


def e2e_mask_iou(pred_by_frame: dict, gt_by_frame: dict) -> dict:
    """IoU mask TB "khop theo mask, sot = 0" tren moi mask gold (chuan e2e_iou cua Auto_Label production_lock)."""
    vals = []
    for f, gs in gt_by_frame.items():
        mt = match_by_mask(pred_by_frame.get(f, []), gs)
        vals += [mt[i][1] if i in mt else 0.0 for i in range(len(gs))]
    found = sum(v > 0 for v in vals)
    return {"n": len(vals), "found": found, "e2e_iou": round(float(np.mean(vals)), 4) if vals else None,
            "iou_found": round(float(np.mean([v for v in vals if v > 0])), 4) if found else None}


def e2e_box_matched(props_by_frame: dict, gt_by_frame: dict, thr=0.3) -> dict:
    """IoU mask TB "khop theo BOX, sot = 0" — dung `mask_metrics` cua Auto_Label (CAL-EXP-037, run_fid211_val.py; so 0,4962
    cua production_lock): moi khung, de xuat xep diem giam dan, moi de xuat lay mask gold chua ghep co IoU box lon nhat
    (>= thr); mask gold nhan IoU mask cua de xuat do (de xuat khong mask -> 0). props: [(box, score, mask|None)];
    gt: [(box, mask)]."""
    vals = []
    for f, gs in gt_by_frame.items():
        match = {}
        for b, s, m in sorted(props_by_frame.get(f, []), key=lambda p: -p[1]):
            c = [(iou(b, g[0]), i) for i, g in enumerate(gs) if i not in match]
            best = max(c, default=(0, None))
            if best[0] >= thr:
                match[best[1]] = m
        for i, (_, gm) in enumerate(gs):
            m = match.get(i)
            vals.append(None if m is None else mask_iou(m, gm))
    found = [v for v in vals if v is not None]
    v0 = [v or 0.0 for v in vals]
    return {"n": len(vals), "found": len(found), "e2e_iou": round(float(np.mean(v0)), 4) if vals else None,
            "iou_found": round(float(np.mean(found)), 4) if found else None}


# ----------------------------------------------------------------------------- model (GPU, nap tre)
def load_rgb(path):
    import cv2
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise FileNotFoundError(path)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


class RFDetrBox:
    """RF-DETR fine-tune (nap nhu Auto_Label FID-205: RFDETRSmall(pretrain_weights=ckpt)). predict anh RGB numpy."""

    def __init__(self, ckpt, threshold=0.3, size="small"):
        import rfdetr
        cls = {"small": rfdetr.RFDETRSmall, "nano": rfdetr.RFDETRNano, "medium": rfdetr.RFDETRMedium}[size]
        self.model = cls(pretrain_weights=str(ckpt))
        self.threshold = float(threshold)
        self.class_names = list(getattr(self.model, "class_names", None) or [])

    def __call__(self, image):
        d = self.model.predict(image, threshold=self.threshold)
        out = []
        for (x1, y1, x2, y2), s, c in zip(d.xyxy, d.confidence, d.class_id):
            out.append(((float(x1), float(y1), float(x2 - x1), float(y2 - y1)), float(s), int(c)))
        return out


class Mask2FormerMasks:
    """Mask instance Mask2Former nhu production Auto_Label (CAL-FID-211 v0.2, doc code V0): resize cv2 1024 x 576, chuan hoa
    ImageNet, softmax lop 0, mask sigmoid > 0,5, diem = p(lop) x TB sigmoid trong mask, noi suy bilinear ve kich thuoc goc,
    xep diem giam dan, mask-NMS 0,5."""

    def __init__(self, ckpt_dir, input_size=(1024, 576), min_score=0.05, mask_thr=0.5, nms_iou=0.5, device="cuda"):
        import torch
        from transformers import Mask2FormerForUniversalSegmentation
        self.torch = torch
        self.model = Mask2FormerForUniversalSegmentation.from_pretrained(str(ckpt_dir)).to(device).eval()
        self.device, self.input_size = device, tuple(input_size)
        self.min_score, self.mask_thr, self.nms_iou = min_score, mask_thr, nms_iou

    def __call__(self, image):
        import cv2
        torch = self.torch
        H, W = image.shape[:2]
        x = cv2.resize(image, self.input_size, interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
        x = torch.from_numpy(((x - _MEAN) / _STD).transpose(2, 0, 1)).unsqueeze(0).to(self.device)
        with torch.no_grad():
            out = self.model(pixel_values=x)
        cls = out.class_queries_logits[0].softmax(-1)[:, 0]
        mk = out.masks_queries_logits[0].sigmoid()
        preds = []
        for q in torch.nonzero(cls >= self.min_score).flatten().tolist():
            m = mk[q] > self.mask_thr
            if not m.any():
                continue
            s = float(cls[q] * mk[q][m].mean())
            full = torch.nn.functional.interpolate(mk[q][None, None], size=(H, W), mode="bilinear",
                                                   align_corners=False)[0, 0] > self.mask_thr
            full = full.cpu().numpy()
            if full.any():
                preds.append((s, full))
        preds.sort(key=lambda p: -p[0])
        keep = []
        for s, m in preds:
            if all(mask_iou(m, k[1]) <= self.nms_iou for k in keep):
                keep.append((s, m))
        return keep


class RFDetrSegMasks:
    """RF-DETR-Seg (co, A4): nhu Auto_Label rfdetr_seg.py — RFDETRSegSmall(pretrain_weights), predict PIL, nguong 0,05."""

    def __init__(self, ckpt, threshold=0.05):
        import rfdetr
        self.model = rfdetr.RFDETRSegSmall(pretrain_weights=str(ckpt))
        self.threshold = float(threshold)

    def __call__(self, image):
        from PIL import Image
        d = self.model.predict(Image.fromarray(image), threshold=self.threshold)
        if d.mask is None:
            return []
        return [(float(s), np.asarray(m, bool)) for s, m in zip(d.confidence, d.mask) if np.asarray(m).any()]
