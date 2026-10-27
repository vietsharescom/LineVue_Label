"""LVL-FID-019 v1.1 §2 (3) / §3.4 `train` — adapter train RF-DETR O DAI CAP cho `pipeline.train` / `stage2.train` (o 12):
  - du lieu theo dung cach EXP-056 `data` (tile): moi anh -> o vuong 512 px do phan giai goc doc khung cap (rfdetr_tiles), box giu
    khi >= min_box_frac dien tich trong o; o khong box van vao train (nen); anh MAU AM (0 vet, da kiem toan anh — FID-019 Q11)
    vao nhu anh khong box
  - R0 (1 lop `defect`) hoac R1 (nhieu lop) theo config `single_class`
  - CHECKPOINT CUOI (khong bao gio `best` chon tren VALID — CT-080 / FID-019 H3): `last.ckpt` > `checkpoint_<n>` lon nhat >
    `checkpoint.pth`; ghi lich su chon checkpoint (provenance)
Adapter contract (FID-007): train(manifest, init=, seed=, config=) -> {weights_relpath, conf_threshold, mask_match_iou, ...}."""
import json
import random
import re
import time
from pathlib import Path

from .rfdetr_tiles import boxes_in_tile, square_tiles
from .stage2_rfdetr import RFDetrBoxAdapter, coco_dataset

BEST_RE = re.compile(r"best", re.I)
EPOCH_RE = re.compile(r"checkpoint_?(\d+)\.(ckpt|pth)$")


def choose_final_checkpoint(out_dir: Path):
    """Tra (path, history). history = moi tep checkpoint thay + ly do chon. Khong co checkpoint cuoi -> loi (khong lui ve best)."""
    out_dir = Path(out_dir)
    files = sorted(p.name for p in out_dir.glob("*") if p.suffix in (".ckpt", ".pth"))
    hist = {"found": files, "rule": "last.ckpt > checkpoint_<n> lon nhat > checkpoint.pth; khong dung *best*"}
    if "last.ckpt" in files:
        pick = "last.ckpt"
    else:
        ep = sorted(((int(m.group(1)), f) for f in files if (m := EPOCH_RE.search(f))), reverse=True)
        pick = ep[0][1] if ep else ("checkpoint.pth" if "checkpoint.pth" in files else None)
    if pick is None:
        raise RuntimeError(f"khong co checkpoint cuoi trong {out_dir} (co: {files}) — khong lui ve *best* (CT-080)")
    hist["chosen"] = pick
    hist["skipped_best"] = [f for f in files if BEST_RE.search(f)]
    return out_dir / pick, hist


def build_tile_dataset(out_dir: Path, image_ids, labels_by_img: dict, image_paths: dict, crops: dict, classes: list, *,
                       size=512, overlap=0.10, min_box_frac=0.5, single_class=False, open_image=None):
    """Cat o + ghi COCO (train hoac valid) vao out_dir. labels_by_img {image_id: [{bbox, class_id}]}; anh khong co nhan
    (mau am) -> moi o khong box. Tra {images (o), boxes, src_images}."""
    if open_image is None:
        from PIL import Image

        def open_image(p):
            return Image.open(p).convert("RGB")
    out_dir = Path(out_dir)
    tiles_dir = out_dir.parent / "_tiles"
    tiles_dir.mkdir(parents=True, exist_ok=True)
    paths, sizes, L = {}, {}, {}
    cls = ["defect"] if single_class else list(classes)
    for i in sorted(image_ids):
        if i not in crops:
            raise ValueError(f"{i}: thieu khung cap (crop) — chay tach dai cap truoc")
        im = open_image(image_paths[i])
        W, H = im.size
        lab = [{"bbox": b["bbox"], "class_id": "defect" if single_class else b["class_id"]} for b in labels_by_img.get(i, [])]
        for k, t in enumerate(square_tiles(crops[i], W, H, size, overlap)):
            tid = f"{i}__t{k}"
            p = tiles_dir / f"{tid}.jpg"
            if not p.exists():
                im.crop(tuple(int(round(x)) for x in t)).save(p, "JPEG", quality=95)
            paths[tid], sizes[tid] = str(p), (size, size)
            L[tid] = boxes_in_tile(lab, t, min_box_frac)
    c = coco_dataset(out_dir, sorted(paths), L, paths, sizes, cls)
    return {**c, "src_images": len(set(image_ids)), "classes": cls}


class RFDetrTileAdapter(RFDetrBoxAdapter):
    """labels / image_paths nhu RFDetrBoxAdapter + crops {image_id: [x0, y0, x1, y1]} + negatives (anh mau am, 0 vet).
    config them: single_class (R0), tile {size, overlap, min_box_frac}, valid_frac, epochs, batch_size, grad_accum_steps, lr."""

    def __init__(self, store, labels, image_paths: dict, sizes: dict, crops: dict, negatives=()):
        super().__init__(store, labels, image_paths, sizes)
        self.crops, self.negatives = crops, set(negatives)

    def train(self, man, init, seed, config):
        import rfdetr
        if init != "from_public_pretrain":
            raise ValueError("adapter nay chi train tu trong so cong khai (init from_public_pretrain)")
        classes = [c["class_id"] for c in man["classes"]]
        use = [self.by_id[a] for a in man["box_branch"]["annotations"] if a in self.by_id]
        by_img = {}
        for l in use:
            by_img.setdefault(l["image_id"], []).append(l)
        imgs = sorted(set(man["box_branch"]["images"]) | self.negatives)
        rng = random.Random(seed)
        rng.shuffle(imgs)
        nv = max(1, int(round(config.get("valid_frac", 0.2) * len(imgs)))) if len(imgs) > 1 else 0
        valid, train = sorted(imgs[:nv]), sorted(imgs[nv:])
        if not valid:
            valid = train
        T = config.get("tile", {})
        kw = dict(size=T.get("size", 512), overlap=T.get("overlap", 0.10), min_box_frac=T.get("min_box_frac", 0.5),
                  single_class=bool(config.get("single_class")))
        tag = f"rfdetr_tile_{man.get('created_at', '')[:19].replace(':', '')}_s{seed}"
        ds = self.store.path("cache", f"stage2/{tag}/dataset")
        counts = {"train": build_tile_dataset(ds / "train", train, by_img, self.paths, self.crops, classes, **kw),
                  "valid": build_tile_dataset(ds / "valid", valid, by_img, self.paths, self.crops, classes, **kw)}
        rel = f"stage2/runs/{tag}"
        out = self.store.path("models", rel)
        out.mkdir(parents=True, exist_ok=True)
        try:
            import torch
            cuda = torch.cuda.is_available()
            if cuda:
                torch.cuda.reset_peak_memory_stats()
        except ImportError:                                     # test khong GPU
            torch, cuda = None, False
        t0 = time.time()
        m = getattr(rfdetr, config.get("cls", "RFDETRSmall"))(pretrain_weights=str(config["pretrain_weights"]))
        m.train(dataset_dir=str(ds), output_dir=str(out), epochs=config["epochs"], batch_size=config.get("batch_size", 2),
                grad_accum_steps=config.get("grad_accum_steps", 8), lr=config.get("lr", 1e-4), num_workers=0, tensorboard=False,
                seed=seed)
        final, hist = choose_final_checkpoint(out)
        (out / "data_counts.json").write_text(json.dumps({"counts": counts, "classes": counts["train"]["classes"],
                                                          "valid": valid, "negatives": sorted(self.negatives & set(imgs)),
                                                          "checkpoint_history": hist}, indent=1), encoding="utf-8")
        return {"weights_relpath": f"{rel}/{final.name}", "conf_threshold": config.get("conf_threshold", 0.35),
                "mask_match_iou": 0.5, "checkpoint_history": hist, "n_negative": len(self.negatives & set(imgs)),
                "packages": {"rfdetr": getattr(rfdetr, "__version__", "?"), "torch": getattr(torch, "__version__", None)},
                "vram_peak_mb": round(torch.cuda.max_memory_reserved() / 2**20) if cuda else None,
                "seconds": round(time.time() - t0, 1)}


__all__ = ["RFDetrTileAdapter", "build_tile_dataset", "choose_final_checkpoint"]
