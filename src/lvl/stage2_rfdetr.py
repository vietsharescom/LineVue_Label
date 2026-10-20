"""Adapter train THAT cho `pipeline.train` / `stage2.train` (o 12): RF-DETR box nhieu lop, cung cach train EXP-010
(`rfdetr.<cls>(pretrain_weights).train(dataset_dir, ...)`, COCO kieu Roboflow train / valid). LVL-FID-007 adapter contract:
  adapter.train(manifest, init=, seed=, config=) -> {weights_relpath (trong models/), conf_threshold, mask_match_iou,
                                                     packages, vram_peak_mb, seconds}
Chi nhanh BOX (mask_match_iou = None-> ghi 0,5 quy uoc; khong train mask). Them cho LVL-EXP-040 (QD 77).
@req SRS-ST2-001 SRS-P1-006"""
import json
import os
import random
import shutil
import time
from pathlib import Path

from .store import ProjectStore


def coco_dataset(out_dir: Path, image_ids, labels_by_img: dict, image_paths: dict, sizes: dict, classes: list) -> dict:
    """Ghi 1 split COCO kieu Roboflow (`_annotations.coco.json` + anh hardlink / copy). Tra so anh / so box."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cid = {c: k + 1 for k, c in enumerate(classes)}
    imgs, anns = [], []
    for k, i in enumerate(sorted(image_ids), 1):
        p = Path(image_paths[i])
        name = i + p.suffix
        if not (out_dir / name).exists():
            try:
                os.link(p, out_dir / name)
            except OSError:
                shutil.copyfile(p, out_dir / name)
        w, h = sizes[i]
        imgs.append({"id": k, "file_name": name, "width": w, "height": h})
        for l in labels_by_img.get(i, []):
            if l["class_id"] not in cid:
                continue
            x, y, bw, bh = l["bbox"]
            anns.append({"id": len(anns) + 1, "image_id": k, "category_id": cid[l["class_id"]], "bbox": [x, y, bw, bh],
                         "area": bw * bh, "iscrowd": 0})
    (out_dir / "_annotations.coco.json").write_text(json.dumps({
        "images": imgs, "annotations": anns,
        "categories": [{"id": v, "name": c, "supercategory": "defect"} for c, v in cid.items()]}), encoding="utf-8")
    return {"images": len(imgs), "boxes": len(anns)}


class RFDetrBoxAdapter:
    """labels: nhan da duyet (pipeline.labels()), image_paths / sizes: {image_id: duong dan anh / (W, H)}.
    config: {cls: RFDETRSmall, epochs, batch_size, grad_accum_steps, lr, conf_threshold, valid_frac, pretrain_weights}."""

    def __init__(self, store: ProjectStore, labels, image_paths: dict, sizes: dict):
        self.store, self.paths, self.sizes = store, image_paths, sizes
        self.by_id = {l["annotation_id"]: l for l in labels}

    def train(self, man, init, seed, config):
        import rfdetr
        import torch
        if init != "from_public_pretrain":
            raise ValueError("adapter nay chi train tu trong so cong khai (init from_public_pretrain)")
        classes = [c["class_id"] for c in man["classes"]]
        use = [self.by_id[a] for a in man["box_branch"]["annotations"] if a in self.by_id]
        by_img = {}
        for l in use:
            by_img.setdefault(l["image_id"], []).append(l)
        imgs = list(man["box_branch"]["images"])
        rng = random.Random(seed)
        rng.shuffle(imgs)
        nv = max(1, int(round(config.get("valid_frac", 0.2) * len(imgs)))) if len(imgs) > 1 else 0
        valid, train = sorted(imgs[:nv]), sorted(imgs[nv:])
        if not valid:                                              # 1 anh: valid = train (chi kiem thong suot)
            valid = train
        tag = f"rfdetr_{man.get('created_at', '')[:19].replace(':', '')}_s{seed}"
        ds = self.store.path("cache", f"stage2/{tag}/dataset")
        counts = {"train": coco_dataset(ds / "train", train, by_img, self.paths, self.sizes, classes),
                  "valid": coco_dataset(ds / "valid", valid, by_img, self.paths, self.sizes, classes)}
        rel = f"stage2/runs/{tag}"
        out = self.store.path("models", rel)
        out.mkdir(parents=True, exist_ok=True)
        torch.cuda.reset_peak_memory_stats()
        t0 = time.time()
        m = getattr(rfdetr, config.get("cls", "RFDETRSmall"))(pretrain_weights=str(config["pretrain_weights"]))
        m.train(dataset_dir=str(ds), output_dir=str(out), epochs=config["epochs"], batch_size=config.get("batch_size", 2),
                grad_accum_steps=config.get("grad_accum_steps", 8), lr=config.get("lr", 1e-4), num_workers=0, tensorboard=False,
                seed=seed)
        best = out / "checkpoint_best_total.pth"
        if not best.exists():
            cands = sorted(out.glob("checkpoint*.pth"))
            if not cands:
                raise RuntimeError(f"RF-DETR khong sinh checkpoint trong {out}")
            best = cands[-1]
        (out / "data_counts.json").write_text(json.dumps({"counts": counts, "classes": classes, "valid": valid}, indent=1),
                                              encoding="utf-8")
        return {"weights_relpath": f"{rel}/{best.name}", "conf_threshold": config.get("conf_threshold", 0.35),
                "mask_match_iou": 0.5, "packages": {"rfdetr": getattr(rfdetr, "__version__", "?"), "torch": torch.__version__},
                "vram_peak_mb": round(torch.cuda.max_memory_reserved() / 2**20), "seconds": round(time.time() - t0, 1)}


__all__ = ["RFDetrBoxAdapter", "coco_dataset"]
