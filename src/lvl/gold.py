"""Gold set: chon theo don vi, dac ta task CVAT, nhap + kiem COCO, dong bang bang hash, xac nhan GOLD_READY, doc chi de cham.
LVL-FID-003 (v1.0 APPROVED; nguon khung theo v1.2 §3.1 = be DANH GIA cua FID-009 v1.0). Moi doc / ghi qua ProjectStore.
Gold chi de cham: duong doc duy nhat la `read_for_scoring`, chi module cham (FID-005) duoc goi (§3.5).
@req SRS-CS-002 SRS-CS-003 SRS-CS-004"""
import hashlib
import json
import random
import sys
from datetime import datetime, timezone

from . import masks
from .store import GOLD_KEY, IsolationError, ProjectStore, StateLog, StoreError, sha256_file

ROLES = ("decision", "holdout")
BOX_SOURCES = ("annotated", "converted", "from_mask")
CHECKLIST = ("rules_written", "completeness_reviewed", "boundaries_per_rules", "negatives_checked", "edge_cases_recorded",
             "units_correct")                                    # §3.3 checklist chat luong bat buoc (D2)
RULE_KEYS = ("definition", "include", "exclude", "boundary", "occluded", "touching", "multipart", "uncertain")
ALLOWED_READERS = ("lvl.score", "lvl.score_mask")
MIN_UNITS = 5                                                    # luat bao cao tam (Andy #70, D3)


class GoldError(ValueError):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- §3.1 chon theo don vi
def select_units(splitter, class_id: str, role: str, n_negative_units: int = 0, seed: int = None) -> dict:
    """Gold lay tu phep chia FID-009: decision = tap `val`, holdout = tap `test` (sau buoc B). Theo NHOM lien thong.
    Am tinh: chon theo don vi, tu don vi KHONG co lop do trong cung tap; so luong khai (khong dat san)."""
    if role not in ROLES:
        raise GoldError(f"gold_role phai la {ROLES}")
    split = "val" if role == "decision" else "test"
    s = splitter.s
    pos = splitter._class_units(class_id, (split,))
    groups, seen = [], set()
    for u in sorted(pos):
        if u in seen:
            continue
        g = sorted(x for x in splitter._component(u) if s.unit_split.get(x) == split)
        seen |= set(g)
        groups.append(g)
    neg_pool = sorted(u for u, sp in s.unit_split.items() if sp == split and class_id not in s.unit_classes.get(u, ()) and u not in seen)
    rng = random.Random(splitter.cfg.stratify_seed if seed is None else seed)
    rng.shuffle(neg_pool)
    negs = sorted(neg_pool[:n_negative_units])

    def frames(units):
        return sorted(i for i, m in s.image_meta.items() if i in s.image_split and i not in s.excluded and set(m["units"]) & set(units))
    out = {"class_id": class_id, "gold_role": role, "split": split, "seed": splitter.cfg.stratify_seed if seed is None else seed,
           "groups": [{"group": g[0], "units": g, "frames": frames(g)} for g in groups],
           "negatives": [{"unit": u, "frames": frames([u])} for u in negs]}
    out["n_units_with_class"] = sum(len(g["units"]) for g in out["groups"])
    out["n_negative_units"] = len(negs)
    return out


def all_frames(units_doc: dict):
    return sorted({f for g in units_doc["groups"] for f in g["frames"]} | {f for n in units_doc["negatives"] for f in n["frames"]})


# ----------------------------------------------------------------------------- §3.2 task CVAT
def cvat_task_spec(project_cfg: dict, class_id: str, frames, rules: dict) -> dict:
    """Dac ta task CVAT (chua goi CVAT that — cai CVAT can Andy cho phep rieng, FID-003 Q2).
    Nhan = class_id; mo ta ghi definition_version + ten hien thi + description (cho nguoi gan) + prompts[0] (cho VLM)."""
    cl = next((c for c in project_cfg["classes"] if c["class_id"] == class_id), None)
    if not cl:
        raise GoldError(f"lop {class_id} khong co trong khai bao")
    missing = [k for k in RULE_KEYS if not str(rules.get(k, "")).strip()]
    if missing:
        raise GoldError(f"quy tac gan phai viet TRUOC khi gan, thieu: {missing}")
    from .project import class_types
    ts = class_types(cl)                                                          # #298: [box, point] -> ca hai hinh
    shapes = (["rectangle"] if "box" in ts else []) + (["points"] if "point" in ts else []) + ["polygon"]   # mask cho gold (D5)
    return {"name": f"{project_cfg['project_id']}:{class_id}:v{cl['definition_version']}",
            "labels": [{"name": class_id, "shapes": shapes, "attributes": [{"name": "uncertain", "input_type": "checkbox"}]}],
            "description": {"display_name": cl["name"], "definition_version": cl["definition_version"],
                            "operational_definition": cl.get("description", ""), "vlm_prompt": cl["prompts"][0],
                            "annotation_rules": {k: rules[k] for k in RULE_KEYS}},
            "frames": sorted(frames), "export_format": "COCO 1.0"}


# ----------------------------------------------------------------------------- §3.3 nhap + kiem
def import_coco(coco: dict, *, project_cfg: dict, class_id: str, image_index: dict, outside_shas=frozenset()):
    """image_index: image_id -> {sha256, width, height, units}. Tra (annotations chuan hoa, report{errors, warnings})."""
    cl = next((c for c in project_cfg["classes"] if c["class_id"] == class_id), None)
    if not cl:
        raise GoldError(f"lop {class_id} khong co trong khai bao")
    errors, warnings = [], []
    dv = (coco.get("info") or {}).get("definition_version")
    if dv != cl["definition_version"]:
        errors.append(f"definition_version trong tep = {dv!r}, khai bao hien tai = {cl['definition_version']} (nhan cua phien ban cu?)")
    cats = {c["id"]: c["name"] for c in coco.get("categories", [])}
    imgs = {}
    for im in coco.get("images", []):
        iid = str(im.get("image_id") or im["file_name"]).rsplit("/", 1)[-1].rsplit(".", 1)[0]
        if iid not in image_index:
            errors.append(f"anh {iid} khong co trong manifest du an")
            continue
        meta = image_index[iid]
        if meta.get("sha256") in outside_shas:
            errors.append(f"anh {iid}: hash noi dung trung voi anh ngoai gold (ro)")
        if project_cfg.get("independence_unit") and not meta.get("units"):
            errors.append(f"anh {iid}: thieu truong don vi {project_cfg['independence_unit']!r}")
        imgs[im["id"]] = (iid, meta)
    anns = []
    for a in coco.get("annotations", []):
        name = cats.get(a.get("category_id"))
        if name != class_id:
            errors.append(f"annotation {a.get('id')}: nhan {name!r} khong thuoc lop {class_id!r}")
            continue
        if a.get("image_id") not in imgs:
            continue
        iid, meta = imgs[a["image_id"]]
        W, H = int(meta["width"]), int(meta["height"])
        attrs = a.get("attributes") or {}
        rle = None
        seg = a.get("segmentation")
        if seg:
            try:
                m = masks.decode(seg, H, W)
            except masks.MaskError as e:
                errors.append(f"annotation {a.get('id')} ({iid}): {e}")
                continue
            if masks.area(m) == 0:
                errors.append(f"annotation {a.get('id')} ({iid}): mask rong")
                continue
            rle = masks.canonical_rle(m)
        bbox = a.get("bbox")
        if bbox:
            x, y, w, h = map(float, bbox)
            if w <= 0 or h <= 0:
                errors.append(f"annotation {a.get('id')} ({iid}): box w / h <= 0")
                continue
            x1, y1, x2, y2 = max(0.0, x), max(0.0, y), min(float(W), x + w), min(float(H), y + h)
            if (x1, y1, x2, y2) != (x, y, x + w, y + h):
                warnings.append(f"annotation {a.get('id')} ({iid}): box vuot anh -> cat theo anh")
            bbox = [x1, y1, x2 - x1, y2 - y1]
            src = attrs.get("box_source", "annotated")
        elif rle:
            bbox, src = list(masks.bbox_from_mask(masks.decode(rle, H, W))), "from_mask"
        else:
            errors.append(f"annotation {a.get('id')} ({iid}): khong co box lan mask")
            continue
        if src not in BOX_SOURCES:
            errors.append(f"annotation {a.get('id')}: box_source {src!r} khong hop le {BOX_SOURCES}")
            continue
        anns.append({"image_id": iid, "class_id": class_id, "bbox": [round(v, 2) for v in bbox], "box_source": src,
                     "mask": rle, "uncertain": bool(attrs.get("uncertain", False))})
    units = {u for _, (iid, meta) in imgs.items() for u in meta.get("units", [])
             if any(x["image_id"] == iid and not x["uncertain"] for x in anns)}
    if len(units) < MIN_UNITS:
        warnings.append(f"lop {class_id} co {len(units)} don vi gold < {MIN_UNITS} -> FID-005 chi bao mo ta (khong chan GOLD_READY)")
    return anns, {"errors": errors, "warnings": warnings, "n_images": len(imgs), "n_annotations": len(anns),
                  "n_units_with_class": len(units), "n_uncertain": sum(x["uncertain"] for x in anns)}


# ----------------------------------------------------------------------------- hash chuan hoa
def _canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def annotation_hash(anns) -> str:
    """Hash tren nhan da chuan hoa: sap theo anh / lop / box, toa do lam tron, mask RLE chuan, JSON khoa sap xep."""
    norm = sorted(({"image_id": a["image_id"], "class_id": a["class_id"], "bbox": [round(float(v), 2) for v in a["bbox"]],
                    "box_source": a["box_source"], "mask": a.get("mask"), "uncertain": bool(a.get("uncertain"))} for a in anns),
                  key=lambda a: (a["image_id"], a["class_id"], a["bbox"]))
    return hashlib.sha256(_canon(norm)).hexdigest()


def dataset_manifest_hash(images: dict) -> str:
    """images: image_id -> sha256 noi dung."""
    return hashlib.sha256(_canon(sorted(images.items()))).hexdigest()


# ----------------------------------------------------------------------------- dong bang
DATA_ROLES = ("gold_dev", "gold_final")                         # FID-008 v1.2 §3.10a (truc khac voi ROLES FID-003)
PROV_KEYS = ("gold_assisted", "data_role", "candidate_sources", "reviewed_fraction", "reviewer_saw_suggestions",
             "shown_sources", "n_good")
MIN_GOOD_FINAL = 20                                             # QD 82 Q14


def check_provenance(prov: dict, *, evaluated_config_hash=None, min_good=MIN_GOOD_FINAL) -> dict:
    """FID-008 v1.2 §3.10f (QD 82 / 83; CONS-037 GPT e6, Pilot r2): gold_assisted BAT BUOC (minh bach nguon, khong bao dam
    doc lap); nguoi duyet co thay de xuat may khong + de xuat nao (nguon + phien ban); gold_final: xem 100 %, >= min_good anh
    Good, ung vien KHONG tu cau hinh dang cham (Q18)."""
    if not isinstance(prov, dict):
        raise GoldError("thieu khoi provenance (gold_assisted ...) — khong dong bang")
    miss = [k for k in PROV_KEYS if k not in prov]
    if miss:
        raise GoldError(f"provenance thieu {miss} — khong dong bang")
    if not isinstance(prov["gold_assisted"], bool) or not isinstance(prov["reviewer_saw_suggestions"], bool):
        raise GoldError("gold_assisted / reviewer_saw_suggestions phai la true / false")
    if prov["data_role"] not in DATA_ROLES:
        raise GoldError(f"data_role mot trong {DATA_ROLES}")
    if prov["gold_assisted"] and not prov["shown_sources"]:
        raise GoldError("gold_assisted = true nhung khong ghi nguon de xuat (shown_sources)")
    if prov["data_role"] == "gold_final":
        if float(prov["reviewed_fraction"]) < 1.0:
            raise GoldError(f"gold_final can xem 100 % (reviewed_fraction {prov['reviewed_fraction']})")
        if int(prov["n_good"]) < min_good:
            raise GoldError(f"gold_final can >= {min_good} anh Good (co {prov['n_good']})")
        if evaluated_config_hash and any(s.get("config_hash") == evaluated_config_hash for s in prov["shown_sources"]):
            raise GoldError("ung vien gold_final gom chinh cau hinh dang cham (vong tron — QD 82 Q18)")
    return prov


def freeze(store: ProjectStore, class_id: str, definition_version: int, *, annotations, units_doc: dict, images: dict,
           gold_role: str, source: str, annotator: str, checklist: dict, checked_by: str, limitations: dict,
           represented: dict = None, reviewer: str = "", review_notes: str = "", provenance: dict = None,
           evaluated_config_hash: str = None) -> int:
    """Ghi gold/<class_id>/v<N>/ — khong bao gio ghi de phien ban da dong bang. Sua gold = phien ban moi.
    v1.2 (FID-008 §3.10f): `provenance` bat buoc (check_provenance) — thieu -> khong dong bang."""
    if gold_role not in ROLES:
        raise GoldError(f"gold_role bat buoc, mot trong {ROLES}")
    check_provenance(provenance, evaluated_config_hash=evaluated_config_hash)
    base = store.path("gold", class_id, key=GOLD_KEY)
    base.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(p.name[1:]) for p in base.glob("v*") if p.name[1:].isdigit()] or [0])
    vdir = f"{class_id}/v{n}"
    if store.path("gold", vdir, key=GOLD_KEY).exists():
        raise GoldError(f"phien ban {vdir} da ton tai — khong ghi de")
    ahash, dhash = annotation_hash(annotations), dataset_manifest_hash(images)
    store.write_json("gold", f"{vdir}/annotations.json", {"annotations": annotations}, class_id, definition_version, key=GOLD_KEY)
    store.write_json("gold", f"{vdir}/gold_units.json", units_doc, class_id, definition_version, key=GOLD_KEY)
    store.write_json("gold", f"{vdir}/gold_manifest.json", {
        "gold_version": n, "gold_role": gold_role, "source": source, "annotator": annotator, "frozen_at": _now(),
        "annotation_hash": ahash, "dataset_manifest_hash": dhash, "images": images,
        "checklist": {k: bool(checklist.get(k)) for k in CHECKLIST}, "checked_by": checked_by,
        "limitations": limitations, "represented": represented or {}, "reviewer": reviewer, "review_notes": review_notes,
        "n_units_with_class": units_doc.get("n_units_with_class", 0), "n_negative_units": units_doc.get("n_negative_units", 0),
        "n_images": len(images), "n_annotations": len(annotations),
        "n_uncertain": sum(bool(a.get("uncertain")) for a in annotations),
        "provenance": provenance, "gold_assisted": provenance["gold_assisted"], "data_role": provenance["data_role"]},
        class_id, definition_version, key=GOLD_KEY)
    return n


def _load(store, class_id, version):
    vdir = f"{class_id}/v{version}"
    man = store.read_json("gold", f"{vdir}/gold_manifest.json", key=GOLD_KEY)
    anns = store.read_json("gold", f"{vdir}/annotations.json", key=GOLD_KEY)["annotations"]
    if annotation_hash(anns) != man["annotation_hash"]:
        raise GoldError(f"gold {vdir}: annotation_hash khong khop — nhan bi sua sau dong bang, phai tao phien ban moi")
    return man, anns


def confirm_gold_ready(statelog: StateLog, store: ProjectStore, class_id: str, definition_version: int, version: int,
                       by: str, splitter=None):
    """§3.6: kiem du 7 dieu kien roi goi ham chuyen FID-002. FID-003 khong tu sua trang thai."""
    man, anns = _load(store, class_id, version)
    problems = []
    if (man.get("project_id"), man.get("class_id"), man.get("definition_version")) != (store.project_id, class_id, definition_version):
        problems.append("(1) lien ket project_id / class_id / definition_version sai")
    if not man.get("images") or not anns:
        problems.append("(2) danh sach anh / nhan rong")
    if not all(man["checklist"].get(k) for k in CHECKLIST) or not man.get("checked_by"):
        problems.append("(3) checklist chat luong chua hoan tat")
    if man.get("gold_role") not in ROLES:
        problems.append("(4) gold_role chua khai")
    if not man.get("annotation_hash") or not man.get("dataset_manifest_hash"):
        problems.append("(5) thieu hash")
    if not man.get("annotator"):
        problems.append("(6) thieu nguoi thuc hien")
    lim = man.get("limitations") or {}
    if not all(k in lim for k in ("n_units", "not_represented", "uncertain")):
        problems.append("(7) han che chua ghi (n_units, not_represented, uncertain)")
    if problems:
        raise GoldError("chua du dieu kien GOLD_READY: " + "; ".join(problems))
    if splitter is not None:
        ids = list(man["images"])
        kw = {"gold_ids": ids} if man["gold_role"] == "decision" else {"holdout_ids": ids}
        splitter.assert_no_leaks(**kw)                           # kiem ro FID-009 §3.3 truoc GOLD_READY
    path = store.path("gold", f"{class_id}/v{version}/gold_manifest.json", key=GOLD_KEY)
    return statelog.transition(class_id, definition_version, "GOLD_READY", by, reason=f"gold v{version} ({man['gold_role']})",
                               evidence=[path])


# ----------------------------------------------------------------------------- §3.5 chi de cham
def read_for_scoring(store: ProjectStore, class_id: str, version: int, purpose: str, by: str) -> dict:
    """Duong doc gold DUY NHAT. Chi module cham (FID-005) duoc goi; moi lan dung ghi vao lich su dung cua phien ban."""
    caller = sys._getframe(1).f_globals.get("__name__", "")
    if caller not in ALLOWED_READERS:
        raise IsolationError(f"gold chi doc qua module cham {ALLOWED_READERS}; '{caller}' bi tu choi (FID-003 §3.5)")
    man, anns = _load(store, class_id, version)
    units = store.read_json("gold", f"{class_id}/v{version}/gold_units.json", key=GOLD_KEY)
    frame_units = {}
    for g in units.get("groups", []):
        for f in g["frames"]:
            frame_units[f] = g["group"]                          # bootstrap theo NHOM don vi (lien thong)
    for n in units.get("negatives", []):
        for f in n["frames"]:
            frame_units.setdefault(f, n["unit"])
    use = store.path("gold", f"{class_id}/v{version}/usage.jsonl", key=GOLD_KEY)
    with use.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": _now(), "purpose": purpose, "by": by, "reader": caller}, ensure_ascii=False) + "\n")
    return {"annotations": anns, "annotation_hash": man["annotation_hash"], "dataset_manifest_hash": man["dataset_manifest_hash"],
            "gold_role": man["gold_role"], "gold_version": version, "definition_version": man["definition_version"],
            "images": man["images"], "source": man["source"], "frame_units": frame_units,
            "manifest_sha256": sha256_file(store.path("gold", f"{class_id}/v{version}/gold_manifest.json", key=GOLD_KEY))}


def usage_history(store: ProjectStore, class_id: str, version: int):
    p = store.path("gold", f"{class_id}/v{version}/usage.jsonl", key=GOLD_KEY)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def hashes_for_training(store: ProjectStore, class_id: str, version: int) -> dict:
    """Cho FID-007: CHI hash noi dung anh + don vi gold de tu kiem ro — khong duong dan, khong nhan."""
    man, _ = _load(store, class_id, version)
    units = store.read_json("gold", f"{class_id}/v{version}/gold_units.json", key=GOLD_KEY)
    us = sorted({u for g in units.get("groups", []) for u in g["units"]} | {n["unit"] for n in units.get("negatives", [])})
    return {"image_sha256": sorted(man["images"].values()), "units": us}


class GoldLeakError(GoldError):
    pass


def check_no_gold_in_train(train_items, gold_hashes: dict):
    """Ham kiem FID-007 phai goi truoc khi train (FID-005 §3.1, T5): train_items = [{image_sha256, unit}].
    Bat anh gold doi ten (trung noi dung) va don vi bi chia giua gold va train."""
    gs, gu = set(gold_hashes["image_sha256"]), set(gold_hashes["units"])
    bad_img = sorted({t["image_sha256"] for t in train_items if t.get("image_sha256") in gs})
    bad_unit = sorted({t["unit"] for t in train_items if t.get("unit") in gu})
    if bad_img or bad_unit:
        raise GoldLeakError(f"gold lot vao train: {len(bad_img)} anh trung noi dung, don vi chung {bad_unit[:5]}")
    return True


__all__ = ["check_no_gold_in_train", "GoldLeakError","select_units", "cvat_task_spec", "import_coco", "annotation_hash", "dataset_manifest_hash", "freeze",
           "confirm_gold_ready", "read_for_scoring", "usage_history", "hashes_for_training", "GoldError", "StoreError"]
