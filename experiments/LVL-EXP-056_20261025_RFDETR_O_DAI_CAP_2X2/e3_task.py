"""LVL-EXP-056 E3 (QD 154 / 156 / 157; pipeline_map E3; CA-067) — Andy ra nhap "sai" tren VALID: vet that Andy sot hay khong.
Nguon: du doan VALID da luu `chinh_thuc/preds_{R1-tile,R0-full}_last_valid.json` (checkpoint cuoi, top 10), cham NHU score_valid
(`stage0_e2e.image_counts_k`: bo nhap chi cham vung ignore -> top 10 -> ghep tam 1-1). Ung vien E3 = nhap KHONG ghep VA KHONG cham
box nao cua Andy (vet loi / shadow / ignore) — nhap trung vet da ghep hoac nam tren shadow khong phai "vet sot".
  build : ung vien 2 nhanh -> gop trung (IoU >= 0,3 hoac cham, giu box diem cao) -> cat vung quanh nhap -> runs/LVL-EXP-056/e3/
          (anh cat + e3_build.json: id, anh, box goc, nhanh nao co, o cat). KHONG ghi nhanh vao CVAT (Andy khong biet nguon).
  push  : task CVAT: label `nhap` (rectangle, ket_luan · lop) dat san o moi khung + `vet_da_ve` (box Andy quanh do — chi tham khao)
          thu tu khung xao theo seed -> runs/LVL-EXP-056/e3/e3_cvat_task.json
  pull  : (Andy bao xong, --confirm) -> runs/LVL-EXP-056/e3/e3_result.json (ket luan tung nhap, box anh goc)
  python scripts/run_exp.py LVL-EXP-056 -- python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/e3_task.py build|push|pull [--confirm]"""
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv += [] if "--run" in sys.argv else ["--run", "chinh_thuc"]
sys.path.insert(0, str(HERE))
import exp056 as E  # noqa: E402

from lvl import stage0_e2e as s0  # noqa: E402

ARMS = ("R1-tile", "R0-full")
K = 10
SEED = 20261027
OUT = E.ROOT / "runs" / "LVL-EXP-056" / "e3"
BUILD = OUT / "e3_build.json"
# --v2 (Andy #1997 "hinh kha mo … chinh lai cho ro"): CUNG muc / nhap, vung cat rong hon, phong 2x Lanczos, PNG (khong nen lai),
# ghep canh ban TANG TUONG PHAN (CLAHE + lam net nhe — chi de nhin). Anh goc khach = JPEG nay (clean_map: hardlink) -> khong co
# nguon sac hon. Task 46 (v1) giu nguyen, khong xoa.
V2 = "--v2" in sys.argv
SCALE, GAP = (2, 24) if V2 else (1, 0)
TASK = OUT / ("e3_cvat_task_v2.json" if V2 else "e3_cvat_task.json")
RESULT = OUT / ("e3_result_v2.json" if V2 else "e3_result.json")
# --turn N (Andy #2011): Andy xet lai CUNG task 47 theo QD 158 (bo mold + deposit giua hai soi) -> ket qua luot N rieng, khong ghi de
# luot 1 (e3_result_v2.json = ban sao khoa e3_result_v2_turn1.json)
if "--turn" in sys.argv:
    RESULT = OUT / f"{RESULT.stem}_turn{int(sys.argv[sys.argv.index('--turn') + 1])}.json"
CROPS = OUT / ("crops_v2" if V2 else "crops")
KET_LUAN = ["chua_xet", "vet_that", "khong_phai_vet", "khong_chac"]


def _lop():
    P = E.project()
    return ["chua_chon"] + [c["class_id"] for c in P["classes"]] + [c["class_id"] for c in P["non_defect"]]


def _iou(a, b):
    iw = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = iw * ih
    return i / (a[2] * a[3] + b[2] * b[3] - i) if i > 0 else 0.0


def candidates(pr, gt_boxes):
    """Tai hien image_counts_k (score_valid) -> FP top k khong cham box Andy nao."""
    D = [g for g in gt_boxes if g["kind"] == "defect"]
    N = [g for g in gt_boxes if g["kind"] == "nuisance"]
    I = [g for g in gt_boxes if g["kind"] == "ignore"]
    P = []
    for p in s0._valid(pr):
        hd = any(s0.touch(p["box"], g["bbox"]) for g in D)
        if not hd and any(s0.touch(p["box"], g["bbox"]) for g in I) and not any(s0.touch(p["box"], g["bbox"]) for g in N):
            continue
        P.append(p)
    P = P[:K]
    hit = {a for a, _ in s0.one_to_one(P, D)}
    fp = [P[a] for a in range(len(P)) if a not in hit]
    free = [p for p in fp if not any(s0.touch(p["box"], g["bbox"]) for g in gt_boxes)]
    return fp, free


def crop_window(box, W, H, minside=320):
    x, y, w, h = box
    px, py = max(64.0, 0.75 * w), max(64.0, 0.75 * h)
    x0, y0, x1, y1 = x - px, y - py, x + w + px, y + h + py
    for lo_i, hi_i, lim in ((0, 2, W), (1, 3, H)):
        c = [x0, y0, x1, y1]
        if c[hi_i] - c[lo_i] < minside:
            mid = (c[lo_i] + c[hi_i]) / 2
            c[lo_i], c[hi_i] = mid - minside / 2, mid + minside / 2
        x0, y0, x1, y1 = c
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    return [x0, y0, min(W, int(x1)), min(H, int(y1))]


def build():
    from PIL import Image
    if BUILD.exists():
        raise SystemExit(f"DA CO {BUILD.relative_to(E.ROOT)} — khong dung lai (xoa = Andy quyet)")
    v, lab, mf = E.valid(), E.labels(), E.manifest()
    gt = E.gt_of(v["valid"], lab)
    stat, items = {}, []
    for a in ARMS:
        pr = E._read(E.RUNS / f"preds_{a}_last_valid.json")["preds"]
        n_fp = n_free = 0
        for i in gt["images"]:
            fp, free = candidates(pr.get(i, []), gt["boxes"][i])
            n_fp += len(fp)
            n_free += len(free)
            items += [{"image_id": i, "box": [float(x) for x in p["box"]], "score": float(p["score"]), "arm": a} for p in free]
        stat[a] = {"fp_top10": n_fp, "khong_cham_box_andy": n_free}
    merged = []                                                   # gop trung giua 2 nhanh (cung anh, IoU >= 0,3 hoac cham)
    for it in sorted(items, key=lambda t: (t["image_id"], -t["score"])):
        m = next((x for x in merged if x["image_id"] == it["image_id"] and
                  (_iou(x["box"], it["box"]) >= 0.3 or s0.touch(x["box"], it["box"]))), None)
        if m:
            m["arms"] = sorted(set(m["arms"]) | {it["arm"]})
        else:
            merged.append({**{k: it[k] for k in ("image_id", "box", "score")}, "arms": [it["arm"]]})
    (OUT / "crops").mkdir(parents=True, exist_ok=True)
    cur = im = None
    for n, m in enumerate(merged):
        m["id"] = f"e3_{n:03d}"
        if m["image_id"] != cur:
            cur = m["image_id"]
            im = Image.open(E.ROOT / E.C["data"]["root"] / mf[cur]["path"]).convert("RGB")
        m["crop"] = crop_window(m["box"], *im.size)
        m["crop_path"] = str((OUT / "crops" / f"{m['id']}.jpg").relative_to(E.ROOT))
        im.crop(tuple(m["crop"])).save(E.ROOT / m["crop_path"], "JPEG", quality=95)
        x0, y0, x1, y1 = m["crop"]
        m["andy_in_crop"] = [{**{k: g[k] for k in ("lop", "kind")}, "bbox": g["bbox"]} for g in gt["boxes"][cur]
                             if g["bbox"][0] < x1 and g["bbox"][0] + g["bbox"][2] > x0 and g["bbox"][1] < y1 and g["bbox"][1] + g["bbox"][3] > y0]
    rec = {"at": E._now(), "nguon": {a: f"runs/LVL-EXP-056/chinh_thuc/preds_{a}_last_valid.json" for a in ARMS},
           "luat": "FP top 10 nhu score_valid (image_counts_k) va KHONG cham box Andy nao; gop 2 nhanh IoU >= 0,3 hoac cham",
           "valid_sha256": E.C["valid"]["sha256"], "theo_nhanh": stat, "n_muc": len(merged),
           "theo_nhanh_sau_gop": dict(Counter("+".join(m["arms"]) for m in merged)),
           "theo_video": dict(Counter(v["units"][m["image_id"]] for m in merged)), "items": merged}
    OUT.mkdir(parents=True, exist_ok=True)
    BUILD.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("theo_nhanh", "n_muc", "theo_nhanh_sau_gop", "theo_video")}, ensure_ascii=False))


def build_v2():
    """Anh khung v2: [goc phong 2x | tang tuong phan phong 2x]. Shape CVAT dat tren nua TRAI (toa do x SCALE); nua phai ve san
    vien do (nhap) + xanh la (box Andy) de doi chieu. Ra crops_v2/<id>.png + them `crop_v2` vao tung muc (file rieng)."""
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw
    b = json.loads(BUILD.read_text(encoding="utf-8"))
    mf = E.manifest()
    CROPS.mkdir(parents=True, exist_ok=True)
    meta = {}
    cur = arr = None
    for m in b["items"]:
        if m["image_id"] != cur:
            cur = m["image_id"]
            arr = np.asarray(Image.open(E.ROOT / E.C["data"]["root"] / mf[cur]["path"]).convert("RGB"))
        H, W = arr.shape[:2]
        x, y, w, h = m["box"]
        px, py = max(96.0, 1.0 * w), max(96.0, 1.0 * h)
        c = crop_window([x - px + 64, y - py + 64, w + 2 * px - 128, h + 2 * py - 128], W, H, minside=448)
        sub = arr[c[1]:c[3], c[0]:c[2]]
        big = cv2.resize(sub, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_LANCZOS4)
        lab = cv2.cvtColor(big, cv2.COLOR_RGB2LAB)
        lab[..., 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[..., 0])
        enh = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        enh = cv2.addWeighted(enh, 1.5, cv2.GaussianBlur(enh, (0, 0), 2.0), -0.5, 0)
        hh, ww = big.shape[:2]
        canvas = Image.new("RGB", (2 * ww + GAP, hh + 28), "white")
        canvas.paste(Image.fromarray(big), (0, 28))
        canvas.paste(Image.fromarray(enh), (ww + GAP, 28))
        d = ImageDraw.Draw(canvas)
        d.text((4, 6), "GOC (phong 2x) - sua / ket luan o ben nay", fill="black")
        d.text((ww + GAP + 4, 6), "TANG TUONG PHAN - chi de nhin (co the tao van gia)", fill="black")
        off = ww + GAP
        for g in m["andy_in_crop"]:
            gx, gy, gw, gh = g["bbox"]
            d.rectangle([off + (gx - c[0]) * SCALE, 28 + (gy - c[1]) * SCALE, off + (gx - c[0] + gw) * SCALE, 28 + (gy - c[1] + gh) * SCALE],
                        outline=(0, 200, 0), width=2)
        d.rectangle([off + (x - c[0]) * SCALE, 28 + (y - c[1]) * SCALE, off + (x - c[0] + w) * SCALE, 28 + (y - c[1] + h) * SCALE],
                    outline=(255, 0, 0), width=2)
        p = CROPS / f"{m['id']}.png"
        canvas.save(p)
        meta[m["id"]] = {"crop": c, "png": str(p.relative_to(E.ROOT)), "top": 28}
    (OUT / "e3_build_v2.json").write_text(json.dumps({"at": E._now(), "scale": SCALE, "gap": GAP, "items": meta,
                                                       "ghi_chu": "nguon = JPEG goc khach (hardlink), khong co ban sac hon"},
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"v2: {len(meta)} anh -> {CROPS.relative_to(E.ROOT)}")


def _geo(i, by):
    """(x0, y0, top, scale) cua khung i trong anh CVAT (v1: o cat · v2: nua trai anh ghep)."""
    if V2:
        g = json.loads((OUT / "e3_build_v2.json").read_text(encoding="utf-8"))["items"][i]
        return g["crop"][0], g["crop"][1], g["top"], SCALE
    return by[i]["crop"][0], by[i]["crop"][1], 0, 1


def push():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if TASK.exists():
        raise SystemExit(f"da co task {json.loads(TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    b = json.loads(BUILD.read_text(encoding="utf-8"))
    items = b["items"]
    order = [m["id"] for m in items]
    random.Random(SEED).shuffle(order)
    by = {m["id"]: m for m in items}
    LOP = _lop()
    client, org, ver = connect()
    attrs = [("ket_luan", "select", KET_LUAN, "chua_xet"), ("lop", "select", LOP, "chua_chon")]
    nhap = models.PatchedLabelRequest(name="nhap", type="rectangle", attributes=[
        models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=d, values=v) for n, t, v, d in attrs])
    ref = models.PatchedLabelRequest(name="vet_da_ve", type="rectangle")
    name = f"linevue-e3-ra-fp-valid-{'v2-' if V2 else ''}{time.strftime('%Y%m%d-%H%M%S')}"
    if V2:
        v2 = json.loads((OUT / "e3_build_v2.json").read_text(encoding="utf-8"))["items"]
        res = [str(E.ROOT / v2[i]["png"]) for i in order]
    else:
        res = [str(E.ROOT / by[i]["crop_path"]) for i in order]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[nhap, ref]), resource_type=ResourceType.LOCAL,
                                         resources=res, data_params={"image_quality": 100, "sorting_method": "predefined"})
    L = {l.name: l for l in task.get_labels()}
    aid = {a.name: a.id for a in L["nhap"].attributes}
    shapes = []

    def pts(bx, x0, y0, top, s):
        x, y, w, h = bx
        return [(x - x0) * s, top + (y - y0) * s, (x - x0 + w) * s, top + (y - y0 + h) * s]
    for f, i in enumerate(order):
        m = by[i]
        x0, y0, top, s = _geo(i, by)
        shapes.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=L["nhap"].id,
                                                 points=pts(m["box"], x0, y0, top, s), attributes=[
                                                     models.AttributeValRequest(spec_id=aid["ket_luan"], value="chua_xet"),
                                                     models.AttributeValRequest(spec_id=aid["lop"], value="chua_chon")]))
        for g in m["andy_in_crop"]:
            shapes.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=L["vet_da_ve"].id,
                                                     points=pts(g["bbox"], x0, y0, top, s)))
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    n_nhap = sum(1 for s in task.get_annotations().shapes if s.label_id == L["nhap"].id)
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(order), "frame_items": order,
           "n_nhap_dat": n_nhap, "seed_thu_tu": SEED, "ket_luan": KET_LUAN, "lop": LOP, "an_nguon": True, "at": E._now(),
           "build_at": b["at"], "exp": "LVL-EXP-056 E3 (QD 154 / 156 / 157)"}
    TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if n_nhap != len(order):
        raise SystemExit(f"task {task.id}: {n_nhap} nhap != {len(order)} khung — kiem lai")
    print(json.dumps({x: rec[x] for x in ("task_id", "task", "n_frames", "n_nhap_dat")}), flush=True)


def pull():
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao xong task)")
    t = json.loads(TASK.read_text(encoding="utf-8"))
    by = {m["id"]: m for m in json.loads(BUILD.read_text(encoding="utf-8"))["items"]}
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    res = {i: {"ket_luan": "mat_nhap"} for i in t["frame_items"]}             # Andy xoa nhap -> ghi ro, khong doan
    by_f = {}
    for s in got["shapes"]:
        if s["label"] == "nhap":
            by_f.setdefault(s["frame"], []).append(s)
    for f, L in by_f.items():                         # Andy #1998: co the ve THEM `nhap` cho vet moi -> khong ghi de ket luan
        i = t["frame_items"][f]
        x0, y0, top, sc = _geo(i, by)
        boxes = []
        for s in L:
            a, b_, c, d = s["points"]
            boxes.append({"ket_luan": s["attributes"]["ket_luan"], "lop": s["attributes"]["lop"],
                          "box_goc": [min(a, c) / sc + x0, (min(b_, d) - top) / sc + y0, abs(c - a) / sc, abs(d - b_) / sc]})
        k = max(range(len(boxes)), key=lambda j: (_iou(boxes[j]["box_goc"], by[i]["box"]), -j))   # khung goc = gan nhap nhat
        for bx in boxes:                              # Andy #1999 (e3_011): keo nhap len vet DA CO box vang (ve thieu / lech)
            bx["trung_box_andy"] = [{"lop": g["lop"], "bbox": g["bbox"]} for g in by[i]["andy_in_crop"] if g["kind"] == "defect"
                                    and (_iou(bx["box_goc"], g["bbox"]) >= 0.1 or s0.touch(bx["box_goc"], g["bbox"]))]
        # vet_that + trung_box_andy -> VALID v2 THAY box cu bang box Andy vua sua (khong dem thanh 2 vet) — xu ly o buoc lam VALID v2
        res[i] = {**boxes[k], "vet_moi": [b for j, b in enumerate(boxes) if j != k]}
    out = {"pulled_at": E._now(), "task_id": t["task_id"], "n": len(res), "theo_ket_luan": dict(Counter(r["ket_luan"] for r in res.values())),
           "vet_that_theo_lop": dict(Counter(r.get("lop") for r in res.values() if r["ket_luan"] == "vet_that")),
           "n_vet_moi_ve_them": sum(len(r.get("vet_moi", [])) for r in res.values()),
           "n_sua_box_cu": sum(1 for r in res.values() if r["ket_luan"] == "vet_that" and r.get("trung_box_andy")),
           "items": {i: {**r, "image_id": by[i]["image_id"], "arms": by[i]["arms"], "box_nhap": by[i]["box"]} for i, r in res.items()}}
    if RESULT.exists():
        raise SystemExit(f"DA CO {RESULT.relative_to(E.ROOT)} — khong ghi de (ban moi + ly do)")
    RESULT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("n", "theo_ket_luan", "vet_that_theo_lop")}, ensure_ascii=False))
    if out["theo_ket_luan"].get("chua_xet"):
        print(f"CANH BAO: {out['theo_ket_luan']['chua_xet']} nhap chua chon ket_luan")


if __name__ == "__main__":
    {"build": build, "build_v2": build_v2, "push": push, "pull": pull}[sys.argv[1]]()
