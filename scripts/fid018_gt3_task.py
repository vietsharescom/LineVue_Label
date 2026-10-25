"""LVL-FID-018 v1.0 §3.0 S4 — task CVAT D1 + D2 tren GT3 (24 anh task 38), lop theo ontology LineVue v1.0 (QD 119 / 120 / 121).
  push : anh goc + 132 box v1.1 (lop da quy doi class_map_v1_to_v2) — KHONG nhap model, KHONG nguon / provenance, KHONG ten lop Hydro
  pull : (sau khi Andy bao xong, --confirm) -> gt3_v1_2.json + gt3_changes.csv + kiem hinh hoc 132 box cu khong doi
  PYTHONPATH=src python scripts/fid018_gt3_task.py push|pull [--confirm]"""
import csv
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

import exp041 as e41  # noqa: E402

LAB = ROOT / "projects" / "linevue" / "data" / "labels"
V11, V12, CHG = LAB / "gt3_v1_1.json", LAB / "gt3_v1_2.json", LAB / "gt3_changes.csv"
RUNS = ROOT / "runs" / "LVL-EXP-053"
TASK = RUNS / "gt3_v1_2_cvat_task.json"
T38 = ROOT / "runs" / "LVL-EXP-044" / "f85_cvat_task.json"
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
CMAP = PROJ["class_map_v1_to_v2"]
LOP = [c["class_id"] for c in PROJ["classes"]] + [c["class_id"] for c in PROJ["non_defect"]] + ["ignore"]
CAP = ["-", "light", "important", "superficial"]          # gia tri cap co trong GT3 v1.1 (khong doi du lieu)
CHAC = ["sure", "unsure"]
NN = ["-", "ontology", "missed"]                           # FID-018 §3.0 S4: nguyen nhan thay doi


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def push():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if TASK.exists():
        raise SystemExit(f"da co task {json.loads(TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    v11 = json.loads(V11.read_text(encoding="utf-8"))
    order = json.loads(T38.read_text(encoding="utf-8"))["frame_images"]           # cung thu tu khung task 38
    assert sorted(order) == sorted(v11["gt3"]) and v11["n_boxes"] == 132
    mf = e41.manifest()
    client, org, ver = connect()
    attrs = [("lop", "select", LOP, "other"), ("cap", "select", CAP, "-"), ("chac", "select", CHAC, "sure"),
             ("nguyen_nhan", "select", NN, "-"), ("box_id", "text", [""], "")]
    lab = models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
        models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=d, values=v) for n, t, v, d in attrs])
    name = f"linevue-fid018-gt3-v1_2-d1d2-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[lab]), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    L = task.get_labels()[0]
    aid = {a.name: a.id for a in L.attributes}
    req, k = [], 0
    for f, img in enumerate(order):
        for b in v11["gt3"][img]:
            x, y, w, h = b["bbox"]
            val = {"lop": CMAP[b["lop"]], "cap": b["cap"], "chac": b["chac"], "nguyen_nhan": "-", "box_id": f"v11_{k:03d}"}
            req.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=L.id, points=[x, y, x + w, y + h],
                                                  attributes=[models.AttributeValRequest(spec_id=aid[n], value=v) for n, v in val.items()]))
            k += 1
    task.set_annotations(models.LabeledDataRequest(shapes=req))
    n0 = len(task.get_annotations().shapes)
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(order), "frame_images": order,
           "frame_names": [fr.name for fr in task.get_frames_info()], "initial_shapes": n0, "v1_1_sha256":
           hashlib.sha256(V11.read_bytes()).hexdigest(), "labels_lop": LOP, "no_drafts": True, "at": _now(),
           "fid": "LVL-FID-018 v1.0 §3.0 S4"}
    RUNS.mkdir(parents=True, exist_ok=True)
    TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if n0 != 132:
        raise SystemExit(f"task {task.id}: {n0} shape ban dau, can 132")
    print(json.dumps({k: rec[k] for k in ("task_id", "task", "n_frames", "initial_shapes")}), flush=True)


def pull():
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da lam xong D1 + D2)")
    t = json.loads(TASK.read_text(encoding="utf-8"))
    v11 = json.loads(V11.read_text(encoding="utf-8"))
    old = {}
    k = 0
    for img in t["frame_images"]:
        for b in v11["gt3"][img]:
            old[f"v11_{k:03d}"] = (img, b); k += 1
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    gt, rows, seen, bad = {i: [] for i in t["frame_images"]}, [], set(), []
    for s in got["shapes"]:
        if s["label"] != "vet":
            continue
        img = t["frame_images"][s["frame"]]
        x1, y1, x2, y2 = s["points"]
        bb = [min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)]
        a = s["attributes"]
        bid = a.get("box_id", "")
        rec = {"bbox": bb, "lop": a["lop"], "cap": a["cap"], "chac": a["chac"], "box_id": bid or None,
               "layer": "v1_1" if bid in old else "gt3_v1_2_them"}
        gt[img].append(rec)
        if bid in old:
            seen.add(bid)
            oi, ob = old[bid]
            if oi != img or any(abs(p - q) > 0.5 for p, q in zip(ob["bbox"], bb)):
                bad.append(bid)
            if a["lop"] != CMAP[ob["lop"]]:
                rows.append([img, bid, "doi_lop", a["nguyen_nhan"], f"{CMAP[ob['lop']]} -> {a['lop']}"])
        else:
            rows.append([img, "", "them", a["nguyen_nhan"], a["lop"]])
    lost = sorted(set(old) - seen)
    out = {"version": "1.2", "pulled_at": _now(), "task_id": t["task_id"], "ontology_version": PROJ["class_card"]["ontology_version"],
           "n_images": len(gt), "n_boxes": sum(len(v) for v in gt.values()), "n_v1_1": len(seen), "n_them": sum(r[2] == "them" for r in rows),
           "n_doi_lop": sum(r[2] == "doi_lop" for r in rows), "geometry_changed": bad, "v1_1_lost": lost, "gt3": gt}
    raw = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    V12.write_bytes(raw)
    with CHG.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["image_id", "box_id", "loai", "nguyen_nhan", "chi_tiet", "nguoi", "ngay"])
        for r in rows:
            w.writerow(r + ["Andy", out["pulled_at"][:10]])
    print(json.dumps({k: v for k, v in out.items() if k != "gt3"}, ensure_ascii=False), "sha256", hashlib.sha256(raw).hexdigest(), flush=True)
    if bad or lost:
        raise SystemExit(f"CANH BAO: {len(bad)} box v1.1 doi hinh, {len(lost)} box v1.1 bi xoa — bao Andy truoc khi dong bang")


def pull13():
    """QD 125 / Andy #1742 -> #1752: Andy sua task 40 (doi lop + ve lai vung moc / deposit, them welded) -> GT3 v1.3 =
    TRANG THAI HIEN TAI cua task 40; ghi so DU moi thay doi so v1.2 (xoa / doi hinh · them · doi lop). v1.2 khong ghi de."""
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da xong task 40)")
    t = json.loads(TASK.read_text(encoding="utf-8"))
    v12 = json.loads(V12.read_text(encoding="utf-8"))
    client, _, _ = connect()
    tk = client.tasks.retrieve(t["task_id"])
    got = stage1.pull_task(client, t["task_id"])
    cur = {i: [] for i in t["frame_images"]}
    for s in got["shapes"]:
        if s["label"] == "vet":
            x1, y1, x2, y2 = s["points"]
            cur[t["frame_images"][s["frame"]]].append(([min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)], s["attributes"]))
    day, why = _now()[:10], "Andy #1752: ve lai vung moc / deposit + them welded tren task 40 (QD 124 / 125)"
    gt, rows, n_keep, n_rm, n_add, n_cls = {}, [], 0, 0, 0, 0
    for img in t["frame_images"]:
        pool = list(cur[img])
        gt[img] = []
        for b in v12["gt3"][img]:
            j = next((k for k, (bb, _) in enumerate(pool) if all(abs(p - q) <= 0.5 for p, q in zip(bb, b["bbox"]))), None)
            if j is None:
                n_rm += 1
                rows.append([img, b.get("box_id") or "", "xoa_hoac_doi_hinh", "ontology", f"{b['lop']} {[round(x) for x in b['bbox']]} — {why}", "Andy", day])
                continue
            bb, a = pool.pop(j)
            nb = dict(b); n_keep += 1
            if a["lop"] != b["lop"]:
                nb["lop"], nb["lop_v1_2"] = a["lop"], b["lop"]; n_cls += 1
                rows.append([img, b.get("box_id") or "", "doi_lop", "ontology", f"{b['lop']} -> {a['lop']} — {why}", "Andy", day])
            gt[img].append(nb)
        for bb, a in pool:
            n_add += 1
            gt[img].append({"bbox": bb, "lop": a["lop"], "cap": a.get("cap"), "chac": a.get("chac"), "box_id": None, "layer": "gt3_v1_3_them"})
            rows.append([img, "", "them", "ontology", f"{a['lop']} {[round(x) for x in bb]} — {why}", "Andy", day])
    allb = [b for v in gt.values() for b in v]
    out = {"version": "1.3", "task_id": t["task_id"], "cvat_updated": str(tk.updated_date), "pulled_at": _now(), "base": "gt3_v1_2.json",
           "base_sha256": hashlib.sha256(V12.read_bytes()).hexdigest(), "ontology_version": PROJ["class_card"]["ontology_version"],
           "label_renames": PROJ["class_card"].get("label_renames", {}), "n_images": len(gt), "n_boxes": len(allb),
           "n_v1_2_giu": n_keep, "n_v1_2_xoa_hoac_doi_hinh": n_rm, "n_them": n_add, "n_doi_lop": n_cls,
           "lop": {c: sum(b["lop"] == c for b in allb) for c in sorted({b["lop"] for b in allb})}, "gt3": gt}
    raw = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    (LAB / "gt3_v1_3.json").write_bytes(raw)
    with (LAB / "gt3_changes_v1_3.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["image_id", "box_id", "loai", "nguyen_nhan", "chi_tiet", "nguoi", "ngay"])
        w.writerows(rows)
    hc = hashlib.sha256((LAB / "gt3_changes_v1_3.csv").read_bytes()).hexdigest()
    fz = {k: v for k, v in out.items() if k != "gt3"}
    fz.update({"gt3_v1_3_sha256": hashlib.sha256(raw).hexdigest(), "gt3_changes_v1_3_sha256": hc, "frozen_at": _now()})
    (RUNS / "gt3_v1_3_freeze.json").write_text(json.dumps(fz, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(fz, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    {"push": push, "pull": pull, "pull13": pull13}[sys.argv[1]]()
