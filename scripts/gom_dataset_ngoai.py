"""Gom dataset ngoai ve LVL (Andy #2065, QD 163) — SAO CHEP, giu nguon. Dich: data/raw/<ten>/ (ngoai git).
Zip: giai nen AN TOAN (chan duong dan tuyet doi / '..' / o dia), chi lay duoi cho phep; thu muc: chep tep duoi cho phep.
Bo qua .py / .ipynb / .cache (du lieu tai ve khong tin cay). Ghi <dich>/COPY_MANIFEST.json (nguon, ngay, kich thuoc tung tep,
sha256 tep nhan + zip goc) roi kiem lai so tep / kich thuoc.
  python -I scripts/gom_dataset_ngoai.py [--dry-run]"""
import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ALLOW = {".jpg", ".jpeg", ".png", ".json", ".txt", ".yaml", ".yml", ".md", ".csv", ".pdf"}
NEWDATA = Path(r"C:\Users\PC\Downloads\NewData")
AUTO = Path(r"D:\Auto_Label\data\raw")
SETS = [  # (ten dich, nguon, kieu)
    ("rf100_cable_damage", NEWDATA / "cable damage.v1i.coco.zip", "zip"),
    ("cable_damage_algo", NEWDATA / "cable-damage-algo.v1i.coco.zip", "zip"),
    ("transmission_line_v3i", AUTO / "transmission-line.v3i.coco", "dir"),
    ("hv_transmission_lines_v1i", AUTO / "high-voltage-transmission-lines.v1i.coco", "dir"),
    ("mpcd_multicable", NEWDATA / "MulticableData", "dir"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def safe(name):
    p = PurePosixPath(name.replace("\\", "/"))
    return not (p.is_absolute() or ".." in p.parts or (p.parts and ":" in p.parts[0]))


def copy_one(dst_name, src, kind, dry):
    dst = ROOT / "data" / "raw" / dst_name
    files, skipped, labels = {}, [], {}
    if kind == "zip":
        z = zipfile.ZipFile(src)
        for m in z.infolist():
            if m.is_dir():
                continue
            if not safe(m.filename) or Path(m.filename).suffix.lower() not in ALLOW:
                skipped.append(m.filename)
                continue
            files[m.filename] = m.file_size
            if not dry:
                out = dst / m.filename
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(m) as fi, open(out, "wb") as fo:
                    shutil.copyfileobj(fi, fo)
    else:
        for p in sorted(src.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(src).as_posix()
            if p.suffix.lower() not in ALLOW:
                skipped.append(rel)
                continue
            files[rel] = p.stat().st_size
            if not dry:
                out = dst / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, out)
    if dry:
        return {"dich": str(dst), "tep": len(files), "bo_qua": len(skipped), "MB": round(sum(files.values()) / 2**20, 1)}
    # kiem lai
    bad = [r for r, s in files.items() if not (dst / r).exists() or (dst / r).stat().st_size != s]
    for r in files:
        if r.endswith((".json", ".yaml", ".yml")) or r.endswith("README.dataset.txt") or r.endswith("README.roboflow.txt"):
            labels[r] = sha(dst / r)
    man = {"source": str(src), "kind": kind, "copied_at": date.today().isoformat(), "decision": "QD 163 (Andy #2065)",
           "source_sha256": sha(src) if kind == "zip" else None, "n_files": len(files), "bytes": sum(files.values()),
           "skipped": skipped, "label_sha256": labels, "files": files, "verify_bad": bad}
    (dst / "COPY_MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"dich": str(dst), "tep": len(files), "bo_qua": len(skipped), "MB": round(sum(files.values()) / 2**20, 1),
            "kiem_loi": len(bad), "zip_sha256": man["source_sha256"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    for name, src, kind in SETS:
        if (ROOT / "data" / "raw" / name).exists() and not a.dry_run:
            print(name, "DA CO — bo qua (khong ghi de)")
            continue
        print(name, json.dumps(copy_one(name, src, kind, a.dry_run), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
