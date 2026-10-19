"""LVL-EXP-036 — prompt theo cach tu duy Andy (#1020 / #1026 / #1028): Qwen3-VL-4B tim loi (box) + goi ten, KHONG hoi theo lop
-> SAM 3 box -> mask -> day len CVAT (box Qwen + mask SAM 3 + ten) cho Andy xem / sua, nhu P10c / b001.
  python scripts/run_exp.py LVL-EXP-036 -- python experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/exp036.py [--step qwen|sam|cvat|all]
Ghi dan runs/LVL-EXP-036/ (chay tiep khi dut). Chi train_dev LineVue — khong mo test / hold / 50 anh ban giao (QD 65).
@req SRS-CS-005 SRS-P1-002 D-06"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import vlm_run  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-036"
RES = HERE / "results"


def items():
    rows = {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
            if r.get("role") == C["data"]["role"]}
    ids = [s.strip() for s in (ROOT / C["data"]["sample_from"]).read_text(encoding="utf-8").splitlines() if s.strip()]
    hand = ROOT / "projects/linevue/handover/handover50_v1.json"
    banned = {i["image_id"] for i in json.loads(hand.read_text(encoding="utf-8"))["items"]} if hand.exists() else set()
    out, n = [], {"anomaly": 0, "good": 0}
    for i in ids:
        r = rows.get(i)
        if r is None or i in banned:
            raise SystemExit(f"{i}: khong thuoc {C['data']['role']} hoac nam trong 50 anh ban giao — dung")
        if n[r["label"]] < C["data"]["n_per_label"]:
            out.append(r)
            n[r["label"]] += 1
    return out


def _jl(p):
    return {json.loads(x)["image_id"]: json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()} if p.exists() else {}


def names(raw):
    s, e = raw.find("["), raw.rfind("]") + 1
    try:
        its = json.loads(raw[s:e]) if 0 <= s < e else []
    except Exception:
        return None
    return [str(it.get("label", "")).strip() for it in its if isinstance(it, dict) and it.get("bbox_2d")]


def step_qwen(its):
    out = RUNS / "qwen.jsonl"
    done = _jl(out)
    todo = [r for r in its if r["image_id"] not in done]
    if not todo:
        return
    model, proc, load_s = vlm_run.load(C, C["models"][0]["key"])
    text = " ".join(C["prompt"]["text"].split())
    try:
        with out.open("a", encoding="utf-8") as fh:
            for k, r in enumerate(todo):
                rec = vlm_run.ask(model, proc, ROOT / C["data"]["root"] / r["path"], text, C["generation"])
                boxes = vlm_run.parse(rec, C["scale"])
                nm = names(rec["raw"])
                rec.update(image_id=r["image_id"], label_khach=r["label"], path=r["path"], load_sec=round(load_s, 1),
                           boxes_xywh=None if boxes is None else [[round(v, 1) for v in b] for b in boxes],
                           names=nm if (nm is not None and boxes is not None and len(nm) == len(boxes)) else nm)
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"({k + 1}/{len(todo)}) {r['image_id'][-28:]} {r['label']:<7} {rec['sec']}s {rec['vram_peak_mb']}MB "
                      f"boxes={len(boxes or [])} names={nm}", flush=True)
    finally:
        del model, proc
        vlm_run.release()


def step_sam(its):
    import numpy as np
    from PIL import Image

    from lvl import sam3_run
    from lvl.geometry import encode_rle
    q = _jl(RUNS / "qwen.jsonl")
    out = RUNS / "sam.jsonl"
    done = _jl(out)
    todo = [r for r in its if r["image_id"] not in done]
    if not todo:
        return
    seg = sam3_run.build(C["segmenter"])
    seg.load()
    with out.open("a", encoding="utf-8") as fh:
        for r in todo:
            qq = q[r["image_id"]]
            img = Image.open(ROOT / C["data"]["root"] / r["path"]).convert("RGB")
            W, H = img.size
            dets = []
            for j, b in enumerate(qq.get("boxes_xywh") or []):
                x, y, w, h = b
                if w <= 0 or h <= 0:
                    continue
                o = seg.segment(img, [{"type": "box", "xyxy": [x, y, x + w, y + h]}])[0]
                m = np.asarray(o["mask"], bool)
                nm = (qq.get("names") or [])
                dets.append({"box_xywh": b, "name": nm[j] if j < len(nm) else "", "mask_rle": encode_rle(m) if m.any() else None,
                             "sam3_score": round(float(o["scores"][o["chosen_index"]]), 4), "mask_frac": round(float(m.mean()), 4)})
            fh.write(json.dumps({"image_id": r["image_id"], "size": [W, H], "dets": dets}, ensure_ascii=False) + "\n")
            fh.flush()
            print(f"SAM {r['image_id'][-28:]} {len(dets)} mask", flush=True)


def step_cvat(its):
    """Task CVAT: anh goc + rectangle `qwen_box` (Qwen) + mask `defect_mask` (SAM 3), ca hai mang ten_qwen. Khong tao lai."""
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    from lvl.stage1 import cvat_mask_points
    rec_p = RUNS / "cvat_task.json"
    if rec_p.exists():
        print("task da tao:", json.loads(rec_p.read_text(encoding="utf-8")))
        return
    s = _jl(RUNS / "sam.jsonl")
    client, org, ver = connect()
    order = sorted(its, key=lambda r: r["image_id"])
    attrs = [models.AttributeRequest(name="ten_qwen", mutable=True, input_type="text", default_value="", values=[""])]
    labs = [models.PatchedLabelRequest(name=C["cvat"]["labels"]["box"], type="rectangle", attributes=attrs),
            models.PatchedLabelRequest(name=C["cvat"]["labels"]["mask"], type="any", attributes=attrs)]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=C["cvat"]["task_name"], labels=labs),
                                         resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / C["data"]["root"] / r["path"]) for r in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    lab = {l.name: l for l in task.get_labels()}
    aid = {n: {a.name: a.id for a in lab[n].attributes} for n in lab}
    shapes = []
    for f, r in enumerate(order):
        for d in s[r["image_id"]]["dets"]:
            x, y, w, h = d["box_xywh"]
            nb, nm = C["cvat"]["labels"]["box"], C["cvat"]["labels"]["mask"]
            shapes.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=lab[nb].id, points=[x, y, x + w, y + h],
                                                     attributes=[models.AttributeValRequest(spec_id=aid[nb]["ten_qwen"], value=d["name"])]))
            if d["mask_rle"]:
                shapes.append(models.LabeledShapeRequest(type="mask", frame=f, label_id=lab[nm].id,
                                                         points=cvat_mask_points(decode_rle(d["mask_rle"])),
                                                         attributes=[models.AttributeValRequest(spec_id=aid[nm]["ten_qwen"], value=d["name"])]))
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    rec = {"task_id": task.id, "task_name": task.name, "org": org, "server_version": ver, "n_frames": len(order),
           "frames": [r["image_id"] for r in order], "n_shapes": len(shapes)}
    rec_p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CVAT:", rec)


def summary(its):
    q, s = _jl(RUNS / "qwen.jsonl"), _jl(RUNS / "sam.jsonl")
    rows = []
    for r in its:
        qq, ss = q.get(r["image_id"], {}), s.get(r["image_id"], {"dets": []})
        rows.append({"image_id": r["image_id"], "label_khach": r["label"], "unreadable": qq.get("boxes_xywh") is None,
                     "n_boxes": len(qq.get("boxes_xywh") or []), "names": [d["name"] for d in ss["dets"]],
                     "mask_frac": [d["mask_frac"] for d in ss["dets"]], "sec": qq.get("sec"), "vram_peak_mb": qq.get("vram_peak_mb")})
    flag = lambda r: r["n_boxes"] > 0                                       # noqa: E731
    tp = sum(flag(r) and r["label_khach"] == "anomaly" for r in rows)
    fp = sum(flag(r) and r["label_khach"] == "good" for r in rows)
    fn = sum((not flag(r)) and r["label_khach"] == "anomaly" for r in rows)
    tn = sum((not flag(r)) and r["label_khach"] == "good" for r in rows)
    from collections import Counter
    res = {"n": len(rows), "cap_anh_theo_nhan_khach": {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
                                                       "P": round(tp / (tp + fp), 3) if tp + fp else None,
                                                       "R": round(tp / (tp + fn), 3) if tp + fn else None},
           "unreadable": sum(r["unreadable"] for r in rows),
           "ten_qwen_top": Counter(n.lower() for r in rows for n in r["names"]).most_common(15), "rows": rows}
    RES.mkdir(exist_ok=True)
    (RES / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", default="all", choices=["qwen", "sam", "cvat", "summary", "all"])
    a = ap.parse_args()
    RUNS.mkdir(parents=True, exist_ok=True)
    its = items()
    print(f"{len(its)} anh: {sum(r['label'] == 'anomaly' for r in its)} anomaly / {sum(r['label'] == 'good' for r in its)} good", flush=True)
    for name, fn in (("qwen", step_qwen), ("sam", step_sam), ("summary", summary), ("cvat", step_cvat)):
        if a.step in (name, "all"):
            fn(its)


if __name__ == "__main__":
    main()
