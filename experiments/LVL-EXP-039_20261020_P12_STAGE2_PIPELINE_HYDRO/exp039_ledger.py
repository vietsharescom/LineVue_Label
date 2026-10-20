"""LVL-EXP-039 §3.1-3.2 — GHI SO THAT hydro_sim qua lenh pipeline (Andy #1177 "ok"; QD 70 / 72 / 73 / 75):
  prep : import_expert (nhan chuyen gia TRAIN v3, 6 lop != welded_strand) · exclude C02_A02_frame_000354 (QD 73) ·
         enough x 7 (basis.mode = pilot_pipeline_validation) · import_model EXP-010 s0 (box + Mask2Former).
  keep : (CHI chay sau khi Andy xem so va xac nhan) quyet dinh o 16 tren gold v2 — cung dau vao keep_o16.py EXP-010,
         ung vien = model nhap, scope pipeline_pilot / development_evidence_only.
Moi buoc qua Pipeline (runs.jsonl + events.jsonl, khoa chay lai) — chay lai cung dau vao -> bo qua.
  python scripts/run_exp.py LVL-EXP-039 -- python experiments/LVL-EXP-039_20261020_P12_STAGE2_PIPELINE_HYDRO/exp039_ledger.py prep"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl.pipeline import open_project  # noqa: E402

E10 = ROOT / "experiments/LVL-EXP-010_20261013_STAGE2_TRAIN_AUTOLABEL_RECIPE"
BY = "Andy Phan"
PILOT = {"mode": "pilot_pipeline_validation", "source": "LVL-EXP-039 (QD 72 / 75, Andy #1177)",
         "note": "nhan du do nhap chuyen gia (expert_import) + nhan pipeline welded — KHONG phai du nhan that"}
FRAME_354 = "C02_A02_frame_000354"


def _mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def prep(root=None):
    pl = open_project("hydro_sim", root)
    X = _mod("exp010", E10 / "exp010.py")
    ctx = X.Ctx(False)
    dv = {c["class_id"]: c["definition_version"] for c in pl.cfg["classes"]}
    labs = []
    for f in ctx.train:                                            # TRAIN v3, bo khung excluded cua phep chia
        for k, a in enumerate(ctx.ann.get(f, [])):
            if a["class_id"] == "welded_strand":
                continue                                           # welded: chi nhan qua pipeline (Stage 1 that)
            labs.append({"annotation_id": f"expert-{f}-{k}", "image_id": f, "unit_id": a["unit"], "class_id": a["class_id"],
                         "definition_version": dv[a["class_id"]], "bbox": [float(v) for v in a["bbox"]],
                         "mask_rle": a.get("mask"), "mask_status": "expert" if a.get("mask") is not None else "none"})
    out = {"import_expert": pl.import_expert("hydro_train_v3_6lop", labs, BY,
                                             "Q8 / QD 63 + QD 72: nhan chuyen gia TRAIN v3 cho 6 lop != welded (EXP-039 P12)")}
    out["exclude"] = pl.exclude(FRAME_354, BY, "QD 73: Andy welded vs chuyen gia deposit — loai khoi train cho Andy phan xu")
    out["enough"] = {}
    for c in sorted(dv):
        out["enough"][c] = pl.enough(c, BY, "EXP-039 P12 tich hop — co pilot (QD 72 / 75)", PILOT)
    e10 = yaml.safe_load((E10 / "config.yaml").read_text(encoding="utf-8"))
    rec = {"conf_threshold": 0.35, "mask_match_iou": None, "seed": 0, "thresholds_chosen_on": "train-val (EXP-010 eval_full.json)",
           "config": {"box": e10["box"], "m2f": e10["m2f"], "pipeline": e10["pipeline"]},
           "eval_ref": "experiments/LVL-EXP-010_.../results/eval_full.json seeds.0 (gold289 box F1 co xet lop 0,655)"}
    out["import_model"] = pl.import_model(
        exp_id="LVL-EXP-010", family="rfdetr_m2f",
        weights={"box": str(ROOT / "runs/LVL-EXP-010/full/box_s0/checkpoint_best_total.pth"),
                 "mask": str(ROOT / "runs/LVL-EXP-010/full/m2f_s0/best/model.safetensors")},
        record=rec, trained_on="TRAIN v3 nhan chuyen gia (EXP-010, 2.162 khung train + 538 train-val chon nguong) — KHONG gom nhan pipeline",
        by=BY, reason="QD 70: dung checkpoint EXP-010 s0, khong train lai (EXP-039)")
    print(json.dumps({k: (v if k != "enough" else {c: r.get("report") or r.get("skipped") for c, r in v.items()})
                      for k, v in out.items()}, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prep"])
    ap.add_argument("--root", help="thu kho tren BAN SAO (thu muc co configs/projects + projects/hydro_sim)")
    a = ap.parse_args()
    prep(a.root)
