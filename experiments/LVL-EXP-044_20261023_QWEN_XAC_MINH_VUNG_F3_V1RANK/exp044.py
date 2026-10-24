"""LVL-EXP-044 — FID-017 v1.2 §3.9 F8.1 (luat o FID): Qwen xac minh vung tren de xuat ban do F3 (EXP-046 cau hinh chon),
luat V1-rank ghi truoc. Lan nay CHI gold v1 dev (F8.5 chua co) -> "dev gold v1 lan N", khong ket luan.
  qwen_gpu : K-81b tai lap s tren 20 o Q0 -> Qwen NF4 1 forward / de xuat (top 10 / anh) -> runs/LVL-EXP-044/qwen.jsonl
  score    : map_top3 vs v1rank_top3 (chinh) + K = 5 + cong s >= t + chi s -> decide_cascade -> results/f81.json + f81.md
  python scripts/run_exp.py LVL-EXP-044 -- python experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/exp044.py <buoc>"""
import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-044"
RES = HERE / "results"
PROPS = ROOT / "runs" / "LVL-EXP-046" / "proposals_S4_two_tier_nolf.json"
OUT = RUNS / "qwen.jsonl"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _props():
    d = json.loads(PROPS.read_text(encoding="utf-8"))
    return d["config"], d["proposals"]


def qwen_gpu():
    from PIL import Image

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    cfg, P = _props()
    mf = e41.manifest()
    q0 = json.loads((e41.RUNS / e41.Q0_ITEMS).read_text(encoding="utf-8"))["items"][:20]
    old = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q0Q) if r["variant"] == "M" and e41._qnorm(r.get("quant")) == "nf4"}
    done = {r["key"] for r in e41._jl(OUT)}
    model, proc, load_s = vlm_run.load(e41.C, e41.C["models"][0]["key"])
    text = e41.Q0_PROMPTS["M"]

    def s_of(im, it):
        lp, _, sec = e41._yesno_fast(model, proc, e41._q0_image(im, it, "M"), text)
        ly = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["yes"]))
        ln = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["no"]))
        return qv.yes_no_score(ly, ln), sec
    try:
        rep = []
        for it in q0:                                                  # K-81b
            im = Image.open(ROOT / e41.C["data"]["root"] / mf[it["image_id"]]["path"]).convert("RGB")
            rep.append(abs(s_of(im, it)[0] - old[it["key"]]))
        k81b = {"n": len(rep), "max_abs": round(max(rep), 6), "pass": max(rep) <= 1e-3}
        print("K-81b", k81b, flush=True)
        RES.mkdir(exist_ok=True)
        (RES / "k81b.json").write_text(json.dumps(k81b) + "\n", encoding="utf-8", newline="\n")
        if not k81b["pass"]:
            raise SystemExit("K-81b FAIL: s khong tai lap — dung")
        RUNS.mkdir(parents=True, exist_ok=True)
        with OUT.open("a", encoding="utf-8") as fh:
            for i, L in P.items():
                im = Image.open(ROOT / e41.C["data"]["root"] / mf[i]["path"]).convert("RGB")
                W, H = im.size
                for k, p in enumerate(L):
                    key = f"{i}:{k}"
                    if key in done or p["box"][2] <= 0 or p["box"][3] <= 0:
                        continue
                    it = {"box": p["box"], "crop": list(qv.square_crop(p["box"], W, H, mult=4.0, lo=128, hi=640))}
                    s, sec = s_of(im, it)
                    fh.write(json.dumps({"key": key, "image_id": i, "rank": k, "box": p["box"], "map_score": p["score"],
                                         "map_rank_pct": p["rank_pct"], "s": s, "sec": sec, "quant": "nf4",
                                         "model": e41.C["models"][0]["hf_id"], "prompt_sha256": e41._sha(text),
                                         "proposals": str(PROPS.relative_to(ROOT)), "map_config": cfg, "at": _now()},
                                        ensure_ascii=False) + "\n")
                    fh.flush()
    finally:
        del model, proc
        vlm_run.release()
    print("qwen_gpu xong", flush=True)


def score():
    import statistics

    import numpy as np

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    cfg_name, P = _props()
    ims, images, units, gold = e41._ladder_ctx()
    gb = {i: [{"bbox": g["bbox"], "class_id": g["class_id"]} for g in v] for i, v in gold.items()}
    rows = {r["key"]: r for r in e41._jl(OUT)}
    need = [f"{i}:{k}" for i, L in P.items() for k, p in enumerate(L) if p["box"][2] > 0 and p["box"][3] > 0]
    if any(k not in rows for k in need):
        raise SystemExit(f"thieu {sum(k not in rows for k in need)} o — chay qwen_gpu")
    allr = [rows[k] for k in need]
    srt = sorted(r["s"] for r in allr)
    srank = {r["key"]: float(np.searchsorted(srt, r["s"], side="right")) / len(srt) for r in allr}
    t = statistics.median(srt) if srt else 0.0

    def lst(i):
        return [{**p, "class_id": "_region", "s": rows[f"{i}:{k}"]["s"], "s_rank": srank[f"{i}:{k}"],
                 "v1": (p["rank_pct"] + srank[f"{i}:{k}"]) / 2} for k, p in enumerate(P.get(i, []))
                if f"{i}:{k}" in rows]
    cfg = {}
    for K in (3, 5):
        cfg[f"map_top{K}"] = {i: lst(i)[:K] for i in ims}
        cfg[f"v1rank_top{K}"] = {i: sorted(lst(i), key=lambda p: -p["v1"])[:K] for i in ims}
    cfg["gate_s_t_top3"] = {i: sorted([p for p in lst(i) if p["s"] >= t], key=lambda p: -p["s"])[:3] for i in ims}
    cfg["s_only_top3"] = {i: sorted(lst(i), key=lambda p: -p["s"])[:3] for i in ims}
    good = [i for i in ims if str(images[i]).lower() == "good"]
    res = {}
    for n, Pc in cfg.items():
        r = e41._prf(Pc, gb, ims)
        r["fp_on_good_images"] = sum(len(Pc.get(i, [])) for i in good)
        res[n] = r
    pairs = {"K3 (CHINH)": ("map_top3", "v1rank_top3"), "K5": ("map_top5", "v1rank_top5"),
             "gate_s_t": ("map_top3", "gate_s_t_top3"), "s_only": ("map_top3", "s_only_top3")}
    dec = {}
    for nm, (a, b) in pairs.items():
        d = e41._paired_delta(cfg[a], cfg[b], gb, ims, units)
        dec[nm] = {**d, "decision": qv.decide_cascade(d["dP"]["obs"], d["dP"]["ci95"], d["dF1"]["ci95"])}
    items_u, items_map, items_v1 = [], [], []
    for i in ims:
        L = lst(i)
        m = {a for a, _, _ in rs._match(L, gb.get(i, []), rs.IOU_MAIN)}
        items_u += [(units[i], int(k in m), p["s"]) for k, p in enumerate(L)]
        items_map += [(units[i], int(k in m), p["rank_pct"]) for k, p in enumerate(L)]
        items_v1 += [(units[i], int(k in m), p["v1"]) for k, p in enumerate(L)]
    ranking = {"map_score": qv.auroc_ci(items_map, seed=44), "map_plus_qwen_v1": qv.auroc_ci(items_v1, seed=44),
               "delta_v1_minus_map": qv.auroc_delta_ci(dict(enumerate(items_map)), dict(enumerate(items_v1)), seed=44),
               "delta_qwen_minus_map": qv.auroc_delta_ci(dict(enumerate(items_map)), dict(enumerate(items_u)), seed=44)}
    lost = {}
    for i in ims:
        Gm = {j for _, j, _ in rs._match(cfg["map_top3"][i], gb.get(i, []), rs.IOU_MAIN)}
        Gq = {j for _, j, _ in rs._match(cfg["v1rank_top3"][i], gb.get(i, []), rs.IOU_MAIN)}
        for j in Gm - Gq:
            lost[gb[i][j]["class_id"]] = lost.get(gb[i][j]["class_id"], 0) + 1
    secs = sorted(r["sec"] for r in allr)
    out = {"scored_at": _now(), "map_config": cfg_name, "tap": "gold v1 dev (F8.5 CHUA CO) — KHONG ket luan (EXP-044 §0)",
           "n_proposals": len(allr), "images_with_proposals": sum(1 for i in ims if P.get(i)),
           "t_median_s": round(t, 6), "configs": res, "pairs": dec, "decision_main_dev": dec["K3 (CHINH)"]["decision"],
           "auroc_s_on_proposals": qv.auroc_ci(items_u, seed=44) if len({y for _, y, _ in items_u}) == 2 else None,
           "ranking_auroc_on_proposals": ranking, "gold_lost_v1rank_vs_map_K3": lost, "sec_per_crop_median": secs[len(secs) // 2] if secs else None}
    e41._write(RES / "f81.json", out)
    L = [f"Bản đồ: {cfg_name} · {len(allr)} đề xuất / {out['images_with_proposals']} ảnh · t = {out['t_median_s']}",
         "| Cấu hình | Nháp | TP | P | R | F1 | Nháp / 5 Good |", "|---|---|---|---|---|---|---|"]
    L += [f"| {n} | {r['n']} | {r['tp']} | {r['p']} | {r['r']} | {r['f1']} | {r['fp_on_good_images']} |" for n, r in res.items()]
    L += ["", "| Cặp | ΔP [KTC] | ΔR [KTC] | ΔF1 [KTC] | Quyết (dev) |", "|---|---|---|---|---|"]
    L += [f"| {n} | {d['dP']['obs']} {d['dP']['ci95']} | {d['dR']['obs']} {d['dR']['ci95']} | {d['dF1']['obs']} {d['dF1']['ci95']} | "
          f"{d['decision']} |" for n, d in dec.items()]
    L += ["", f"AUROC s trên đề xuất: {out['auroc_s_on_proposals']} · vết mất (V1-rank so bản đồ, K = 3): {lost}",
          f"AUROC xếp hạng trên {len(allr)} đề xuất: map {ranking['map_score']['auroc']} {ranking['map_score']['ci95']} · "
          f"map + Qwen (V1) {ranking['map_plus_qwen_v1']['auroc']} {ranking['map_plus_qwen_v1']['ci95']} · "
          f"Δ(V1 − map) {ranking['delta_v1_minus_map']} · Δ(Qwen − map) {ranking['delta_qwen_minus_map']}"]
    (RES / "f81.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L), flush=True)


# ------------------------------------------------------------------ F8.5 dev moi (README §6 Q2 + K-81c; Andy #1522)
F85_N = {"anomaly": 20, "good": 10}       # 30 anh (FID §3.9 F8.5: 20–30); nhan khach chi de phan tang, khong phai gold
F85_SEED = 20261023
F85_DHASH = 6                             # K-81c: khong gan trung (dHash <= 6) voi vai tro khac
F85_SEL = RUNS / "f85_select.json"
F85_TASK = RUNS / "f85_cvat_task.json"
F85_CLASSES = ["bent strand", "broken strand", "crushed", "deposit", "long scratch", "spaced strand", "welded strand", "other"]
F85_GRADES = ["-", "light", "important", "partial", "complete", "extracted", "superficial", "deep"]     # Table S1 (DEC-001 C6)
F85_SURE = ["sure", "unsure"]                                                                       # FID-008 v1.3 Q21


def f85_select():
    """Chon anh F8.5 tu `hold` (phep chia v4): khac `group_id` voi moi vai tro khac + khong cap dHash <= 6 voi
    train_fit / train_dev (gom gold_dev, kho anh lanh B0) / test (gold_final) + khong gan trung nhau; 1 anh / nhom;
    phan tang theo `run` (vong tron run, seed co dinh). Ghi so vai tro gold_dev (gold_version f85_v1) -> ra khoi hold."""
    import random

    from lvl import split_audit as sa
    if F85_SEL.exists():
        raise SystemExit("da chon F8.5 — khong chon lai (doc runs/LVL-EXP-044/f85_select.json)")
    mf = e41.manifest()
    rec = list(mf.values())
    other = [r for r in rec if r["role"] in ("train_fit", "train_dev", "test")]
    other_groups = {r["group_id"] for r in other}
    hold = [r for r in rec if r["role"] == "hold"]
    cand, why = [], {"same_group": 0, "near_dhash": 0}
    for r in hold:
        if r["group_id"] in other_groups:
            why["same_group"] += 1
            continue
        if any(sa.hamming(r["dhash"], o["dhash"]) <= F85_DHASH for o in other):
            why["near_dhash"] += 1
            continue
        cand.append(r)
    rng = random.Random(F85_SEED)
    picked = []
    for lab, n in F85_N.items():
        by_run = {}
        for r in sorted(cand, key=lambda r: r["image_id"]):
            if r["label"] == lab:
                by_run.setdefault(r["run"], []).append(r)
        for v in by_run.values():
            rng.shuffle(v)
        runs = sorted(by_run)
        rng.shuffle(runs)
        got = []
        while len(got) < n and any(by_run.values()):
            for run in runs:
                while by_run[run]:
                    r = by_run[run].pop()
                    if r["group_id"] in {p["group_id"] for p in picked + got}:
                        continue
                    if any(sa.hamming(r["dhash"], p["dhash"]) <= F85_DHASH for p in picked + got):
                        continue
                    got.append(r)
                    break
                if len(got) >= n:
                    break
        picked += got
    ids = sorted(r["image_id"] for r in picked)
    from lvl.pipeline import open_project
    pl = open_project(e41.C["project"])
    led = pl.set_roles("gold_dev", "f85_v1", {i: mf[i]["sha256"] for i in ids}, {i: mf[i]["physical_unit_id"] for i in ids},
                       e41.C["by"], "F8.5 dev moi (FID-017 §3.9) — ra khoi hold; ve mu theo DEC-001; SPLIT_UNVERIFIED (Andy #1522)",
                       split_version=e41.C["data"]["split_version"])
    out = {"at": _now(), "seed": F85_SEED, "plan": F85_N, "dhash_thr": F85_DHASH, "hold": len(hold), "excluded": why,
           "candidates": len(cand), "candidates_by_label": {l: sum(1 for r in cand if r["label"] == l) for l in F85_N},
           "picked": len(ids), "picked_by_label": {l: sum(1 for r in picked if r["label"] == l) for l in F85_N},
           "picked_by_run": {k: sum(1 for r in picked if r["run"] == k) for k in sorted({r["run"] for r in picked})},
           "split_status": "SPLIT_UNVERIFIED (hold chung run voi train_fit — FID-017 §3.0)", "role_ledger": led, "images": ids}
    RUNS.mkdir(parents=True, exist_ok=True)
    F85_SEL.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "f85_select.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "images"}, ensure_ascii=False), flush=True)


def f85_push():
    """Task CVAT local VE MU: anh F8.5, KHONG co box / nhap nao (blind-first FID-008 v1.3); nhan `vet` (rectangle) +
    lop / cap (DEC-001 C2 / C6) + do chac sure / unsure (Q21). K-81a: ghi so shape ban dau = 0."""
    import time

    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    if F85_TASK.exists():
        raise SystemExit(f"da co task {json.loads(F85_TASK.read_text(encoding='utf-8'))['task_id']} — khong tao lai")
    sel = json.loads(F85_SEL.read_text(encoding="utf-8"))
    mf = e41.manifest()
    order = sel["images"]
    rng_order = list(order)
    import random
    random.Random(F85_SEED).shuffle(rng_order)                # tron thu tu (khong lo nhan khach theo ten / thu tu)
    client, org, ver = connect()
    lab = models.PatchedLabelRequest(name="vet", type="rectangle", attributes=[
        models.AttributeRequest(name="lop", mutable=True, input_type="select", default_value=F85_CLASSES[-1], values=F85_CLASSES),
        models.AttributeRequest(name="cap", mutable=True, input_type="select", default_value=F85_GRADES[0], values=F85_GRADES),
        models.AttributeRequest(name="chac", mutable=True, input_type="select", default_value=F85_SURE[0], values=F85_SURE)])
    name = f"linevue-exp044-f85-ve-mu-{time.strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=[lab]), resource_type=ResourceType.LOCAL,
                                         resources=[str(ROOT / e41.C["data"]["root"] / mf[i]["path"]) for i in rng_order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    n0 = len(task.get_annotations().shapes)
    if n0:
        raise SystemExit(f"task co {n0} shape ban dau — khong phai ve mu")
    frames = [f.name for f in task.get_frames_info()]
    rec = {"task_id": task.id, "task": name, "org": org, "cvat_server": ver, "n_frames": len(rng_order),
           "frame_images": rng_order, "frame_names": frames, "initial_shapes": n0, "rubric": "LVL-DEC-001 + bang_chuan_vet.png",
           "at": _now()}
    F85_TASK.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "f85_cvat_task.json", {k: rec[k] for k in ("task_id", "task", "org", "cvat_server", "n_frames",
                                                                  "initial_shapes", "rubric", "at")})
    print(json.dumps({k: rec[k] for k in ("task_id", "task", "n_frames", "initial_shapes")}), flush=True)


# ----------------------------------------------------------------------------- §2.5 GT3 / F8.5 — cau hinh KHOA truoc khi Andy ve
F85_CAB = RUNS / "cable"                                     # f85_cable.py
F85_GT3 = RUNS / "f85_gt3.json"
F85_PROPS = {"P1": RUNS / "f85_props_s45.json", "P2": RUNS / "f85_props_s345.json"}
F85_QWEN = {"P1": RUNS / "qwen_f85_s45.jsonl", "P2": RUNS / "qwen_f85_s345.jsonl"}
F85_LOCK = {                                                 # README §2.5 — KHONG doi sau khi khoa (sha256 ghi README)
    "proposals": {"P1": ["S4", "S5"], "P2": ["S3", "S4", "S5"]},           # P1 = QD 112 · P2 = ban do cu Q3
    "max_regions_per_source": 3, "rank_pct_pool": "24 anh F8.5, tung nguon", "nms_iou": 0.5, "top_saved": 10,
    "maps": "runs/LVL-EXP-046/maps_S{3,4,5}_f85.npz (kho B0, cau hinh EXP-031)",
    "qwen": "NF4, prompt Q0 M, o vuong 4x (exp044.qwen_gpu); V1 = (rank_pct + hang phan vi s trong 24 anh) / 2",
    "gate_t": 0.011040,                                      # trung vi s Qwen tren dev (S4 + S5 3 vung, EXP-048 §4e) — khoa
    "iou": "region_score.IOU_MAIN", "ruler": "GT3 = box `vet` Andy ve mu task 38 (DEC-001); khong co vung bo qua",
    "primary": "F8.1b tren P1: dAUROC (V1 - ban do) + dF1 K3 + d recall spaced -> qwen_verify.decide_ranking",
    "secondary": ["F1 ban do top 3 / top 5: P1 vs P2", "F1 V1-rank top 5: P1 vs P2", "F8.1a cong s >= gate_t top 3 tren P1 (decide_cascade)"],
    "bootstrap_unit": "group_id (manifest)", "seed": 44}


def _f85_ids():
    return sorted(json.loads(F85_TASK.read_text(encoding="utf-8"))["frame_images"])


def f85_prep():
    """[CPU] De xuat F8.5 theo F85_LOCK: moi nguon legacy_boxes (3 vung / anh) tren ban do f85 + mask cap F8.5 -> hang phan vi
    trong 24 anh -> gop nguon, NMS theo hang -> top 10 -> f85_props_s45.json (P1) / f85_props_s345.json (P2). Khong doc GT3."""
    import numpy as np
    from PIL import Image

    from lvl import anomaly_region as ar
    ids = _f85_ids()
    mf = e41.manifest()
    maps = {}
    for s in ("S3", "S4", "S5"):
        z = np.load(ROOT / f"runs/LVL-EXP-046/maps_{s}_f85.npz", allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
    cab = {i: np.asarray(Image.open(next((F85_CAB / "mask").glob(f"**/{i}.png")))) > 0 for i in ids}
    per = {}
    for s in ("S3", "S4", "S5"):
        per[s] = {i: [{**b, "src": s} for b in ar.legacy_boxes(maps[s][i], cab[i], mf[i]["width"], mf[i]["height"],
                                                                max_regions=F85_LOCK["max_regions_per_source"])] for i in ids}
        sc = sorted(p["score"] for v in per[s].values() for p in v)
        for v in per[s].values():
            for p in v:
                p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
    summ = {"at": _now(), "n_images": len(ids), "lock": F85_LOCK}
    for name, srcs in F85_LOCK["proposals"].items():
        P = {i: e41._nms([p for s in srcs for p in per[s][i]], key=lambda p: -p["rank_pct"])[:F85_LOCK["top_saved"]] for i in ids}
        F85_PROPS[name].write_text(json.dumps({"config": f"F8.5 {name} {'+'.join(srcs)} 3 vung / nguon", "proposals": P},
                                              ensure_ascii=False), encoding="utf-8")
        summ[name] = {"n_props": sum(len(v) for v in P.values()), "n_images_with_props": sum(1 for v in P.values() if v)}
    e41._write(RES / "f85_prep.json", summ)
    print(json.dumps({k: v for k, v in summ.items() if k != "lock"}), flush=True)


def f85_pull():
    """[CPU] Doc task 38 (Andy ve mu xong) -> GT3 {image_id: [{bbox xywh, lop, cap, chac}]}. Chi chay khi Andy bao "xong"
    (--confirm): anh 0 box = anh khong vet (khong phan biet duoc voi chua xem)."""
    from lvl import stage1
    from lvl.cvat_client import connect
    if "--confirm" not in sys.argv:
        raise SystemExit("can --confirm (Andy bao da ve xong task 38)")
    t = json.loads(F85_TASK.read_text(encoding="utf-8"))
    client, _, _ = connect()
    got = stage1.pull_task(client, t["task_id"])
    gt = {i: [] for i in t["frame_images"]}
    for s in got["shapes"]:
        if s["label"] == "vet":
            x1, y1, x2, y2 = s["points"]
            gt[t["frame_images"][s["frame"]]].append({"bbox": [min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)], **s["attributes"]})
    rec = {"pulled_at": _now(), "task_id": t["task_id"], "n_images": len(gt), "n_boxes": sum(len(v) for v in gt.values()),
           "n_images_with_box": sum(1 for v in gt.values() if v), "gt3": gt}
    F85_GT3.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    e41._write(RES / "f85_gt3.json", {k: v for k, v in rec.items() if k != "gt3"})
    print(json.dumps({k: v for k, v in rec.items() if k != "gt3"}), flush=True)


def f85_score():
    """[CPU] Cham MOT LAN tren GT3 theo F85_LOCK (README §2.5). -> results/f85_score.json + .md"""
    import numpy as np

    from lvl import qwen_verify as qv
    from lvl import region_score as rs
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT"))
    import exp048 as e48
    L = F85_LOCK
    ids = _f85_ids()
    mf = e41.manifest()
    units = {i: mf[i]["group_id"] for i in ids}
    G = {i: [{"bbox": g["bbox"], "class_id": g.get("lop", "_")} for g in v]
         for i, v in json.loads(F85_GT3.read_text(encoding="utf-8"))["gt3"].items()}

    def lists(name):
        P = json.loads(F85_PROPS[name].read_text(encoding="utf-8"))["proposals"]
        S = {r["key"]: r["s"] for r in e41._jl(F85_QWEN[name])}
        srt = sorted(S.values())
        sr = lambda s: float(np.searchsorted(srt, s, side="right")) / len(srt)   # noqa: E731
        return {i: [{**p, "class_id": "_region", "s": S[f"{i}:{k}"], "v1": (p["rank_pct"] + sr(S[f"{i}:{k}"])) / 2}
                    for k, p in enumerate(P.get(i, [])) if f"{i}:{k}" in S] for i in ids}
    LS = {n: lists(n) for n in L["proposals"]}
    sets = {}
    for n, Lx in LS.items():
        for K in (3, 5):
            sets[f"{n} ban do top{K}"] = {i: Lx[i][:K] for i in ids}
            sets[f"{n} V1-rank top{K}"] = {i: sorted(Lx[i], key=lambda p: -p["v1"])[:K] for i in ids}
        sets[f"{n} cong s>=t top3"] = {i: sorted([p for p in Lx[i] if p["s"] >= L["gate_t"]], key=lambda p: -p["s"])[:3] for i in ids}

    def spaced(P):
        hit = n = 0
        for i in ids:
            Gi = [g for g in G[i] if "spaced" in str(g["class_id"])]
            hit += len(rs._match(P.get(i, []), Gi, rs.IOU_MAIN))
            n += len(Gi)
        return round(hit / n, 4) if n else None
    table = {k: {**e48.prf(P, G, {}, ids), "spaced_recall": spaced(P)} for k, P in sets.items()}
    gb = {i: [{"bbox": g["bbox"], "class_id": "_"} for g in G[i]] for i in ids}
    pairs = {nm: e41._paired_delta(sets[a], sets[b], gb, ids, units) for nm, (a, b) in {
        "P1 V1-rank K3 (CHINH)": ("P1 ban do top3", "P1 V1-rank top3"), "P1 V1-rank K5": ("P1 ban do top5", "P1 V1-rank top5"),
        "P1 cong s>=t": ("P1 ban do top3", "P1 cong s>=t top3"), "P1 - P2 ban do top5": ("P2 ban do top5", "P1 ban do top5"),
        "P1 - P2 V1-rank top5": ("P2 V1-rank top5", "P1 V1-rank top5")}.items()}
    it_m, it_v = [], []
    for i in ids:
        m = {a for a, _, _ in rs._match(LS["P1"][i], gb[i], rs.IOU_MAIN)}
        it_m += [(units[i], int(k in m), p["rank_pct"]) for k, p in enumerate(LS["P1"][i])]
        it_v += [(units[i], int(k in m), p["v1"]) for k, p in enumerate(LS["P1"][i])]
    ok = len({y for _, y, _ in it_m}) == 2
    dauc = qv.auroc_delta_ci(dict(enumerate(it_m)), dict(enumerate(it_v)), seed=L["seed"]) if ok else None
    ds = (spaced(sets["P1 V1-rank top3"]) or 0) - (spaced(sets["P1 ban do top3"]) or 0)
    f81b = {"dAUROC": dauc, "dF1_K3": pairs["P1 V1-rank K3 (CHINH)"]["dF1"], "d_spaced": round(ds, 4),
            "decision": qv.decide_ranking(dauc["ci95"], pairs["P1 V1-rank K3 (CHINH)"]["dF1"]["ci95"], ds) if ok else "NO_DATA"}
    g = pairs["P1 cong s>=t"]
    f81a = {"dP": g["dP"], "dF1": g["dF1"], "decision": qv.decide_cascade(g["dP"]["obs"], g["dP"]["ci95"], g["dF1"]["ci95"])}
    out = {"scored_at": _now(), "lock": L, "n_images": len(ids), "n_gt3": sum(len(v) for v in G.values()), "table": table,
           "pairs": pairs, "F8.1b_P1": f81b, "F8.1a_P1": f81a}
    e41._write(RES / "f85_score.json", out)
    md = ["| Cấu hình | P | R | **F1** | spaced R |", "|---|---|---|---|---|"]
    md += [f"| {k} | {v['p']} | {v['r']} | **{v['f1']}** | {v['spaced_recall']} |" for k, v in table.items()]
    md += ["", f"**F8.1b (P1):** {f81b['decision']} · ΔAUROC {dauc} · ΔF1 K3 {f81b['dF1_K3']} · Δ spaced {f81b['d_spaced']}",
           f"**F8.1a (P1, t = {L['gate_t']}):** {f81a['decision']} · ΔP {f81a['dP']} · ΔF1 {f81a['dF1']}"]
    (RES / "f85_score.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md), flush=True)


def f85_loose():
    """[CPU] CA-051 (Andy #1592 duyet): thuoc BO SUNG hop kieu box DEC-001 (manh, bam soi) — PHAN TICH PHU, chon SAU khi xem so,
    khong thay ket qua khoa §4c. 'cham' = tam de xuat nam trong box Andy HOAC tam box Andy nam trong de xuat (mot-nhieu).
    P_tam = ti le de xuat cham >= 1 box Andy · R_tam = ti le box Andy duoc >= 1 de xuat cham · F1_tam; + IoA >= 0,5 (hai chieu).
    Ap cho moi cau hinh F85_LOCK + RF-DETR EXP-051 (L50 / L100, nguong valid) + recall theo lop (crushed / long scratch)."""
    from lvl import qwen_verify as qv
    L = F85_LOCK
    ids = _f85_ids()
    G = {i: [{"bbox": g["bbox"], "lop": g.get("lop", "_")} for g in v]
         for i, v in json.loads(F85_GT3.read_text(encoding="utf-8"))["gt3"].items()}

    def inside(x, y, b):
        return b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]

    def touch(p, g, mode):
        if mode == "tam":
            return inside(p[0] + p[2] / 2, p[1] + p[3] / 2, g) or inside(g[0] + g[2] / 2, g[1] + g[3] / 2, p)
        return qv.ioa(p, g) >= 0.5 or qv.ioa(g, p) >= 0.5

    def score(P, mode):
        tp_p = n_p = hit = n_g = 0
        cls = {}
        for i in ids:
            ps = [p for p in P.get(i, []) if p[2] > 0 and p[3] > 0]
            gs = G[i]
            n_p += len(ps)
            tp_p += sum(any(touch(p, g["bbox"], mode) for g in gs) for p in ps)
            for g in gs:
                h = any(touch(p, g["bbox"], mode) for p in ps)
                hit += h
                n_g += 1
                c = cls.setdefault(g["lop"], [0, 0])
                c[0] += h
                c[1] += 1
        pp, rr = tp_p / n_p if n_p else 0.0, hit / n_g if n_g else 0.0
        return {"n_props": n_p, "p": round(pp, 3), "r": round(rr, 3), "f1": round(2 * pp * rr / (pp + rr), 3) if pp + rr else 0.0,
                "r_by_class": {k: round(a / b, 3) for k, (a, b) in cls.items() if k in ("crushed", "long scratch", "spaced strand", "deposit")}}

    import numpy as np
    sets = {}
    for name in L["proposals"]:
        P = json.loads(F85_PROPS[name].read_text(encoding="utf-8"))["proposals"]
        S = {r["key"]: r["s"] for r in e41._jl(F85_QWEN[name])}
        srt = sorted(S.values())
        Lx = {i: [{**p, "s": S[f"{i}:{k}"], "v1": (p["rank_pct"] + float(np.searchsorted(srt, S[f"{i}:{k}"], side="right")) / len(srt)) / 2}
                  for k, p in enumerate(P.get(i, [])) if f"{i}:{k}" in S] for i in ids}
        for K in (3, 5):
            sets[f"{name} ban do top{K}"] = {i: [p["box"] for p in Lx[i][:K]] for i in ids}
            sets[f"{name} V1-rank top{K}"] = {i: [p["box"] for p in sorted(Lx[i], key=lambda p: -p["v1"])[:K]] for i in ids}
        sets[f"{name} cong s>=t top3"] = {i: [p["box"] for p in sorted([p for p in Lx[i] if p["s"] >= L["gate_t"]], key=lambda p: -p["s"])[:3]]
                                          for i in ids}
    e51 = ROOT / "experiments/LVL-EXP-051_20261024_RFDETR_PILOT_NHAN_TASK39/results/score.json"
    if e51.exists():
        sc = json.loads(e51.read_text(encoding="utf-8"))
        for lv in ("L50", "L100"):
            thr = sc[lv]["thr_valid"]
            rows = [json.loads(x) for x in (ROOT / f"runs/LVL-EXP-051/preds_{lv}.jsonl").open(encoding="utf-8")]
            sets[f"RF-DETR {lv} (thr {thr})"] = {r["image_id"]: [b["box"] for b in r["boxes"] if b["score"] >= thr] for r in rows if r["set"] == "gt3"}
    res = {k: {"tam": score(P, "tam"), "ioa05": score(P, "ioa")} for k, P in sets.items()}
    out = {"at": _now(), "note": "CA-051 thuoc bo sung — phan tich phu, chon sau khi xem so; ket qua khoa = f85_score", "n_gt3": sum(len(v) for v in G.values()),
           "configs": res}
    e41._write(RES / "f85_loose.json", out)
    md = ["| Cấu hình (GT3, ghép lỏng) | n đề xuất | P tâm | R tâm | **F1 tâm** | R crushed | R long scratch | F1 IoA ≥ 0,5 |", "|---|---|---|---|---|---|---|---|"]
    for k, v in res.items():
        t = v["tam"]
        md.append(f"| {k} | {t['n_props']} | {t['p']} | {t['r']} | **{t['f1']}** | {t['r_by_class'].get('crushed')} | {t['r_by_class'].get('long scratch')} | {v['ioa05']['f1']} |")
    (RES / "f85_loose.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["qwen_gpu", "score", "f85_select", "f85_push", "f85_prep", "f85_pull", "f85_score", "f85_loose"])
    ap.add_argument("--confirm", action="store_true", help="f85_pull: Andy bao da ve xong task 38")
    ap.add_argument("--props", help="tep de xuat khac (vd runs/LVL-EXP-046/proposals_s45_B0_old.json — QD 112)")
    ap.add_argument("--out", help="tep s Qwen ra (mac dinh runs/LVL-EXP-044/qwen.jsonl)")
    a = ap.parse_args()
    if a.props:
        PROPS = ROOT / a.props
    if a.out:
        OUT = ROOT / a.out
    {"qwen_gpu": qwen_gpu, "score": score, "f85_select": f85_select, "f85_push": f85_push, "f85_prep": f85_prep,
     "f85_pull": f85_pull, "f85_score": f85_score, "f85_loose": f85_loose}[a.step]()
