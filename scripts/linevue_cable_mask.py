"""Bo LineVue CHI DAY CAP (LVL-RPT-014 / RPT-015 §7.2, LVL-EXP-022; Andy tin #658 / #662 / #663) — data goc GIU NGUYEN, tao bo moi:
  data/clean/LineVue_v1_cable/{crop, bgfill, mask}/<duong dan goc>.png + cable_map.csv + boxes_qwen.json (ngoai git).
Buoc: C0 nguon chat luong cao nhat (JPEG goc khach; old_defect_folder = PNG goc trong data/raw) · C1 Qwen 2B box "the cable"
· C2 SAM 3 box -> mask, noi 12 px · C3a crop + xoay dung 90 do (khong noi suy, giu do phan giai goc) · C3b thay nen xam 128
· C4 luu PNG khong nen mat · C5 so anh xa sha256 + co · C6 anh ghep kiem.
  python scripts/run_exp.py LVL-EXP-022 -- python scripts/linevue_cable_mask.py --qa20     (20 anh kiem)
  python scripts/run_exp.py LVL-EXP-022 -- python scripts/linevue_cable_mask.py             (train_fit good + train_dev)
--scope missing (LVL-EXP-033 §2.5 buoc 3a, FID-014 §2.6): anh se cham o EXP-033 (nhom audit-train / dev-select trong --roles
group_role.csv) chua co mask duoi OUT/mask; RoleGuard op "score" tung anh truoc khi doc; split khac 'train' -> dung.
KHONG cham artefact EXP-022: khong ghi de mask / crop / bgfill, khong ghi cable_map_full.csv / boxes_qwen.json (chi doc lam cache)
/ figs EXP-022; so anh xa ghi them vao cable_map_missing.csv, box vao boxes_qwen_missing.json, anh ghep + qa20_missing_ids.txt
(anh da lo) vao runs/LVL-EXP-033/.
  python scripts/run_exp.py LVL-EXP-033 -- python scripts/linevue_cable_mask.py --scope missing --roles <group_role.csv> --limit 3
KHONG sua data/raw, data/clean/LineVue_v1. @req SRS-CS-007 D-09 SRS-CS-004"""
import argparse
import csv
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import label_audit as la, sam3_run, vlm_run  # noqa: E402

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
SCORE_ROLES = ("audit-train", "dev-select")                   # LVL-EXP-033 §2.6: chi nhom duoc cham moi tao mask (ALLOWED["score"])
SEED = 20261018
RUNS_033 = ROOT / "runs/LVL-EXP-033"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_roles(path):
    """group_role.csv (lvl.label_audit.roles_csv) -> {group_id: {role, ...}}."""
    with Path(path).open(encoding="utf-8") as f:
        return {r["group_id"]: r for r in csv.DictReader(f)}


def select_missing(manifest, roles, mask_dir, done=()):
    """Anh nhom audit-train / dev-select chua co mask (mask_dir/<path>.png) va chua co trong `done` (da ghi so anh xa).
    Nhom khong co vai tro / vai tro la -> dung; anh nhom duoc cham ma split != 'train' -> dung. Khong in id nhom (co the la hold / test)."""
    mask_dir, done = Path(mask_dir), set(done)
    unknown = {r["physical_unit_id"] for r in manifest if r["physical_unit_id"] not in roles}
    bad_role = {g for g, v in roles.items() if v["role"] not in la.ROLES}
    if unknown or bad_role:
        raise la.AuditError(f"group_role.csv khong khop manifest: {len(unknown)} nhom thieu vai tro, {len(bad_role)} vai tro la — dung")
    scored = [r for r in manifest if roles[r["physical_unit_id"]]["role"] in SCORE_ROLES]
    n_bad = sum(1 for r in scored if r["split"] != "train")
    if n_bad:
        raise la.AuditError(f"{n_bad} anh nhom duoc cham co split khac 'train' — vai tro hong, dung")
    sel = [r for r in scored if r["image_id"] not in done and not (mask_dir / Path(r["path"]).with_suffix(".png")).exists()]
    return sorted(sel, key=lambda r: r["image_id"])


def rows_missing(rows, roles, args, done=()):
    """--scope missing: chon + RoleGuard op "score" tung anh truoc khi doc; --qa20 = 20 anh ngau nhien (SEED) cua tap thieu."""
    sel = select_missing(rows, roles, OUT / "mask", done)
    if args.qa20:
        sel = sorted(random.Random(SEED).sample(sel, min(20, len(sel))), key=lambda r: r["image_id"])
    sel = sel[: args.limit or None]
    assert all(r["split"] == "train" for r in sel), "missing: anh ngoai split train"
    guard = la.RoleGuard(roles, rows, args.audit_log, by="scripts/linevue_cable_mask.py")
    guard.filter([r["image_id"] for r in sel], "score", "S0 mask cap (EXP-033 §2.5)")
    return sel


def save_new(p, data, mode):
    """--scope missing: khong bao gio ghi de artefact cu."""
    from PIL import Image
    if p.exists():
        raise SystemExit(f"DUNG: {p} da co — khong ghi de (kiem tay anh do dang)")
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.ascontiguousarray(data), mode).save(p, "PNG", compress_level=6)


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
    ap.add_argument("--scope", choices=["default", "missing"], default="default")
    ap.add_argument("--roles", type=Path, help="group_role.csv (bat buoc voi --scope missing)")
    ap.add_argument("--audit-log", type=Path, default=None, help="mac dinh runs/LVL-EXP-033/audit_log.jsonl")
    a = ap.parse_args(argv)
    miss = a.scope == "missing"
    cmap = {row["clean_path"]: row for row in csv.DictReader((CLEAN / "clean_map.csv").open(encoding="utf-8-sig"))}   # tep co BOM
    fields = ["image_id", "label", "role", "run", "source_kind", "source_path", "source_sha256", "qwen_box_xywh", "sam3_iou",
              "mask_area_frac", "crop_xyxy", "rot90", "crop_sha256", "bgfill_sha256", "mask_sha256", "flags"]
    cache = {}
    if miss:
        if not a.roles:
            raise SystemExit("--scope missing can --roles <group_role.csv>")
        a.audit_log = a.audit_log or RUNS_033 / "audit_log.jsonl"
        mp = OUT / "cable_map_missing.csv"
        done = [r_["image_id"] for r_ in csv.DictReader(mp.open(encoding="utf-8"))] if mp.exists() else []
        rows = rows_missing(json.loads(MANIFEST.read_text(encoding="utf-8")), load_roles(a.roles), a, done)
        tag = "missing_qa20" if a.qa20 else "missing"
        old = OUT / "boxes_qwen.json"                         # EXP-022: chi doc lam cache, khong ghi
        cache = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
        if a.qa20 and rows:                                   # nguoi xem anh ghep -> anh da lo (FID-014 §2.2)
            RUNS_033.mkdir(parents=True, exist_ok=True)
            with (RUNS_033 / "qa20_missing_ids.txt").open("a", encoding="utf-8") as fh:
                fh.write("".join(r["image_id"] + "\n" for r in rows))
    else:
        rows = rows_for(a)
        tag = "qa20" if a.qa20 else "full"
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"[{tag}] {len(rows)} anh", flush=True)
    if not rows:
        return
    # C1 Qwen box (luu ket qua de chay lai khong goi lai Qwen)
    bfile = OUT / ("boxes_qwen_missing.json" if miss else "boxes_qwen.json")
    boxes = json.loads(bfile.read_text(encoding="utf-8")) if bfile.exists() else {}
    boxes.update({r["image_id"]: cache[r["image_id"]] for r in rows if r["image_id"] in cache and r["image_id"] not in boxes})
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
    if not miss:
        mp = OUT / f"cable_map_{tag}.csv"
    out_rows = []

    def emit(row):                                            # missing: ghi them tung dong ngay (chay tiep khi ngat), khong ghi de
        out_rows.append(row)
        if miss:
            new = not mp.exists()
            with mp.open("a", newline="", encoding="utf-8") as fh:
                wr = csv.DictWriter(fh, fieldnames=fields)
                if new:
                    wr.writeheader()
                wr.writerow({k_: (json.dumps(v) if isinstance(v, list) else v) for k_, v in row.items()})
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
            emit(row)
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
            emit(row)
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
            if miss:
                save_new(p, data, mode)                       # mask ghi cuoi: co mask = anh xong
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(np.ascontiguousarray(data), mode).save(p, "PNG", compress_level=6)   # PNG khong nen mat
            paths[sub] = p
        row.update({"sam3_iou": round(o["scores"][o["chosen_index"]], 4), "mask_area_frac": round(frac, 5),
                    "crop_xyxy": [int(x1), int(y1), int(x2), int(y2)], "rot90": bool(rot),
                    "crop_sha256": sha(paths["crop"]), "bgfill_sha256": sha(paths["bgfill"]), "mask_sha256": sha(paths["mask"]),
                    "flags": ";".join(flags)})
        emit(row)
        if i % 50 == 0 or i == len(rows) - 1:
            print(f"  SAM 3 ({i + 1}/{len(rows)}) {time.time() - t:.0f}s mask {frac:.3f} iou {row['sam3_iou']} VRAM {seg.vram_mb()}MB", flush=True)
    seg.unload()
    if not miss:
        with mp.open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=fields)
            wr.writeheader()
            for row in out_rows:
                wr.writerow({k_: (json.dumps(v) if isinstance(v, list) else v) for k_, v in row.items()})
    fl = [r_["flags"] for r_ in out_rows if r_["flags"]]
    print(f"xong {len(out_rows)} anh -> {mp.relative_to(ROOT)} · co: {len(fl)} {sorted(set(fl))[:8]}", flush=True)
    if a.qa20:
        if miss:
            qa_grid(out_rows, rows, cmap, RUNS_033, f"qa20_cable_mask_missing_{time.strftime('%Y%m%dT%H%M%S')}.png")
        else:
            qa_grid(out_rows, rows, cmap)


def qa_grid(out_rows, rows, cmap, figs=None, name="qa20_cable_mask.png"):
    """C6: moi anh 3 o — goc + box Qwen (do) + vien mask (xanh) | crop | thay nen; ghi ten tep goc + co."""
    import cv2
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw
    figs = figs or FIGS
    figs.mkdir(parents=True, exist_ok=True)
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
    if figs != FIGS and (figs / name).exists():
        raise SystemExit(f"DUNG: {figs / name} da co — khong ghi de")
    fig.tight_layout(rect=(0, 0, 1, 0.99)); fig.savefig(figs / name); plt.close(fig)
    print("anh ghep:", (figs / name).relative_to(ROOT) if (figs / name).is_relative_to(ROOT) else figs / name, flush=True)


if __name__ == "__main__":
    main()
