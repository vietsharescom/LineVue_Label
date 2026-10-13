"""Tai checkpoint RF-DETR NANO (detection + segmentation) cho LVL-EXP-007 vao projects/<id>/models/pretrain/ (ngoai git), kiem md5
cua chinh goi rfdetr 1.8.3, ghi sha256 + nguon + licence (khoi `pretrain` FID-007 §3.2). Andy #352 duyet cong 2 (tai NANO, ~0,5 GB).
Chay tu goc repo: python scripts/fetch_rfdetr_weights.py hydro_sim"""
import hashlib
import json
import shutil
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WANT = ("RF_DETR_NANO", "RF_DETR_SEG_NANO")
LICENCE_NOTE = ("README chinh thuc github.com/roboflow/rf-detr muc License (doc 2026-10-13, V1): goi rfdetr + trong so 'Apache-designated' = "
                "Apache License 2.0; Detection Nano/Small/Medium/Large = Apache 2.0; Segmentation Nano/Small/Medium/Large = Apache 2.0; "
                "Detection XL/2XL, Atto/Femto/Pico (rfdetr_plus) = PML 1.0 (khong dung). Du lieu pretrain goc (COCO / Objects365): chua kiem.")


def _hash(p, algo):
    h = hashlib.new(algo)
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(project_id):
    import importlib.metadata as md
    import rfdetr
    from rfdetr.assets.model_weights import ModelWeights
    ver = md.version("rfdetr")
    out = ROOT / "projects" / project_id / "models" / "pretrain"
    out.mkdir(parents=True, exist_ok=True)
    lic_src = Path(rfdetr.__file__).resolve().parent.parent / f"rfdetr-{ver}.dist-info" / "licenses" / "LICENSE"
    lic = out / "LICENSE_rfdetr.txt"
    shutil.copyfile(lic_src, lic)
    (out / "LICENSE_rfdetr_weights_note.txt").write_text(LICENCE_NOTE + "\n", encoding="utf-8")
    rec = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rfdetr_version": ver, "files": {}}
    for name in WANT:
        a = getattr(ModelWeights, name).value
        dst = out / a.filename
        if not dst.exists() or _hash(dst, "md5") != a.md5_hash:
            tmp = dst.with_suffix(dst.suffix + ".part")
            print(f"tai {a.url} -> {dst}", flush=True)
            with urllib.request.urlopen(a.url, timeout=60) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            tmp.replace(dst)
        md5 = _hash(dst, "md5")
        if md5 != a.md5_hash:
            raise SystemExit(f"{name}: md5 {md5} khac {a.md5_hash} — dung")
        rec["files"][name] = {"filename": a.filename, "url": a.url, "md5": md5, "sha256": _hash(dst, "sha256"), "bytes": dst.stat().st_size}
        print(name, "OK", rec["files"][name]["bytes"], "bytes", flush=True)
    rec["license_file"] = str(lic.relative_to(ROOT)).replace("\\", "/")
    rec["license_file_sha256"] = _hash(lic, "sha256")
    (out / "fetch_record.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("->", out / "fetch_record.json")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hydro_sim")
