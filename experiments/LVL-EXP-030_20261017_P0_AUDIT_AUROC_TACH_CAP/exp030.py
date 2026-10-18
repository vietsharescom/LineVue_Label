"""LVL-EXP-030 — P0a audit AUROC 0,71 (baseline chi luot / chi nen / chi mask) + P0s anh ghep tach cap + kiem nhiem hold
(LVL-FID-012 v1.0 §3.5). Ham chung: lvl.stage0.
  python scripts/run_exp.py LVL-EXP-030 -- python experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/exp030.py
  --part all|p0a|p0s|exposure · --limit N (thu kho, chi p0a, khong ghi results)
@req SRS-P1-002 SRS-CS-005 D-09"""
import argparse
import csv
import hashlib
import json
import random
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from lvl import stage0 as s0  # noqa: E402
from lvl import vlm_run  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RES, FIGS, RUNS = HERE / "results", HERE / "figs", ROOT / "runs" / "LVL-EXP-030"
CABLE = ROOT / C["data"]["cable_root"]


def load_rows():
    rows = json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))
    cmap = {r["image_id"]: r for r in csv.DictReader((CABLE / "cable_map_full.csv").open(encoding="utf-8"))}
    return rows, cmap


def png(r):
    return str(Path(r["path"]).with_suffix(".png"))


def make_image(kind, r, cm):
    """Anh vao 'mat' Qwen cho tung bien the (RGB uint8) + mask cap noi (bool, khung goc)."""
    from PIL import Image
    mask = np.asarray(Image.open(CABLE / "mask" / png(r))) > 0
    if kind == "bgfill":
        img = np.asarray(Image.open(CABLE / "bgfill" / png(r)).convert("RGB"))
    elif kind == "background":
        img = s0.background_only(np.asarray(Image.open(ROOT / cm["source_path"]).convert("RGB")), mask)
    elif kind == "mask":
        img = s0.mask_only(mask)
    else:
        raise ValueError(kind)
    return img, mask


def features(model, proc, images, sample_frac=None, rng=None):
    """'Mat' Qwen (nhu EXP-021): token sau gop 2 x 2, chuan hoa L2 -> [gh, gw, D] fp16; sample_frac -> [k, D]."""
    import torch
    from PIL import Image
    vis = model.model.visual
    merge = vis.spatial_merge_size
    x = proc.image_processor(images=[Image.fromarray(i) for i in images], return_tensors="pt")
    thw = x["image_grid_thw"].to(model.device)
    with torch.inference_mode():
        o = vis(x["pixel_values"].to(model.device, model.dtype), grid_thw=thw)
    out, off = [], 0
    for t in thw:
        _, gh, gw = (int(v) for v in t)
        n = (gh // merge) * (gw // merge)
        f = torch.nn.functional.normalize(o.pooler_output[off:off + n].float(), dim=-1).half().cpu().numpy()
        off += n
        f = f.reshape(gh // merge, gw // merge, -1)
        if sample_frac:
            flat = f.reshape(-1, f.shape[-1])
            f = flat[rng.choice(len(flat), max(1, int(round(len(flat) * sample_frac))), replace=False)]
        out.append(f)
    return out


def knn_maps(bank, feats, chunk):
    import torch
    B = torch.from_numpy(bank).cuda()
    out = []
    for f in feats:
        q = torch.from_numpy(f.reshape(-1, f.shape[-1])).cuda()
        best = torch.cat([(q[j:j + chunk] @ B.T).max(1).values for j in range(0, len(q), chunk)])
        out.append((1 - best.float()).cpu().numpy().reshape(f.shape[:2]))
    del B
    torch.cuda.empty_cache()
    return out


def auroc_ci(y, s, groups):
    by = defaultdict(list)
    for i, g in enumerate(groups):
        by[g].append(i)
    keys, rng, v = sorted(by), random.Random(C["bootstrap"]["seed"]), []
    y, s = np.asarray(y), np.asarray(s, float)
    for _ in range(C["bootstrap"]["n"]):
        idx = [i for k in (rng.choice(keys) for _ in keys) for i in by[k]]
        a = s0.auroc(y[idx], s[idx])
        if a is not None:
            v.append(a)
    v.sort()
    return {"auroc": s0.auroc(y, s), "ci95_group": [v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]] if v else None}


def p0a(rows, cmap, limit):
    seed = C["seed"]
    ok = lambda r: r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"] and not cmap[r["image_id"]]["flags"]   # noqa: E731
    good = [r for r in rows if r["role"] == C["data"]["fit_role"] and r["label"] == "good" and ok(r)]
    dev_all = [r for r in rows if r["role"] == C["data"]["eval_role"]]
    dev = [r for r in dev_all if r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]]
    rng = random.Random(seed)
    held = sorted(rng.sample([r["image_id"] for r in good], max(1, round(len(good) * C["data"]["heldout_good_frac"]))))
    bank_rows = [r for r in good if r["image_id"] not in set(held)]
    held_rows = [r for r in good if r["image_id"] in set(held)]
    n_nofile = len(dev_all) - len(dev)
    if limit:                                                        # thu kho: du hai nhan
        bank_rows, held_rows = bank_rows[:limit], held_rows[:max(2, limit // 2)]
        dev = [r for r in dev if r["label"] == "anomaly"][:limit // 2] + [r for r in dev if r["label"] == "good"][:limit - limit // 2]
    print(f"bo nho {len(bank_rows)} good · de rieng {len(held_rows)} · cham {len(dev)} dev (khong tep: {n_nofile})", flush=True)
    model, proc, _ = vlm_run.load(C, "qwen3vl_2b")
    maps, cab_tokens = {}, {}
    t0 = time.time()
    try:
        for kind in ("bgfill", "background", "mask"):
            nrng = np.random.default_rng(seed)
            bank = []
            for r in bank_rows:
                img, m = make_image(kind, r, cmap[r["image_id"]])
                bank += features(model, proc, [img], C["knn"]["bank_frac"], nrng)
            bank = np.concatenate(bank)
            fe, cm_ = [], []
            for r in held_rows + dev:
                img, m = make_image(kind, r, cmap[r["image_id"]])
                f = features(model, proc, [img])[0]
                fe.append(f)
                cm_.append(s0.mask_on_grid(m, f.shape[:2]))
            maps[kind] = knn_maps(bank, fe, C["knn"]["chunk"])
            cab_tokens[kind] = cm_
            print(f"  [{kind}] bo nho {len(bank)} token · {time.time() - t0:.0f}s", flush=True)
            del bank
    finally:
        del model, proc
        vlm_run.release()
    nh = len(held_rows)
    y = [r["label"] == "anomaly" for r in dev]
    groups = [r["physical_unit_id"] for r in dev]
    sc, st = {}, {}
    for v, cfg in C["variants"].items():
        kind = {"bgfill": "bgfill", "background": "background", "mask": "mask"}[cfg["image"]]
        ss, sts = [], []
        for mp, ct in zip(maps[kind][nh:], cab_tokens[kind][nh:]):
            region = {"cable": ct, "all": np.ones_like(ct), "outside": ~ct}[cfg["score_region"]]
            a, b = s0.image_score(mp, region, C["score"]["frac"], C["score"]["min_k"])
            ss.append(a); sts.append(b)
        sc[v], st[v] = ss, sts
    sc["run_rate"] = s0.run_rate_scores([r for r in rows if r["role"] == C["data"]["fit_role"]], dev)
    res = {"exp": "LVL-EXP-030", "n_dev": len(dev), "n_dev_no_file": n_nofile, "n_bank_images": len(bank_rows),
           "heldout_good": {"n": nh, "sha256_list": hashlib.sha256("\n".join(held).encode()).hexdigest()},
           "variants": {}, "delta_vs_A": {}, "spearman_vs_A": {}}
    for v, s in sc.items():
        res["variants"][v] = {**auroc_ci(y, s, groups), "status": {k: st.get(v, ["scored"] * len(s)).count(k) for k in s0.STATUS}}
    for v in ("A_legacy", "bg_only", "mask_only", "run_rate"):
        res["delta_vs_A"][v] = s0.paired_delta_ci(y, sc["A"], sc[v], groups, C["bootstrap"]["n"], C["bootstrap"]["seed"])
        res["spearman_vs_A"][v] = s0.spearman(sc["A"], sc[v])
    single = s0.single_label_runs(dev)
    res["dev_single_label_runs"] = {k: {"label": lab, "n_images": sum(r["run"] == k for r in dev)} for k, lab in single.items()}
    res["auroc_within_run"] = {}
    for run in sorted({r["run"] for r in dev}):
        ii = [i for i, r in enumerate(dev) if r["run"] == run]
        res["auroc_within_run"][run] = {"n": len(ii), **({v: s0.auroc([y[i] for i in ii], [sc[v][i] for i in ii]) for v in ("A", "bg_only", "mask_only")}
                                                         if run not in single else {"A": "undefined"})}
    # vung + FP vi tri tren good (bien the A, FID-012 §3.6): nguong tu 10 % good de rieng
    rg = C["regions"]
    thr = s0.region_threshold(list(zip(maps["bgfill"][:nh], cab_tokens["bgfill"][:nh])), rg["q"], rg["sigma_tokens"])
    recs = []
    for r, mp, ct, stt in zip(dev, maps["bgfill"][nh:], cab_tokens["bgfill"][nh:], st["A"]):
        f = s0.Frame((r["width"], r["height"]))
        regs = s0.regions(mp, ct, thr, f, rg["sigma_tokens"], rg["top_k"], rg["min_tokens"]) if stt == "scored" else []
        recs.append({"image_id": r["image_id"], "label": r["label"], "run": r["run"], "group": r["physical_unit_id"], "status": stt,
                     "image_score_A": sc["A"][len(recs)], "n_regions": len(regs), "regions": regs})
    res["regions_A"] = {"threshold": thr, "fp_good": s0.fp_good(recs)}
    if limit:
        print("thu kho xong:", json.dumps({k: res["variants"][k]["auroc"] for k in res["variants"]}), flush=True)
        return
    RES.mkdir(exist_ok=True)
    (RES / "heldout_good.txt").write_text("\n".join(held) + "\n", encoding="utf-8")
    with (RES / "drafts_A_train_dev.jsonl").open("w", encoding="utf-8") as fh:
        for d in recs:
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    (RES / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print("xong P0a:", json.dumps({k: (round(v["auroc"], 3) if v["auroc"] is not None else None) for k, v in res["variants"].items()}), flush=True)


def p0s(rows, cmap):
    """Anh ghep P0s-random (phan tang theo luot) + P0s-challenge (ca kho, chi train_fit good / train_dev) + bang de Andy cham."""
    import cv2
    from PIL import Image
    allowed = [r for r in rows if r["image_id"] in cmap and cmap[r["image_id"]]["crop_sha256"]
               and ((r["role"] == "train_fit" and r["label"] == "good") or r["role"] == "train_dev")]
    assert all(r["role"] in ("train_fit", "train_dev") for r in allowed)          # CA-021: chi vai tro duoc phep
    rng = random.Random(C["p0s"]["seed"])
    by_run = defaultdict(list)
    for r in allowed:
        by_run[r["run"]].append(r)
    n, runs = C["p0s"]["n_random"], sorted(by_run)
    quota = {k: max(1, round(n * len(by_run[k]) / len(allowed))) for k in runs}
    pick = [x for k in runs for x in rng.sample(by_run[k], min(quota[k], len(by_run[k])))]
    area = sorted(allowed, key=lambda r: float(cmap[r["image_id"]]["mask_area_frac"]))
    chal = {r["image_id"]: (r, "co sam3_iou_lt_0.9") for r in allowed if cmap[r["image_id"]]["flags"]}
    for r in area[:3]:
        chal.setdefault(r["image_id"], (r, "mask nho nhat"))
    for r in area[-3:]:
        chal.setdefault(r["image_id"], (r, "mask lon nhat"))
    for r in [r for r in allowed if r["run"] == "old_defect_folder"][:3]:
        chal.setdefault(r["image_id"], (r, "old_defect_folder (cat vien)"))
    FIGS.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)

    def tile(r, idx, note=""):
        cm = cmap[r["image_id"]]
        img = np.asarray(Image.open(ROOT / cm["source_path"]).convert("RGB")).copy()
        m = (np.asarray(Image.open(CABLE / "mask" / png(r))) > 0).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(img, cs, -1, (0, 255, 0), 6)
        bx = json.loads(cm["qwen_box_xywh"]) if cm["qwen_box_xywh"] else None
        if bx:
            x, y, w, h = (int(v) for v in bx)
            cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 4)
        t = cv2.resize(img, (384, 216), interpolation=cv2.INTER_AREA)
        cv2.putText(t, f"#{idx} {r['run'][:14]} {note}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        return t

    def sheet(items, name, cols=5):
        tiles = [tile(r, i + 1, note) for i, (r, note) in enumerate(items)]
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rowsimg = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        Image.fromarray(np.vstack(rowsimg)).save(FIGS / name)
    sheet([(r, "") for r in pick], "p0s_random.png")
    sheet(list(chal.values()), "p0s_challenge.png")
    with (RES / "p0s_review.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "idx", "image_id", "role", "run", "note", "mask_area_frac", "dat (Andy: 1/0)", "loi (phu_thieu / nen_lot / nham_kep_ong)"])
        for i, r in enumerate(pick):
            w.writerow(["random", i + 1, r["image_id"], r["role"], r["run"], "", cmap[r["image_id"]]["mask_area_frac"], "", ""])
        for i, (r, note) in enumerate(chal.values()):
            w.writerow(["challenge", i + 1, r["image_id"], r["role"], r["run"], note, cmap[r["image_id"]]["mask_area_frac"], "", ""])
    print(f"xong P0s: random {len(pick)} anh ({len(runs)} luot) · challenge {len(chal)} anh -> figs/p0s_*.png, results/p0s_review.csv", flush=True)


def exposure(rows):
    """Nhiem hold theo nhom (FID-012 §3.5): tim image_id / 'insp_NN fNNN' cua anh hold trong tep chu docs/ + experiments/."""
    hold = [r for r in rows if r["role"] == "hold"]
    pats = {}
    for r in hold:
        pats[r["image_id"]] = r["image_id"]
        if r["run"] and r["run"].startswith("inspection_") and r["frame"] is not None:
            pats[f"insp_{r['run'][11:]} f{int(r['frame'])}"] = r["image_id"]
    rx = re.compile("|".join(re.escape(p) for p in sorted(pats, key=len, reverse=True)))
    found = defaultdict(set)
    for d in C["exposure_search"]:
        for p in (ROOT / d).rglob("*"):
            if p.is_file() and p.suffix.lower() in (".md", ".py", ".json", ".jsonl", ".csv", ".txt", ".yaml") and p.stat().st_size < 50e6:
                if HERE in p.parents:
                    continue
                for mt in set(rx.findall(p.read_text(encoding="utf-8", errors="ignore"))):
                    found[pats[mt]].add(str(p.relative_to(ROOT)))
    groups = defaultdict(list)
    for r in hold:
        groups[r["physical_unit_id"]].append(r["image_id"])
    cls = {}
    for g, ids in groups.items():
        cls[g] = "seen_image" if any(i in found for i in ids) else "unseen"
    res = {"n_hold_images": len(hold), "n_hold_groups": len(groups), "n_images_found": len(found),
           "groups_by_class": {k: sum(v == k for v in cls.values()) for k in ("unseen", "seen_image", "seen_group", "used_for_decision", "unknown")},
           "note": "seen_group = cung nhom voi anh seen_image (gop vao seen_image vi phan loai theo nhom); used_for_decision: V0 khong EXP nao cham hold (config eval_role train_dev)",
           "found": {k: sorted(v) for k, v in found.items()}}
    RES.mkdir(exist_ok=True)
    (RES / "hold_exposure.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"xong nhiem hold: {res['groups_by_class']} · {len(found)} anh hold xuat hien trong tep chu", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["all", "p0a", "p0s", "exposure"], default="all")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    rows, cmap = load_rows()
    if a.part in ("all", "exposure"):
        exposure(rows)
    if a.part in ("all", "p0s"):
        p0s(rows, cmap)
    if a.part in ("all", "p0a"):
        p0a(rows, cmap, a.limit)


if __name__ == "__main__":
    main()
