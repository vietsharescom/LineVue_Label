"""Du lieu chung cho do (LVL-FID-001 §3.3): khung + nhan nguoi theo lop + don vi doc lap.
Loi chung khong biet Hydro; `load_cableinspect` la bo chuyen RIENG cho du lieu thu Hydro (quyet dinh 15).
@req SRS-P1-002 SRS-CS-005"""
import json
import math
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Frame:
    frame_id: str
    path: str
    width: int
    height: int
    group: str = ""            # nhom ve (vd doan cap) - chi de bao cao theo nhom


@dataclass(frozen=True)
class Gt:
    frame_id: str
    box: tuple                 # (x, y, w, h) khung thang, pixel anh goc
    label: str
    unit: str = ""             # don vi doc lap (D-04), vd loi vat ly


@dataclass
class Dataset:
    frames: dict = field(default_factory=dict)     # frame_id -> Frame
    gts: list = field(default_factory=list)

    def subset(self, ids):
        ids = set(ids)
        missing = ids - set(self.frames)
        if missing:
            raise KeyError(f"{len(missing)} khung khong co trong du lieu, vd {sorted(missing)[:3]}")
        return Dataset({k: v for k, v in self.frames.items() if k in ids}, [g for g in self.gts if g.frame_id in ids])

    def labels(self):
        return sorted({g.label for g in self.gts})


def rotated_aabb(x, y, w, h, angle_deg, img_w=None, img_h=None):
    """Khung thang bao hinh chu nhat [x, y, w, h] xoay quanh TAM, chieu kim dong ho trong toa do anh (y huong xuong),
    cat theo anh neu co kich thuoc (CAL-RPT-022 v1.1 §4.2, luat 3-4)."""
    if not angle_deg:
        x1, y1, x2, y2 = x, y, x + w, y + h
    else:
        cx, cy, t = x + w / 2, y + h / 2, math.radians(angle_deg)
        c, s = math.cos(t), math.sin(t)
        pts = [(cx + dx * c - dy * s, cy + dx * s + dy * c) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        x1, y1 = min(p[0] for p in pts), min(p[1] for p in pts)
        x2, y2 = max(p[0] for p in pts), max(p[1] for p in pts)
    if img_w is not None:
        x1, x2 = max(0.0, x1), min(float(img_w), x2)
    if img_h is not None:
        y1, y2 = max(0.0, y1), min(float(img_h), y2)
    return (x1, y1, max(0.0, x2 - x1), max(0.0, y2 - y1))


def load_cableinspect(root, gt="rotation_correct"):
    """Bo chuyen Hydro CableInspect-AD -> Dataset. gt='rotation_correct' (khung thang bao box xoay, cat anh) hoac 'old'
    (bbox tho, chi de hieu chuan voi so Auto_Label). Don vi doc lap = cable + anomaly_id (khach Hydro co cung cap, D-04)."""
    root = Path(root)
    ds = Dataset()
    for n in (1, 2, 3):
        d = json.loads((root / f"cable_{n}.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        img = {}
        for im in d["images"]:
            fid = Path(im["file_name"]).stem
            rel = Path(im["file_name"])
            p = root / f"Cable_{n}" / "images" / rel.parent.name / rel.name if len(rel.parts) <= 2 else root / rel
            img[im["id"]] = fid
            ds.frames[fid] = Frame(fid, str(p), im["width"], im["height"], f"C{n:02d}")
        for a in d["annotations"]:
            fid = img[a["image_id"]]
            f = ds.frames[fid]
            at = a.get("attributes") or {}
            x, y, w, h = a["bbox"]
            box = (x, y, w, h) if gt == "old" else rotated_aabb(x, y, w, h, float(at.get("rotation") or 0.0), f.width, f.height)
            ds.gts.append(Gt(fid, box, cat[a["category_id"]], f"C{n:02d}:{at.get('anomaly_id', '')}"))
    return ds


def read_ids(path):
    return [x for x in Path(path).read_text(encoding="utf-8").split() if x]
