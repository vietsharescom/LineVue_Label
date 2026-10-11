"""Nhap du doan DA LUU (chi du lieu, chep tu Auto_Label o B0 — Andy Q2) -> Pred. LVL-FID-001 §3.3 `vlm/stored`.
GPT / Qwen2.5 / InternVL khong co lop (label 'defect' -> chi cham gop); RF-DETR / YOLO 7 lop co lop (quyet dinh 16).
Cach doc toa do theo dung quy uoc prompt luc chay (doc tu script goc, chi doc): GPT box_2d [ymin, xmin, ymax, xmax] 0-1000;
Qwen2.5 bbox_2d pixel cua anh da resize 1344x756; InternVL [x1, y1, x2, y2] 0-1000."""
import json
import re
from pathlib import Path

from .score import Pred

AGG = "defect"
GPT6_FILES = ("gpt6astra_val60.json", "gpt6astra_valall_smoke20.json", "gpt6astra_valall_rest499.partial.json",
              "gpt6astra_valall_rest459.partial.json", "gpt6astra_valall_rest459.json",
              "gpt6astra_valall_rest179.json", "gpt6astra_valall_rest179.partial.json")
GPT4O_FILES = ("gpt4o_val579.partial.json", "gpt4o_val579_rest.json", "gpt4o_val579_rest.partial.json")
QW, QH = 1344, 756


def _rows(d: Path, names):
    seen = {}
    for n in names:                                   # tep truoc uu tien (nhu Auto_Label)
        if (d / n).exists():
            for r in json.loads((d / n).read_text(encoding="utf-8"))["rows"]:
                seen.setdefault(r["frame_id"], r["raw"])
    return seen


def _gpt_dets(raw):
    try:
        s, e = raw.find("{"), raw.rfind("}") + 1
        return json.loads(raw[s:e]).get("detections", [])
    except Exception:
        return []


def _gpt(d, names, frames):
    out = []
    for fid, raw in _rows(d, names).items():
        if fid not in frames:
            continue
        f = frames[fid]
        for det in _gpt_dets(raw):
            b = det.get("box_2d")
            if b and len(b) == 4:
                ymin, xmin, ymax, xmax = b
                w, h = (xmax - xmin) / 1000 * f.width, (ymax - ymin) / 1000 * f.height
                if w > 0 and h > 0:
                    out.append(Pred(fid, (xmin / 1000 * f.width, ymin / 1000 * f.height, w, h), AGG, float(det.get("confidence", 0.5))))
    return out


def _qwen25(path, frames):
    out = []
    for r in json.loads(Path(path).read_text(encoding="utf-8"))["rows"]:
        f = frames.get(r["frame_id"])
        if not f:
            continue
        raw = r["raw"]
        try:
            s, e = raw.find("["), raw.rfind("]") + 1
            for det in json.loads(raw[s:e]):
                b = det.get("bbox_2d")
                if b and len(b) == 4:
                    x1, y1, x2, y2 = b[0] * f.width / QW, b[1] * f.height / QH, b[2] * f.width / QW, b[3] * f.height / QH
                    if x2 > x1 and y2 > y1:
                        out.append(Pred(f.frame_id, (x1, y1, x2 - x1, y2 - y1), AGG, float(det.get("confidence", 0.5) or 0.5)))
        except Exception:
            pass
    return out


def _internvl(path, frames):
    pat = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\]")
    out = []
    for r in json.loads(Path(path).read_text(encoding="utf-8"))["rows"]:
        f = frames.get(r["frame_id"])
        if not f:
            continue
        for m in pat.finditer(r["raw"]):
            x1, y1, x2, y2 = (float(v) for v in m.groups())
            w, h = (x2 - x1) / 1000 * f.width, (y2 - y1) / 1000 * f.height
            if w > 0 and h > 0:
                out.append(Pred(f.frame_id, (x1 / 1000 * f.width, y1 / 1000 * f.height, w, h), AGG, 0.5))
    return out


def _rows_xyxy(path, frames):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    names = d["names"]
    return [Pred(r[0], (r[1], r[2], r[3] - r[1], r[4] - r[2]), names[int(r[6])], float(r[5]))
            for r in d["rows"] if r[0] in frames and r[3] > r[1] and r[4] > r[2]]


def _rfdetr_7cls(path, frames):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Pred(p[1], tuple(p[2]), p[3], float(p[4])) for p in d["preds"] if p[1] in frames and p[2][2] > 0 and p[2][3] > 0]


def load_all(stored_root, frames):
    """-> {ten_model: (co_lop, [Pred])}. frames: {frame_id: Frame}."""
    S = Path(stored_root)
    m = {
        "GPT-6 Astra": (False, _gpt(S / "CAL-EXP-016-gpt6astra-vs-others", GPT6_FILES, frames)),
        "GPT-4o": (False, _gpt(S / "CAL-EXP-053-gpt4o-val579", GPT4O_FILES, frames)),
        "Qwen2.5-VL-3B": (False, _qwen25(S / "CAL-EXP-054-local-vlm" / "raw_qwen3b_v2.json", frames)),
        "InternVL3-2B": (False, _internvl(S / "CAL-EXP-054-local-vlm" / "raw_internvl2b.json", frames)),
        "RF-DETR 7cls full": (True, _rfdetr_7cls(S / "CAL-EXP-040-rfdetr-7cls" / "preds_val_7cls.json", frames)),
        "YOLO11n 7cls full": (True, _rows_xyxy(S / "CAL-EXP-057-yolo-7cls" / "preds_full.json", frames)),
    }
    for s in (0, 1, 2):
        m[f"YOLO11n 7cls 44/class s{s}"] = (True, _rows_xyxy(S / "CAL-EXP-057-yolo-7cls" / f"preds_s{s}.json", frames))
        m[f"RF-DETR 7cls 44/class s{s}"] = (True, _rows_xyxy(S / "CAL-EXP-059-rfdetr-7cls-44" / f"preds_s{s}.json", frames))
    return m


def as_agg(preds):
    return [Pred(p.frame_id, p.box, AGG, p.score) for p in preds]
