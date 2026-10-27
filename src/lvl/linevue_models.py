"""LVL-FID-019 v1.1 §2 (2) / §3.4 `draft` (D9 buoc 9) — thanh phan model THAT cho `LineVueDraftSource` theo FID-018 §3.5.2
+ QD 152 / 154:
  detector  RF-DETR o dai cap, CHECKPOINT CUOI (`last.ckpt` — CT-080 / FID-019 H3) qua `stage2_models.RFDetrBox`
  namer     anh mau: crop E-crop0 (`anchors.crop_square`, le 0) -> DINOv2-small (encoder EXP-034, nap lai NGUYEN cach cua no)
            -> bank vector anh mau -> kNN (cos lon nhat / lop) hoac logistic (cach chon khoa o EXP-052 `selection.json`)
  masker    SAM 3 che do M0 (`sam3_run.build` + `sam3_mode.segment_box` — cach EXP-042 / 053) -> mask RLE + OBB
Khong viet lai thuat toan; `AnchorNamer` / `Sam3Masker` nhan ham encode / segmenter TIEM vao -> test khong GPU.
`build(spec)` nap that (GPU) tu mot dict cau hinh — moi duong dan / phien ban ghi vao `describe()` de dua vao provenance."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from . import anchors as A

METHODS = ("knn", "logistic")


class LineVueModelError(ValueError):
    pass


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------- bank anh mau
def save_bank(path, vecs: dict, rows, meta: dict) -> dict:
    """rows [{key, lop, image_id, video}] co vector trong `vecs` {key: np}. Ghi <path>.npz + <path>.json (meta + dem + sha)."""
    rows = [r for r in rows if r["key"] in vecs]
    if not rows:
        raise LineVueModelError("bank rong — khong co anh mau nao co vector")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    npz = path.with_suffix(".npz")
    np.savez(npz, keys=np.array([r["key"] for r in rows]), cls=np.array([r["lop"] for r in rows]),
             vecs=np.stack([vecs[r["key"]] for r in rows]).astype(np.float32))
    from collections import Counter
    info = {**meta, "n_box": len(rows), "theo_lop": dict(Counter(r["lop"] for r in rows).most_common()),
            "n_anh": len({r["image_id"] for r in rows}), "videos": sorted({str(r.get("video")) for r in rows}),
            "npz_sha256": sha256_file(npz)}
    info["anchor_set_version"] = "bank-" + info["npz_sha256"][:12]
    path.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return info


def load_bank(path):
    path = Path(path)
    info = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    npz = path.with_suffix(".npz")
    if sha256_file(npz) != info["npz_sha256"]:
        raise LineVueModelError(f"{npz.name}: sha256 khac meta — bank bi sua, khong dung (FID-019 §3.7)")
    z = np.load(npz, allow_pickle=False)
    return z["vecs"], [str(c) for c in z["cls"]], info


# ----------------------------------------------------------------------------- namer
class AnchorNamer:
    """encode(list[np crop RGB]) -> np (n, d). __call__(PIL anh, box xywh) -> [(lop, diem)] giam dan (moi lop co anh mau).
    Cung phep tinh EXP-053 `naming`: knn = cos lon nhat toi anh mau tung lop (l2n) · logistic = LogisticRegression tren l2n."""

    def __init__(self, encode, vecs, cls, method, logistic=None, margin=0.0, seed=0):
        if method not in METHODS:
            raise LineVueModelError(f"method {method!r} phai thuoc {METHODS}")
        self.encode, self.method, self.margin = encode, method, margin
        X = np.asarray(vecs, np.float32)
        if method == "knn":
            self.classes = sorted(set(cls))
            self.bank = {c: A.l2n(X[[k for k, y in enumerate(cls) if y == c]]) for c in self.classes}
        else:
            from sklearn.linear_model import LogisticRegression
            lc = {"C": 1.0, "class_weight": "balanced", "max_iter": 2000, **(logistic or {})}
            self.clf = LogisticRegression(C=lc["C"], class_weight=lc["class_weight"], max_iter=lc["max_iter"],
                                          random_state=seed).fit(A.l2n(X), list(cls))
            self.classes = [str(c) for c in self.clf.classes_]

    def scores(self, q):
        qn = A.l2n(np.asarray(q, np.float32).reshape(1, -1))
        if self.method == "knn":
            return np.array([float((qn @ self.bank[c].T).max()) for c in self.classes])
        return self.clf.predict_proba(qn)[0]

    def __call__(self, im, box):
        crop = A.crop_square(np.asarray(im), box, self.margin)[0]
        s = self.scores(self.encode([crop])[0])
        order = np.argsort(-s, kind="stable")
        return [(self.classes[j], float(s[j])) for j in order]


# ----------------------------------------------------------------------------- masker
class Sam3Masker:
    """segment(PIL anh, box xyxy) -> mask np (H, W). __call__(anh, box xywh) -> (rle | None, obb | None); mask rong -> (None, None)
    (nhap giu box, khong mask — khong doan)."""

    def __init__(self, segment):
        self.segment = segment

    def __call__(self, im, box):
        from .geometry import encode_rle, mask_obb
        x, y, w, h = box
        mk = np.asarray(self.segment(im, [x, y, x + w, y + h]))
        if not mk.any():
            return None, None
        return encode_rle(mk.astype(np.uint8)), mask_obb(mk)


# ----------------------------------------------------------------------------- nap that (GPU)
def dinov2_encoder(exp034_dir):
    """Encoder DINOv2-small dung nguyen cach nap cua EXP-034 (vector bank tinh bang chinh encoder nay) -> (encode, mo ta)."""
    import yaml
    d = Path(exp034_dir).resolve()
    sys.path.insert(0, str(d))
    import exp034 as e34
    ecfg = yaml.safe_load((d / "config.yaml").read_text(encoding="utf-8"))["encoder"]
    enc = e34.make_encoder(ecfg)
    return (lambda crops: enc.forward(crops)[0]), {"model": ecfg["model"], "input": ecfg["input"], "precision": ecfg["precision"]}


def sam3_segmenter(seg_cfg, project_cfg, mode="M0"):
    """SAM 3 qua sam3_run.build (cach EXP-042 `_seg`): licence du an neu co khoi model_licences.sam3, nguoc lai QD 78 (thu
    nghiem noi bo, allowed_for_client false — KHONG dung cho ban giao khach khi chua co licence)."""
    from . import sam3_mode, sam3_run
    md = seg_cfg["model_dir"]
    if "sam3" in (project_cfg.get("model_licences") or {}):
        lic = sam3_run.check_licence(project_cfg, "sam3", md)
    else:
        lic = {"basis": "QD 78 — thu nghiem noi bo, allowed_for_client false", "model_revision_checked": sam3_run.model_revision(md),
               "license_file_sha256_checked": sha256_file(Path(md) / "LICENSE")}
    seg = sam3_run.build({**seg_cfg, "box_multimask": False})
    seg.load()

    def segment(im, xyxy):
        return sam3_mode.segment_box(seg, im, xyxy, mode)[0]
    return segment, seg, {**lic, "mode": mode}


def build(spec: dict, project_cfg: dict):
    """spec: {detector: {ckpt, threshold, size}, detector_classes, namer: {bank, exp034_dir, method?, logistic?},
    masker: {segmenter: {...}, mode} | None, image_paths, crops, meta, raw_out?, k, nms_iou, tile, apply_full_strip, model_id?}
    -> (LineVueDraftSource, describe dict, unload()). Method namer mac dinh = method trong meta bank (EXP-052 selection)."""
    from .linevue_source import LineVueDraftSource
    from .stage2_models import RFDetrBox
    D = spec["detector"]
    ck = Path(D["ckpt"])
    if "best" in ck.name.lower():
        raise LineVueModelError(f"{ck.name}: khong dung checkpoint *best* chon tren VALID (CT-080 / FID-019 H3)")
    det = RFDetrBox(ck, threshold=D.get("threshold", 0.01), size=D.get("size", "small"))
    vecs, cls, binfo = load_bank(spec["namer"]["bank"])
    encode, einfo = dinov2_encoder(spec["namer"]["exp034_dir"])
    method = spec["namer"].get("method") or binfo["method"]
    namer = AnchorNamer(encode, vecs, cls, method, logistic=spec["namer"].get("logistic") or binfo.get("logistic"))
    masker, seg, minfo = None, None, None
    if spec.get("masker"):
        segment, seg, minfo = sam3_segmenter(spec["masker"]["segmenter"], project_cfg, spec["masker"].get("mode", "M0"))
        masker = Sam3Masker(segment)
    src = LineVueDraftSource(detector=det, namer=namer, masker=masker, image_paths=spec["image_paths"], crops=spec["crops"],
                             meta=spec["meta"], raw_out=spec.get("raw_out"), tile=spec.get("tile"), nms_iou=spec.get("nms_iou", 0.5),
                             k=spec.get("k", 10), apply_full_strip=spec.get("apply_full_strip", False),
                             detector_classes=spec.get("detector_classes", ("defect",)), model_id=spec.get("model_id"))
    desc = {"detector": {"ckpt": str(ck), "sha256": sha256_file(ck), "threshold": D.get("threshold", 0.01),
                         "class_names": det.class_names},
            "namer": {"method": method, "anchor_set_version": binfo["anchor_set_version"], "bank_n_box": binfo["n_box"],
                      "encoder": einfo, "embedding": binfo.get("embedding")},
            "masker": minfo, "apply_full_strip": spec.get("apply_full_strip", False)}

    def unload():
        if seg is not None:
            seg.unload()
    return src, desc, unload


__all__ = ["LineVueModelError", "AnchorNamer", "Sam3Masker", "save_bank", "load_bank", "dinov2_encoder", "sam3_segmenter", "build"]
