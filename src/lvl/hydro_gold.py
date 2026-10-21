"""Gold hydro_sim (FID-003 v2.0 §3.4 nhanh mo phong Hydro) tren VAL cua phep chia v0.3-LVL (FID-009 §3.5) — RPT-005 E2.
Can nhu G-can cua EXP-001 (Andy #61, #186; FID-001 T2): moi lop toi da `cap` khung co lop do, rai deu theo loi vat ly (seed),
+ `clean` khung sach. Nhan = box chuyen gia (box xoay -> khung thang, box_source = converted) + mask chuyen gia neu co
(noi theo anh + anomaly_id + lop, CAL-RPT-022 luat 2). Hai buoc:
  prepare -> ung vien + anh mau cho NGUOI xem (D4) · freeze -> sau khi nguoi xac nhan: dong bang + GOLD_READY tung lop.
  python -m lvl.hydro_gold prepare configs/projects/hydro_sim.project.yaml data/raw/cableinspect_ad projects
  python -m lvl.hydro_gold freeze  configs/projects/hydro_sim.project.yaml data/raw/cableinspect_ad projects --checked-by "Andy Phan"
@req SRS-CS-002 SRS-CS-003"""
import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
import yaml

from . import gold, masks
from .data import rotated_aabb
from .project import validate_project
from .split import EventLog, SplitConfig, Splitter
from .store import ProjectStore, StateLog

CAP, CLEAN, SEED = 60, 60, 0


def _load(cfg_path, projects_root):
    raw = yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))
    pc = validate_project(raw)
    scfg = SplitConfig.from_dict(raw["split"])
    store = ProjectStore(projects_root, pc["project_id"])
    log = EventLog(store.path("split", f"v{scfg.split_version}", "split_events.jsonl"))
    return raw, pc, scfg, store, Splitter(pc["project_id"], scfg, log)


def _labels(root, class_map):
    """{frame: [{class_id, unit, bbox (xywh khung thang), rotation, mask (RLE) | None}]} + {frame: (w, h, path)}."""
    root = Path(root)
    ann, meta = defaultdict(list), {}
    for n in (1, 2, 3):
        d = json.loads((root / f"cable_{n}.json").read_text(encoding="utf-8"))
        s = json.loads((root / f"cable_{n}_seg.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        scat = {c["id"]: c["name"] for c in s["categories"]}
        sid = {im["id"]: Path(im["file_name"]).stem for im in s["images"]}
        seg = defaultdict(list)
        for a in s["annotations"]:
            seg[(sid[a["image_id"]], (a.get("attributes") or {}).get("anomaly_id", ""), scat[a["category_id"]])].append(a["segmentation"])
        for im in d["images"]:
            meta[Path(im["file_name"]).stem] = (im["width"], im["height"], str(root / im["file_name"]))
        ids = {im["id"]: Path(im["file_name"]).stem for im in d["images"]}
        boxes = defaultdict(list)
        for a in d["annotations"]:
            at = a.get("attributes") or {}
            boxes[(ids[a["image_id"]], at.get("anomaly_id", ""), cat[a["category_id"]])].append(a)
        for (f, aid, name), alist in boxes.items():
            w, h, _ = meta[f]
            bx = [rotated_aabb(*a["bbox"], float((a.get("attributes") or {}).get("rotation") or 0.0), w, h) for a in alist]
            ms = []
            for sg in seg.get((f, aid, name), []):
                m = masks.decode(sg if "size" in sg else dict(sg, size=[h, w]), h, w)
                ms.append(m if masks.area(m) else None)
            # khoa (anh, anomaly_id, lop) co the co nhieu box + nhieu mask (chuyen gia ve 1 loi thanh nhieu vung): ghep 1-1 trong khoa
            # theo IoU box ↔ box-bao-mask (Hungarian, cach B — cho Andy xac nhan); khong ghep duoc -> box khong co mask
            pair = {}
            if ms:
                from .score import iou
                from scipy.optimize import linear_sum_assignment
                M = np.array([[iou(b, masks.bbox_from_mask(m)) if m is not None else 0.0 for m in ms] for b in bx])
                r, cidx = linear_sum_assignment(-M)
                pair = {int(i): int(j) for i, j in zip(r, cidx) if M[i, j] > 0}
                JOIN["multi_keys"] += len(bx) > 1 or len(ms) > 1
                JOIN["masks_unpaired"] += len(ms) - len(pair)
            for i, (a, b) in enumerate(zip(alist, bx)):
                m = ms[pair[i]] if i in pair else None
                ann[f].append({"class_id": class_map[name], "unit": f"C{n:02d}:{aid}", "bbox": list(b),
                               "rotation": float((a.get("attributes") or {}).get("rotation") or 0.0),
                               "mask": masks.canonical_rle(m) if m is not None else None})
    return ann, meta


JOIN = {"multi_keys": 0, "masks_unpaired": 0}


def select_frames(sp, classes, cap=CAP, clean=CLEAN, seed=SEED):
    """Moi lop: khung VAL co lop do, lay vong qua cac loi vat ly (thu tu loi + thu tu khung xao theo seed) toi da `cap`;
    + `clean` khung VAL sach. Tra (tap khung, so khung chon theo lop)."""
    rng = random.Random(seed)
    s = sp.s
    live_val = {i for i, spl in s.image_split.items() if spl == "val" and i not in s.excluded}
    chosen, per_class = set(), {}
    for c in sorted(classes):
        units = sorted(u for u in sp._class_units(c, ("val",)))
        rng.shuffle(units)
        fr = {u: sorted(i for i in live_val if u in s.image_meta[i]["units"]) for u in units}
        for u in units:
            rng.shuffle(fr[u])
        pick = []
        while len(pick) < cap and any(fr.values()):
            for u in units:
                if fr[u] and len(pick) < cap:
                    pick.append(fr[u].pop())
        per_class[c] = len(pick)
        chosen |= set(pick)
    labeled_units = {u for u, cs in s.unit_classes.items() if cs}
    cleans = sorted(i for i in live_val if not set(s.image_meta[i]["units"]) & labeled_units)
    rng.shuffle(cleans)
    chosen |= set(cleans[:clean])
    return chosen, per_class, min(clean, len(cleans))


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def prepare(cfg_path, data_root, projects_root, per_class_samples=4):
    raw, pc, scfg, store, sp = _load(cfg_path, projects_root)
    classes = [c["class_id"] for c in pc["classes"]]
    class_map = {c["name"]: c["class_id"] for c in pc["classes"]}
    frames, per_class, n_clean = select_frames(sp, classes)
    ann, meta = _labels(data_root, class_map)
    cand = {"split_version": scfg.split_version, "split_config_hash": scfg.config_hash(), "cap": CAP, "clean": CLEAN, "seed": SEED,
            "frames": sorted(frames), "images": {f: _sha(meta[f][2]) for f in sorted(frames)},
            "annotations": {f: ann.get(f, []) for f in sorted(frames)}, "frames_per_class_selected": per_class, "clean_frames": n_clean}
    stats = {}
    for c in classes:
        rows = [(f, a) for f in frames for a in ann.get(f, []) if a["class_id"] == c]
        stats[c] = {"frames_with_class": len({f for f, _ in rows}), "boxes": len(rows), "with_mask": sum(a["mask"] is not None for _, a in rows),
                    "units": len({a["unit"] for _, a in rows})}
    cand["stats"] = stats
    cand["join"] = dict(JOIN, rule="khoa anh + anomaly_id + lop; nhieu box / mask trong 1 khoa -> ghep 1-1 theo IoU (cach B)")
    store.write_json("data", f"gold_candidate_split_v{scfg.split_version}.json", cand)
    # anh mau cho nguoi xem (D4): VE DU MOI NHAN trong khung, moi lop mot mau (ban 1 chi ve 1 lop -> nguoi xem thieu nhan, Andy #199)
    out = store.path("reports", f"gold_review_split_v{scfg.split_version}_all_labels")
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    for c in classes:
        fs = sorted({f for f in frames for a in ann.get(f, []) if a["class_id"] == c})
        rng.shuffle(fs)
        for k, f in enumerate(fs[:per_class_samples]):
            cv2.imwrite(str(out / f"{c}_{k + 1}_{f}.jpg"), draw_all(meta[f][2], ann.get(f, []), f), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return cand, out


COLORS = {"broken_strand": (0, 0, 255), "welded_strand": (255, 0, 255), "bent_strand": (0, 165, 255), "long_scratch": (255, 255, 0),
          "crushed": (0, 255, 255), "spaced_strand": (255, 0, 0), "deposit": (0, 255, 0)}       # BGR


def draw_all(path, anns, title=""):
    """Box (net day) + vien mask (net manh) cho MOI nhan, mau theo lop; chu giai mau o goc tren. Tra anh 1280 x 720."""
    img = cv2.imread(path)
    for a in anns:
        col = COLORS.get(a["class_id"], (255, 255, 255))
        x, y, w, h = map(int, a["bbox"])
        cv2.rectangle(img, (x, y), (x + w, y + h), col, 4)
        if a["mask"]:
            m = masks.decode(a["mask"], *a["mask"]["size"])
            cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(img, cnts, -1, col, 2)
        cv2.putText(img, f"{a['class_id']} {a['unit']}{'' if a['mask'] else ' (box only)'}", (x, max(30, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, col, 3)
    yy = 40
    cv2.putText(img, title, (20, yy), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3)
    for c, col in COLORS.items():
        yy += 38
        cv2.putText(img, c, (20, yy), cv2.FONT_HERSHEY_SIMPLEX, 1.0, col, 3)
    return cv2.resize(img, (1280, 720))


def freeze(cfg_path, data_root, projects_root, checked_by):
    """Sau khi NGUOI da xem mau (D4) va ra checklist: dong bang tung lop + GOLD_READY qua FID-002."""
    raw, pc, scfg, store, sp = _load(cfg_path, projects_root)
    cand = store.read_json("data", f"gold_candidate_split_v{scfg.split_version}.json")
    frames = set(cand["frames"])
    statelog = StateLog(store, pc)
    statelog.define_all(checked_by)
    out = {}
    for cl in pc["classes"]:
        c, dv = cl["class_id"], cl["definition_version"]
        anns = [{"image_id": f, "class_id": c, "bbox": a["bbox"], "box_source": "converted", "mask": a["mask"], "uncertain": False}
                for f in sorted(frames) for a in cand["annotations"][f] if a["class_id"] == c]
        doc = gold.select_units(sp, c, "decision")
        doc["groups"] = [dict(g, frames=[f for f in g["frames"] if f in frames]) for g in doc["groups"]]
        doc["groups"] = [g for g in doc["groups"] if g["frames"]]
        neg_units = sorted({u for f in frames for u in sp.s.image_meta[f]["units"]} - {u for g in doc["groups"] for u in g["units"]})
        doc["negatives"] = [{"unit": u, "frames": sorted(f for f in frames if u in sp.s.image_meta[f]["units"])} for u in neg_units]
        doc["n_units_with_class"] = sum(len(g["units"]) for g in doc["groups"])
        doc["n_negative_units"] = len(neg_units)
        st = cand["stats"][c]
        v = gold.freeze(store, c, dv, annotations=anns, units_doc=doc, images={f: cand["images"][f] for f in sorted(frames)},
                        gold_role="decision", source="expert_labels_simulation", annotator="Hydro-Quebec (nhan chuyen gia CableInspect-AD)",
                        provenance={"gold_assisted": False, "data_role": "gold_dev",                   # FID-008 v1.2 §3.10f
                                    "candidate_sources": {"expert_labels": "CableInspect-AD"}, "reviewed_fraction": 1.0,
                                    "reviewer_saw_suggestions": False, "shown_sources": [], "n_good": len(neg_units)},
                        checklist={k: True for k in gold.CHECKLIST}, checked_by=checked_by,
                        limitations={"n_units": doc["n_units_with_class"],
                                     "not_represented": ["mask chi co o luot quay 1", "3 cap Hydro, khong phai LineVue",
                                                         "val / test cu da xem o Auto_Label (tai phan tich)"],
                                     "uncertain": 0, "mask_frames": st["with_mask"], "box_frames": st["frames_with_class"]},
                        represented={"cables": sorted({f[:3] for f in frames})}, reviewer=checked_by,
                        review_notes=("D4: nguoi xem mau 17 khung bang anh VE DU NHAN (LVL-RPT-006 v1.1) va xac nhan nhan chuyen gia "
                                      "dung (Andy #217); gold = nhan chuyen gia Hydro (PA-017 cach A, Andy #219). Tinh day du dua "
                                      "vao nhan chuyen gia, nguoi KHONG ra tung khung. Box = M2 (trung CAL axis_box 3.864 / 3.864)."))
        out[c] = gold.confirm_gold_ready(statelog, store, c, dv, v, checked_by, splitter=sp)["to"]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prepare", "freeze"])
    ap.add_argument("config")
    ap.add_argument("data_root")
    ap.add_argument("projects_root")
    ap.add_argument("--checked-by", default="")
    a = ap.parse_args()
    if a.step == "prepare":
        cand, out = prepare(a.config, a.data_root, a.projects_root)
        print(json.dumps({"frames": len(cand["frames"]), "clean": cand["clean_frames"], "per_class": cand["frames_per_class_selected"],
                          "stats": cand["stats"]}, ensure_ascii=False, indent=1))
        print("anh mau ->", out)
    else:
        if not a.checked_by:
            raise SystemExit("freeze can --checked-by <nguoi da xem mau D4>")
        print(freeze(a.config, a.data_root, a.projects_root, a.checked_by))
