"""LVL-FID-018 v1.4 (CONS-044 / GPT r2 "VALID chi dung anh nhan day du") — task CVAT ra lai 54 anh mau cu (s1b002 = task 35 · task 39),
ve ngay 24/10 truoc QD 125 / 126 (chua co lop mold / shadow) -> bo sung mold / discoloration / shadow cho dung ontology v1.5.
  push : anh goc + box cu (lop v1.5 nhu anchors.json) — KHONG nhap model, KHONG nguon; tag `da_ra_het` theo tung khung
  pull : (Andy bao xong, --confirm) -> labels/ra54_v1_5.json + ra54_changes.csv; kiem box cu khong doi hinh / khong bi xoa;
         chi khung co tag `da_ra_het` -> annotation_complete = true
  PYTHONPATH=src python scripts/fid018_ra54_task.py push|pull [--confirm] [--andy-done]
  --andy-done: Andy bao xong ca task -> moi khung annotation_complete; box cu doi hinh / bi xoa ghi vao ra54_changes.csv, khong chan"""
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
OUT, CHG = LAB / "ra54_v1_5.json", LAB / "ra54_changes.csv"
RUNS = ROOT / "runs" / "LVL-EXP-053"
ANCH = RUNS / "anchors.json"
TASK = RUNS / "ra54_cvat_task.json"
SETS = ("s1b002", "B1_task39")
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
LOP = [c["class_id"] for c in PROJ["classes"]] + [c["class_id"] for c in PROJ["non_defect"]] + ["ignore"]
CAP = ["-", "light", "important"]
CHAC = ["sure", "unsure"]
TAG = "da_ra_het"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def old_boxes():
    """{image_id: [{bbox, lop, set}]} tu anchors.json (A-moi) — 2 bo cu; anh co o ca 2 bo: gop, bo box trung toa do."""
    rows = json.loads(ANCH.read_text(encoding="utf-8"))["anchors"]["A-moi"]
    out = {}
    for r in rows:
        if r["set"] not in SETS:
            continue
        L = out.setdefault(r["image_id"], [])
        key = tuple(round(v, 1) for v in r["box"])
        if all(tuple(round(v, 1) for v in b["bbox"]) != key for b in L):
            L.append({"bbox": list(r["box"]), "lop": r["lop"], "set": r["set"]})
    return out


def push():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if TASK.exists():
        raise SystemExit(f"da co task {json.loads(TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    old = old_boxes()
    mf = e41.manifest()
    order = sorted(old, key=lambda i: (str(mf[i]["run"]), i))               # nhom theo video cho de ra
    assert all(mf[i]["role"] == "train_fit" for i in order), "anh khong phai train_fit"
    client, org, ver = connect()
    attrs = [("lop", "select", LOP, "mold"), ("cap", "select", CAP, "-"), ("chac", "select", CHAC, "sure"), ("box_id", "text", [""], "")]
    vet = models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
        models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=d, values=v) for n, t, v, d in attrs])
    tag = models.PatchedLabelRequest(name=TAG, type="tag")
    name = f"linevue-fid018-ra54-mold-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[vet, tag]), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    L = next(l for l in task.get_labels() if l.name == "vet")
    aid = {a.name: a.id for a in L.attributes}
    req, k, ids = [], 0, {}
    for f, img in enumerate(order):
        for b in old[img]:
            x, y, w, h = b["bbox"]
            bid = f"old_{k:03d}"
            ids[bid] = (img, b)
            val = {"lop": b["lop"], "cap": "-", "chac": "sure", "box_id": bid}
            req.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=L.id, points=[x, y, x + w, y + h],
                                                  attributes=[models.AttributeValRequest(spec_id=aid[n], value=v) for n, v in val.items()]))
            k += 1
    task.set_annotations(models.LabeledDataRequest(shapes=req))
    n0 = len(task.get_annotations().shapes)
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(order), "frame_images": order,
           "frame_runs": [str(mf[i]["run"]) for i in order], "initial_shapes": n0, "n_old": k,
           "old": {b: {"image_id": i, "bbox": x["bbox"], "lop": x["lop"], "set": x["set"]} for b, (i, x) in ids.items()},
           "anchors_sha256": hashlib.sha256(ANCH.read_bytes()).hexdigest(), "labels_lop": LOP, "tag": TAG, "no_drafts": True,
           "ontology_version": PROJ["class_card"]["ontology_version"], "at": _now(), "fid": "LVL-FID-018 v1.4 (ra 54 anh cu)"}
    RUNS.mkdir(parents=True, exist_ok=True)
    TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if n0 != k:
        raise SystemExit(f"task {task.id}: {n0} shape ban dau, can {k}")
    print(json.dumps({x: rec[x] for x in ("task_id", "task", "n_frames", "initial_shapes")}), flush=True)


def pull():
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da ra xong)")
    t = json.loads(TASK.read_text(encoding="utf-8"))
    client, _, _ = connect()
    tk = client.tasks.retrieve(t["task_id"])
    got = stage1.pull_task(client, t["task_id"])
    done = {t["frame_images"][g["frame"]] for g in got["tags"] if g["label"] == TAG}
    gt, rows, seen, bad = {i: [] for i in t["frame_images"]}, [], set(), []
    for s in got["shapes"]:
        if s["label"] != "vet":
            continue
        img = t["frame_images"][s["frame"]]
        x1, y1, x2, y2 = s["points"]
        bb = [min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)]
        a = s["attributes"]
        bid = a.get("box_id", "")
        gt[img].append({"bbox": bb, "lop": a["lop"], "cap": a["cap"], "chac": a["chac"], "box_id": bid or None,
                        "layer": "cu" if bid in t["old"] else "ra54_them"})
        if bid in t["old"]:
            seen.add(bid)
            o = t["old"][bid]
            if o["image_id"] != img or any(abs(p - q) > 0.5 for p, q in zip(o["bbox"], bb)):
                bad.append(bid)
            if a["lop"] != o["lop"]:
                rows.append([img, bid, "doi_lop", f"{o['lop']} -> {a['lop']}"])
        else:
            rows.append([img, "", "them", a["lop"]])
    lost = sorted(set(t["old"]) - seen)
    # --andy-done: Andy bao xong ca task (#1933) -> moi khung la xong; box cu sua / xoa = Andy sua nhan, ghi so, khong chan
    andy_done = "--andy-done" in sys.argv
    if andy_done:
        done = set(t["frame_images"])
        rows += [[t["old"][b]["image_id"], b, "doi_hinh", t["old"][b]["lop"]] for b in bad]
        rows += [[t["old"][b]["image_id"], b, "xoa", t["old"][b]["lop"]] for b in lost]
    out = {"pulled_at": _now(), "task_id": t["task_id"], "cvat_updated": str(tk.updated_date),
           "complete_basis": "Andy bao xong ca task (#1932 / #1933)" if andy_done else f"tag {TAG}",
           "ontology_version": PROJ["class_card"]["ontology_version"], "n_images": len(gt),
           "n_boxes": sum(len(v) for v in gt.values()), "n_old_kept": len(seen), "n_them": sum(r[2] == "them" for r in rows),
           "n_doi_lop": sum(r[2] == "doi_lop" for r in rows), "geometry_changed": bad, "old_lost": lost,
           "annotation_complete": {i: i in done for i in t["frame_images"]}, "n_complete": len(done), "labels": gt}
    raw = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    OUT.write_bytes(raw)
    with CHG.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["image_id", "box_id", "loai", "chi_tiet", "nguoi", "ngay"])
        for r in rows:
            w.writerow(r + ["Andy", out["pulled_at"][:10]])
    print(json.dumps({k: v for k, v in out.items() if k not in ("labels", "annotation_complete")}, ensure_ascii=False),
          "sha256", hashlib.sha256(raw).hexdigest(), flush=True)
    if (bad or lost) and not andy_done:
        raise SystemExit(f"CANH BAO: {len(bad)} box cu doi hinh, {len(lost)} box cu bi xoa — bao Andy")


if __name__ == "__main__":
    {"push": push, "pull": pull}[sys.argv[1]]()
