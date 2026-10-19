"""LVL-EXP-033 buoc 3b — cham diem xep hang NIEM PHONG (README v0.3 §2.6, FID-014 v1.1 §2.5–§2.6, QD 49 b).
Tap cham = moi anh nhom audit-train + dev-select (group_role.csv); gold / calib / locked KHONG doc. RoleGuard truoc moi lan doc:
op "score" cho tap cham, op "memory" cho bo nho good.
  dinov2      DINOv2-small ca khung bgfill (EXP-031 `dinov2_full`), kNN patch voi bo nho good audit-train (bo nhom lan nhan,
              anh co co mask cap); --folds logo (mac dinh): anh audit-train bo patch CUA CHINH NHOM no · kfold: K=5 fold theo nhom,
              bo ca fold cua no; anh dev-select cham voi toan bo nho. Bo nho rong sau khi bo -> unavailable (khong lui in-sample).
  anomalyclip zero-shot o cap 518 (EXP-031, chay bang .venv-aclip), khoa checkpoint + sha256.
Ghi dan <model>.jsonl (chay tiep khi ngat) -> scores_<model>.csv (phan vi trong luot du 2 nhan + thu hang) -> SEAL_MANIFEST.json
(khong ghi de: phien ban moi = --version moi). KHONG in diem tung anh ra man hinh / log (chi dem + tien do).
  python scripts/run_exp.py LVL-EXP-033 -- python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/score033.py --roles <group_role.csv> --model dinov2 --limit 5 --seal
  .venv-aclip/Scripts/python.exe experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/score033.py --roles <group_role.csv> --model anomalyclip
@req SRS-CS-002 SRS-CS-003 SRS-CS-004"""
import argparse
import csv
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
import zlib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import label_audit as la  # noqa: E402

MANIFEST = ROOT / "projects/linevue/split/v4/manifest.json"
CABLE = ROOT / "data/clean/LineVue_v1_cable"
OUT = ROOT / "runs/LVL-EXP-033/scores_sealed"
AUDIT_LOG = ROOT / "runs/LVL-EXP-033/audit_log.jsonl"
EXP031 = ROOT / "experiments/LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP"
SCORE_ROLES = ("audit-train", "dev-select")
MODELS = ("dinov2", "anomalyclip")
BAD_FLAGS = ("sam3_iou_lt_0.9", "empty_mask", "no_box")       # anh co co nay khong vao bo nho
CFG = {"seed": 20261018, "folds": "logo", "k": 5, "bank_frac": 0.10, "knn_chunk": 1024, "score_frac": 0.01, "score_min_k": 3,
       "dinov2": "EXP-031 dinov2_full (facebook/dinov2-small, 1344 x 756, bicubic, imagenet)",
       "anomalyclip": {"checkpoint": "checkpoints/9_12_4_multiscale_visa/epoch_15.pth",       # EXP-031 resources_anomalyclip.json
                       "checkpoint_sha256": "415c5dcb52668b8c33fb9c1a351c686d632b919df5b384d63fa9ce7a2338ced4",
                       "clip_weights": "ViT-L-14-336px.pt",
                       "clip_sha256": "3035c92b350959924f9f00213499208652fc7ea050643e8b385c2dac08641f02",
                       "input": 518, "features_list": [6, 12, 18, 24], "dpam_layer": 20, "sigma": 4}}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def png(r):
    return Path(r["path"]).with_suffix(".png")


def load_roles(path):
    with Path(path).open(encoding="utf-8") as f:
        return {r["group_id"]: r for r in csv.DictReader(f)}


def load_cable_map(cable):
    """cable_map_full.csv (EXP-022) + cable_map_missing.csv (S0 EXP-033) -> {image_id: dong}; dong sau thang."""
    out = {}
    for name in ("cable_map_full.csv", "cable_map_missing.csv"):
        p = Path(cable) / name
        if p.exists():
            out.update({r["image_id"]: r for r in csv.DictReader(p.open(encoding="utf-8"))})
    return out


# ----------------------------------------------------------------------------- chon tap (thuan, CPU)
def scoring_rows(manifest, roles):
    """Anh nhom audit-train / dev-select. Nhom thieu vai tro / vai tro la / split khac 'train' -> dung (khong in id)."""
    unknown = {r["physical_unit_id"] for r in manifest if r["physical_unit_id"] not in roles}
    bad = {g for g, v in roles.items() if v["role"] not in la.ROLES}
    if unknown or bad:
        raise la.AuditError(f"group_role.csv khong khop manifest: {len(unknown)} nhom thieu vai tro, {len(bad)} vai tro la — dung")
    sel = [r for r in manifest if roles[r["physical_unit_id"]]["role"] in SCORE_ROLES]
    n_bad = sum(1 for r in sel if r["split"] != "train")
    if n_bad:
        raise la.AuditError(f"{n_bad} anh nhom duoc cham co split khac 'train' — dung")
    return sorted(sel, key=lambda r: r["image_id"])


def memory_rows(manifest, roles, cmap):
    """Bo nho good: anh nhan good cua nhom audit-train khong lan nhan, co dong so anh xa mask cap khong co co xau."""
    out = []
    for r in manifest:
        g = roles.get(r["physical_unit_id"], {})
        if g.get("role") != "audit-train" or r["label"] != "good" or str(g.get("mixed_label", "0")) in ("1", "True", "true"):
            continue
        cm = cmap.get(r["image_id"])
        if not cm or not cm.get("crop_sha256") or any(f in (cm.get("flags") or "") for f in BAD_FLAGS):
            continue
        out.append(r)
    return sorted(out, key=lambda r: r["image_id"])


def assign_folds(roles, k=5, seed=CFG["seed"]):
    """kfold: moi nhom audit-train dung 1 fold. Tang (luot, phia) xep, xao trong tang (seed), chia vong tiep noi giua tang."""
    strata = defaultdict(list)
    for gid, v in roles.items():
        if v["role"] == "audit-train":
            strata[(v["run"], v["side"])].append(gid)
    rng, folds, i = random.Random(seed), {}, 0
    for key in sorted(strata):
        gs = sorted(strata[key])
        rng.shuffle(gs)
        for gid in gs:
            folds[gid] = i % k
            i += 1
    return folds


def bucket_of(r, roles, mode, folds):
    """Khoa bo trong bo nho khi cham anh r: logo -> nhom, kfold -> fold; dev-select -> None (dung ca bo nho)."""
    gid = r["physical_unit_id"]
    if roles[gid]["role"] != "audit-train":
        return None
    return gid if mode == "logo" else folds[gid]


def pick_limit(rows, n):
    """--limit: vong qua tang (vai tro, nhan) de thu kho co du loai."""
    by = defaultdict(list)
    for r in rows:
        by[(r["_role"], r["label"])].append(r)
    keys, out, i = sorted(by), [], 0
    while len(out) < min(n, len(rows)):
        q = by[keys[i % len(keys)]]
        if q:
            out.append(q.pop(0))
        i += 1
    return sorted(out, key=lambda r: r["image_id"])


# ----------------------------------------------------------------------------- ghi dan / chay tiep
def read_done(path):
    """{image_id: ban ghi cuoi} tu jsonl; dong cuoi hong (ngat giua chung) bo qua."""
    out = {}
    if Path(path).exists():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            out[d["image_id"]] = d
    return out


def _append(path, rec):
    path, lead = Path(path), ""
    if path.exists() and path.stat().st_size:
        with path.open("rb") as f:
            f.seek(-1, 2)
            lead = "" if f.read(1) == b"\n" else "\n"                # dong cuoi hong (ngat) -> xuong dong truoc
    with path.open("a", encoding="utf-8") as f:
        f.write(lead + json.dumps(rec, ensure_ascii=False) + "\n")


def _rec(r, model, fold, score, status, reason=""):
    s = None if score is None or (isinstance(score, float) and math.isnan(score)) else float(score)
    return {"image_id": r["image_id"], "model": model, "fold": fold, "score": s, "status": status, "reason": reason,
            "group": r["physical_unit_id"], "role": r["_role"], "run": r["run"]}


def available(r, cable):
    miss = [sub for sub in ("bgfill", "mask") if not (Path(cable) / sub / png(r)).exists()]
    return "" if not miss else "thieu " + " + ".join(miss) + " cap (S0)"


# ----------------------------------------------------------------------------- DINOv2 OOF
def run_dinov2(score_rows, mem_rows, roles, *, mode, folds, backend, out_jsonl, cable, seed=CFG["seed"],
               bank_frac=CFG["bank_frac"], log=print):
    """backend = {embed(r)->F[gh,gw,d], take(F_flat, idx)->patch, cat(list)->bank, knn(bank, F, (s, e))->ban do kc[gh,gw]
    (bo cot bank[s:e]), to_score(r, ban_do)->(diem, trang thai)}. Bo nho sap theo khoa bo -> moi khoa la mot doan lien."""
    done = read_done(out_jsonl)
    todo = [r for r in score_rows if r["image_id"] not in done]
    log(f"[dinov2] cham {len(score_rows)} · da co {len(done)} · con {len(todo)} · bo nho {len(mem_rows)} anh · folds {mode}")
    if not todo:
        return
    key = lambda r: str(bucket_of(r, roles, mode, folds))      # noqa: E731
    mem = sorted((r for r in mem_rows if available(r, cable) == ""), key=lambda r: (key(r), r["image_id"]))
    parts, span, n, t0 = [], {}, 0, time.time()
    for i, r in enumerate(mem):
        f = backend["embed"](r)
        flat = f.reshape(-1, f.shape[-1])
        k = max(1, int(round(len(flat) * bank_frac)))
        idx = np.random.default_rng([seed, zlib.crc32(r["image_id"].encode())]).choice(len(flat), k, replace=False)
        parts.append(backend["take"](flat, idx))
        b = key(r)
        s, _ = span.get(b, (n, n))
        n += k
        span[b] = (s, n)
        if i % 100 == 0:
            log(f"  [dinov2] bo nho {i}/{len(mem)} · {time.time() - t0:.0f}s")
    bank = backend["cat"](parts) if parts else None
    for i, r in enumerate(todo):
        b = bucket_of(r, roles, mode, folds)
        fold = "all" if b is None else ("logo" if mode == "logo" else int(b))
        s, e = span.get(str(b), (0, 0)) if b is not None else (0, 0)
        why = available(r, cable)
        if why:
            rec = _rec(r, "dinov2", fold, None, "unavailable", why)
        elif bank is None or n - (e - s) <= 0:
            rec = _rec(r, "dinov2", fold, None, "unavailable", "bo nho good rong sau khi bo nhom / fold cua anh")
        else:
            sc, st = backend["to_score"](r, backend["knn"](bank, backend["embed"](r), (s, e)))
            rec = _rec(r, "dinov2", fold, sc, st)
        _append(out_jsonl, rec)
        if i % 100 == 0 or i == len(todo) - 1:
            log(f"  [dinov2] cham {i + 1}/{len(todo)} · {time.time() - t0:.0f}s")      # khong in diem (niem phong)


# ----------------------------------------------------------------------------- AnomalyCLIP zero-shot
def run_anomalyclip(score_rows, cmap, *, backend, out_jsonl, cable, log=print):
    """backend = {map(r, dong_so_anh_xa)->ban do luoi, to_score(r, ban_do)->(diem, trang thai)}."""
    done = read_done(out_jsonl)
    todo = [r for r in score_rows if r["image_id"] not in done]
    log(f"[anomalyclip] cham {len(score_rows)} · da co {len(done)} · con {len(todo)}")
    t0 = time.time()
    for i, r in enumerate(todo):
        cm = cmap.get(r["image_id"])
        why = available(r, cable) or ("" if cm and cm.get("crop_xyxy") else "khong co crop_xyxy trong so anh xa cap")
        if why:
            rec = _rec(r, "anomalyclip", "zero-shot", None, "unavailable", why)
        else:
            sc, st = backend["to_score"](r, backend["map"](r, cm))
            rec = _rec(r, "anomalyclip", "zero-shot", sc, st)
        _append(out_jsonl, rec)
        if i % 50 == 0 or i == len(todo) - 1:
            log(f"  [anomalyclip] cham {i + 1}/{len(todo)} · {time.time() - t0:.0f}s")


# ----------------------------------------------------------------------------- tong hop + niem phong
def finalize(recs, label_of):
    """recs {image_id: ban ghi} -> list ban ghi + pct_in_run (chi luot co ca 2 nhan trong anh scored) + rank (1 = bat thuong nhat)."""
    rows = [dict(v) for _, v in sorted(recs.items())]
    sc = [d for d in rows if d["status"] == "scored" and d["score"] is not None]
    for i, d in enumerate(sorted(sc, key=lambda d: (-d["score"], d["image_id"]))):
        d["rank"] = i + 1
    by_run = defaultdict(list)
    for d in sc:
        by_run[d["run"]].append(d)
    for run, ds in by_run.items():
        if len({label_of[d["image_id"]] for d in ds}) < 2:
            continue
        v = np.array([d["score"] for d in ds])
        for d in ds:
            d["pct_in_run"] = float(((v < d["score"]).sum() + 0.5 * ((v == d["score"]).sum())) / len(v))
    for d in rows:
        d.setdefault("rank", None)
        d.setdefault("pct_in_run", None)
    return rows


def write_scores_csv(path, rows):
    cols = ["image_id", "model", "fold", "status", "reason", "group", "role", "run", "score", "pct_in_run", "rank"]
    with Path(path).open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def git_state(root=ROOT):
    def g(*a):
        try:
            return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    st = g("status", "--porcelain")
    return {"commit": g("rev-parse", "HEAD"), "dirty": None if st is None else bool(st)}


def write_seal(out_dir, files, config, checkpoints, git=None):
    """SEAL_MANIFEST.json = sha256 tep diem + cau hinh + checkpoint + commit + thoi diem. Da co -> dung (phien ban moi)."""
    p = Path(out_dir) / "SEAL_MANIFEST.json"
    if p.exists():
        raise SystemExit(f"DUNG: {p} da niem phong — khong ghi de; cham lai = --version moi")
    seal = {"exp": "LVL-EXP-033", "step": "3b score --sealed", "created_utc": _now(),
            "files": {Path(f).name: sha256(f) for f in files}, "config": config, "checkpoints": checkpoints,
            "git": git if git is not None else git_state(),
            "note": "Khong mo / khong tao hang tu diem toi khi rubric v1.1 khoa (README §2.6); mo diem = ghi nhat ky."}
    p.write_text(json.dumps(seal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return seal


# ----------------------------------------------------------------------------- backend that (GPU, import nang trong ham)
def _e031(cable):
    sys.path.insert(0, str(EXP031))
    import exp031 as E
    E.CABLE = Path(cable)
    return E


def _mask(cable, r):
    from PIL import Image
    return np.asarray(Image.open(Path(cable) / "mask" / png(r))) > 0


def dinov2_backend(cable):
    import cv2
    import torch
    os.environ.setdefault("HF_HUB_CACHE", str(ROOT / "models" / "hf"))
    os.environ.setdefault("HF_HUB_OFFLINE", "1")                                    # khong tai
    E = _e031(cable)
    cfg = E.C["branches"]["dinov2_full"]
    size, chunk = tuple(cfg["input_wh"]), CFG["knn_chunk"]
    net = E.Dinov2(cfg)

    def knn(bank, f, excl):
        s, e = excl
        q, best = f.reshape(-1, f.shape[-1]), []
        for j in range(0, len(q), chunk):
            sim = q[j:j + chunk] @ bank.T
            if e > s:
                sim[:, s:e] = float("-inf")
            best.append(sim.max(1).values)
        return (1 - torch.cat(best).float()).cpu().numpy().reshape(f.shape[:2])

    def to_score(r, dmap):
        m = _mask(cable, r)
        pm = cv2.resize(dmap, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)
        return E.s0.image_score(E.s0.pixel_to_grid(pm, E.GRID), E.s0.mask_on_grid(m, E.GRID), CFG["score_frac"], CFG["score_min_k"])

    return {"embed": lambda r: net.feats([E.load_img(r)], size)[0],
            "take": lambda flat, idx: flat[torch.from_numpy(idx).to(flat.device)],
            "cat": torch.cat, "knn": knn, "to_score": to_score, "info": net.info()}


def anomalyclip_backend(cable):
    import argparse as ap_
    import torch
    repo = ROOT / "models" / "anomalyclip"
    sys.path.insert(0, str(repo))
    import AnomalyCLIP_lib
    from PIL import Image
    from prompt_ensemble import AnomalyCLIP_PromptLearner
    from scipy.ndimage import gaussian_filter
    from utils import get_transform
    E = _e031(cable)
    c = CFG["anomalyclip"]
    ck, clip_pt = repo / c["checkpoint"], ROOT / "models" / "clip" / c["clip_weights"]
    got = {"checkpoint_sha256": sha256(ck), "clip_sha256": sha256(clip_pt)}
    if got["checkpoint_sha256"] != c["checkpoint_sha256"] or got["clip_sha256"] != c["clip_sha256"]:
        raise SystemExit(f"DUNG: sha256 checkpoint AnomalyCLIP lech EXP-031 {got}")
    torch.manual_seed(111)
    params = {"Prompt_length": 12, "learnabel_text_embedding_depth": 9, "learnabel_text_embedding_length": 4}
    model, _ = AnomalyCLIP_lib.load("ViT-L/14@336px", device="cuda", design_details=params, download_root=str(ROOT / "models" / "clip"))
    model.eval()
    preprocess, _ = get_transform(ap_.Namespace(image_size=c["input"]))
    pl = AnomalyCLIP_PromptLearner(model.to("cpu"), params)
    pl.load_state_dict(torch.load(ck, map_location="cpu")["prompt_learner"])
    pl.to("cuda")
    model.to("cuda")
    model.visual.DAPM_replace(DPAM_layer=c["dpam_layer"])
    with torch.no_grad():
        prompts, tok, comp = pl(cls_id=None)
        tf = model.encode_text_learn(prompts, tok, comp).float()
        tf = torch.stack(torch.chunk(tf, dim=0, chunks=2), dim=1)
        tf = tf / tf.norm(dim=-1, keepdim=True)

    def amap(r, cm):
        ims, tiles, fr = E.tiles_of(r, cm)
        x = torch.stack([preprocess(Image.fromarray(t)) for t in ims]).cuda()
        with torch.no_grad():
            _, patch = model.encode_image(x, c["features_list"], DPAM_layer=c["dpam_layer"])
            am = []
            for p in patch:
                p = p / p.norm(dim=-1, keepdim=True)
                sim, _ = AnomalyCLIP_lib.compute_similarity(p, tf[0])
                sm = AnomalyCLIP_lib.get_similarity_map(sim[:, 1:, :], c["input"])
                am.append((sm[..., 1] + 1 - sm[..., 0]) / 2.0)
            am = torch.stack(am).sum(0).cpu().numpy()
        tm = [gaussian_filter(m, sigma=c["sigma"]) for m in am]
        return E.s0.pixel_to_grid(E.s0.tiles_to_pixel_map(tm, tiles, fr), E.GRID)

    def to_score(r, gmap):
        return E.s0.image_score(gmap, E.s0.mask_on_grid(_mask(cable, r), E.GRID), CFG["score_frac"], CFG["score_min_k"])

    rc = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"map": amap, "to_score": to_score,
            "info": {**c, **got, "repo_commit": rc, "torch": torch.__version__, "uses_linevue_images_to_build": False}}


# ----------------------------------------------------------------------------- main
def main(argv=None, backends=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, default=MANIFEST)
    ap.add_argument("--roles", type=Path, required=True, help="group_role.csv da khoa")
    ap.add_argument("--cable", type=Path, default=CABLE, help="thu muc bgfill/ mask/ cable_map_*.csv")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--version", default="v1")
    ap.add_argument("--model", choices=[*MODELS, "all"], default="all")
    ap.add_argument("--folds", choices=["logo", "kfold"], default=CFG["folds"])
    ap.add_argument("--k", type=int, default=CFG["k"])
    ap.add_argument("--limit", type=int, default=0, help="thu kho: N anh cham -> <out>/dry_<version>")
    ap.add_argument("--seal", action="store_true", help="niem phong voi model da xong (mac dinh: tu niem phong khi du 2 model)")
    ap.add_argument("--audit-log", type=Path, default=AUDIT_LOG)
    a = ap.parse_args(argv)
    backends = backends or {"dinov2": dinov2_backend, "anomalyclip": anomalyclip_backend}
    out_dir = a.out / (f"dry_{a.version}" if a.limit else a.version)
    if (out_dir / "SEAL_MANIFEST.json").exists():
        raise SystemExit(f"DUNG: {out_dir} da niem phong — cham lai = --version moi")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(a.manifest.read_text(encoding="utf-8"))
    roles = load_roles(a.roles)
    cmap = load_cable_map(a.cable)
    rows = [{**r, "_role": roles[r["physical_unit_id"]]["role"]} for r in scoring_rows(manifest, roles)]
    mem = memory_rows(manifest, roles, cmap)
    if a.limit:
        rows = pick_limit(rows, a.limit)
        mem = mem[: max(2, 2 * a.limit)]
    guard = la.RoleGuard(roles, manifest, a.audit_log, by="score033.py")
    guard.filter([r["image_id"] for r in rows], "score", "EXP-033 3b cham niem phong")       # truoc khi doc anh nao
    guard.filter([r["image_id"] for r in mem], "memory", "EXP-033 3b bo nho good")
    folds = assign_folds(roles, a.k, CFG["seed"]) if a.folds == "kfold" else {}
    print(f"[score033] cham {len(rows)} anh ({sum(r['_role'] == 'audit-train' for r in rows)} audit-train / "
          f"{sum(r['_role'] == 'dev-select' for r in rows)} dev-select) · bo nho {len(mem)} · thieu bgfill/mask "
          f"{sum(1 for r in rows if available(r, a.cable))} · -> {out_dir}", flush=True)
    info = {}
    log = lambda s: print(s, flush=True)                                                   # noqa: E731
    for m in (MODELS if a.model == "all" else (a.model,)):
        jl = out_dir / f"{m}.jsonl"
        if all(r["image_id"] in read_done(jl) for r in rows):
            log(f"[{m}] da du {len(rows)} anh")
            continue
        be = backends[m](a.cable)
        info[m] = be.get("info", {})
        if m == "dinov2":
            run_dinov2(rows, mem, roles, mode=a.folds, folds=folds, backend=be, out_jsonl=jl, cable=a.cable, log=log)
        else:
            run_anomalyclip(rows, cmap, backend=be, out_jsonl=jl, cable=a.cable, log=log)
        (out_dir / f"resources_{m}.json").write_text(json.dumps(info[m], ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    label_of = {r["image_id"]: r["label"] for r in rows}
    files, complete = [], []
    for m in MODELS:
        jl = out_dir / f"{m}.jsonl"
        recs = {k: v for k, v in read_done(jl).items() if k in label_of}
        if len(recs) < len(rows):
            continue
        complete.append(m)
        csv_p = out_dir / f"scores_{m}.csv"
        fin = finalize(recs, label_of)
        write_scores_csv(csv_p, fin)
        files += [jl, csv_p] + ([out_dir / f"resources_{m}.json"] if (out_dir / f"resources_{m}.json").exists() else [])
        st = defaultdict(int)
        for d in fin:
            st[d["status"]] += 1
        log(f"[{m}] xong {len(fin)} anh · trang thai {dict(st)}")
    if complete and (a.seal or len(complete) == len(MODELS)):
        cfg = {**CFG, "folds": a.folds, "k": a.k, "limit": a.limit, "models": complete, "n_score": len(rows), "n_memory": len(mem),
               "manifest_sha256": sha256(a.manifest), "roles_sha256": sha256(a.roles),
               "cable_maps_sha256": {n: sha256(a.cable / n) for n in ("cable_map_full.csv", "cable_map_missing.csv") if (a.cable / n).exists()}}
        ck = {m: json.loads((out_dir / f"resources_{m}.json").read_text(encoding="utf-8")) for m in complete
              if (out_dir / f"resources_{m}.json").exists()}
        write_seal(out_dir, files, cfg, ck)
        log(f"NIEM PHONG {out_dir / 'SEAL_MANIFEST.json'} · model {complete}")
    else:
        log(f"chua niem phong: model xong {complete} / {list(MODELS)}")


if __name__ == "__main__":
    main()
