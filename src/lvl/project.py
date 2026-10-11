"""Kiem hop le khai bao du an (slide 1 o 1 "Define class" + o 2 gold) — LVL-FID-001 v1.2 §3.3 (LVL-CONS-002 §4, LVL-CONS-003 2.5b).
@req SRS-CS-001 SRS-CS-003"""
from pathlib import Path

from .data import read_ids


class ProjectError(ValueError):
    pass


def validate(c: dict, base: Path) -> dict:
    """Kiem: >= 1 lop; ten lop khong rong, khong trung (khong phan biet hoa thuong / khoang trang); moi lop co prompt khong rong;
    tep gold / dev ton tai; dev giao gold = rong (gold chi de cham, khong dung chon prompt / thang toa do)."""
    cls = c.get("class_prompts") or {}
    if not cls:
        raise ProjectError("can >= 1 lop (class_prompts)")
    norm = {}
    for name, prompt in cls.items():
        k = " ".join(str(name).split()).lower()
        if not k:
            raise ProjectError("ten lop rong")
        if k in norm:
            raise ProjectError(f"ten lop trung: {name!r} va {norm[k]!r}")
        norm[k] = name
        if not str(prompt or "").strip():
            raise ProjectError(f"lop {name!r} khong co prompt")
    files = {}
    for key in ("frames_val579.txt", "frames_gold_bal.txt", "frames_train20.txt"):
        p = Path(base) / key
        if not p.exists():
            raise ProjectError(f"thieu tep {p}")
        files[key] = set(read_ids(p))
    gold = files["frames_val579.txt"] | files["frames_gold_bal.txt"]
    leak = gold & files["frames_train20.txt"]
    if leak:
        raise ProjectError(f"dev giao gold: {len(leak)} khung, vd {sorted(leak)[:3]}")
    return {"n_classes": len(cls), "n_gold": len(gold), "n_dev": len(files["frames_train20.txt"])}
