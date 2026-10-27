"""LVL-FID-019 v1.1 D9 buoc 9 — CHAY THU GPU nguon nhap LineVue that (khong phai thi nghiem, khong cham diem):
RF-DETR R1-tile `last.ckpt` (QD 152) -> o dai cap -> NMS -> top 10 -> [khong loc box ca dai — QD 154] -> ten anh mau (bank EXP-052)
-> SAM 3 M0 -> nhap -> stage1.prepare_drafts + cvat_shapes (KHONG day CVAT, KHONG ghi trang thai du an).
Anh: N anh train_fit CHUA VE, ngoai VALID, co khung cap (chon ngau nhien seed) — khong dung VALID / GT3 / I-gold / I-handover.
Ra: runs/D9_smoke/<tag>/ (ngoai git): provenance.json · raw.jsonl · drafts.json · result.json (giay / anh, VRAM dinh, dem).
  python scripts/linevue_d9_smoke.py [--n 5] [--seed 20261027] [--no-mask]"""
import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
E56_DIR = ROOT / "experiments" / "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2"
E42_CFG = ROOT / "experiments" / "LVL-EXP-042_20261023_SAM3_CHE_DO_CAT_M0_M4" / "config.yaml"
sys.argv += [] if "--run" in sys.argv else ["--run", "chinh_thuc"]          # exp056: khung cap + model cua lan chay chinh thuc
sys.path.insert(0, str(E56_DIR))
import exp056 as E  # noqa: E402

from lvl import linevue_models as LM  # noqa: E402
from lvl import provenance, sam3_run, stage1  # noqa: E402

BANK = ROOT / "projects" / "linevue" / "models" / "namer" / "bank_exp052_v1"
ARM = "R1-tile"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _h(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def pick(n, seed):
    mf, cr, lab = E.manifest(), E.crops(), E.labels()
    vimg = set(E.valid()["valid"])
    pool = sorted(i for i, r in mf.items() if r.get("role") == "train_fit" and i not in lab and i not in vimg and i in cr)
    ids = sorted(random.Random(seed).sample(pool, n))
    return ids, mf, cr, len(pool)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--seed", type=int, default=20261027)
    ap.add_argument("--no-mask", action="store_true")
    ap.add_argument("--run", default="chinh_thuc")
    a = ap.parse_args()
    import torch
    proj = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
    info = E._read(E.RUNS / "models" / ARM / "train_info.json")
    ckpt = ROOT / info["weights_last"].replace("\\", "/")
    ids, mf, cr, n_pool = pick(a.n, a.seed)
    seg_cfg = yaml.safe_load(E42_CFG.read_text(encoding="utf-8"))["segmenter"]
    _, _, binfo = LM.load_bank(BANK)
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    out = ROOT / "runs" / "D9_smoke" / tag
    out.mkdir(parents=True, exist_ok=True)
    w_sha = LM.sha256_file(ckpt)
    cfg = {"detector": {"arm": ARM, "ckpt": str(ckpt.relative_to(ROOT)), "threshold": E.C["predict"]["min_score"]},
           "tile": {"size": E.C["tile"]["size"], "overlap": E.C["tile"]["overlap"]}, "k": E.C["predict"]["k"],
           "nms_iou": E.C["predict"]["nms_iou"], "apply_full_strip": False, "namer": binfo["anchor_set_version"],
           "masker": None if a.no_mask else {"mode": "M0", "model_dir": seg_cfg["model_dir"]}}
    ch = _h(cfg)
    sam_rev = None if a.no_mask else sam3_run.model_revision(seg_cfg["model_dir"])
    pv = provenance.write(out / "provenance.json", provenance.build(
        "draft_source", root=ROOT, video_scope="train_fit (chay thu D9, khong phai o 5 A)",
        ontology_version=proj["class_card"]["ontology_version"], source_id="d9_smoke", detector_version=f"rfdetr-small-{ARM}-last",
        weights_sha256=w_sha, classifier_version=f"anchors-{binfo['method']}-{binfo['embedding']}",
        anchor_set_version=binfo["anchor_set_version"], prompt_version="none (khong VLM)", experiment_config_hash=ch,
        checkpoint="last.ckpt", checkpoint_history={"chosen": "last.ckpt", "rule": "CT-080 / FID-019 H3", "arm_chon": "QD 152"},
        full_strip_rule={"frac": 0.8, "applied": False, "by": "QD 154"}, tile=cfg["tile"], top_k=cfg["k"],
        score_threshold=cfg["detector"]["threshold"], sam3_mode="none" if a.no_mask else "M0",
        cable_segmentation="khung cap co san (EXP-056 crops: EXP-044 / 054 / 056 cable_map)"))
    meta = {"model": f"rfdetr-small-{ARM}-last", "revision": w_sha[:12], "prompt_version": "none", "config_hash": ch,
            "sam_version": sam_rev or "none", "provenance": str(pv)}
    spec = {"detector": {"ckpt": str(ckpt), "threshold": cfg["detector"]["threshold"]}, "detector_classes": E.C["classes_multi"],
            "namer": {"bank": str(BANK), "exp034_dir": str(ROOT / binfo["exp034_dir"])},
            "masker": None if a.no_mask else {"segmenter": seg_cfg, "mode": "M0"},
            "image_paths": {i: str(ROOT / E.C["data"]["root"] / mf[i]["path"]) for i in ids}, "crops": {i: cr[i] for i in ids},
            "meta": meta, "raw_out": str(out / "raw.jsonl"), "tile": cfg["tile"], "k": cfg["k"], "nms_iou": cfg["nms_iou"],
            "apply_full_strip": False}
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    src, desc, unload = LM.build(spec, proj)
    t_load = time.time() - t0
    batch = {"batch_id": "d9_smoke", "images": {i: mf[i]["sha256"] for i in ids}}
    allowed = [c["class_id"] for c in proj["classes"]]                    # chay thu: moi lop loi coi nhu dang nhap
    t1 = time.time()
    drafts, smeta = src.drafts(batch, allowed)
    t_run = time.time() - t1
    vram = round(torch.cuda.max_memory_allocated() / 2 ** 20)
    unload()
    dv = {c["class_id"]: c["definition_version"] for c in proj["classes"]}
    prep = stage1.prepare_drafts(batch, drafts, {c: "drafts" for c in allowed}, meta, dv)
    shapes = stage1.cvat_shapes(prep["drafts"], {i: k for k, i in enumerate(sorted(ids))})
    res = {"at": _now(), "images": ids, "n_pool_train_fit_chua_ve_co_khung": n_pool, "seed": a.seed, "config": cfg,
           "config_hash": ch, "describe": desc, "seconds_load": round(t_load, 1), "seconds_draft": round(t_run, 1),
           "seconds_per_image": round(t_run / len(ids), 2), "vram_peak_alloc_mb_process": vram,
           "n_drafts": len(drafts), "n_raw": smeta["n_raw"], "n_region_needs_review": smeta["n_region_needs_review"],
           "needs_s0": smeta["needs_s0"], "n_mask": sum(1 for d in drafts if d.get("mask_rle")),
           "top1_theo_lop": dict(Counter(d["lop_goi_y_top1"] for d in drafts)),
           "n_shapes_cvat": len(shapes), "shape_types": dict(Counter(s["type"] for s in shapes)),
           "vi_du_shape_attributes": shapes[0]["attributes"] if shapes else None, "prepare_dropped": prep["dropped"]}
    (out / "drafts.json").write_text(json.dumps({"drafts": prep["drafts"], "meta": smeta}, ensure_ascii=False, default=float), encoding="utf-8")
    (out / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("seconds_load", "seconds_draft", "seconds_per_image", "vram_peak_alloc_mb_process", "n_drafts",
                                          "n_mask", "n_region_needs_review", "top1_theo_lop", "n_shapes_cvat", "shape_types")},
                     ensure_ascii=False))
    print("->", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
