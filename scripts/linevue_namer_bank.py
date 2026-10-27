"""LVL-FID-019 v1.1 D9 buoc 9 — dung bank anh mau cho namer pipeline TU KET QUA EXP-052 DA KHOA (khong tinh lai, CPU):
anh mau = exp052.anchors() (so muc dich nhan_train+anh_mau, bo anh VALID) · vector = runs/LVL-EXP-052/emb_ecrop0_dinov2s.npz
(DINOv2-small E-crop0, encoder EXP-034) · cach goi ten = results/selection.json (QD 154: ten top-3 = anh mau D2).
Ra: projects/linevue/models/namer/bank_exp052_v1.{npz,json} (ngoai git — `models/`); co tep roi -> dung (khong ghi de).
  python scripts/linevue_namer_bank.py"""
import hashlib
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
E52_DIR = ROOT / "experiments" / "LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3"
sys.path.insert(0, str(E52_DIR))
import exp052 as E52  # noqa: E402

from lvl import linevue_models as LM  # noqa: E402

OUT = ROOT / "projects" / "linevue" / "models" / "namer" / "bank_exp052_v1"


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    if OUT.with_suffix(".json").exists():
        raise SystemExit(f"DUNG: {OUT.with_suffix('.json').relative_to(ROOT)} da co — khong ghi de (tang ten v2 neu doi anh mau)")
    sel_p = E52.RES / "selection.json"
    sel = E52._read(sel_p)
    emb = E52.E53.load_emb(E52.EMB)
    rows, _ = E52.anchors()
    bank_rows = [{"key": E52.E53._bkey(r["image_id"], r["box"]), "lop": r["lop"], "image_id": r["image_id"], "video": r["video"]}
                 for r in rows]
    miss = sum(1 for r in bank_rows if r["key"] not in emb)
    c53 = yaml.safe_load((E52.E53_DIR / "config.yaml").read_text(encoding="utf-8"))["goi_ten"]
    meta = {"nguon": "LVL-EXP-052 v1.0 (QD 156) — anchors() + embed", "method": sel["method"], "embedding": sel["embedding"],
            "backbone": sel["backbone"], "logistic": c53["logistic"], "exp034_dir": c53["exp034_dir"],
            "selection_sha256": _sha(sel_p), "emb_sha256": _sha(E52.EMB), "n_thieu_vector": miss,
            "ghi_chu": "anh mau bo anh VALID (EXP-052); video anh mau phai khong giao video I-gold (FID-019 §3.2) — inspection_14 toan test"}
    info = LM.save_bank(OUT, emb, bank_rows, meta)
    print({k: info[k] for k in ("anchor_set_version", "n_box", "n_anh", "theo_lop", "method", "n_thieu_vector")})


if __name__ == "__main__":
    main()
