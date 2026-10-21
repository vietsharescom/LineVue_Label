"""LVL-EXP-040 (README v1.0 APPROVED, QD 77) — o 11-13 sau khi Andy sua xong CVAT task 35 (CT-047, #1237).
  pretrain : hardlink trong so cong khai RF-DETR Small (COCO, Apache 2.0 — REF-003 / EXP-007 #352) vao projects/linevue/models/pretrain
             + khoi `pretrain` (FID-007 §3.2) -> runs/LVL-EXP-040/s2_pretrain.json
  enough   : o 11 — `pipeline.enough` cac lop co nhan, basis.mode = pilot_pipeline_validation (Andy #1237)
  train    : o 12 — `pipeline.train` voi adapter RF-DETR THAT (stage2_rfdetr.RFDetrBoxAdapter), 2 epoch (chi kiem thong suot)
  python scripts/run_exp.py LVL-EXP-040 -- python experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/exp040_stage2.py train"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

RUNS = ROOT / "runs" / "LVL-EXP-040"
SRC_PT = ROOT / "projects/hydro_sim/models/pretrain"         # tep tai cong khai (fetch_record.json) — chi lay ban sao, khong lay model Hydro
DST_PT = ROOT / "projects/linevue/models/pretrain"
BY = "Andy Phan"
PILOT = {"mode": "pilot_pipeline_validation", "source": "LVL-EXP-040 o 11 (QD 77, Andy #1237 'done CT-047')",
         "note": "20 anh train_fit, nhan Andy sua task 35 — chi kiem thong suot o 11-13, khong phai du nhan that"}
CONFIG = {"cls": "RFDETRSmall", "epochs": 2, "batch_size": 2, "grad_accum_steps": 4, "lr": 1e-4, "conf_threshold": 0.35,
          "valid_frac": 0.2}


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _link(src, dst):
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def pretrain():
    rec = json.loads((SRC_PT / "fetch_record.json").read_text(encoding="utf-8"))
    f = rec["files"]["RF_DETR_SMALL"]
    DST_PT.mkdir(parents=True, exist_ok=True)
    w, lic = DST_PT / f["filename"], DST_PT / "LICENSE_rfdetr.txt"
    _link(SRC_PT / f["filename"], w)
    _link(SRC_PT / "LICENSE_rfdetr.txt", lic)
    _link(SRC_PT / "LICENSE_rfdetr_weights_note.txt", DST_PT / "LICENSE_rfdetr_weights_note.txt")
    if _sha(w) != f["sha256"] or _sha(lic) != rec["license_file_sha256"]:
        raise SystemExit("sha256 trong so / licence khac fetch_record — dung")
    block = {"weights": str(w), "source_url": f["url"], "version": rec["rfdetr_version"], "sha256": f["sha256"],
             "license_file": str(lic), "license_file_sha256": rec["license_file_sha256"], "license_code": "Apache-2.0",
             "license_weights": "Apache-2.0", "trained_on": "COCO (public pretrain)", "allowed_for_client": True,
             "accepted_by": BY, "date": "2026-10-13"}
    (RUNS / "s2_pretrain.json").write_text(json.dumps(block, indent=1), encoding="utf-8")
    print("pretrain ->", RUNS / "s2_pretrain.json", flush=True)


def enough():
    from lvl.pipeline import open_project
    pl = open_project("linevue")
    labs, _ = pl.labels()
    classes = sorted({l["class_id"] for l in labs if l["class_id"] != "other"})
    for c in classes:
        r = pl.enough(c, BY, "o 11 pilot EXP-040 — kiem thong suot Stage 2 tren nhan task 35 (CT-047)", PILOT)
        print(c, json.dumps(r, ensure_ascii=False)[:300], flush=True)


def train():
    from lvl.pipeline import open_project
    from lvl.stage2_rfdetr import RFDetrBoxAdapter
    pl = open_project("linevue")
    labs, clean = pl.labels()
    b = json.loads((RUNS / "s1_batch.json").read_text(encoding="utf-8"))
    mf = {r["image_id"]: r for r in json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))}
    images = {i: {**v, "video": mf[i]["run"], "seq": mf[i]["frame"] if mf[i]["frame"] is not None else mf[i]["idx"],
                  "no_object_confirmed": i in clean} for i, v in b["images"].items()}
    protected = {k: set(v) for k, v in b["protected"].items()}
    protected["frames"] = []
    block = json.loads((RUNS / "s2_pretrain.json").read_text(encoding="utf-8"))
    ad = RFDetrBoxAdapter(pl.store, labs, b["paths"], {i: tuple(s) for i, s in b["sizes"].items()})
    r = pl.train(ad, images=images, protected=protected, buffer_frames=0, pretrain=block, family="rfdetr_small_box", seed=0,
                 config={**CONFIG, "pretrain_weights": block["weights"]}, by=BY, client_project=True)
    (RUNS / "s2_train.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, default=str)[:1500], flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["pretrain", "enough", "train"])
    globals()[ap.parse_args().step]()
