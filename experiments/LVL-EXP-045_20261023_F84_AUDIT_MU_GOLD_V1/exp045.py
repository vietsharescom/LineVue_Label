"""LVL-EXP-045 (README phai APPROVED truoc `push`) — FID-017 v1.2 §3.9 F8.4: audit mu gold v1 (thuoc cong bang cho moi nguon).
  sample : [CPU] mau ghi truoc: A11_vote2 (Qwen) chua ghep gold · GPT S2 chua ghep · ban do top 3 chua ghep (lay 30, seed 0) ·
           20 vung ngau nhien tren cap (seed 0, khong cham box nao) -> khu trung lap (IoU >= 0,5 / IoA >= 0,7) -> tron (seed 0)
           -> runs/LVL-EXP-045/audit_items.json (CO nguon, ngoai CVAT) + audit_cvat.json (KHONG nguon)
  push / pull / score : viet sau khi README APPROVED (task CVAT local, Andy gan real_defect / not_defect / uncertain)
  python scripts/run_exp.py LVL-EXP-045 -- python experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/exp045.py <buoc>"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-045"
RES = HERE / "results"
SEED = 0
N_PLAN = {"qwen_a11_vote2": 82, "gpt_s2": 30, "map_top3": 30, "random": 20}       # FID-017 §3.9 F8.4 (ghi truoc)


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _unmatched(P, gb, ims):
    from lvl import region_score as rs
    out = []
    for i in ims:
        Pi = [p for p in P.get(i, []) if p["box"][2] > 0 and p["box"][3] > 0]
        m = {a for a, _, _ in rs._match(Pi, gb.get(i, []), rs.IOU_MAIN)}
        out += [{"image_id": i, "box": [round(float(v), 2) for v in p["box"]]} for k, p in enumerate(Pi) if k not in m]
    return out


def sample():
    import numpy as np

    from lvl import qwen_verify as qv
    ims, images, units, gold = e41._ladder_ctx()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    bacs = e41._ladder_bacs(ims, images)
    heat = e41._heat_preds(ims)
    map3 = {i: e41._nms([p for s in e41.HEAT for p in heat[s][i]], key=lambda p: -p["rank_pct"])[:3] for i in ims}
    pools = {"qwen_a11_vote2": _unmatched(bacs["A11_vote2"]["preds"], gb, ims),
             "gpt_s2": _unmatched(e41._s2_preds(ims), gb, ims), "map_top3": _unmatched(map3, gb, ims)}
    rng = np.random.default_rng(SEED)
    picked, avail = [], {}
    for src, pool in pools.items():
        avail[src] = len(pool)
        n = min(N_PLAN[src], len(pool))
        idx = sorted(rng.choice(len(pool), n, replace=False)) if n < len(pool) else range(len(pool))
        picked += [{**pool[k], "source": src, "source_id": f"{src}:{k}"} for k in idx]
    merged = qv.audit_merge(picked)
    # vung ngau nhien: tren mask cap, co lay tu phan bo co box gold, khong cham box nao (ung vien + gold), seed 0
    sizes = [(g["bbox"][2], g["bbox"][3]) for v in gold.values() for g in v]
    busy = {i: [g["bbox"] for g in gold.get(i, [])] + [p["box"] for p in picked if p["image_id"] == i] for i in ims}
    randoms, tries = [], 0
    while len(randoms) < N_PLAN["random"] and tries < 20000:
        tries += 1
        i = ims[int(rng.integers(len(ims)))]
        cab = e41._cable_mask(i)
        ys, xs = np.nonzero(cab)
        if not len(xs):
            continue
        w, h = sizes[int(rng.integers(len(sizes)))]
        k = int(rng.integers(len(xs)))
        b = [float(xs[k] - w / 2), float(ys[k] - h / 2), float(w), float(h)]
        if b[0] < 0 or b[1] < 0 or b[0] + w > cab.shape[1] or b[1] + h > cab.shape[0]:
            continue
        if not qv.audit_random_ok(b, busy[i]):
            continue
        randoms.append({"image_id": i, "box": [round(v, 2) for v in b], "source_id": f"random:{len(randoms)}"})
        busy[i].append(b)
    items = qv.audit_shuffle(merged, randoms, seed=SEED)
    counts = {"plan": N_PLAN, "available_unmatched": avail,
              "picked": {s: sum(1 for p in picked if p["source"] == s) for s in pools}, "random": len(randoms),
              "items_after_merge": len(items), "merged_multi_source": sum(1 for t in merged if len(t["source_ids"]) > 1),
              "images": len({t["image_id"] for t in items}), "seed": SEED, "at": _now()}
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / "audit_items.json").write_text(json.dumps({"counts": counts, "items": items}, ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    (RUNS / "audit_cvat.json").write_text(json.dumps(qv.audit_cvat_view(items), ensure_ascii=False, indent=1), encoding="utf-8")
    RES.mkdir(exist_ok=True)
    (RES / "sample_counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                            newline="\n")
    print(json.dumps(counts, ensure_ascii=False), flush=True)


VERDICT = ["chua_xet", "real_defect", "not_defect", "uncertain"]              # qv.AUDIT_LABELS + mac dinh "chua xet"
REAL_KIND = ["-", "gold_co_box_lech", "loi_chua_ghi"]
TASK = RUNS / "cvat_task.json"


def push():
    """Task CVAT local (org linevue): 1 khung / anh, 1 box `audit` / muc — CHI audit_id + box (khong ten nguon)."""
    import time

    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if TASK.exists():
        raise SystemExit(f"da co task {json.loads(TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    view = json.loads((RUNS / "audit_cvat.json").read_text(encoding="utf-8"))
    if any(set(v) != {"audit_id", "image_id", "box"} for v in view):
        raise SystemExit("audit_cvat.json co truong ngoai audit_id / image_id / box — dung (che nguon)")
    mf = e41.manifest()
    order = sorted({v["image_id"] for v in view})
    frame = {i: k for k, i in enumerate(order)}
    client, org, ver = connect()
    lab = models.PatchedLabelRequest(name="audit", type="rectangle", attributes=[
        models.AttributeRequest(name="audit_id", mutable=False, input_type="text", default_value="", values=[""]),
        models.AttributeRequest(name="verdict", mutable=True, input_type="select", default_value=VERDICT[0], values=VERDICT),
        models.AttributeRequest(name="real_kind", mutable=True, input_type="select", default_value=REAL_KIND[0], values=REAL_KIND)])
    name = f"linevue-exp045-audit-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[lab]), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    L = task.get_labels()[0]
    aid = {a.name: a.id for a in L.attributes}
    shapes = []
    for v in view:
        x, y, w, h = v["box"]
        shapes.append(models.LabeledShapeRequest(type="rectangle", frame=frame[v["image_id"]], label_id=L.id,
                                                 points=[float(x), float(y), float(x + w), float(y + h)], attributes=[
                                                     models.AttributeValRequest(spec_id=aid["audit_id"], value=v["audit_id"]),
                                                     models.AttributeValRequest(spec_id=aid["verdict"], value=VERDICT[0]),
                                                     models.AttributeValRequest(spec_id=aid["real_kind"], value=REAL_KIND[0])]))
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    frames = [f.name for f in task.get_frames_info()]
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_items": len(view), "n_frames": len(order),
           "frame_images": order, "frame_names": frames, "at": _now()}
    TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    RES.mkdir(exist_ok=True)
    (RES / "cvat_task.json").write_text(json.dumps({k: rec[k] for k in ("task_id", "task", "org", "cvat_server", "n_items",
                                                                         "n_frames", "at")}, indent=1) + "\n",
                                        encoding="utf-8", newline="\n")
    print(json.dumps({k: rec[k] for k in ("task_id", "task", "n_items", "n_frames")}), flush=True)


def add_gold():
    """Them box gold v1 (nhan `gold_v1`, mau do, CHI de xem) vao task da co — Andy can thay gold moi chon duoc real_kind
    (gold_co_box_lech / loi_chua_ghi). Chi THEM (action create); khong dung box `audit`. Andy #1491."""
    from cvat_sdk.api_client import models

    from lvl.cvat_client import connect
    t = json.loads(TASK.read_text(encoding="utf-8"))
    if t.get("gold_added"):
        raise SystemExit("gold_v1 da them — khong them lai")
    _, ann, _ = e41.gold_dev()
    frame = {i: k for k, i in enumerate(t["frame_images"])}
    client, _, _ = connect()
    task = client.tasks.retrieve(t["task_id"])
    if "gold_v1" not in {l.name for l in task.get_labels()}:
        task.update(models.PatchedTaskWriteRequest(labels=[models.PatchedLabelRequest(name="gold_v1", type="rectangle",
                                                                                       color="#ff3b30", attributes=[])]))
    L = next(l for l in task.get_labels() if l.name == "gold_v1")
    shapes = [models.LabeledShapeRequest(type="rectangle", frame=frame[a["image_id"]], label_id=L.id,
                                         points=[float(a["bbox"][0]), float(a["bbox"][1]), float(a["bbox"][0] + a["bbox"][2]),
                                                 float(a["bbox"][1] + a["bbox"][3])], attributes=[])
              for a in ann if a["image_id"] in frame]
    from cvat_sdk.core.proxies.annotations import AnnotationUpdateAction
    task.update_annotations(models.PatchedLabeledDataRequest(shapes=shapes), action=AnnotationUpdateAction.CREATE)
    t.update(gold_added=len(shapes), gold_added_at=_now())
    TASK.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"task_id": t["task_id"], "gold_v1_boxes_added": len(shapes)}), flush=True)


def pull():
    """Doc quyet dinh Andy -> runs/LVL-EXP-045/audit_result.json (theo audit_id)."""
    from lvl import stage1
    from lvl.cvat_client import connect
    t = json.loads(TASK.read_text(encoding="utf-8"))
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    res = {}
    for s in got["shapes"]:
        a = s["attributes"]
        if a.get("audit_id"):
            res[a["audit_id"]] = {"verdict": a.get("verdict"), "real_kind": a.get("real_kind")}
    (RUNS / "audit_result.json").write_text(json.dumps({"task_id": t["task_id"], "pulled_at": _now(), "items": res},
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    n = {v: sum(1 for x in res.values() if x["verdict"] == v) for v in VERDICT}
    print(json.dumps({"n": len(res), **n}), flush=True)


def score():
    """P truoc / sau phan xu moi nguon (FID §3.9 F8.4). Truoc = TP / (TP + FP) theo gold v1 @ 0,3. Sau = (TP + 'loi_chua_ghi' uoc
    tren toan bo FP cua nguon) / (TP + FP − 'uncertain' uoc) — nguon lay mau (ban do 30 / 80) quy ti le mau len toan bo FP."""
    from lvl import region_score as rs
    items = {t["audit_id"]: t for t in json.loads((RUNS / "audit_items.json").read_text(encoding="utf-8"))["items"]}
    res = json.loads((RUNS / "audit_result.json").read_text(encoding="utf-8"))["items"]
    todo = [k for k in items if res.get(k, {}).get("verdict") in (None, "chua_xet")]
    if todo:
        raise SystemExit(f"con {len(todo)} muc chua xet — Andy xet het roi pull lai")
    counts = json.loads((RES / "sample_counts.json").read_text(encoding="utf-8"))
    ims, images, _, gold = e41._ladder_ctx()
    gb = {i: [{"bbox": g["bbox"]} for g in v] for i, v in gold.items()}
    bacs = e41._ladder_bacs(ims, images)
    heat = e41._heat_preds(ims)
    full = {"qwen_a11_vote2": bacs["A11_vote2"]["preds"], "gpt_s2": e41._s2_preds(ims),
            "map_top3": {i: e41._nms([p for s in e41.HEAT for p in heat[s][i]], key=lambda p: -p["rank_pct"])[:3] for i in ims}}
    from lvl import qwen_verify as qv
    gold_by = {}
    for i, v in gold.items():
        gold_by[i] = [g["bbox"] for g in v]
    # kiem nhat quan (khong doi nhan Andy): 'loi_chua_ghi' ma box nam trong box gold (IoA >= 0,5) -> do nhay "coi la box lech"
    incons = sorted(k for k, t in items.items() if res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi"
                    and any(qv.ioa(t["box"], g) >= 0.5 for g in gold_by.get(t["image_id"], [])))
    out = {"scored_at": _now(), "sources": {}, "consistency": {
        "loi_chua_ghi_inside_gold_box_ioa_0.5": incons, "n": len(incons),
        "note": "nhan Andy giu nguyen; p_after_sens = coi cac muc nay la gold_co_box_lech"}}
    for src, P in full.items():
        c = rs._counts(P, gb, ims, rs.IOU_MAIN)
        tp, fp = sum(v[0] for v in c.values()), sum(v[1] for v in c.values())
        mine = [res[k] for k, t in items.items() if any(s.startswith(src + ":") for s in t["source_ids"])]
        n = len(mine)
        frac = {v: (sum(1 for x in mine if x["verdict"] == v) / n if n else 0.0) for v in ("real_defect", "not_defect", "uncertain")}
        mine_k = [k for k, t in items.items() if any(s.startswith(src + ":") for s in t["source_ids"])]
        frac_missing = sum(1 for x in mine if x["verdict"] == "real_defect" and x["real_kind"] == "loi_chua_ghi") / n if n else 0.0
        frac_missing_sens = (sum(1 for k in mine_k if res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi"
                                 and k not in incons) / n) if n else 0.0
        add, unc = frac_missing * fp, frac["uncertain"] * fp
        add_s = frac_missing_sens * fp
        out["sources"][src] = {"tp": tp, "fp_gold_v1": fp, "n_audited": n, "picked_of_available": counts["picked"].get(src),
                               "frac": {k: round(v, 4) for k, v in frac.items()}, "frac_loi_chua_ghi": round(frac_missing, 4),
                               "p_before": round(tp / (tp + fp), 4) if tp + fp else None,
                               "p_after": round((tp + add) / (tp + fp - unc), 4) if tp + fp - unc > 0 else None,
                               "p_after_sens": round((tp + add_s) / (tp + fp - unc), 4) if tp + fp - unc > 0 else None,
                               "frac_gold_co_box_lech": round(sum(1 for x in mine if x["real_kind"] == "gold_co_box_lech"
                                                                  and x["verdict"] == "real_defect") / n, 4) if n else 0.0}
    rnd = [res[k] for k, t in items.items() if t["sources"] == ["random"]]
    out["random_baseline_real_defect"] = round(sum(1 for x in rnd if x["verdict"] == "real_defect") / len(rnd), 4) if rnd else None
    e41._write(RES / "f84.json", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "push", "add_gold", "pull", "score"])
    {"sample": sample, "push": push, "add_gold": add_gold, "pull": pull, "score": score}[ap.parse_args().step]()
