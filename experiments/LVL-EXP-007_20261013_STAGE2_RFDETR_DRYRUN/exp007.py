"""LVL-EXP-007 — FID-007 §3.7 buoc 1: THU KHO train RF-DETR NANO (nhanh box) + RF-DETR-Seg NANO (nhanh mask) tren ~48 khung
TRAIN v3 hydro_sim. Kiem KY THUAT (C0–C3), khong do chat luong. Khong gold, khong TEST.
Chay tu goc repo:
  python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/exp007.py --fake    # CPU: chon khung + COCO + C0 / C2, khong train
  python scripts/run_exp.py LVL-EXP-007 -- python experiments/LVL-EXP-007_20261013_STAGE2_RFDETR_DRYRUN/exp007.py
@req SRS-ST2-001 SRS-ST2-002"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import hydro_gold, masks, stage2  # noqa: E402

RES = HERE / "results"
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


# ----------------------------------------------------------------------------- du lieu
def load():
    raw, pc, scfg, store, sp = hydro_gold._load(ROOT / C["project"]["config"], ROOT / C["project"]["root"])
    class_ids = sorted(x["class_id"] for x in pc["classes"])
    class_map = {x["name"]: x["class_id"] for x in pc["classes"]}
    ann, meta = hydro_gold._labels(ROOT / C["data"]["root"], class_map)
    s = sp.s
    train = {i for i, spl in s.image_split.items() if spl == "train" and i not in s.excluded}
    other = {i for i, spl in s.image_split.items() if spl != "train"}           # val / test (gold nam o day)
    return store, class_ids, ann, meta, train, other


def _units(anns):
    return frozenset(a["unit"] for a in anns)


def select(ann, train, other):
    """1 khung / don vi, rut theo don vi (seed). valid: don vi KHONG giao don vi train da chon (va khong giao val / test)."""
    rng = random.Random(C["seed"])
    n = C["select"]
    full = sorted(f for f in train if ann.get(f) and all(a["mask"] is not None for a in ann[f]))
    boxo = sorted(f for f in train if ann.get(f) and any(a["mask"] is None for a in ann[f]))
    clean = sorted(f for f in train if not ann.get(f))
    other_units = set().union(*(_units(ann.get(f, [])) for f in other))

    def pick(pool, k, used):
        by_unit = defaultdict(list)
        for f in pool:
            by_unit[_units(ann[f])].append(f)
        keys = sorted(by_unit, key=lambda u: sorted(u))
        rng.shuffle(keys)
        out = []
        for u in keys:
            if len(out) == k:
                break
            if u & used:
                continue
            out.append(rng.choice(sorted(by_unit[u])))
            used |= u
        if len(out) < k:
            raise SystemExit(f"chi chon duoc {len(out)} / {k} khung")
        return out

    used = set()
    t_full = pick(full, n["train_full_mask"], used)
    t_box = pick(boxo, n["train_box_only"], used)
    t_clean = sorted(rng.sample(clean, n["train_clean"]))
    v_full = pick(full, n["valid_full_mask"], used)          # `used` da chua moi don vi train -> tach
    sel = {"train_full_mask": t_full, "train_box_only": t_box, "train_clean": t_clean, "valid_full_mask": v_full}
    # kiem ro (thay build_manifest — chua lop nao ENOUGH_LABELS, FID-007 dung tu choi)
    allf = [f for v in sel.values() for f in v]
    tr_u = set().union(*(_units(ann.get(f, [])) for f in t_full + t_box + t_clean))
    va_u = set().union(*(_units(ann.get(f, [])) for f in v_full))
    leak = {"all_in_train_v3": all(f in train for f in allf), "frames_in_val_test": sorted(set(allf) & other),
            "units_train_x_valid": sorted(tr_u & va_u), "units_x_val_test": sorted((tr_u | va_u) & other_units),
            "duplicate_frames": len(allf) - len(set(allf))}
    ok = leak["all_in_train_v3"] and not (leak["frames_in_val_test"] or leak["units_train_x_valid"] or leak["units_x_val_test"]
                                          or leak["duplicate_frames"])
    if not ok:
        raise SystemExit(f"KIEM RO HONG: {leak}")
    return sel, leak


def _link(src, dst):
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def write_coco(store, branch, frames, ann, meta, class_ids):
    """Thu muc kieu Roboflow rfdetr 1.8.3 (coco.py build_roboflow_from_coco): <goc>/train|valid/_annotations.coco.json + anh."""
    base = store.root / "cache" / C["exp"] / branch
    cats = [{"id": i + 1, "name": c, "supercategory": "defect"} for i, c in enumerate(class_ids)]
    cid = {c: i + 1 for i, c in enumerate(class_ids)}
    counts = {}
    for split, fs in frames.items():
        d = base / split
        d.mkdir(parents=True, exist_ok=True)
        imgs, anns = [], []
        for k, f in enumerate(sorted(fs), 1):
            w, h, p = meta[f]
            name = f + Path(p).suffix
            _link(Path(p), d / name)
            imgs.append({"id": k, "file_name": name, "width": w, "height": h})
            for a in ann.get(f, []):
                x, y, bw, bh = a["bbox"]
                e = {"id": len(anns) + 1, "image_id": k, "category_id": cid[a["class_id"]], "bbox": [x, y, bw, bh],
                     "area": bw * bh, "iscrowd": 0}
                if branch == "mask":
                    if a["mask"] is None:
                        raise SystemExit(f"nhanh mask nhan vat thieu mask: {f}")
                    e["segmentation"] = a["mask"]
                    e["area"] = float(masks.area(masks.decode(a["mask"], h, w)))
                anns.append(e)
        (d / "_annotations.coco.json").write_text(json.dumps({"images": imgs, "annotations": anns, "categories": cats}),
                                                  encoding="utf-8")
        counts[split] = {"images": len(imgs), "annotations": len(anns)}
    return base, counts


def check_coco(base, branch, frames, ann, box_only):
    """C2: doc lai tep COCO da xuat (khong qua code cua minh): dem khop, khung chi-box KHONG co trong nhanh mask, mask khong rong."""
    from pycocotools import mask as mu
    out = {}
    for split, fs in frames.items():
        d = json.loads((base / split / "_annotations.coco.json").read_text(encoding="utf-8"))
        names = {Path(i["file_name"]).stem for i in d["images"]}
        exp_ann = sum(len(ann.get(f, [])) for f in fs)
        r = {"images_match": names == set(fs), "annotations": len(d["annotations"]), "annotations_expected": exp_ann,
             "files_exist": all((base / split / i["file_name"]).exists() for i in d["images"])}
        if branch == "mask":
            r["box_only_frames_present"] = sorted(names & set(box_only))
            r["empty_masks"] = sum(int(mu.area(a["segmentation"])) == 0 for a in d["annotations"])
            r["missing_segmentation"] = sum("segmentation" not in a for a in d["annotations"])
        r["ok"] = (r["images_match"] and r["files_exist"] and r["annotations"] == exp_ann
                   and not r.get("box_only_frames_present") and not r.get("empty_masks") and not r.get("missing_segmentation"))
        out[split] = r
    return out


def pretrain_block(key):
    rec = json.loads((ROOT / C["pretrain"]["dir"] / C["pretrain"]["record"]).read_text(encoding="utf-8"))
    f = rec["files"][key]
    p = C["pretrain"]
    return {"weights": f"{p['dir']}/{f['filename']}", "source_url": f["url"], "version": f"rfdetr {rec['rfdetr_version']}",
            "sha256": f["sha256"], "license_file": rec["license_file"], "license_file_sha256": rec["license_file_sha256"],
            "license_code": p["license_code"], "license_weights": p["license_weights"],
            "allowed_for_client": p["allowed_for_client"], "accepted_by": p["accepted_by"], "date": str(p["date"])}


# ----------------------------------------------------------------------------- GPU
class NvSmiPeak:
    """Lay mau nvidia-smi moi 0,5 s (VRAM toan GPU, gom ca tien trinh khac)."""

    def __init__(self):
        self.peak, self._stop = None, threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        while not self._stop.is_set():
            try:
                v = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                       capture_output=True, text=True).stdout.strip().splitlines()[0])
                self.peak = v if self.peak is None else max(self.peak, v)
            except Exception:
                pass
            self._stop.wait(0.5)

    def __enter__(self):
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join()


def _dets(d, k):
    import numpy as np
    order = np.argsort(-d.confidence)[:k]
    return {"xyxy": d.xyxy[order].round(2).tolist(), "conf": d.confidence[order].round(4).tolist(),
            "cls": d.class_id[order].tolist(), "n_masks": None if d.mask is None else int(len(d.mask[order]))}


def _max_diff(a, b):
    import numpy as np
    if len(a["xyxy"]) != len(b["xyxy"]) or a["cls"] != b["cls"]:
        return None
    if not a["xyxy"]:
        return 0.0
    return float(max(np.abs(np.array(a["xyxy"]) - np.array(b["xyxy"])).max(), np.abs(np.array(a["conf"]) - np.array(b["conf"])).max()))


def train_branch(branch, base, valid_frames, meta):
    import torch
    import rfdetr
    b = C["branches"][branch]
    cls = getattr(rfdetr, b["cls"])
    rec = json.loads((ROOT / C["pretrain"]["dir"] / C["pretrain"]["record"]).read_text(encoding="utf-8"))
    weights = str(ROOT / C["pretrain"]["dir"] / rec["files"][b["weights_key"]]["filename"])
    out_dir = ROOT / "runs" / C["exp"] / branch
    out_dir.mkdir(parents=True, exist_ok=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    with NvSmiPeak() as nv:
        model = cls(pretrain_weights=weights)
        model.train(dataset_dir=str(base), output_dir=str(out_dir), **C["train"])
    sec = time.time() - t0
    r = {"class": b["cls"], "pretrain_weights": weights, "output_dir": str(out_dir.relative_to(ROOT)).replace("\\", "/"),
         "train_seconds": round(sec, 1), "seconds_per_epoch": round(sec / C["train"]["epochs"], 1),
         "vram_peak_mb": {"torch_allocated": round(torch.cuda.max_memory_allocated() / 2**20),
                          "torch_reserved": round(torch.cuda.max_memory_reserved() / 2**20), "nvidia_smi_gpu": nv.peak},
         "checkpoints": sorted(p.name for p in out_dir.glob("*.pth"))}
    r["c1_vram_ok"] = r["vram_peak_mb"]["torch_reserved"] <= C["vram_peak_gb_max"] * 1024
    # C3: du doan bang model trong bo nho -> nap lai checkpoint_best_total 2 lan doc lap -> so
    from PIL import Image
    k, thr = C["c3"]["top_k"], C["c3"]["threshold"]
    fs = sorted(valid_frames)[:C["c3"]["n_frames"]]
    imgs = [Image.open(meta[f][2]).convert("RGB") for f in fs]
    mem = [_dets(model.predict(im, threshold=thr), k) for im in imgs]
    ck = out_dir / "checkpoint_best_total.pth"
    c3 = {"frames": fs, "checkpoint": ck.name, "checkpoint_exists": ck.exists()}
    if ck.exists():
        del model
        torch.cuda.empty_cache()
        loads = []
        for _ in range(2):
            m = rfdetr.RFDETR.from_checkpoint(str(ck))
            loads.append([_dets(m.predict(im, threshold=thr), k) for im in imgs])
            c3["reloaded_class"] = type(m).__name__
            del m
            torch.cuda.empty_cache()
        c3["reload1_vs_reload2_maxdiff"] = [_max_diff(a, b) for a, b in zip(*loads)]
        c3["memory_vs_reload_maxdiff"] = [_max_diff(a, b) for a, b in zip(mem, loads[0])]
        c3["n_dets_memory"] = [len(x["xyxy"]) for x in mem]
        c3["n_dets_reload"] = [len(x["xyxy"]) for x in loads[0]]
        c3["masks_reload"] = [x["n_masks"] for x in loads[0]]
        c3["ok"] = all(v is not None and v < 1e-3 for v in c3["reload1_vs_reload2_maxdiff"])
    else:
        c3["ok"] = False
    r["c3"] = c3
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true", help="khong train: chon khung + COCO + C0 / C2")
    a = ap.parse_args()
    store, class_ids, ann, meta, train, other = load()
    sel, leak = select(ann, train, other)
    # C0: cong pretrain cho ca hai checkpoint (sha trong so + licence)
    c0 = {k: stage2.check_pretrain(store, pretrain_block(b["weights_key"]), client_project=False)
          for k, b in C["branches"].items()}
    frames = {"box": {"train": sel["train_full_mask"] + sel["train_box_only"] + sel["train_clean"], "valid": sel["valid_full_mask"]},
              "mask": {"train": sel["train_full_mask"] + sel["train_clean"], "valid": sel["valid_full_mask"]}}
    data, c2 = {}, {}
    for br, fr in frames.items():
        base, counts = write_coco(store, br, fr, ann, meta, class_ids)
        data[br] = {"dir": str(base.relative_to(ROOT)).replace("\\", "/"), "counts": counts}
        c2[br] = check_coco(base, br, fr, ann, sel["train_box_only"])
    cls_count = {br: dict(Counter(a["class_id"] for f in fr["train"] for a in ann.get(f, []))) for br, fr in frames.items()}
    out = {"exp": C["exp"], "fake": a.fake, "selection": sel, "leak_check": leak, "c0_pretrain": c0, "datasets": data,
           "train_class_counts": cls_count, "c2_format": c2,
           "c2_ok": all(s["ok"] for br in c2.values() for s in br.values())}
    if not out["c2_ok"]:
        _write("dryrun_fake.json" if a.fake else "dryrun.json", out)
        raise SystemExit("C2 hong — dung truoc khi train")
    if not a.fake:
        import importlib.metadata as md
        import torch
        out["env"] = {"rfdetr": md.version("rfdetr"), "torch": torch.__version__, "gpu": torch.cuda.get_device_name(0)}
        out["branches"] = {}
        for br in ("box", "mask"):
            print(f"== nhanh {br}", flush=True)
            out["branches"][br] = train_branch(br, ROOT / data[br]["dir"], frames[br]["valid"], meta)
            _write("dryrun.json", out)                                   # ghi sau moi nhanh (lo hong nhanh 2 van con nhanh 1)
        out["c1_ok"] = all(b["c1_vram_ok"] for b in out["branches"].values())
        out["c3_ok"] = all(b["c3"]["ok"] for b in out["branches"].values())
    _write("dryrun_fake.json" if a.fake else "dryrun.json", out)


if __name__ == "__main__":
    main()
