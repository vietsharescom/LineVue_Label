"""LVL-FID-018 §3.1 D4 — lo tang mau lop hiem (Andy #1726 "60"): chon 60 anh tu danh dau cua Andy (m0_candidates/andy_marks.json)
D 25 · B 15 · S 9 · W 11, trai deu video (vong tron theo video, seed co dinh) -> 2 task CVAT x 30, VE TAY (khong nhap), lop ontology hien hanh.
Anh ve xong = nhan train (vai tro train_fit) -> phai VE HET moi vet tren anh, khong chi lop da danh dau.
  PYTHONPATH=src python scripts/fid018_m0_task.py select|push|pull [--confirm]"""
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

import exp041 as e41  # noqa: E402

CAND = ROOT / "projects" / "linevue" / "data" / "m0_candidates"
SEL = CAND / "m0_selection.json"
RUNS = ROOT / "runs" / "LVL-EXP-053"
TASKS = RUNS / "m0_rare_cvat_tasks.json"
PULLED = ROOT / "projects" / "linevue" / "data" / "labels" / "m0_rare_labels.json"
QUOTA = {"D": 25, "B": 15, "S": 9, "W": 11}
SEED, PER_TASK = 20261025, 30
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
LOP = [c["class_id"] for c in PROJ["classes"]] + [c["class_id"] for c in PROJ["non_defect"]] + ["ignore"]
RENAME = PROJ["class_card"].get("label_renames", {})


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def select():
    marks = json.loads((CAND / "andy_marks.json").read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    picked = []
    for code, q in QUOTA.items():
        by_run = {}
        for m in sorted(marks, key=lambda m: m["so"]):
            if code in m["ma"]:
                by_run.setdefault(m["run"], []).append(m)
        for v in by_run.values():
            rng.shuffle(v)
        runs = sorted(by_run)
        rng.shuffle(runs)
        got = []
        while len(got) < q and any(by_run.values()):              # vong tron theo video -> trai deu
            for r in runs:
                if by_run[r] and len(got) < q:
                    got.append({**by_run[r].pop(), "ma_chon": code})
        picked += got
    rng.shuffle(picked)                                              # tron ma trong task
    tasks = [picked[i:i + PER_TASK] for i in range(0, len(picked), PER_TASK)]
    out = {"at": _now(), "seed": SEED, "quota": QUOTA, "n": len(picked), "ontology_version": PROJ["class_card"]["ontology_version"],
           "by_code": {c: sum(p["ma_chon"] == c for p in picked) for c in QUOTA},
           "by_run": {r: sum(p["run"] == r for p in picked) for r in sorted({p["run"] for p in picked})},
           "tasks": [[p["image_id"] for p in t] for t in tasks], "items": picked}
    SEL.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("n", "by_code", "by_run")}, ensure_ascii=False))


def push():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if TASKS.exists():
        raise SystemExit("da co task lo tang mau — khong tao lai")
    sel = json.loads(SEL.read_text(encoding="utf-8"))
    mf = e41.manifest()
    assert all(mf[i]["role"] == "train_fit" for t in sel["tasks"] for i in t)
    client, org, ver = connect()
    attrs = [("lop", "select", LOP, "other"), ("cap", "select", ["-", "light", "important"], "-"), ("chac", "select", ["sure", "unsure"], "sure")]
    recs = []
    for k, ids in enumerate(sel["tasks"], 1):
        lab = models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
            models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=d, values=v) for n, t, v, d in attrs])
        name = f"linevue-fid018-m0-tangmau-{k}of{len(sel['tasks'])}-{time.strftime('%Y%m%d-%H%M%S')}"
        task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[lab]), resource_type=ResourceType.LOCAL,
                                             resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in ids],
                                             data_params={"image_quality": 100, "sorting_method": "predefined"})
        n0 = len(task.get_annotations().shapes)
        recs.append({"task_id": task.id, "task": name, "frame_images": ids, "n_frames": len(ids), "initial_shapes": n0})
        print(json.dumps({"task_id": task.id, "task": name, "n_frames": len(ids), "initial_shapes": n0}), flush=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    TASKS.write_text(json.dumps({"at": _now(), "org": org, "cvat_server": ver, "labels_lop": LOP, "no_drafts": True,
                                 "fid": "LVL-FID-018 §3.1 D4", "tasks": recs}, ensure_ascii=False, indent=1), encoding="utf-8")


def pull():
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da ve xong)")
    t = json.loads(TASKS.read_text(encoding="utf-8"))
    done = {}                                                        # --done 42:0-19 -> chi khung Andy bao da xet (khung khac KHONG tinh la anh lanh)
    for arg in sys.argv:
        if arg.startswith("--done="):
            for part in arg.split("=", 1)[1].split(","):
                tid, rng_ = part.split(":")
                a, b = rng_.split("-")
                done[int(tid)] = set(range(int(a), int(b) + 1))
    client, _, _ = connect()
    gt, pending = {}, []
    for rec in t["tasks"]:
        tk = client.tasks.retrieve(rec["task_id"])
        got = stage1.pull_task(client, rec["task_id"])
        ok = done.get(rec["task_id"], set(range(len(rec["frame_images"]))) if not done else set())
        for f, i in enumerate(rec["frame_images"]):
            if f in ok:
                gt[i] = []
            else:
                pending.append(i)
        for s in got["shapes"]:
            if s["label"] == "vet" and s["frame"] in ok:
                x1, y1, x2, y2 = s["points"]
                a = dict(s["attributes"])
                a["lop"] = RENAME.get(a.get("lop"), a.get("lop"))                     # QD 126: bong_ram (task CVAT cu) -> shadow
                gt[rec["frame_images"][s["frame"]]].append({"bbox": [min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)], **a})
        rec["cvat_updated"] = str(tk.updated_date)
        rec["frames_reviewed"] = sorted(ok)
    out = {"pulled_at": _now(), "ontology_version": PROJ["class_card"]["ontology_version"], "tasks": t["tasks"],
           "n_images": len(gt), "n_boxes": sum(len(v) for v in gt.values()), "n_pending": len(pending),
           "n_images_no_box": sum(1 for v in gt.values() if not v), "labels": gt, "pending_images": pending}
    PULLED.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("labels", "tasks")}), flush=True)


if __name__ == "__main__":
    {"select": select, "push": push, "pull": pull}[sys.argv[1]]()
