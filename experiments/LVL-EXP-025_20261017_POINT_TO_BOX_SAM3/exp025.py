"""LVL-EXP-025 v1.1 — FID-012 v1.3 P2a: SAM 3 voi goi y chuyen gia co nhieu (Hydro) + cach doi point -> prompt (G0 / G1 / G2).
v1.1 (QD 47, CONS-031 §2d E1–E6): tap chon = TOAN BO mask TRAIN v3 (+ bang con <= 60 / lop = EXP-003 tang a, do nhay);
2 nhanh nhieu diem: Pb (sigma = 0,25 x canh ngan box gold) va Pt (sigma = 0,5 x do day mask, distance transform), moi nhanh
3 lan, bao chung + trong / ngoai mask; Pu = diem deu trong mask (oracle co dieu kien); B-n ghi IoU(box nhieu, box gold);
chon G: phai thang G0 (KTC > 0) o CA 2 nhanh Pb va Pt. Phan `gold`: MOT LAN — B0, B-n, P0, {Pb, Pt, Pu} x {G0, cach chon}
+ Q-hit (point Qwen EXP-014 da luu, chi diem trung) x G0–G2, kem ti le trung. Chi cham loi CO mask. G3 khong chay o P2a.
Chay tu goc repo:
  python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part dev --fake --limit 3     # thu kho khong GPU
  python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part dev --limit 3
  python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part dev
  python scripts/run_exp.py LVL-EXP-025 -- python experiments/LVL-EXP-025_20261017_POINT_TO_BOX_SAM3/exp025.py --part gold
@req SRS-CS-007 SRS-ST1-003"""
import argparse
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
E14 = ROOT / "experiments" / "LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD"
sys.path[:0] = [str(ROOT / "src"), str(E3)]
import exp003  # noqa: E402
from lvl import geometry, masks, sam3_run, score_mask, vlm_run  # noqa: E402
from lvl.score import iou as box_iou  # noqa: E402

EXP = "LVL-EXP-025"
RES = HERE / "results"
RUNS = ROOT / "runs" / EXP
SEED = 20261018
NOISE_SIGMA = 0.25            # nhanh Pb: x canh ngan box gold (README §2.1)
THICK_SIGMA = 0.5             # nhanh Pt: x do day mask (2 x max distance transform) — QD 47 E2
NOISE_REPEATS = 3
BRANCHES = ("Pb", "Pt")       # chon G phai thang G0 o ca hai (E4)
BOX_JITTER = 0.10             # moi canh +- 10 % rong / cao box
G_SIZES = (0.05, 0.10, 0.20)  # canh box G1 / G2 = s x canh ngan anh
QWEN = ("qwen3vl_2b", "qwen3vl_4b")


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _write(name, obj):
    RES.mkdir(exist_ok=True)
    (RES / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("->", RES / name, flush=True)


class FakeSam(exp003.FakeSam):
    """Gia lap + combo (chi kiem duong ong --fake, KHONG phai ket qua): combo co box -> lap day box, khong -> dia quanh diem 1."""
    supports = frozenset({"box", "point", "combo"})

    def _predict(self, wh, kind, coords):
        if kind != "combo":
            return super()._predict(wh, kind, coords)
        ms, ss = [], []
        for c in coords:
            if c.get("xyxy"):
                m, s = super()._predict(wh, "box", [c["xyxy"]])
            else:
                m, s = super()._predict(wh, "point", [c["points"][0]])
            ms += m
            ss += s
        return ms, ss


# ----------------------------------------------------------------------------- loi + goi y
def defects_dev(ctx, limit):
    """Tap chon = TOAN BO loi co mask chuyen gia trong TRAIN v3 (E1). `balanced` = thuoc bo EXP-003 tang a
    (<= 60 mask / lop, rai theo loi vat ly, seed config) -> bang con do nhay. Tra [{frame, k, cid, unit, gmask, gbox, balanced}]."""
    bal = {(f, k) for picks in exp003.select_reference(ctx, ctx.c["tier_a"]["cap_per_class"], ctx.c["seed"]).values()
           for f, k in picks}
    frames = sorted(f for f in ctx.train if any(a["mask"] is not None for a in ctx.ann.get(f, [])))[: limit or None]
    out = []
    for f in frames:
        for k, a in enumerate(ctx.ann.get(f, [])):
            if a["mask"] is not None:
                out.append({"frame": f, "k": k, "cid": a["class_id"], "unit": a["unit"], "balanced": (f, k) in bal,
                            "gmask": masks.decode(a["mask"], *a["mask"]["size"]).astype(bool), "gbox": tuple(a["bbox"])})
    return out


def defects_gold(ctx, limit, fake):
    """Gold v1 qua duong doc duy nhat (score_mask.load_gold -> gold.read_for_scoring, ghi so). Chi loi co mask."""
    out, n_box_only = [], 0
    purpose = "LVL-EXP-025 P2a cham mot lan tren gold" + (" — KIEM DUONG ONG (--fake), khong phai ket qua" if fake else "")
    for cid, ver in sorted(ctx.c["tier_b"]["gold_versions"].items()):
        golds, _ = score_mask.load_gold(ctx.store, cid, ver, purpose, "exp025")
        for g in golds:
            if g.mask is None:
                n_box_only += 1
                continue
            out.append({"frame": g.frame_id, "cid": cid, "unit": g.unit, "gmask": g.mask.astype(bool), "gbox": tuple(g.box)})
    if limit:
        keep = sorted({d["frame"] for d in out})[:limit]
        out = [d for d in out if d["frame"] in keep]
    return out, n_box_only


def _clip_pt(x, y, W, H):
    return [float(min(max(x, 0.0), W - 1)), float(min(max(y, 0.0), H - 1))]


def _sq_box(p, side, W, H):
    h = side / 2
    return [max(0.0, p[0] - h), max(0.0, p[1] - h), min(float(W), p[0] + h), min(float(H), p[1] + h)]


def point_configs(p, W, H):
    """G0 / G1(s) / G2(s) tu MOT diem (README §2.2)."""
    short = min(W, H)
    cfg = {"G0": {"type": "point", "xy": p}}
    for s in G_SIZES:
        b = _sq_box(p, s * short, W, H)
        cfg[f"G1_{int(s * 100)}"] = {"type": "box", "xyxy": b}
        cfg[f"G2_{int(s * 100)}"] = {"type": "combo", "points": [p], "labels": [1], "xyxy": b}
    return cfg


def thickness(m):
    """Do day mask = 2 x khoang cach lon nhat tu pixel trong mask toi bien (distance transform, L2) — QD 47 E2."""
    import cv2
    dt = cv2.distanceTransform(np.pad(m.astype(np.uint8), 1), cv2.DIST_L2, 5)
    return float(2 * dt.max())


def make_hints(defs, rng, W, H, branches=BRANCHES, with_pu=True):
    """Moi loi: B0, B-n (+ IoU voi box gold), P0; moi nhanh nhieu (Pb / Pt) 3 lan x 7 cach; Pu 3 diem deu trong mask x 7 cach.
    Tra [{defect, hint, rep, inside, cfg, prompt, sigma?, bn_iou?}] — hint = nhanh; `inside` = diem nam trong mask gold."""
    rows = []
    for i, d in enumerate(defs):
        x, y, w, h = d["gbox"]
        rows.append({"defect": i, "hint": "B0", "rep": 0, "inside": None, "cfg": "B0",
                     "prompt": {"type": "box", "xyxy": [x, y, x + w, y + h]}})
        j = [rng.uniform(-BOX_JITTER, BOX_JITTER) for _ in range(4)]
        bn = [max(0.0, x + j[0] * w), max(0.0, y + j[1] * h), min(float(W), x + w + j[2] * w), min(float(H), y + h + j[3] * h)]
        if bn[2] - bn[0] >= 1 and bn[3] - bn[1] >= 1:
            rows.append({"defect": i, "hint": "B-n", "rep": 0, "inside": None, "cfg": "B-n", "prompt": {"type": "box", "xyxy": bn},
                         "bn_iou": box_iou((bn[0], bn[1], bn[2] - bn[0], bn[3] - bn[1]), tuple(d["gbox"])),
                         "bn_center_shift": float(np.hypot((bn[0] + bn[2]) / 2 - (x + w / 2), (bn[1] + bn[3]) / 2 - (y + h / 2)))})
        p0 = geometry.reference_point(d["gmask"])
        rows.append({"defect": i, "hint": "P0", "rep": 0, "inside": True, "cfg": "P0", "prompt": {"type": "point", "xy": p0}})
        sig = {"Pb": NOISE_SIGMA * min(w, h), "Pt": THICK_SIGMA * thickness(d["gmask"])}
        for b in branches:
            for r in range(NOISE_REPEATS):
                p = _clip_pt(p0[0] + rng.gauss(0, sig[b]), p0[1] + rng.gauss(0, sig[b]), W, H)
                inside = bool(d["gmask"][int(p[1]), int(p[0])])
                for name, pr in point_configs(p, W, H).items():
                    rows.append({"defect": i, "hint": b, "rep": r, "inside": inside, "cfg": name, "prompt": pr, "sigma": sig[b]})
        if with_pu:
            ys, xs = np.nonzero(d["gmask"])
            for r in range(NOISE_REPEATS):
                q = rng.randrange(len(xs))
                p = [float(xs[q]) + 0.5, float(ys[q]) + 0.5]
                for name, pr in point_configs(p, W, H).items():
                    rows.append({"defect": i, "hint": "Pu", "rep": r, "inside": True, "cfg": name, "prompt": pr})
    return rows


def qhit_hints(ctx, defs, W, H):
    """Point Qwen EXP-014 (da luu, khong goi lai Qwen) -> chi diem nam trong mask gold; moi loi lay diem trung dau tien."""
    rows, info = [], {}
    by_frame = defaultdict(list)
    for i, d in enumerate(defs):
        by_frame[d["frame"]].append(i)
    for key in QWEN:
        pred = ROOT / "runs" / "LVL-EXP-014" / "point" / f"pred_{key}.jsonl"
        scale = json.loads((E14 / "results" / f"coord_check_point_{key}.json").read_text(encoding="utf-8"))["chosen"]
        recs = vlm_run._jsonl(pred)
        n_pts = n_hit = 0
        used = set()
        for f, idx in sorted(by_frame.items()):
            r = recs.get((f, "defect"))
            pts = [p for p in (vlm_run.parse(r, scale) or [])] if r else []
            n_pts += len(pts)
            for px, py, _, _ in pts:
                for i in idx:
                    if i not in used and defs[i]["gmask"][int(min(py, H - 1)), int(min(px, W - 1))]:
                        used.add(i)
                        n_hit += 1
                        for name, pr in point_configs([float(px), float(py)], W, H).items():
                            rows.append({"defect": i, "hint": f"Q-hit_{key}", "rep": 0, "cfg": name, "prompt": pr})
                        break
        info[key] = {"input": str(pred.relative_to(ROOT)), "input_sha256": _sha(pred), "scale": scale,
                     "points": n_pts, "defects_hit": n_hit, "defects": len(defs)}
    return rows, info


# ----------------------------------------------------------------------------- chay + cham
def run_sam(ctx, seg, defs, rows, ckpt, hints_sha):
    """Moi anh nhung 1 lan, moi prompt -> 1 mask (luat chon mask cua Segmenter). Ghi diem tung prompt vao rows.
    GHI DAN theo tung anh vao `ckpt` (jsonl, dong dau = sha256 hints): dut giua chung -> chay lai cung lenh se bo qua anh
    da xong (chi khi sha256 hints khop — cung seed, cung tap). Sha khac -> dung, khong tron ket qua."""
    by_f = defaultdict(list)
    for k, r in enumerate(rows):
        by_f[defs[r["defect"]]["frame"]].append(k)
    done = set()
    if ckpt.exists():
        lines = ckpt.read_text(encoding="utf-8").splitlines()
        head = json.loads(lines[0]) if lines else {}
        if head.get("hints_sha256") != hints_sha:
            raise SystemExit(f"{ckpt} thuoc hints khac ({head.get('hints_sha256', '?')[:12]}) — xoa / doi ten tay, khong tron")
        good = [lines[0]]
        for i, line in enumerate(lines[1:], 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                if i != len(lines) - 1:
                    raise SystemExit(f"{ckpt} hong o dong {i + 1} (khong phai dong cuoi) — dung, khong doan")
                print(f"bo dong cuoi hong (dung giua chung): {ckpt.name}", flush=True)
                ckpt.write_text("\n".join(good) + "\n", encoding="utf-8")
                break
            good.append(line)
            for k, sc in rec["scores"].items():
                rows[int(k)].update(sc)
            done.add(rec["frame"])
        print(f"tiep tuc: {len(done)} / {len(by_f)} anh da co trong {ckpt.name}", flush=True)
    else:
        ckpt.write_text(json.dumps({"hints_sha256": hints_sha}) + "\n", encoding="utf-8")
    seg.load()
    seg.reset_peak()
    t0 = time.time()
    todo = [(f, ks) for f, ks in sorted(by_f.items()) if f not in done]
    with ckpt.open("a", encoding="utf-8") as fh:
        for n, (f, ks) in enumerate(todo, 1):
            img = sam3_run._load_image(ctx.path(f))
            outs = seg.segment(img, [rows[k]["prompt"] for k in ks])
            rec = {}
            for k, o in zip(ks, outs):
                sc = {**score_one(o["mask"], defs[rows[k]["defect"]]), "sam_score": float(o["scores"][o["chosen_index"]])}
                rows[k].update(sc)
                rec[str(k)] = sc
            fh.write(json.dumps({"frame": f, "scores": rec}) + "\n")
            fh.flush()
            if n % 10 == 0:
                el = time.time() - t0
                print(f"{n} / {len(todo)} anh, {el:.0f} s, con ~{el / n * (len(todo) - n) / 60:.0f} phut", flush=True)
    env = {"vram_peak_mb": seg.vram_mb(), "sec": round(time.time() - t0, 1), "images": len(by_f),
           "images_resumed": len(done), "prompts": len(rows)}
    seg.unload()
    return env


def score_one(m, d):
    g = d["gmask"]
    m = np.asarray(m, bool)
    if not m.any():
        return {"iou": 0.0, "dice": 0.0, "cldice": 0.0, "box_iou": 0.0, "obb_iou": 0.0, "pt_in_gold": False,
                "empty": True, "disconnected": False, "area_ratio": 0.0}
    aabb = geometry.mask_aabb(m)
    rp = geometry.reference_point(m)
    go, mo = geometry.mask_obb(g), geometry.mask_obb(m)
    mc, gc = masks.crop_union(m, g)                      # cham nhanh (Andy #876) — so trung tuyet doi voi ban day du
    return {"iou": masks.mask_iou(mc, gc), "dice": masks.dice(mc, gc), "cldice": masks.cldice(mc, gc),
            "box_iou": box_iou(tuple(aabb), tuple(d["gbox"])),
            "obb_iou": masks.obb_iou(mo["points"], go["points"]) if mo and go else 0.0,
            "pt_in_gold": bool(g[int(rp[1]), int(rp[0])]), "empty": False,
            "disconnected": geometry.n_parts(mc) > 1, "area_ratio": float(m.sum() / max(1, g.sum()))}


def _unit_boot(per_unit, n, seed):
    keys = sorted(per_unit)
    if not keys:
        return None
    arr = [per_unit[k] for k in keys]
    rng = np.random.default_rng(seed)
    v = [np.mean([x for i in rng.integers(0, len(arr), len(arr)) for x in arr[i]]) for _ in range(n)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def summarize(defs, rows, boot):
    """Theo (hint, cfg): trung binh tren LOI (P-n: trung binh cac lan trong mask truoc), KTC bootstrap theo don vi.
    Chenh ghep cap so G0 cung nguon goi y (theo loi, roi don vi). Canh bao `disconnected`: P / R so IoU < 0,3."""
    agg = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if "iou" in r:
            agg[(r["hint"], r["cfg"])][r["defect"]].append(r)
    out = {}
    for (hint, cfg), per_def in sorted(agg.items()):
        vals = {k: {m: float(np.mean([x[m] for x in rs])) for m in ("iou", "dice", "cldice", "box_iou", "obb_iou")}
                for k, rs in per_def.items()}
        per_unit = defaultdict(list)
        for k, v in vals.items():
            per_unit[defs[k]["unit"]].append(v["iou"])
        flat = [x for rs in per_def.values() for x in rs]
        bad = [x["iou"] < 0.3 for x in flat]
        dis = [x["disconnected"] for x in flat]
        tp = sum(a and b for a, b in zip(dis, bad))
        rec = {"n_defects": len(vals), "n_units": len(per_unit), "n_prompts": len(flat),
               **{f"m{m}": float(np.mean([v[m] for v in vals.values()])) for m in ("iou", "dice", "cldice", "box_iou", "obb_iou")},
               "miou_ci95": _unit_boot(per_unit, boot["n"], boot["seed"]),
               "box_from_mask_f1_iou05": None, "point_from_mask_in_gold": float(np.mean([x["pt_in_gold"] for x in flat])),
               "empty": sum(x["empty"] for x in flat),
               "warn_disconnected": {"n": sum(dis), "precision_vs_iou_lt_0.3": tp / sum(dis) if sum(dis) else None,
                                     "recall_vs_iou_lt_0.3": tp / sum(bad) if sum(bad) else None},
               "area_ratio_median": float(np.median([x["area_ratio"] for x in flat])),
               "per_class_miou": {c: float(np.mean([v["iou"] for k, v in vals.items() if defs[k]["cid"] == c]))
                                  for c in sorted({defs[k]["cid"] for k in vals})}}
        bx = [x["box_iou"] for x in flat]
        rec["box_from_mask_hit_iou05"], rec["box_from_mask_hit_iou03"] = float(np.mean([b >= 0.5 for b in bx])), float(np.mean([b >= 0.3 for b in bx]))
        out[f"{hint}|{cfg}"] = rec
        out[f"{hint}|{cfg}"]["_per_defect_iou"] = {k: v["iou"] for k, v in vals.items()}
    for key, rec in out.items():
        hint, cfg = key.split("|")
        base = out.get(f"{hint}|G0")
        if cfg.startswith(("G1", "G2")) and base:
            per_unit = defaultdict(list)
            for k, v in rec["_per_defect_iou"].items():
                if k in base["_per_defect_iou"]:
                    per_unit[defs[k]["unit"]].append(v - base["_per_defect_iou"][k])
            rec["diff_vs_G0"] = {"mean": float(np.mean([x for v in per_unit.values() for x in v])) if per_unit else None,
                                 "ci95": _unit_boot(per_unit, boot["n"], boot["seed"])}
    for rec in out.values():
        rec.pop("_per_defect_iou")
    return out


def relabel(rows, fn):
    """Doi nhan `hint` de tong hop theo nhom khac (vd Pb-in / Pb-out); fn tra None -> bo hang."""
    return [{**r, "hint": h} for r in rows if "iou" in r and (h := fn(r))]


def choose(summary):
    """C1 v1.1 (E4, khoa truoc): cach G1 / G2 co KTC chenh so G0 > 0 o CA HAI nhanh Pb va Pt (tong hop trong + ngoai mask);
    trong cac cach do chon mIoU trung binh 2 nhanh cao nhat; khong co -> G0. Hoa -> cach don gian hon (G0 < G1 < G2, co nho truoc)."""
    order = ["G0"] + [f"G1_{int(s * 100)}" for s in G_SIZES] + [f"G2_{int(s * 100)}" for s in G_SIZES]

    def wins(c, b):
        ci = (summary.get(f"{b}|{c}", {}).get("diff_vs_G0") or {}).get("ci95")
        return bool(ci) and ci[0] > 0
    ok = [c for c in order[1:] if all(wins(c, b) for b in BRANCHES)]
    if not ok:
        return "G0", "khong cach nao co KTC chenh so G0 > 0 o ca 2 nhanh Pb, Pt -> giu G0"
    best = max(ok, key=lambda c: (np.mean([summary[f"{b}|{c}"]["miou"] for b in BRANCHES]), -order.index(c)))
    return best, f"{len(ok)} cach thang G0 o ca 2 nhanh; chon mIoU trung binh 2 nhanh cao nhat"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=("dev", "gold"), required=True)
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="so khung (thu kho)")
    a = ap.parse_args()
    ctx = exp003.Ctx(exp003.cfg_load(), fake=a.fake)
    boot = ctx.c["scoring"]["bootstrap"]
    tag = ("fake_" if a.fake else "") + (f"dry{a.limit}_" if a.limit else "")
    if a.part == "gold" and not a.fake and not a.limit:
        if (RES / "gold.json").exists():
            raise SystemExit("gold da cham MOT LAN (results/gold.json) — khong chay lai (README §2.3 C2)")
        dev = json.loads((RES / "dev.json").read_text(encoding="utf-8"))
        chosen = dev["chosen"]["config"]
    else:
        chosen = "G1_10"                                     # chi de kiem duong ong khi --fake / --limit
    seg = FakeSam(ctx.seg_cfg()) if a.fake else exp003._seg(ctx, False)
    if a.fake:
        sam3_run.check_licence(ctx.raw, seg.licence_key, ctx.c["segmenter"]["model_dir"])
    rng = random.Random(SEED)
    if a.part == "dev":
        defs, extra = defects_dev(ctx, a.limit), {}
    else:
        defs, n_box_only = defects_gold(ctx, a.limit, a.fake)
        extra = {"gold_defects_box_only_skipped": n_box_only}
    W, H = sam3_run._load_image(ctx.path(defs[0]["frame"])).size
    rows = make_hints(defs, rng, W, H)
    if a.part == "gold":
        keep = {"B0", "B-n", "P0", "G0", chosen}
        rows = [r for r in rows if r["cfg"] in keep]
        q, qinfo = qhit_hints(ctx, defs, W, H)
        rows += q
        extra["q_hit"] = qinfo
    RUNS.mkdir(parents=True, exist_ok=True)
    hp = RUNS / f"{tag}hints_{a.part}.jsonl"
    hp.write_text("".join(json.dumps({k: v for k, v in r.items()}, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(defs)} loi / {len({d['frame'] for d in defs})} khung / {len(rows)} prompt; hints sha256 {_sha(hp)[:12]}", flush=True)
    env = run_sam(ctx, seg, defs, rows, RUNS / f"{tag}partial_{a.part}.jsonl", _sha(hp))
    summ = summarize(defs, rows, boot)
    inout = summarize(defs, relabel(rows, lambda r: f"{r['hint']}-{'in' if r['inside'] else 'out'}"
                                    if r["hint"] in BRANCHES else None), boot)
    bal = summarize(defs, [r for r in rows if defs[r["defect"]].get("balanced")], boot) if a.part == "dev" else None
    hint_stats = {b: {"inside_rate": float(np.mean([r["inside"] for r in rows if r["hint"] == b and r["cfg"] == "G0"])),
                      "sigma_median_px": float(np.median([r["sigma"] for r in rows if r["hint"] == b and r["cfg"] == "G0"]))}
                  for b in BRANCHES if any(r["hint"] == b for r in rows)}
    bn = [r["bn_iou"] for r in rows if r["hint"] == "B-n"]
    hint_stats["B-n"] = {"iou_vs_gold_box_median": float(np.median(bn)) if bn else None,
                         "center_shift_px_median": float(np.median([r["bn_center_shift"] for r in rows if r["hint"] == "B-n"])) if bn else None}
    res = {"exp": EXP, "version": "v1.1", "part": a.part, "fake": a.fake, "limit": a.limit, "seed": SEED,
           "params": {"Pb_sigma_x_short_box_side": NOISE_SIGMA, "Pt_sigma_x_mask_thickness": THICK_SIGMA,
                      "repeats": NOISE_REPEATS, "box_jitter": BOX_JITTER, "g_sizes_x_short_image_side": G_SIZES,
                      "G3": "khong chay o P2a (README v1.0 §8 cau 1)"},
           "hint_stats": hint_stats, "summary_in_out": inout, "summary_balanced_le60": bal,
           "n_defects_balanced": sum(bool(d.get("balanced")) for d in defs) if a.part == "dev" else None,
           "hints": {"path": str(hp.relative_to(ROOT)), "sha256": _sha(hp),
                     "n_by_hint": {h: sum(r["hint"] == h for r in rows) for h in sorted({r["hint"] for r in rows})}},
           "n_defects": len(defs), "n_frames": len({d["frame"] for d in defs}), "n_units": len({d["unit"] for d in defs}),
           "env": {**env, **(seg.env() if not a.fake else {})}, "licence": "model_licences.sam3 qua (exp003._seg)",
           "warnings_note": "too_large / outside_cable can mask cap — Hydro khong co -> chi do disconnected", **extra,
           "summary": summ}
    if a.part == "dev":
        c, why = choose(summ)
        res["chosen"] = {"config": c, "rule": why}
    else:
        res["chosen_from_dev"] = chosen
    (RUNS / f"{tag}rows_{a.part}.jsonl").write_text(
        "".join(json.dumps({k: v for k, v in r.items() if k != "prompt"}, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    _write(f"{tag}{a.part}.json", res)


if __name__ == "__main__":
    main()
