"""Bo LineVue CHI DAY CAP (LVL-RPT-014 / RPT-015 §7.2, LVL-EXP-022; Andy tin #658 / #662 / #663) — data goc GIU NGUYEN, tao bo moi:
  data/clean/LineVue_v1_cable/{crop, bgfill, mask}/<duong dan goc>.png + cable_map.csv + boxes_qwen.json (ngoai git).
Buoc: C0 nguon chat luong cao nhat (JPEG goc khach; old_defect_folder = PNG goc trong data/raw) · C1 Qwen 2B box "the cable"
· C2 SAM 3 box -> mask, noi 12 px · C3a crop + xoay dung 90 do (khong noi suy, giu do phan giai goc) · C3b thay nen xam 128
· C4 luu PNG khong nen mat · C5 so anh xa sha256 + co · C6 anh ghep kiem.
  python scripts/run_exp.py LVL-EXP-022 -- python scripts/linevue_cable_mask.py --qa20     (20 anh kiem)
  python scripts/run_exp.py LVL-EXP-022 -- python scripts/linevue_cable_mask.py             (train_fit good + train_dev)
KHONG sua data/raw, data/clean/LineVue_v1. @req SRS-CS-007 D-09"""
import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import sam3_run, vlm_run  # noqa: E402

MANIFEST = ROOT / "projects/linevue/split/v4/manifest.json"
CLEAN = ROOT / "data/clean/LineVue_v1"
RAW = ROOT / "data/raw/LineVue data"
OUT = ROOT / "data/clean/LineVue_v1_cable"
FIGS = ROOT / "experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/figs"
CFG = {"models": [{"key": "qwen3vl_2b", "hf_id": "Qwen/Qwen3-VL-2B-Instruct", "dtype": "fp16", "quant": "none"}],
       "max_pixels": 1016064, "generation": {"do_sample": False, "max_new_tokens": 128}}
PROMPT = ('Locate the power cable (the thick braided metal wire) in this image. '
          'Output a JSON list only: [{"bbox_2d": [x1, y1, x2, y2], "label": "cable"}].')
SEG = {"name": "sam3_tracker", "model_id": "facebook/sam3", "model_dir": "D:/Auto_Label/models/sam3", "precision": "fp16"}
DILATE_PX, PAD_PX, BG = 12, 16, (128, 128, 128)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rows_for(args):
    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    sel = [r for r in rows if (r["role"] == "train_fit" and r["label"] == "good") or r["role"] == "train_dev"]
    if args.qa20:                                            # 20 anh da dang: rai deu theo luot / nhan, co old_defect_folder + insp_14 f81744 (ong thep, ngoai bo nay -> them)
        by = {}
        for r in sorted(sel, key=lambda r: r["image_id"]):
            by.setdefault((r["run"], r["label"]), []).append(r)
        keys = sorted(by)
        pick, i = [], 0
        while len(pick) < 19 and any(by.values()):
            q = by[keys[i % len(keys)]]
            if q:
                pick.append(q.pop(len(q) // 2))
            i += 1
        steel = [r for r in rows if r["image_id"].endswith("f00081744_000404") or "f00081744" in r["image_id"]]
        sel = pick + steel[:1]
    return sel[: args.limit or None]


def source_of(r, cmap):
    """C0: anh chat luong cao nhat co: neu bo sach da doi PNG -> JPEG thi doc PNG goc trong data/raw."""
    m = cmap.get(r["path"])
    if m and m["action"].startswith("convert"):
        return RAW / m["raw_path"], m["raw_sha256"], "raw_png"
    return CLEAN / r["path"], (m or {}).get("clean_sha256") or sha(CLEAN / r["path"]), "clean_jpeg_original"


def main(argv=None):
    import cv2
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa20", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    cmap = {row["clean_path"]: row for row in csv.DictReader((CLEAN / "clean_map.csv").open(encoding="utf-8-sig"))}   # tep co BOM
    rows = rows_for(a)
    tag = "qa20" if a.qa20 else "full"
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"[{tag}] {len(rows)} anh", flush=True)
    # C1 Qwen box (luu ket qua de chay lai khong goi lai Qwen)
    bfile = OUT / "boxes_qwen.json"
    boxes = json.loads(bfile.read_text(encoding="utf-8")) if bfile.exists() else {}
    todo = [r for r in rows if r["image_id"] not in boxes]
    if todo:
        model, proc, _ = vlm_run.load(CFG, "qwen3vl_2b")
        t = time.time()
        try:
            for i, r in enumerate(todo):
                src, _, _ = source_of(r, cmap)
                rec = vlm_run.ask(model, proc, src, PROMPT, CFG["generation"])
                dets = vlm_run.parse(rec, "rel1000") or []
                best = max(dets, key=lambda b: b[3] * (1 + b[2] * 0), default=None)   # hop cao nhat (cap chay doc het anh)
                boxes[r["image_id"]] = {"raw": rec["raw"][:300], "box_xywh": None if best is None else [round(v, 1) for v in best]}
                if i % 50 == 0 or i == len(todo) - 1:
                    print(f"  Qwen box ({i + 1}/{len(todo)}) {time.time() - t:.0f}s :: {boxes[r['image_id']]['box_xywh']}", flush=True)
                    bfile.write_text(json.dumps(boxes, ensure_ascii=False), encoding="utf-8")
        finally:
            del model, proc
            vlm_run.release()
        bfile.write_text(json.dumps(boxes, ensure_ascii=False), encoding="utf-8")
    # C2–C5 SAM 3 -> mask -> crop / thay nen -> PNG + so anh xa
    seg = sam3_run.build(SEG)
    seg.load()
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * DILATE_PX + 1, 2 * DILATE_PX + 1))
    mp = OUT / f"cable_map_{tag}.csv"
    fields = ["image_id", "label", "role", "run", "source_kind", "source_path", "source_sha256", "qwen_box_xywh", "sam3_iou",
              "mask_area_frac", "crop_xyxy", "rot90", "crop_sha256", "bgfill_sha256", "mask_sha256", "flags"]
    out_rows = []
    t = time.time()
    for i, r in enumerate(rows):
        src, src_sha, kind = source_of(r, cmap)
        img = Image.open(src).convert("RGB")
        arr = np.asarray(img)
        H, W = arr.shape[:2]
        b = boxes[r["image_id"]]["box_xywh"]
        row = {"image_id": r["image_id"], "label": r["label"], "role": r["role"], "run": r["run"], "source_kind": kind,
               "source_path": str(src.relative_to(ROOT)), "source_sha256": src_sha, "qwen_box_xywh": b, "flags": []}
        if b is None:
            row["flags"] = "no_box"
            out_rows.append(row)
            continue
        x, y, w, h = b
        o = seg.segment(img, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
        m = cv2.dilate(o["mask"].astype(np.uint8), k) > 0
        frac = float(m.mean())
        flags = (["mask_lt_1pct"] if frac < 0.01 else []) + (["mask_gt_40pct"] if frac > 0.40 else []) \
            + (["sam3_iou_lt_0.9"] if o["scores"][o["chosen_index"]] < 0.9 else [])   # v1.1: kiem 20 anh — ong thep f81744 iou 0,70
        ys, xs = np.nonzero(m)
        if not len(xs):
            row.update({"sam3_iou": round(o["scores"][o["chosen_index"]], 4), "mask_area_frac": 0.0, "flags": "empty_mask"})
            out_rows.append(row)
            continue
        x1, x2 = max(0, xs.min() - PAD_PX), min(W, xs.max() + 1 + PAD_PX)
        y1, y2 = max(0, ys.min() - PAD_PX), min(H, ys.max() + 1 + PAD_PX)
        crop = arr[y1:y2, x1:x2]
        rot = crop.shape[0] > crop.shape[1]
        if rot:
            crop = np.rot90(crop, k=1)                        # xoay dung 90 do: hoan vi mang, khong noi suy
        bg = arr.copy()
        bg[~m] = BG
        rel = Path(r["path"]).with_suffix(".png")
        paths = {}
        for sub, data, mode in (("crop", crop, "RGB"), ("bgfill", bg, "RGB"), ("mask", (m * 255).astype(np.uint8), "L")):
            p = OUT / sub / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.ascontiguousarray(data), mode).save(p, "PNG", compress_level=6)   # PNG khong nen mat
            paths[sub] = p
        row.update({"sam3_iou": round(o["scores"][o["chosen_index"]], 4), "mask_area_frac": round(frac, 5),
                    "crop_xyxy": [int(x1), int(y1), int(x2), int(y2)], "rot90": bool(rot),
                    "crop_sha256": sha(paths["crop"]), "bgfill_sha256": sha(paths["bgfill"]), "mask_sha256": sha(paths["mask"]),
                    "flags": ";".join(flags)})
        out_rows.append(row)
        if i % 50 == 0 or i == len(rows) - 1:
            print(f"  SAM 3 ({i + 1}/{len(rows)}) {time.time() - t:.0f}s mask {frac:.3f} iou {row['sam3_iou']} VRAM {seg.vram_mb()}MB", flush=True)
    seg.unload()
    with mp.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        for row in out_rows:
            wr.writerow({k_: (json.dumps(v) if isinstance(v, list) else v) for k_, v in row.items()})
    fl = [r_["flags"] for r_ in out_rows if r_["flags"]]
    print(f"xong {len(out_rows)} anh -> {mp.relative_to(ROOT)} · co: {len(fl)} {sorted(set(fl))[:8]}", flush=True)
    if a.qa20:
        qa_grid(out_rows, rows, cmap)


def qa_grid(out_rows, rows, cmap):
    """C6: moi anh 3 o — goc + box Qwen (do) + vien mask (xanh) | crop | thay nen; ghi ten tep goc + co."""
    import cv2
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw
    FIGS.mkdir(parents=True, exist_ok=True)
    by = {r["image_id"]: r for r in rows}
    n = len(out_rows)
    fig, axs = plt.subplots(n, 3, figsize=(12, 2.35 * n), dpi=110, gridspec_kw={"width_ratios": [1.8, 1.2, 1.8]})
    for ax3, row in zip(axs, out_rows):
        r = by[row["image_id"]]
        src, _, _ = source_of(r, cmap)
        im = Image.open(src).convert("RGB")
        dr = ImageDraw.Draw(im)
        if row["qwen_box_xywh"]:
            x, y, w, h = row["qwen_box_xywh"]
            dr.rectangle([x, y, x + w, y + h], outline=(255, 40, 40), width=6)
        mpath = OUT / "mask" / Path(r["path"]).with_suffix(".png")
        if mpath.exists():
            m = np.asarray(Image.open(mpath)) > 0
            cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in cs:
                dr.line([tuple(p[0]) for p in c] + [tuple(c[0][0])], fill=(0, 255, 90), width=5)
        ax3[0].imshow(im); ax3[0].axis("off")
        ax3[0].set_title(f"{r['label']} · {r['run']} f{r['frame']} · {row.get('flags') or 'ok'} · mask {row.get('mask_area_frac')}\n{Path(r['path']).name}",
                         fontsize=6, loc="left")
        for ax, sub in ((ax3[1], "crop"), (ax3[2], "bgfill")):
            p = OUT / sub / Path(r["path"]).with_suffix(".png")
            if p.exists():
                ax.imshow(Image.open(p))
            ax.axis("off"); ax.set_title(sub, fontsize=6, loc="left")
    fig.suptitle("Kiểm 20 ảnh — đỏ = box Qwen \"the cable\", xanh = viền mask SAM 3 (nới 12 px) | crop (xoay ngang) | thay nền xám", fontsize=9, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.99)); fig.savefig(FIGS / "qa20_cable_mask.png"); plt.close(fig)
    print("anh ghep:", (FIGS / "qa20_cable_mask.png").relative_to(ROOT), flush=True)


if __name__ == "__main__":
    main()
