"""LVL-FID-019 v1.1 §3.2b E1 / §3.3 bước 3 (QD 149 / 150 / 151) — task CVAT I-gold: Andy VE MU 30 anh `igold_v1.json`
(inspection_14, 15 khoi) — gold `decision` o 16 (EXP-059) + gold_final. Ve TRUOC moi ket qua model Stage 2.
  push : anh goc, KHONG nhap, KHONG nguon, KHONG box; label `vet` (lop ontology v1.5 + non_defect + ignore · cap · chac
         sure / unsure); tag `da_ve_het` moi khung (Andy kiem toan anh xong); thu tu khung xao theo seed (khong theo thoi gian
         video — tranh doan tu khung lien ke); kiem moi anh dung vai tro `test` + nam trong igold_v1.json (sha khop)
  pull : (Andy bao xong, --confirm) -> projects/linevue/data/labels/igold_v1_labels.json (ngoai git) + bao so vet / khoi theo lop
         (so nhom co vet cua tung lop — FID-019 E1-luc), anh chua tag `da_ve_het` -> annotation_complete = false
  PYTHONPATH=src python scripts/linevue_igold_task.py push | pull [--confirm] [--andy-done]
  --andy-done: Andy bao xong ca task -> moi khung annotation_complete (khong bat tag tung khung — CA-067)"""
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

GOLD = ROOT / "projects/linevue/data/splits/igold_v1.json"
GOLD_SHA = "95022e2ba86eb4af"                        # khoa 26/10 (FID-019 v1.1 §3.2b) — prefix sha256
OUT = ROOT / "projects/linevue/data/labels/igold_v1_labels.json"
TASK = ROOT / "runs/LVL-FID-019/igold_cvat_task.json"
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
LOP = [c["class_id"] for c in PROJ["classes"]] + [c["class_id"] for c in PROJ["non_defect"]] + ["ignore"]
CAP = ["-", "light", "important"]
CHAC = ["sure", "unsure"]
TAG = "da_ve_het"
SEED = 20261026


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_gold():
    raw = GOLD.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if not sha.startswith(GOLD_SHA):
        raise SystemExit(f"igold_v1.json sha {sha[:16]} != khoa {GOLD_SHA} — dung lai")
    return json.loads(raw), sha


def frame_order(items, seed=SEED):
    ids = sorted(i["image_id"] for i in items)
    random.Random(seed).shuffle(ids)
    return ids


def summarize(labels, block_of):
    """labels {image_id: [{lop, chac, ...}]} -> so vet + so khoi co vet theo lop (khong tinh non_defect / ignore)."""
    defect = {c["class_id"] for c in PROJ["classes"]}
    n_vet, blocks = Counter(), defaultdict(set)
    for img, L in labels.items():
        for b in L:
            if b["lop"] in defect:
                n_vet[b["lop"]] += 1
                blocks[b["lop"]].add(block_of[img])
    return {"n_vet_theo_lop": dict(n_vet), "n_khoi_co_vet_theo_lop": {k: len(v) for k, v in blocks.items()},
            "n_unsure": sum(b["chac"] == "unsure" for L in labels.values() for b in L),
            "anh_khong_vet": sorted(i for i, L in labels.items() if not any(b["lop"] in defect for b in L))}


def push():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    import exp041 as e41
    from lvl.cvat_client import connect
    if TASK.exists():
        raise SystemExit(f"da co task {json.loads(TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    g, sha = load_gold()
    mf = e41.manifest()
    items = {i["image_id"]: i for i in g["items"]}
    order = frame_order(g["items"])
    assert all(mf[i]["role"] == "test" and mf[i]["run"] == "inspection_14" for i in order), "anh khong phai test / inspection_14"
    assert all(mf[i]["sha256"] == items[i]["sha256"] for i in order), "sha anh lech manifest"
    client, org, ver = connect()
    attrs = [("lop", "select", LOP, LOP[0]), ("cap", "select", CAP, "-"), ("chac", "select", CHAC, "sure")]
    vet = models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
        models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=d, values=v) for n, t, v, d in attrs])
    tag = models.PatchedLabelRequest(name=TAG, type="tag")
    name = f"linevue-fid019-igold-ve-mu-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[vet, tag]), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    n0 = len(task.get_annotations().shapes)
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(order), "frame_images": order,
           "frame_blocks": [items[i]["block"] for i in order], "initial_shapes": n0, "no_drafts": True, "blind": True,
           "igold_sha256": sha, "labels_lop": LOP, "tag": TAG, "seed_thu_tu": SEED,
           "ontology_version": PROJ["class_card"]["ontology_version"], "at": _now(),
           "fid": "LVL-FID-019 v1.1 §3.2b E1 (QD 149 / 150 / 151)"}
    TASK.parent.mkdir(parents=True, exist_ok=True)
    TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if n0 != 0:
        raise SystemExit(f"task {task.id}: co {n0} shape ban dau — phai la 0 (ve mu)")
    print(json.dumps({x: rec[x] for x in ("task_id", "task", "n_frames", "initial_shapes")}), flush=True)


def pull():
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da ve xong)")
    t = json.loads(TASK.read_text(encoding="utf-8"))
    client, _, _ = connect()
    tk = client.tasks.retrieve(t["task_id"])
    got = stage1.pull_task(client, t["task_id"])
    done = {t["frame_images"][x["frame"]] for x in got["tags"] if x["label"] == TAG}
    andy_done = "--andy-done" in sys.argv                    # Andy bao xong ca task -> moi khung xong (CA-067, #1937)
    if andy_done:
        done = set(t["frame_images"])
    labels = {i: [] for i in t["frame_images"]}
    for s in got["shapes"]:
        if s["label"] != "vet":
            continue
        img = t["frame_images"][s["frame"]]
        x1, y1, x2, y2 = s["points"]
        a = s["attributes"]
        labels[img].append({"bbox": [min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)],
                            "lop": a["lop"], "cap": a["cap"], "chac": a["chac"]})
    block_of = dict(zip(t["frame_images"], t["frame_blocks"]))
    out = {"pulled_at": _now(), "task_id": t["task_id"], "cvat_updated": str(tk.updated_date), "igold_sha256": t["igold_sha256"],
           "ontology_version": PROJ["class_card"]["ontology_version"], "n_images": len(labels),
           "n_boxes": sum(len(v) for v in labels.values()), "annotation_complete": {i: i in done for i in labels},
           "n_complete": len(done), "complete_basis": "Andy bao xong ca task (#1937)" if andy_done else f"tag {TAG}",
           "block_of": block_of, **summarize(labels, block_of), "labels": labels}
    if OUT.exists() and json.loads(OUT.read_text(encoding="utf-8")).get("n_boxes") == 0 and out["n_boxes"] > 0:
        # ban keo RONG (0 box, truoc khi Andy ve — 27/10 04:00Z) khong phai gold -> giu ban sao, ghi ban that (#1937)
        bak = OUT.with_name(OUT.stem + "_rong_" + json.loads(OUT.read_text(encoding="utf-8"))["pulled_at"][:19].replace(":", "") + ".json")
        bak.write_bytes(OUT.read_bytes())
        out["thay_ban_rong"] = bak.name
        OUT.unlink()
    if OUT.exists():
        raise SystemExit(f"DA KHOA: {OUT.relative_to(ROOT)} da co — gold khong ghi de (sua = ban moi + ly do)")
    raw = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(raw)
    print(json.dumps({k: v for k, v in out.items() if k not in ("labels", "annotation_complete", "block_of")}, ensure_ascii=False),
          "sha256", hashlib.sha256(raw).hexdigest(), flush=True)
    if len(done) < len(labels):
        print(f"CANH BAO: {len(labels) - len(done)} anh chua tag `{TAG}` — chua du dung lam gold")


if __name__ == "__main__":
    {"push": push, "pull": pull}[sys.argv[1]]()
