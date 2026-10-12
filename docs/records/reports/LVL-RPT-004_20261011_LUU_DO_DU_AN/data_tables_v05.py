"""So lieu cho RPT-004 v0.5 §D (du lieu goc -> phep chia goc -> phep chia v3 -> gold v1 -> G-579). Chi doc, khong go tay.
Chay tu goc repo: python docs/records/reports/LVL-RPT-004_20261011_LUU_DO_DU_AN/data_tables_v05.py
Ra: data_tables_v05.json cung thu muc (make_rpt_v05.py doc)."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "cableinspect_ad"
OLD = ROOT / "data" / "share" / "LVL-DS-001_hydro_split_v1" / "hydro_split_seed0.csv"
V3 = ROOT / "projects" / "hydro_sim" / "split" / "v3" / "split_assignment.csv"
CAND = ROOT / "projects" / "hydro_sim" / "data" / "gold_candidate_split_v3.json"
GOLD = ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "frames_gold_v1.txt"
E1 = ROOT / "experiments" / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "results"
SPLITS = ("train", "val", "test", "excluded")


def raw_counts():
    """Du lieu goc: khung, video, box, mask, lop, loi vat ly (cap + anomaly_id) — doc thang cable_*.json / *_seg.json."""
    frames, videos, boxes, masks_ = 0, set(), Counter(), Counter()
    units = defaultdict(set)
    for n in (1, 2, 3):
        d = json.loads((RAW / f"cable_{n}.json").read_text(encoding="utf-8"))
        s = json.loads((RAW / f"cable_{n}_seg.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        scat = {c["id"]: c["name"] for c in s["categories"]}
        frames += len(d["images"])
        videos |= {Path(im["file_name"]).stem.rsplit("_frame", 1)[0] for im in d["images"]}
        for a in d["annotations"]:
            c = cat[a["category_id"]]
            boxes[c] += 1
            units[c].add(f"C{n:02d}:{(a.get('attributes') or {}).get('anomaly_id', '')}")
        for a in s["annotations"]:
            masks_[scat[a["category_id"]]] += 1
        classes = [c["name"] for c in d["categories"]]
    all_units = set().union(*units.values())
    return {"frames": frames, "videos": len(videos), "boxes": sum(boxes.values()), "masks": sum(masks_.values()),
            "physical_defects": len(all_units), "classes": classes,
            "per_class": {c: {"boxes": boxes[c], "masks": masks_[c], "physical_defects": len(units[c])} for c in classes}}


def old_split():
    """Phep chia goc (Auto_Label v0.2) theo lop: dem LOI VAT LY (cap + anomaly_id) cua tung lop theo nhan goc da noi dung
    (anh + anomaly_id + lop — hydro_gold._labels), roi tra tap cua khung chua loi do. Mot loi co the co khung o >1 tap
    (excluded = khung bi loai cua Auto_Label) -> bao them so loi nam o nhieu tap."""
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from lvl.hydro_gold import _labels
    rows = list(csv.DictReader(open(OLD, encoding="utf-8")))
    fr = Counter(r["split"] for r in rows)
    split_of = {r["frame_id"]: r["split"] for r in rows}
    names = {c: c.replace(" ", "_") for c in raw_counts()["classes"]}
    ann, _ = _labels(RAW, names)
    where = defaultdict(lambda: defaultdict(set))           # lop -> loi -> {tap}
    for f, lst in ann.items():
        for a in lst:
            where[a["class_id"]][a["unit"]].add(split_of[f])
    per, multi = {}, {}
    for c, units in sorted(where.items()):
        per[c] = {s: sum(1 for u in units.values() if s in u) for s in SPLITS}
        per[c]["main_split_count"] = dict(Counter(min(u - {"excluded"} or u, key=SPLITS.index) for u in units.values()))
        multi[c] = sum(1 for u in units.values() if len(u - {"excluded"}) > 1)
    return {"frames": dict(fr), "per_class_units": per, "units_in_more_than_one_split_excl_excluded": multi}


def v3_split():
    rows = list(csv.DictReader(open(V3, encoding="utf-8")))
    live = Counter(r["split"] for r in rows if not r["excluded"])
    buf = sum(1 for r in rows if r["excluded"])
    return {"frames_live": dict(live), "buffer_excluded": buf, "total": len(rows)}


def gold():
    cand = json.loads(CAND.read_text(encoding="utf-8"))
    g = GOLD.read_text(encoding="utf-8").split()
    old = {r["frame_id"]: r["split"] for r in csv.DictReader(open(OLD, encoding="utf-8"))}
    v579 = (E1.parent / "frames_val579.txt").read_text(encoding="utf-8").split()
    return {"frames": len(cand["frames"]), "boxes": sum(v["boxes"] for v in cand["stats"].values()),
            "cap": cand["cap"], "clean_target": cand["clean"], "clean_frames": cand["clean_frames"], "seed": cand["seed"],
            "per_class": {c: {"frames_selected": cand["frames_per_class_selected"][c], **cand["stats"][c]} for c in cand["stats"]},
            "origin_in_old_split": dict(Counter(old[f] for f in g)), "overlap_g579": len(set(g) & set(v579))}


def g579():
    s = json.loads((E1 / "stored_rescored.json").read_text(encoding="utf-8"))
    q = json.loads((E1 / "metrics_qwen3vl_2b.json").read_text(encoding="utf-8"))["G579"]["aggregate"]
    pick = {k: v["aggregate"] for k, v in s["models"].items()}
    pick["Qwen3-VL-2B (LVL)"] = q
    return {"n_frames": s["n_frames"], "n_gt": s["n_gt"],
            "models": {k: {x: v[x] for x in ("f1", "f1_ci95", "precision", "recall", "f1_iou0.5", "units_found")} for k, v in pick.items()}}


def class_split_table():
    rep = json.loads((V3.parent / "split_report.json").read_text(encoding="utf-8"))
    return rep["class_split_table"]


def train_use():
    """TRAIN v3 dung cho o 3 (VLM) va o 4 (SAM 3): mask chuyen gia theo lop + so mask chon cho tang (a) + 20 khung dev."""
    import sys
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO")]
    import exp003
    ctx = exp003.Ctx(exp003.cfg_load())
    sel = exp003.select_reference(ctx, ctx.c["tier_a"]["cap_per_class"], ctx.c["seed"])
    masks_ = Counter(a["class_id"] for f in ctx.train for a in ctx.ann.get(f, []) if a["mask"] is not None)
    mframes = {f for f in ctx.train for a in ctx.ann.get(f, []) if a["mask"] is not None}
    dev = exp003._dev_frames(ctx)
    old = {r["frame_id"]: r["split"] for r in csv.DictReader(open(OLD, encoding="utf-8"))}
    return {"train_frames": len(ctx.train), "mask_frames": len(mframes), "masks_total": sum(masks_.values()),
            "per_class": {c: {"masks": masks_[c], "selected": len(sel.get(c, []))} for c in sorted(masks_)},
            "selected_total": sum(len(v) for v in sel.values()), "dev_frames": len(dev),
            "dev_defect_frames": sum(1 for f in dev if ctx.ann.get(f)), "dev_in_old_split": dict(Counter(old[f] for f in dev)),
            "prompts": {c["class_id"]: c["prompts"][0] for c in ctx.raw["classes"]},
            "anchors": {c["class_id"]: c.get("anchors", []) for c in ctx.raw["classes"]}}


if __name__ == "__main__":
    out = {"raw": raw_counts(), "old_split": old_split(), "v3": v3_split(), "gold_v1": gold(), "g579": g579(),
           "class_split_table": class_split_table(), "train_use": train_use()}
    (HERE / "data_tables_v05.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: (v if k != "g579" else "...") for k, v in out.items()}, indent=1, ensure_ascii=False)[:3500])
