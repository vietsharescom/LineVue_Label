"""Du an gia dung chung cho test FID-003 / FID-005: chia (FID-009) -> gold (FID-003) -> cham (FID-005) -> quyet."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl import gold, masks  # noqa: E402
from lvl.split import SplitConfig, Splitter  # noqa: E402
from lvl.store import ProjectStore, StateLog  # noqa: E402

H, W = 60, 80
CFG = {"schema_version": 1, "project_id": "pw", "independence_unit": "defect_id",
       "classes": [{"class_id": "crack", "name": "Vết nứt", "prompts": ["crack"]},
                   {"class_id": "bent", "name": "Sợi cong", "prompts": ["bent strand"]}]}
RULES = {k: f"quy tac {k}" for k in gold.RULE_KEYS}
CHECK = {k: True for k in gold.CHECKLIST}
LIMITS = {"n_units": 6, "not_represented": ["anh dem"], "uncertain": 0}
PROV = {"gold_assisted": False, "data_role": "gold_dev", "candidate_sources": {}, "reviewed_fraction": 1.0,
        "reviewer_saw_suggestions": False, "shown_sources": [], "n_good": 0}          # FID-008 v1.2 §3.10f


def rect(x, y, w, h):
    m = np.zeros((H, W), np.uint8)
    m[y:y + h, x:x + w] = 1
    return m


def coco_for(frames, boxes, dv=1, cat="crack", extra_ann=None):
    """frames: [image_id]; boxes: {image_id: [(x, y, w, h)]} -> COCO co mask RLE + bbox."""
    images = [{"id": i + 1, "file_name": f"{f}.jpg", "width": W, "height": H} for i, f in enumerate(frames)]
    anns, k = [], 1
    for i, f in enumerate(frames):
        for (x, y, w, h) in boxes.get(f, []):
            anns.append({"id": k, "image_id": i + 1, "category_id": 1, "bbox": [x, y, w, h],
                         "segmentation": masks.canonical_rle(rect(x, y, w, h)), "attributes": {}})
            k += 1
    for a in extra_ann or []:
        anns.append({"id": k, **a})
        k += 1
    return {"info": {"definition_version": dv}, "images": images, "annotations": anns, "categories": [{"id": 1, "name": cat}]}


def world(tmp_path, n_units=8, cls="crack"):
    """Tra dict: store, log, cfg, sp (splitter da phan tang), units_doc decision, image_index, boxes (gold that)."""
    store = ProjectStore(tmp_path, "pw")
    cfg = store.load_config(CFG)
    log = StateLog(store, cfg)
    log.define_all("andy")
    sp = Splitter("pw", SplitConfig.from_dict({"salt": "w", "stratify_seed": 3, "pool_ratio": {"train": 0.0, "hold": 1.0}}))
    imgs = [{"image_id": f"f{i}", "image_sha256": f"sha{i}", "units": [f"d{i}"], "video_or_pass": f"v{i}", "seq_index": 0}
            for i in range(n_units)]
    sp.ingest("b1", imgs)
    for i in range(n_units):
        sp.observe_label(f"d{i}", cls, 1, "andy", "gold")
    sp.stratify([cls])
    units_doc = gold.select_units(sp, cls, "decision")
    frames = gold.all_frames(units_doc)
    index = {f"f{i}": {"sha256": f"sha{i}", "width": W, "height": H, "units": [f"d{i}"]} for i in range(n_units)}
    boxes = {f: [(10, 10, 30, 20)] for f in frames}
    return {"store": store, "log": log, "cfg": cfg, "sp": sp, "units_doc": units_doc, "frames": frames, "index": index,
            "boxes": boxes}


def frozen(w, cls="crack", boxes=None):
    anns, rep = gold.import_coco(coco_for(w["frames"], boxes or w["boxes"]), project_cfg=w["cfg"], class_id=cls,
                                 image_index=w["index"])
    assert rep["errors"] == []
    images = {f: w["index"][f]["sha256"] for f in w["frames"]}
    v = gold.freeze(w["store"], cls, 1, annotations=anns, units_doc=w["units_doc"], images=images, gold_role="decision",
                    source="cvat", annotator="andy", checklist=CHECK, checked_by="andy", limitations=LIMITS, provenance=PROV)
    return v, anns
