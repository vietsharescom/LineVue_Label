"""Kiem hop le khai bao du an (slide 1 o 1 "Define class" + o 2 gold) — MOT validator duy nhat.
- Cau hinh do cu (khoi `class_prompts` + tep khung) — LVL-FID-001 v1.2 §3.3 (LVL-CONS-002 §4, LVL-CONS-003 2.5b).
- `project.yaml` schema_version 1 (`classes:` voi class_id / definition_version / type / prompts / anchors) — LVL-FID-002 v1.0 §3.1.
@req SRS-CS-001 SRS-CS-003 SRS-CS-011 SRS-CS-012"""
import hashlib
import json
import re
from pathlib import Path

from .data import read_ids

SCHEMA_VERSIONS = {1}
TYPES = {"box", "point"}                       # GIA DINH TAM (OPN-09), mo rong khi James tra loi


def class_types(cl: dict) -> list:
    """`type` cua lop: mot chuoi (vd 'box') hoac danh sach (vd [box, point] — FID-002 v1.1 'ca hai bat buoc', #298)
    -> danh sach. Rong / trung / ngoai TYPES -> ProjectError."""
    t = cl.get("type", "box")
    ts = [t] if isinstance(t, str) else list(t) if isinstance(t, list) else None
    if not ts or len(set(ts)) != len(ts) or any(x not in TYPES for x in ts):
        raise ProjectError(f"lop {cl.get('class_id')}: type {t!r} phai la mot / danh sach khong trung trong {sorted(TYPES)} (OPN-09)")
    return ts
ID_RE = re.compile(r"^[a-z0-9_-]+$")


class ProjectError(ValueError):
    pass


def _norm_name(name) -> str:
    return " ".join(str(name).split()).lower()


def _check_names_prompts(pairs):
    """pairs: [(ten, prompt)] — ten khong rong, khong trung (khong phan biet hoa thuong / khoang trang); prompt khong rong."""
    if not pairs:
        raise ProjectError("can >= 1 lop")
    norm = {}
    for name, prompt in pairs:
        k = _norm_name(name)
        if not k:
            raise ProjectError("ten lop rong")
        if k in norm:
            raise ProjectError(f"ten lop trung: {name!r} va {norm[k]!r}")
        norm[k] = name
        if not str(prompt or "").strip():
            raise ProjectError(f"lop {name!r} khong co prompt")


def validate(c: dict, base: Path = None, metadata_fields=None) -> dict:
    """Mot diem vao. Co `schema_version` -> project.yaml (FID-002); khong co -> cau hinh do FID-001 (can `base`)."""
    if "schema_version" in c or "classes" in c:
        return validate_project(c, metadata_fields)
    return _validate_bench(c, base)


def _validate_bench(c: dict, base: Path) -> dict:
    """FID-001: >= 1 lop; ten / prompt hop le; tep gold / dev ton tai; dev giao gold = rong (gold chi de cham)."""
    cls = c.get("class_prompts") or {}
    if not cls:
        raise ProjectError("can >= 1 lop (class_prompts)")
    _check_names_prompts(list(cls.items()))
    gold_files = [g["frames"] for g in (c.get("gold") or {}).values() if isinstance(g, dict) and g.get("frames")] or \
        ["frames_val579.txt", "frames_gold_bal.txt"]
    dev_file = (c.get("dev") or {}).get("frames", "frames_train20.txt")
    files = {}
    for key in gold_files + [dev_file]:
        p = Path(base) / key
        if not p.exists():
            raise ProjectError(f"thieu tep {p}")
        files[key] = set(read_ids(p))
    gold = set().union(*(files[k] for k in gold_files))
    leak = gold & files[dev_file]
    if leak:
        raise ProjectError(f"dev giao gold: {len(leak)} khung, vd {sorted(leak)[:3]}")
    return {"n_classes": len(cls), "n_gold": len(gold), "n_dev": len(files[dev_file])}


def class_config_hash(cl: dict) -> str:
    """Hash cac truong anh huong nghia lop (+ dinh danh). Doi ten hien thi KHONG doi hash."""
    keep = {k: cl.get(k) for k in ("class_id", "definition_version", "type", "prompts", "anchors")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def validate_project(c: dict, metadata_fields=None) -> dict:
    """FID-002 §3.1. Tra {project_id, classes, unit_fallback, warnings}. `metadata_fields`: tap ten truong co trong metadata
    anh (neu biet) de kiem `independence_unit`."""
    warnings = []
    if "schema_version" not in c:
        raise ProjectError("thieu schema_version")
    if c["schema_version"] not in SCHEMA_VERSIONS:
        raise ProjectError(f"schema_version {c['schema_version']!r} khong ho tro (ho tro: {sorted(SCHEMA_VERSIONS)})")
    pid = str(c.get("project_id") or "")
    if not ID_RE.match(pid):
        raise ProjectError(f"project_id {pid!r} sai mau [a-z0-9_-]")
    classes = c.get("classes") or []
    if not classes:
        raise ProjectError("can >= 1 lop (classes)")
    ids = {}
    for cl in classes:
        cid = str(cl.get("class_id") or "")
        if not ID_RE.match(cid):
            raise ProjectError(f"class_id {cid!r} sai mau [a-z0-9_-]")
        if cid.lower() in ids:
            raise ProjectError(f"class_id trung: {cid!r}")
        ids[cid.lower()] = cid
        dv = cl.get("definition_version", 1)
        if not isinstance(dv, int) or isinstance(dv, bool) or dv < 1:
            raise ProjectError(f"lop {cid}: definition_version phai la so nguyen >= 1")
        class_types(cl)
        prompts = cl.get("prompts")
        if not isinstance(prompts, list) or not prompts:
            raise ProjectError(f"lop {cid}: prompts phai la danh sach >= 1 cau")
        if len(prompts) > 1:
            warnings.append(f"lop {cid}: Phase 1 chi dung prompts[0], {len(prompts) - 1} cau sau bi bo qua")
        if not isinstance(cl.get("anchors", []), list):
            raise ProjectError(f"lop {cid}: anchors phai la danh sach")
    _check_names_prompts([(cl.get("name") or cl["class_id"], (cl.get("prompts") or [""])[0]) for cl in classes])
    unit = c.get("independence_unit")
    if unit:
        if metadata_fields is not None and unit not in set(metadata_fields):
            raise ProjectError(f"independence_unit {unit!r} khong co trong metadata anh")
    else:
        warnings.append("khong khai independence_unit -> lui ve group (video / luot chup), so cham = 'don vi lui — so tam' "
                        "(quyet dinh 19)")
    norm = [{"class_id": cl["class_id"], "name": cl.get("name") or cl["class_id"],
             "definition_version": cl.get("definition_version", 1), "description": cl.get("description", ""),
             "type": cl.get("type", "box"), "prompts": list(cl["prompts"]), "anchors": list(cl.get("anchors", []))}
            for cl in classes]
    for cl in norm:
        cl["config_hash"] = class_config_hash(cl)
    return {"project_id": pid, "classes": norm, "independence_unit": unit or "", "unit_fallback": not unit,
            "warnings": warnings, "n_classes": len(norm)}


def check_definition_change(old: dict, new: dict):
    """Doi type / prompts / anchors ma KHONG tang definition_version -> loi (FID-002 §3.2, T7). Doi ten -> giu class_id."""
    o = {cl["class_id"]: cl for cl in validate_project(old)["classes"]}
    for cl in validate_project(new)["classes"]:
        p = o.get(cl["class_id"])
        if not p:
            continue
        changed = any(p[k] != cl[k] for k in ("type", "prompts", "anchors"))
        if cl["definition_version"] < p["definition_version"]:
            raise ProjectError(f"lop {cl['class_id']}: definition_version giam")
        if changed and cl["definition_version"] == p["definition_version"]:
            raise ProjectError(f"lop {cl['class_id']}: doi type / prompts / anchors phai tang definition_version")
    return True
