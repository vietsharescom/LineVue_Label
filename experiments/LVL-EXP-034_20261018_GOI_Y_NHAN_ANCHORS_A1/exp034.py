"""LVL-EXP-034 v0.2 — FID-015 dot A1: goi y nhan lop bang anh mau (anchors) tren Hydro TRAIN v3, vung oracle (mask / box chuyen gia).
5-fold nhom theo loi vat ly (seed 20261018; gom truoc cap dHash <= 2 cung lop vao cung fold — §8 cau 3), kiem fallback patch tren CPU
truoc GPU (dung neu o lop x che do >= 40 % — §8 cau 1), DINOv2-small 448 fp16 (5 embedding, mot lan), luoi 15 cau hinh x K {1, 3, 5, all},
gop out-of-fold, chi so chinh top-1 macro 7 lop CAP LOI VAT LY, diem chon = trung binh K {3, 5, all} x {mask, box}, bootstrap cum ghep cap,
coverage–accuracy + diem lam viec, xao nhan anchors (sanity). Gold KHONG doc: moi vung gold / ngoai TRAIN toi embedding / cham -> GoldLeak.
Chay tu goc repo:
  python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py split
  python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py patches
  python scripts/run_exp.py LVL-EXP-034 -- python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py embed --limit 20
  python scripts/run_exp.py LVL-EXP-034 -- python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py embed
  python experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py score
  --fake (embed / score): encoder gia lap tren CPU, ghi runs/LVL-EXP-034/fake/ — chi kiem duong ong, KHONG phai ket qua.
@req SRS-CS-001 SRS-CS-009"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import anchors as A  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
EXP = C["exp"]
SEED = C["seed"]
RES, RUNS = HERE / "results", ROOT / "runs" / EXP
MODES = tuple(C["score"]["modes"])                  # ("mask", "box") = Q-oracle-mask / Q-oracle-box
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
E31 = ROOT / "experiments" / "LVL-EXP-031_20261017_FID013_VONG1_DINOV2_PATCHCORE_ANOMALYCLIP" / "exp031.py"
CFG_ORDER = {"E-crop0": (0, 0.0), "E-crop25": (0, 0.25), "E-crop50": (0, 0.5), "E-mask": (1, 0.25), "E-early": (2, 0.25)}


class GoldLeak(A.AnchorError):
    pass


def _sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _sha_obj(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=_js) + "\n", encoding="utf-8", newline="\n")
    print("->", path, flush=True)
    return _sha_file(path)


def _js(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return sorted(o) if isinstance(o, set) else list(o)
    raise TypeError(type(o))


def _f(x):
    return None if x is None or not np.isfinite(x) else float(x)


# ----------------------------------------------------------------------------- du lieu + rao chan gold
def load_ctx():
    sys.path.insert(0, str(E3))
    import exp003
    c3 = exp003.cfg_load()
    if (E3 / "config.yaml").resolve() != (ROOT / C["data"]["exp003_config"]).resolve():
        raise SystemExit("config exp003 lech config.yaml EXP-034")
    return exp003.Ctx(c3)


def gold_guard(ctx):
    """Rao chan (chi id + metadata phep chia, KHONG doc nhan / anh gold): khung TRAIN v3; khung gold v1; loi vat ly cua khung gold."""
    from lvl.data import read_ids
    gf = set(read_ids(ROOT / C["data"]["gold_frames"]))
    s = ctx.sp.s
    gu = {u for f in gf for u in s.image_meta.get(f, {}).get("units", [])}
    return {"train": set(ctx.train), "gold_frames": gf, "gold_units": gu, "gold_shas": set()}


def assert_no_gold(items, guard):
    """Moi vung (frame, unit, sha256?) phai thuoc TRAIN, khong thuoc gold. Vi pham -> GoldLeak (dung ngay, khong bo qua)."""
    bad = [r for r in items if r["frame"] in guard["gold_frames"] or r["frame"] not in guard["train"]
           or r["unit"] in guard["gold_units"] or (r.get("sha256") and r["sha256"] in guard["gold_shas"])]
    if bad:
        raise GoldLeak(f"{len(bad)} vung gold / ngoai TRAIN toi A1 (vd {bad[0].get('region_id', bad[0]['frame'])}) — dung")
    return True


def build_regions(ctx, hashes):
    """Moi nhan TRAIN = mot vung: lo co mask -> Q-oracle-mask (khung cat = bbox mask), chi box -> Q-oracle-box (khung = box)."""
    from lvl import masks
    out, skipped = [], []
    s = ctx.sp.s
    for f in sorted(ctx.train):
        W, H, _ = ctx.meta[f]
        for k, a in enumerate(ctx.ann.get(f, [])):
            if a["mask"] is not None:
                box, mode = masks.bbox_from_mask(masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)), "mask"
            else:
                box, mode = tuple(a["bbox"]), "box"
            rid = f"{f}#{k}"
            if box is None or box[2] < 1 or box[3] < 1:
                skipped.append(rid)
                continue
            out.append({"region_id": rid, "frame": f, "k": k, "cls": a["class_id"], "unit": a["unit"],
                        "defect": f"{a['unit']}|{a['class_id']}", "mode": mode, "box": [float(v) for v in box],
                        "ann_box": [float(v) for v in a["bbox"]], "video": s.image_meta[f]["video"], "wh": [W, H],
                        "sha256": hashes[f]["sha256"]})
    return out, skipped


def get_mask_fn(ctx):
    from lvl import masks

    def get(r):
        a = ctx.ann[r["frame"]][r["k"]]
        W, H = r["wh"]
        if r["mode"] == "mask":
            return masks.decode(a["mask"], *a["mask"]["size"]).astype(bool)
        m = np.zeros((H, W), bool)
        x, y, w, h = r["box"]
        m[int(np.floor(y)):int(np.ceil(y + h)), int(np.floor(x)):int(np.ceil(x + w))] = True
        return m
    return get


def get_image_fn(ctx):
    def get(r):
        from PIL import Image
        return np.asarray(Image.open(ctx.path(r["frame"])).convert("RGB"))
    return get


# ----------------------------------------------------------------------------- split (CPU)
def frame_hashes(ctx, frames, cache):
    """sha256 + dHash (lvl.manifest.dhash) moi khung TRAIN, cache theo (duong dan, kich thuoc, mtime)."""
    from lvl import manifest
    old = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    out, t0 = {}, time.time()
    for i, f in enumerate(sorted(frames)):
        p = Path(ctx.path(f))
        st = p.stat()
        key = [str(p), st.st_size, int(st.st_mtime)]
        if old.get(f, {}).get("key") == key:
            out[f] = old[f]
        else:
            out[f] = {"key": key, "sha256": _sha_file(p), "dhash": manifest.dhash(p)}
        if i % 500 == 0:
            print(f"  hash {i} / {len(frames)} · {time.time() - t0:.0f} s", flush=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out), encoding="utf-8")
    return out


def near_dup_frames(dh, bits):
    """Cap khung KHAC nhau co Hamming dHash <= bits. dh: {frame: hex}. Tra [(f, g, d)]."""
    fs = sorted(dh)
    h = np.array([int(dh[f], 16) for f in fs], dtype=np.uint64)
    out = []
    for i in range(len(fs) - 1):
        x = (h[i] ^ h[i + 1:]).view(np.uint8).reshape(-1, 8)
        d = np.unpackbits(x, axis=1).sum(1)
        for j in np.nonzero(d <= bits)[0]:
            out.append((fs[i], fs[i + 1 + j], int(d[j])))
    return out


def unit_pairs(frame_pairs, regions):
    """Cap khung gan trung -> cap loi vat ly (unit khac nhau) — tach cung lop / khac lop."""
    fu = defaultdict(set)
    for r in regions:
        fu[r["frame"]].add((r["unit"], r["cls"]))
    same, cross = set(), set()
    for f, g, _ in frame_pairs:
        for u, c in fu.get(f, ()):
            for v, d in fu.get(g, ()):
                if u != v:
                    (same if c == d else cross).add(tuple(sorted((u, v))))
    return sorted(same), sorted(cross - same)


def assign_folds(unit_classes, same_pairs, n_folds, seed):
    """Nhom = loi vat ly (unit goc — mot unit nhieu lop o MOT fold) + gom cap dHash cung lop (union-find). Xao nhom (seed), gan lan
    luot vao fold co tai chuan hoa (so loi / tong loi cua lop) nho nhat -> moi lop chia 5 phan gan bang nhau. Tra ({unit: fold}, nhom gop)."""
    par = {u: u for u in unit_classes}

    def find(u):
        while par[u] != u:
            par[u] = par[par[u]]
            u = par[u]
        return u
    for u, v in same_pairs:
        if u in par and v in par:
            a, b = find(u), find(v)
            if a != b:
                par[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for u in sorted(unit_classes):
        groups[find(u)].append(u)
    gl = sorted(sorted(g) for g in groups.values())
    random.Random(seed).shuffle(gl)
    total = Counter(c for u in unit_classes for c in unit_classes[u])
    cnt = defaultdict(lambda: [0] * n_folds)
    fold = {}
    for g in gl:
        cn = Counter(c for u in g for c in unit_classes[u])
        f = min(range(n_folds), key=lambda f: (sum((cnt[c][f] + n) / total[c] for c, n in cn.items()),
                                                sum(cnt[c][f] for c in cn), f))
        for u in g:
            fold[u] = f
        for c, n in cn.items():
            cnt[c][f] += n
    return fold, [g for g in gl if len(g) > 1]


def make_folds(regions, same_pairs, cross_pairs, n_folds=5, seed=SEED, group_same=True, fix_scope="all"):
    """5 fold: fold f -> A-dev = unit fold f, A-anchor = con lai; roi anchors.fix_near_dups (cap vat -> chuyen loi A-dev sang A-anchor,
    ghi so). Tra {unit_fold, folds: [{roles, moved}], merged_groups}."""
    uc = defaultdict(set)
    for r in regions:
        uc[r["unit"]].add(r["cls"])
    fold, merged = assign_folds(uc, same_pairs if group_same else [], n_folds, seed)
    fix_pairs = list(same_pairs) + (list(cross_pairs) if fix_scope == "all" else [])
    out = []
    for f in range(n_folds):
        roles = {u: "A-dev" if fold[u] == f else "A-anchor" for u in uc}
        roles, moved = A.fix_near_dups(roles, fix_pairs)
        out.append({"fold": f, "roles": roles, "moved": sorted(set(moved))})
    return {"unit_fold": fold, "folds": out, "merged_groups": merged, "unit_classes": {u: sorted(c) for u, c in uc.items()}}


def check_folds(F, same_pairs, cross_pairs, regions, fix_scope="all"):
    """C0: khong unit hai phia; 0 cap vat (theo pham vi fix); moi loi o A-dev <= 1 lan; anchors ∩ A-dev = ∅ moi fold."""
    pairs = list(same_pairs) + (list(cross_pairs) if fix_scope == "all" else [])
    dev_count = Counter()
    for fd in F["folds"]:
        ro = fd["roles"]
        dev = {u for u, r in ro.items() if r == "A-dev"}
        dev_count.update(dev)
        vat = [(a, b) for a, b in pairs if {ro.get(a), ro.get(b)} == {"A-anchor", "A-dev"}]
        if vat:
            raise A.AnchorError(f"fold {fd['fold']}: {len(vat)} cap dHash vat hai phia")
        anchors = [{"anchor_id": r["region_id"], "unit": r["unit"]} for r in regions if ro[r["unit"]] == "A-anchor"]
        A.check_disjoint(anchors, dev_units=dev)
    if any(n > 1 for n in dev_count.values()):
        raise A.AnchorError("loi vat ly o A-dev > 1 lan")
    return {"dev_once": sum(n == 1 for n in dev_count.values()), "dev_never": len(F["unit_fold"]) - len(dev_count)}


def side_counts(regions, roles):
    out = {}
    for side in ("A-anchor", "A-dev"):
        rs = [r for r in regions if roles[r["unit"]] == side]
        out[side] = {c: {"defects": len({r["defect"] for r in rs if r["cls"] == c}), "frames": len({r["frame"] for r in rs if r["cls"] == c}),
                         "regions": sum(r["cls"] == c for r in rs), "videos": len({r["video"] for r in rs if r["cls"] == c}),
                         "mask": sum(r["cls"] == c and r["mode"] == "mask" for r in rs)}
                     for c in sorted({r["cls"] for r in regions})}
    return out


def cmd_split(a):
    ctx = load_ctx()
    guard = gold_guard(ctx)
    hashes = frame_hashes(ctx, ctx.train, RUNS / "frame_hashes.json")
    regions, skipped = build_regions(ctx, hashes)
    assert_no_gold(regions, guard)
    sc = C["split"]
    fp = near_dup_frames({f: hashes[f]["dhash"] for f in {r["frame"] for r in regions}}, sc["dhash_bits"])
    same, cross = unit_pairs(fp, regions)
    F = make_folds(regions, same, cross, sc["n_folds"], SEED, sc["group_same_class"], sc["fix_scope"])
    c0 = check_folds(F, same, cross, regions, sc["fix_scope"])
    rsha = _write(RUNS / "regions.json", regions)
    folds = []
    for fd in F["folds"]:
        ro = fd["roles"]
        lost = [r for r in regions if r["unit"] in set(fd["moved"]) and F["unit_fold"][r["unit"]] == fd["fold"]]
        anc = [{"anchor_id": r["region_id"], "sha256": r["sha256"], "unit": r["unit"], "cls": r["cls"]} for r in regions if ro[r["unit"]] == "A-anchor"]
        folds.append({"fold": fd["fold"], "dev_units": sorted(u for u, x in ro.items() if x == "A-dev"), "moved": fd["moved"],
                      "moved_lost": {"defects": dict(Counter(c for c in (d.split("|")[1] for d in {r["defect"] for r in lost}))),
                                     "regions": dict(Counter(r["cls"] for r in lost))},
                      "counts": side_counts(regions, ro), "anchors_version_k_all": A.anchors_version(anc)})
    res = {"exp": EXP, "seed": SEED, "n_folds": sc["n_folds"], "split_version": ctx.c["data"]["split_version"], "dhash_bits": sc["dhash_bits"],
           "group_same_class": sc["group_same_class"], "fix_scope": sc["fix_scope"],
           "regions": {"path": str((RUNS / "regions.json").relative_to(ROOT)), "sha256": rsha, "n": len(regions),
                       "n_mask": sum(r["mode"] == "mask" for r in regions), "skipped_empty_box": skipped},
           "n_frames": len({r["frame"] for r in regions}), "n_defects": len({r["defect"] for r in regions}),
           "n_units_raw": len(F["unit_fold"]), "units_multi_class": sorted(u for u, c in F["unit_classes"].items() if len(c) > 1),
           "dhash": {"frame_pairs": len(fp), "unit_pairs_same_class": len(same), "unit_pairs_cross_class": len(cross),
                     "merged_groups": F["merged_groups"]},
           "c0": c0, "unit_fold": F["unit_fold"], "folds": folds,
           "gold_guard": {"gold_frames": len(guard["gold_frames"]), "gold_units": len(guard["gold_units"]),
                          "gold_sha256": "khong kiem — A1 khong mo anh gold; rao = id khung + unit + TRAIN v3"}}
    sha = _write(RES / "folds.json", res)
    print(f"folds.json sha256 {sha[:12]} · {len(regions)} vung / {res['n_defects']} loi · dHash {len(fp)} cap khung, "
          f"{len(same)} cap loi cung lop (gom), {len(cross)} khac lop · chuyen: {[len(f['moved']) for f in folds]}", flush=True)
    for fd in folds:
        print(f"  fold {fd['fold']} A-dev loi:", {c: v["defects"] for c, v in fd["counts"]["A-dev"].items()}, flush=True)


def load_split():
    F = json.loads((RES / "folds.json").read_text(encoding="utf-8"))
    p = ROOT / F["regions"]["path"]
    if _sha_file(p) != F["regions"]["sha256"]:
        raise SystemExit(f"DUNG: sha256 {p.name} lech folds.json — chay lai split")
    return F, json.loads(p.read_text(encoding="utf-8"))


def fold_roles(F):
    """-> [ {unit: role} ] moi fold (A-dev = fold f tru loi bi chuyen)."""
    out = []
    for fd in F["folds"]:
        dev = set(fd["dev_units"])
        out.append({u: ("A-dev" if u in dev else "A-anchor") for u in F["unit_fold"]})
    return out


# ----------------------------------------------------------------------------- patches (CPU, truoc GPU)
def membership(crop_mask, size, grid):
    """Mask da cat + dem vuong -> doi co `size` (do phu, khong nhi phan hoa) -> anchors.patch_membership luoi grid x grid."""
    import cv2
    m = np.asarray(crop_mask, np.float32)
    m = cv2.resize(m, (size, size), interpolation=cv2.INTER_AREA if m.shape[0] > size else cv2.INTER_LINEAR)
    return A.patch_membership(m, (grid, grid))


def patch_table(rows, bins, stop_frac, min_patches=A.MIN_PATCHES):
    """rows: [{cls, mode, n, w, h, area}] -> bang lop x che do: ti le fallback (< min_patches), histogram, co vet; stop neu o nao >= stop_frac."""
    cells, stop = {}, []
    for c in sorted({r["cls"] for r in rows}):
        for m in MODES:
            rs = [r for r in rows if r["cls"] == c and r["mode"] == m]
            if not rs:
                continue
            fb = sum(r["n"] < min_patches for r in rs) / len(rs)
            hist = {(f"{lo}" if lo == hi else (f">={lo}" if hi >= 100000 else f"{lo}-{hi}")): sum(lo <= r["n"] <= hi for r in rs) for lo, hi in bins}
            cells[f"{c}|{m}"] = {"n": len(rs), "fallback": sum(r["n"] < min_patches for r in rs), "fallback_frac": fb, "hist": hist,
                                 "patches_median": float(np.median([r["n"] for r in rs])),
                                 "box_w_median": float(np.median([r["w"] for r in rs])), "box_h_median": float(np.median([r["h"] for r in rs])),
                                 "area_median_px": float(np.median([r["area"] for r in rs]))}
            if fb >= stop_frac:
                stop.append(f"{c}|{m}")
    return {"cells": cells, "stop": bool(stop), "stop_cells": stop, "stop_frac": stop_frac, "min_patches": min_patches}


def cmd_patches(a):
    ctx = load_ctx()
    F, regions = load_split()
    assert_no_gold(regions, gold_guard(ctx))
    pc, gm = C["patches"], get_mask_fn(ctx)
    rows, per = [], {}
    for i, r in enumerate(regions):
        m = gm(r)
        _, n = membership(A.crop_mask_square(m, r["box"], pc["margin"]), pc["input"], pc["grid"])
        rows.append({"cls": r["cls"], "mode": r["mode"], "n": n, "w": r["box"][2], "h": r["box"][3], "area": int(m.sum())})
        per[r["region_id"]] = n
        if i % 500 == 0:
            print(f"  patches {i} / {len(regions)}", flush=True)
    t = patch_table(rows, pc["bins"], pc["stop_frac"], pc["min_patches"])
    psha = _write(RUNS / "patches_regions.json", per)
    _write(RES / "patches.json", {"exp": EXP, "params": pc, "regions_sha256": F["regions"]["sha256"], "per_region": {
        "path": str((RUNS / "patches_regions.json").relative_to(ROOT)), "sha256": psha}, **t})
    for k, v in t["cells"].items():
        print(f"  {k:24s} n {v['n']:4d} fallback {v['fallback_frac']:.1%}", flush=True)
    if t["stop"]:
        print(f"DUNG TRUOC GPU: fallback >= {pc['stop_frac']:.0%} o {t['stop_cells']} — bao Andy (README §2.2)", flush=True)
        sys.exit(2)


# ----------------------------------------------------------------------------- embed (GPU)
def _exp031():
    spec = importlib.util.spec_from_file_location("exp031", E31)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_encoder(ecfg, fp32=False):
    """DINOv2-small qua cach nap cua EXP-031 (models/hf, offline); tra CLS + patch token (chua chuan hoa) dang fp32 numpy."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    e31 = _exp031()

    class Enc(e31.Dinov2):
        def __init__(self):
            import torch
            from transformers import AutoModel
            self.cfg, self.fp32, self.size = ecfg, fp32, ecfg["input"]
            self.name = ecfg["model"] + (" fp32" if fp32 else " fp16")
            self.m = AutoModel.from_pretrained(ecfg["model"], cache_dir=str(e31.HF_CACHE), local_files_only=True,
                                               dtype=torch.float32 if fp32 else torch.float16).cuda().eval()

        def forward(self, ims):
            import torch
            g = self.size // 14
            cls, tok = [], []
            for j in range(0, len(ims), ecfg["batch"]):
                x = e31.to_tensor(ims[j:j + ecfg["batch"]], self.size, ecfg["interp"]).cuda()
                with torch.inference_mode():
                    h = self.m(pixel_values=x if self.fp32 else x.half()).last_hidden_state.float()
                if h.shape[1] != 1 + g * g:
                    raise SystemExit(f"DUNG: {h.shape[1] - 1} patch token, can {g} x {g} (checklist 3)")
                cls.append(h[:, 0].cpu().numpy())
                tok.append(h[:, 1:].reshape(len(h), g, g, -1).cpu().numpy())
            return np.concatenate(cls), np.concatenate(tok)

        def describe(self):
            import torch
            return {**self.info(), "precision": "fp32" if fp32 else "fp16", "torch": torch.__version__, "input": self.size,
                    "interp": ecfg["interp"], "norm": ecfg["norm"]}
    return Enc()


class FakeEncoder:
    """CPU gia lap (chi kiem duong ong / test): CLS = trung binh mau + vi tri; token = mau tung o 32 x 32. KHONG phai ket qua."""
    name, size, dim = "fake", 448, 8

    def __init__(self, size=448):
        self.size, self.calls = size, 0

    def forward(self, ims):
        import cv2
        self.calls += 1
        g = self.size // 14
        cls, tok = [], []
        for im in ims:
            x = cv2.resize(np.asarray(im, np.float32), (g, g), interpolation=cv2.INTER_AREA) / 255.0
            x = x if x.ndim == 3 else x[..., None].repeat(3, -1)
            t = np.concatenate([x, x ** 2, np.full(x.shape[:2] + (2,), x.mean())], -1)
            tok.append(t)
            cls.append(t.reshape(-1, self.dim).mean(0) + np.arange(self.dim) * 1e-3)
        return np.stack(cls), np.stack(tok)

    def describe(self):
        return {"model": "fake", "revision": None, "weights_sha256": None, "precision": "fp32", "input": self.size}


def embed_regions(enc, img, regs, get_mask, size, margin=0.25):
    """Mot khung, nhieu vung -> (n, 5, d) theo anchors.EMBEDDINGS + meta (patches_in_mask, low_patch_count, fallback)."""
    grid = size // 14
    crops, sels = [], []
    for r in regs:
        cm = A.crop_mask_square(get_mask(r), r["box"], margin)
        c25, _ = A.crop_square(img, r["box"], A.CROP_MARGIN["E-crop25"])
        sel, n = membership(cm, size, grid)
        crops += [A.crop_square(img, r["box"], A.CROP_MARGIN["E-crop0"])[0], c25,
                  A.crop_square(img, r["box"], A.CROP_MARGIN["E-crop50"])[0], A.early_mask(c25, cm)]
        sels.append((sel, n))
    cls, tok = enc.forward(crops)
    vecs, metas = [], []
    for i, (sel, n) in enumerate(sels):
        c25 = cls[4 * i + 1]
        v = {"E-crop0": cls[4 * i], "E-crop25": c25, "E-crop50": cls[4 * i + 2]}
        v["E-mask"], fm = A.region_embedding("E-mask", cls_token=c25, tokens=tok[4 * i + 1], sel=sel)
        v["E-early"], fe = A.region_embedding("E-early", cls_token=c25, tokens=tok[4 * i + 3], sel=sel)
        vecs.append(np.stack([np.asarray(v[e], np.float32) for e in A.EMBEDDINGS]))
        metas.append({"patches_in_mask": n, "low_patch_count": fm["low_patch_count"], "embedding_fallback": fm["embedding_fallback"]})
    return np.stack(vecs), metas


def run_embed(regions, enc, get_image, get_mask, out_dir, header, guard, flush=64, stop_after=None, dtype=np.float16):
    """Ghi dan (CA-027): moi ~flush vung -> part_NNNNN.npz (ghi tam roi doi ten) + mot dong index.jsonl. Dong dau index = header
    (sha256 danh sach vung + encoder + tien xu ly); chay lai cung lenh -> bo qua vung da co; header khac -> dung, khong tron."""
    assert_no_gold(regions, guard)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    idx = out_dir / "index.jsonl"
    done, n_parts = set(), 0
    if idx.exists():
        lines = idx.read_text(encoding="utf-8").splitlines()
        if not lines or json.loads(lines[0]) != header:
            raise SystemExit(f"{idx} thuoc header khac — doi ten / xoa tay, khong tron")
        good = [lines[0]]
        for i, line in enumerate(lines[1:], 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                if i != len(lines) - 1:
                    raise SystemExit(f"{idx} hong o dong {i + 1}")
                break
            if not (out_dir / rec["part"]).exists():
                break
            good.append(line)
            done |= set(rec["region_ids"])
        if len(good) != len(lines):
            idx.write_text("\n".join(good) + "\n", encoding="utf-8")
        n_parts = len(good) - 1
        print(f"tiep tuc: {len(done)} / {len(regions)} vung da co ({n_parts} part)", flush=True)
    else:
        idx.write_text(json.dumps(header) + "\n", encoding="utf-8")
    by_f = defaultdict(list)
    for r in regions:
        if r["region_id"] not in done:
            by_f[r["frame"]].append(r)
    buf_v, buf_m, buf_id = [], {}, []
    t0, n_done, t_warm = time.time(), 0, None

    def dump():
        nonlocal n_parts, buf_v, buf_m, buf_id
        name = f"part_{n_parts:05d}.npz"
        tmp = out_dir / (name + ".tmp.npz")
        np.savez(tmp, emb=np.concatenate(buf_v).astype(dtype), ids=np.array(buf_id))
        os.replace(tmp, out_dir / name)
        with idx.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"part": name, "region_ids": buf_id, "meta": buf_m}) + "\n")
        n_parts += 1
        buf_v, buf_m, buf_id = [], {}, []
    for f in sorted(by_f):
        regs = by_f[f]
        assert_no_gold(regs, guard)
        v, ms = embed_regions(enc, get_image(regs[0]), regs, get_mask, enc.size)
        buf_v.append(v)
        buf_id += [r["region_id"] for r in regs]
        buf_m.update({r["region_id"]: m for r, m in zip(regs, ms)})
        n_done += len(regs)
        if t_warm is None:
            t_warm = time.time()
        if len(buf_id) >= flush:
            dump()
            if stop_after and n_parts >= stop_after:
                raise KeyboardInterrupt("stop_after (gia lap ngat giua chung)")
            if n_parts % 5 == 0:
                el = time.time() - t0
                print(f"  {n_done} / {len(regions) - len(done)} vung · {el:.0f} s · con ~{el / n_done * (len(regions) - len(done) - n_done) / 60:.0f} phut", flush=True)
    if buf_id:
        dump()
    sec = time.time() - t0
    return {"regions_new": n_done, "regions_resumed": len(done), "sec": round(sec, 1),
            "regions_per_s_after_warmup": (n_done - 1) / max(1e-9, time.time() - t_warm) if n_done > 1 else None}


def finalize_embed(regions, out_dir):
    """Gom part -> embeddings.npy (N, 5, d) theo thu tu vung + embeddings_index.json (id, meta, sha256). Thieu / trung vung -> dung."""
    out_dir = Path(out_dir)
    lines = (out_dir / "index.jsonl").read_text(encoding="utf-8").splitlines()
    header, recs = json.loads(lines[0]), [json.loads(x) for x in lines[1:]]
    vec, meta = {}, {}
    for rec in recs:
        z = np.load(out_dir / rec["part"])
        for rid, v in zip(z["ids"].tolist(), z["emb"]):
            if rid in vec:
                raise SystemExit(f"vung trung trong part: {rid}")
            vec[rid] = v
        meta.update(rec["meta"])
    ids = [r["region_id"] for r in regions]
    miss = [i for i in ids if i not in vec]
    if miss:
        raise SystemExit(f"thieu {len(miss)} vung (vd {miss[0]}) — chay lai embed")
    E = np.stack([vec[i] for i in ids])
    np.save(out_dir / "embeddings.npy", E)
    info = {"header": header, "variants": list(A.EMBEDDINGS), "shape": list(E.shape), "dtype": str(E.dtype), "region_ids": ids,
            "meta": {i: meta[i] for i in ids}, "embeddings_sha256": _sha_file(out_dir / "embeddings.npy")}
    _write(out_dir / "embeddings_index.json", info)
    return E, info


def select_dry(regions, n):
    """Thu kho: n vung rai vong qua (lop, che do) theo thu tu id — co ca mask + box, nhieu lop."""
    by = defaultdict(list)
    for r in sorted(regions, key=lambda r: r["region_id"]):
        by[(r["cls"], r["mode"])].append(r)
    keys, out = sorted(by), []
    while len(out) < n and any(by.values()):
        for k in keys:
            if by[k] and len(out) < n:
                out.append(by[k].pop(0))
    return out


def dry_checks(regions, E, info, enc, get_image, get_mask, ecfg, patches_ref):
    """Checklist thu kho §3.1 (muc 1, 2, 3, 5, 6, 11) tren cac vung --limit."""
    n = min(ecfg["dry_repeat"], len(regions))
    out = {}
    v2 = np.stack([embed_regions(enc, get_image(r), [r], get_mask, enc.size)[0][0] for r in regions[:n]])
    out["1_reproducible_max_abs_diff"] = float(np.abs(v2.astype(np.float16).astype(np.float32) - E[:n].astype(np.float32)).max())
    En = A.l2n(E.astype(np.float32))
    out["6_finite"] = bool(np.isfinite(E.astype(np.float32)).all())
    out["6_norm_after_l2n"] = [float(np.linalg.norm(En, axis=-1).min()), float(np.linalg.norm(En, axis=-1).max())]
    cos = np.einsum("ivd,jvd->vij", En, En)
    out["6_cosine_range"] = [float(cos.min()), float(cos.max())]
    out["3_grid"] = f"{enc.size // 14} x {enc.size // 14} (assert trong Enc.forward)"
    if patches_ref:
        mism = [r["region_id"] for r in regions if info["meta"][r["region_id"]]["patches_in_mask"] != patches_ref.get(r["region_id"])]
        out["5_patches_match_cpu"] = {"n_mismatch": len(mism), "examples": mism[:5]}
    if not isinstance(enc, FakeEncoder):
        e32 = make_encoder(ecfg, fp32=True)
        w = np.stack([embed_regions(e32, get_image(r), [r], get_mask, e32.size)[0][0] for r in regions[:max(n, min(10, len(regions)))]])
        m = len(w)
        Wn, Hn = A.l2n(w), En[:m]
        out["2_fp16_vs_fp32_cosine"] = {e: [float(x) for x in (Wn[:, k] * Hn[:, k]).sum(1)] for k, e in enumerate(A.EMBEDDINGS)}
        rank_change = {}
        for k, e in enumerate(A.EMBEDDINGS):                    # ngan hang mini = chinh m vung (bo duong cheo)
            s16, s32 = Hn[:, k] @ Hn[:, k].T, Wn[:, k] @ Wn[:, k].T
            s16[np.arange(m), np.arange(m)] = s32[np.arange(m), np.arange(m)] = -np.inf
            t16, t32 = np.argsort(-s16, 1, kind="stable")[:, :3], np.argsort(-s32, 1, kind="stable")[:, :3]
            rank_change[e] = {"top1_changed": int((t16[:, 0] != t32[:, 0]).sum()), "top3_changed": int((t16 != t32).any(1).sum()), "n": m}
        out["2_rank_change_fp16_vs_fp32_mini_bank"] = rank_change
        del e32
    return out


def cmd_embed(a):
    ctx = load_ctx()
    guard = gold_guard(ctx)
    F, regions = load_split()
    assert_no_gold(regions, guard)
    pj = RES / "patches.json"
    if not pj.exists():
        raise SystemExit("DUNG: chua co results/patches.json — chay `patches` (CPU) truoc GPU (README §2.2)")
    P = json.loads(pj.read_text(encoding="utf-8"))
    if P["stop"] and not a.fake:
        raise SystemExit(f"DUNG: patches.json bao fallback >= {P['stop_frac']:.0%} o {P['stop_cells']} — can Andy quyet truoc GPU")
    ecfg = C["encoder"]
    sub = select_dry(regions, a.limit) if a.limit else regions
    out_dir = RUNS / ("fake" if a.fake else "") / ("dry" if a.limit else "")
    t_init = time.time()
    if a.fake:
        enc = FakeEncoder(ecfg["input"])
    else:
        import torch
        torch.cuda.reset_peak_memory_stats()
        enc = make_encoder(ecfg)
    t_init = time.time() - t_init
    desc = enc.describe()
    header = {"exp": EXP, "regions_sha256": _sha_obj([r["region_id"] for r in sub]), "split_regions_sha256": F["regions"]["sha256"],
              "encoder": {k: desc.get(k) for k in ("model", "revision", "weights_sha256", "precision", "input")},
              "preprocess": {"crop": "anchors.crop_square + dem xam 128 -> vuong", "margins": A.CROP_MARGIN, "resize": ecfg["interp"],
                             "norm": ecfg["norm"], "mask_margin": C["patches"]["margin"], "patch_cover": A.PATCH_COVER,
                             "min_patches": A.MIN_PATCHES, "cls": "last_hidden_state[:, 0]", "pool": "mean patch token (last_hidden_state)"}}
    env = run_embed(sub, enc, get_image_fn(ctx), get_mask_fn(ctx), out_dir, header, guard, ecfg["flush_regions"], a.stop_after)
    E, info = finalize_embed(sub, out_dir)
    env.update({"init_s": round(t_init, 1), "n_regions": len(sub), "encoder": desc})
    if not a.fake:
        import torch
        env["vram_peak_mb"] = torch.cuda.max_memory_allocated() / 2 ** 20
    _write(out_dir / "embed_env.json", env)
    if a.limit:
        pref = json.loads((ROOT / P["per_region"]["path"]).read_text(encoding="utf-8")) if (ROOT / P["per_region"]["path"]).exists() else None
        chk = dry_checks(sub, E, info, enc, get_image_fn(ctx), get_mask_fn(ctx), ecfg, pref)
        chk.update({"9_env": env, "10_resume": "chay lai cung lenh -> 'tiep tuc: N / N'; ngat that: --stop-after 1 roi chay lai",
                    "11_manifest": {"header": header, "embeddings_sha256": info["embeddings_sha256"]},
                    "4_mask_coords": "crop_mask_square cung hinh hoc crop_square (test_lvl_anchors); so patch khop buoc CPU (muc 5)",
                    "7_8_12": "chay `score --src dry` (thu hang, xao nhan) + folds.json c0 (ro ri)"})
        _write(out_dir / "checklist.json", chk)
        if not a.fake:
            _write(RES / "dry_checklist.json", chk)
    print(f"xong embed: {len(sub)} vung · {env['sec']} s · sha256 {info['embeddings_sha256'][:12]}", flush=True)


# ----------------------------------------------------------------------------- score (CPU)
def score_matrix(Q, bank, method, classes):
    """Ban vector hoa cua anchors.class_scores: (n_query, n_class); lop khong co trong bank -> -inf."""
    if method not in A.METHODS:
        raise A.AnchorError(method)
    Qn = A.l2n(np.asarray(Q, np.float32))
    S = np.full((len(Qn), len(classes)), -np.inf)
    for j, c in enumerate(classes):
        b = bank.get(c)
        if b is None:
            continue
        if method == "S-proto" or (method == "S-multi" and b["centers"] is None):
            S[:, j] = Qn @ b["proto"]
        elif method == "S-knn":
            S[:, j] = (Qn @ b["embs"].T).max(1)
        else:
            S[:, j] = (Qn @ b["centers"].T).max(1)
    return S


def rank_top(S, k=3):
    """Thu hang nhu anchors.suggest: diem giam dan, bang nhau -> ten lop (cot da sap xep) nho truoc. Tra (top-k idx, s1, gap)."""
    o = np.argsort(-S, axis=1, kind="stable")
    r = np.arange(len(S))
    s1 = S[r, o[:, 0]]
    gap = s1 - S[r, o[:, 1]] if S.shape[1] > 1 else np.full(len(S), np.inf)
    return o[:, :k], s1, np.where(np.isfinite(gap), gap, np.inf)


def oof_index(regions, roles_by_fold, unit_fold):
    """Moi vung -> fold ma loi cua no o A-dev (bi chuyen -> khong co du doan). Tra [(fold, [idx dev]), ...] + idx OOF."""
    dev = defaultdict(list)
    for i, r in enumerate(regions):
        f = unit_fold[r["unit"]]
        if roles_by_fold[f][r["unit"]] == "A-dev":
            dev[f].append(i)
    return dev


def run_grid(regions, E, roles_by_fold, unit_fold, guard, k_values=(1, 3, 5, "all"), n_draws=5, seed=SEED, configs=None,
             shuffle_seed=None, keep_banks=False):
    """Moi fold: anchors CHI tu A-anchor fold do (check_disjoint voi A-dev + unit gold), moi K / lan rut / embedding -> bank -> 3 cach so.
    Tra (pred {(e, m, K, draw): {top3, s1, gap}} tren thu tu `oof`, oof [idx vung], classes, info {anchors_version, so anchors, S-multi})."""
    assert_no_gold(regions, guard)
    classes = sorted({r["cls"] for r in regions})
    configs = list(configs or A.GRID)
    embs = sorted({e for e, _ in configs}, key=A.EMBEDDINGS.index)
    dev = oof_index(regions, roles_by_fold, unit_fold)
    oof = [i for f in sorted(dev) for i in dev[f]]
    pos = {i: p for p, i in enumerate(oof)}
    pred, info, banks = {}, {"anchors": [], "multi_na": Counter()}, {}
    for f in sorted(dev):
        ro = roles_by_fold[f]
        anc_idx = [i for i, r in enumerate(regions) if ro[r["unit"]] == "A-anchor"]
        labels = [regions[i]["cls"] for i in anc_idx]
        if shuffle_seed is not None:
            random.Random(f"{shuffle_seed}:{f}").shuffle(labels)
        pool = defaultdict(list)
        for i, c in zip(anc_idx, labels):
            r = regions[i]
            pool[c].append({"anchor_id": r["region_id"], "unit": r["unit"], "cls": c, "sha256": r.get("sha256", ""), "i": i})
        A.check_disjoint([a for v in pool.values() for a in v], gold_shas=guard["gold_shas"], gold_units=guard["gold_units"],
                         dev_units={regions[i]["unit"] for i in dev[f]})
        q_idx = dev[f]
        P = [pos[i] for i in q_idx]
        for K in k_values:
            for d in (range(n_draws) if K != "all" else [0]):
                sel = {c: A.sample_k(pool[c], K, d, seed=f"{seed}:{f}:{c}") for c in classes}
                flat = [a for v in sel.values() if v for a in v]
                info["anchors"].append({"fold": f, "K": K, "draw": d, "anchors_version": A.anchors_version(flat),
                                        "per_class": {c: ({"frames": len(v), "defects": len({a["unit"] for a in v})} if v else "khong ap dung")
                                                      for c, v in sel.items()}})
                for e in embs:
                    k = A.EMBEDDINGS.index(e)
                    bank = A.build_bank({c: [{"anchor_id": a["anchor_id"], "unit": a["unit"], "emb": E[a["i"], k].astype(np.float32)}
                                             for a in v] for c, v in sel.items() if v}, seed=seed)
                    if K == "all":
                        info["multi_na"].update(f"{e}|{c}" for c, b in bank.items() if b["centers"] is None)
                    if keep_banks:
                        banks[(f, e, K, d)] = bank
                    for m in A.METHODS:
                        if (e, m) not in configs:
                            continue
                        top, s1, gap = rank_top(score_matrix(E[q_idx, k], bank, m, classes))
                        out = pred.setdefault((e, m, K, d), {"top3": np.full((len(oof), 3), -1, int), "s1": np.full(len(oof), np.nan),
                                                             "gap": np.full(len(oof), np.nan)})
                        out["top3"][P], out["s1"][P], out["gap"][P] = top, s1, gap
    info["multi_na"] = dict(info["multi_na"])
    return pred, oof, classes, info, banks


# ---- chi so cap loi vat ly
def defect_index(regions, oof, classes):
    """Loi vat ly (unit|lop) cua cac vung OOF -> chi so; tra (rdef, rmode, dcls, defects, true)."""
    defects = sorted({regions[i]["defect"] for i in oof})
    di = {d: j for j, d in enumerate(defects)}
    ci = {c: j for j, c in enumerate(classes)}
    rdef = np.array([di[regions[i]["defect"]] for i in oof], int)
    rmode = np.array([MODES.index(regions[i]["mode"]) for i in oof], int)
    dcls = np.array([ci[d.split("|", 1)[1]] for d in defects], int)
    true = np.array([ci[regions[i]["cls"]] for i in oof], int)
    return rdef, rmode, dcls, defects, true


def per_defect(correct, rdef, rmode, n_def):
    """Diem moi loi vat ly = ti le vung (khung) cua loi do dung, tinh RIENG moi che do vung. Tra (n_mode, n_def), nan = khong co vung."""
    out = np.full((len(MODES), n_def), np.nan)
    c = np.asarray(correct, float)
    for m in range(len(MODES)):
        k = rmode == m
        num = np.bincount(rdef[k], c[k], n_def)
        den = np.bincount(rdef[k], None, n_def)
        out[m] = np.where(den > 0, num / np.maximum(den, 1), np.nan)
    return out


def macro_w(val, W, dcls, n_cls, keep=None):
    """Macro theo lop cua diem loi vat ly voi trong so W (B, n_def) (bootstrap / chi bao 1 fold). val: (n_def,). Tra (B,)."""
    W = np.atleast_2d(W)
    ok = ~np.isnan(val)
    v = np.where(ok, val, 0.0)
    cm = []
    for c in range(n_cls):
        if keep is not None and c not in keep:
            continue
        j = np.nonzero(dcls == c)[0]
        den = W[:, j] @ ok[j]
        cm.append(np.where(den > 0, (W[:, j] @ v[j]) / np.maximum(den, 1e-12), np.nan))
    if not cm:
        return np.full(len(W), np.nan)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(np.array(cm), 0)


def region_macro(correct, rmode, mi, true, n_cls):
    """Phu — cap khung (vung): do dung trung binh moi lop tren vung che do mi, roi macro theo lop."""
    k = rmode == mi
    c = np.asarray(correct, float)
    v = [c[k & (true == j)].mean() for j in range(n_cls) if (k & (true == j)).any()]
    return float(np.mean(v)) if v else None


def boot_weights(dcls, n_boot, seed):
    """Bootstrap cum PHAN TANG: lay lai loi vat ly trong tung lop (co hoan lai); CUNG W cho moi cau hinh (ghep cap). Tra (B, n_def)."""
    rng = np.random.default_rng(seed)
    W = np.zeros((n_boot, len(dcls)))
    for c in np.unique(dcls):
        j = np.nonzero(dcls == c)[0]
        s = rng.integers(0, len(j), size=(n_boot, len(j)))
        np.add.at(W, (np.repeat(np.arange(n_boot), len(j)), j[s].ravel()), 1)
    return W


def cfg_key(cfg):
    """Thu tu don gian (hoa -> chon cai dau): S-proto < S-knn < S-multi; E-crop < E-mask < E-early; le nho truoc."""
    e, m = cfg
    return (A.METHODS.index(m), *CFG_ORDER[e])


def select_config(point, boot, cfgs):
    """point {cfg: diem}, boot {cfg: (B,)}. best = diem cao nhat (bang -> don gian hon); tuong duong = KTC 95 % chenh ghep cap
    (cfg − best) chua 0; chon cau hinh don gian nhat trong nhom tuong duong. Tra (chon, best, {cfg: [lo, hi]}, nhom)."""
    best = min(cfgs, key=lambda c: (-point[c], cfg_key(c)))
    ci = {}
    for c in cfgs:
        d = boot[c] - boot[best]
        ci[c] = [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))]
    eq = [c for c in cfgs if c == best or ci[c][0] <= 0 <= ci[c][1]]
    return min(eq, key=cfg_key), best, ci, eq


def _ckey(c):
    return f"{c[0]}|{c[1]}"


def coverage_table(s1, gap, c1, c3, rdef, rmode, taus, deltas):
    """anchors.coverage_accuracy + so vung / loi / sai, 3 trang thai, top-3 dung trong uncertain_known; tong + moi che do."""
    rows = [{"s1": float(a), "gap": float(b), "correct": bool(c)} for a, b, c in zip(s1, gap, c1)]
    base = A.coverage_accuracy(rows, taus, deltas)
    out = []
    for g in base:
        t, d = g["tau"], g["delta"]
        sug, unc, new = (s1 >= t) & (gap >= d), (s1 >= t) & (gap < d), s1 < t
        rec = {**g, "n": len(s1), "n_suggest": int(sug.sum()), "n_suggest_defects": len(set(rdef[sug].tolist())),
               "n_wrong_suggest": int((sug & ~c1).sum()), "n_uncertain_known": int(unc.sum()), "n_possible_new_class": int(new.sum()),
               "n_to_reviewer": int((unc | new).sum()), "top3_in_uncertain_known": float(c3[unc].mean()) if unc.any() else None}
        rec["by_mode"] = {MODES[m]: {"coverage": float(sug[rmode == m].mean()) if (rmode == m).any() else None,
                                     "accuracy": float(c1[sug & (rmode == m)].mean()) if (sug & (rmode == m)).any() else None,
                                     "n_suggest": int((sug & (rmode == m)).sum())} for m in range(len(MODES))}
        out.append(rec)
    return out


def working_points(table, targets_cov, targets_acc):
    """3–5 diem: moi coverage muc tieu -> accuracy cao nhat voi coverage >= muc; moi accuracy muc tieu -> coverage lon nhat."""
    pts = []
    for c in targets_cov:
        cand = [g for g in table if g["coverage"] >= c and g["accuracy"] is not None]
        if cand:
            pts.append(("coverage>=%.2f" % c, max(cand, key=lambda g: (g["accuracy"], g["coverage"], -g["tau"], -g["delta"]))))
    for a in targets_acc:
        cand = [g for g in table if g["accuracy"] is not None and g["accuracy"] >= a]
        if cand:
            pts.append(("accuracy>=%.2f" % a, max(cand, key=lambda g: (g["coverage"], g["accuracy"], -g["tau"], -g["delta"]))))
    seen, out = set(), []
    for name, g in pts:
        k = (g["tau"], g["delta"])
        if k not in seen:
            seen.add(k)
            out.append({"rule": name, "tau": g["tau"], "delta": g["delta"]})
    return out


def score_all(regions, E, F, guard, sc=None, meta=None):
    """Toan bo buoc `score` tren CPU (thuan, test duoc). Tra (ket qua json, bang csv, coverage json, du doan nang)."""
    sc = sc or C["score"]
    roles = fold_roles(F)
    uf = {u: int(f) for u, f in F["unit_fold"].items()}
    kv = [k if k == "all" else int(k) for k in sc["k_values"]]
    ks = [k if k == "all" else int(k) for k in sc["select_k"]]
    pred, oof, classes, info, banks = run_grid(regions, E, roles, uf, guard, kv, sc["n_draws"], SEED, keep_banks=True)
    rdef, rmode, dcls, defects, true = defect_index(regions, oof, classes)
    nD, nC = len(defects), len(classes)
    keep5 = {j for j, c in enumerate(classes) if c not in sc["macro5_exclude"]}
    W = boot_weights(dcls, sc["bootstrap"]["n"], sc["bootstrap"]["seed"])
    one = np.ones((1, nD))
    dfold = np.array([uf[d.split("|", 1)[0]] for d in defects])
    Wf = np.stack([(dfold == f).astype(float) for f in range(len(F["folds"]))])
    draws = lambda K: range(sc["n_draws"]) if K != "all" else [0]   # noqa: E731
    vals, table, cfg_res = {}, [], {}
    for cfg in A.GRID:
        e, m = cfg
        cr = {}
        for K in kv:
            ds = [d for d in draws(K) if (e, m, K, d) in pred]
            c1 = [pred[(e, m, K, d)]["top3"][:, 0] == true for d in ds]
            c3 = [(pred[(e, m, K, d)]["top3"] == true[:, None]).any(1) for d in ds]
            v1 = np.stack([per_defect(x, rdef, rmode, nD) for x in c1])          # (draw, mode, def)
            v3 = np.stack([per_defect(x, rdef, rmode, nD) for x in c3])
            vals[(cfg, K)] = v1.mean(0)
            for mi, mode in enumerate(MODES):
                t1 = [float(macro_w(v[mi], one, dcls, nC)[0]) for v in v1]
                t3 = [float(macro_w(v[mi], one, dcls, nC)[0]) for v in v3]
                fr = [region_macro(x, rmode, mi, true, nC) for x in c1]
                ci = np.nanpercentile(macro_w(v1.mean(0)[mi], W, dcls, nC), [2.5, 97.5])
                rec = {"cfg": _ckey(cfg), "K": K, "mode": mode, "n_draws": len(ds),
                       "top1_defect_macro7": float(np.mean(t1)), "top1_defect_macro7_std": float(np.std(t1)),
                       "top1_defect_macro7_ci95": [float(ci[0]), float(ci[1])],
                       "top3_defect_macro7": float(np.mean(t3)), "top3_defect_macro7_std": float(np.std(t3)),
                       "top1_region_macro7": float(np.mean(fr)),
                       "top1_defect_macro5": float(np.mean([macro_w(v[mi], one, dcls, nC, keep5)[0] for v in v1])),
                       "top1_defect_per_fold": [_f(x) for x in macro_w(v1.mean(0)[mi], Wf, dcls, nC)],
                       "top1_defect_per_class": {classes[c]: _f(macro_w(v1.mean(0)[mi], one, dcls, nC, {c})[0]) for c in range(nC)}}
                if e in ("E-mask", "E-early"):
                    low = np.array([bool((meta or {}).get(regions[i]["region_id"], {}).get("low_patch_count")) for i in oof])
                    k = (rmode == mi)
                    rec["low_patch_count"] = {"n": int((low & k).sum()), "top1_region_acc": _f(np.mean([x[low & k].mean() for x in c1])) if (low & k).any() else None,
                                              "top1_region_acc_rest": _f(np.mean([x[~low & k].mean() for x in c1])) if (~low & k).any() else None}
                cr[f"{K}|{mode}"] = rec
                table.append(rec)
        cfg_res[_ckey(cfg)] = cr

    def sel_score(cfg, Wm):
        return np.nanmean(np.stack([macro_w(vals[(cfg, K)][mi], Wm, dcls, nC) for K in ks for mi in range(len(MODES))]), 0)
    point = {c: float(sel_score(c, one)[0]) for c in A.GRID}
    boot = {c: sel_score(c, W) for c in A.GRID}
    chosen, best, ci, eq = select_config(point, boot, list(A.GRID))
    per_fold = {c: sel_score(c, Wf) for c in A.GRID}
    ranks = {}
    for f in range(len(Wf)):
        order = sorted(A.GRID, key=lambda c: (-np.nan_to_num(per_fold[c][f], nan=-1), cfg_key(c)))
        for r, c in enumerate(order, 1):
            ranks.setdefault(_ckey(c), []).append(r)
    # moc so: lop dong nhat (theo vung A-anchor tung fold) + ngau nhien theo ti le lop
    maj1, maj3, rnd = np.zeros(len(oof), bool), np.zeros(len(oof), bool), np.zeros(len(oof))
    ci_idx = {c: j for j, c in enumerate(classes)}
    pos = {i: p for p, i in enumerate(oof)}
    for f, ro in enumerate(roles):
        cnt = Counter(r["cls"] for r in regions if ro[r["unit"]] == "A-anchor")
        top = [ci_idx[c] for c, _ in sorted(cnt.items(), key=lambda t: (-t[1], t[0]))]
        tot = sum(cnt.values())
        for i, r in enumerate(regions):
            if i in pos and uf[r["unit"]] == f:
                p = pos[i]
                maj1[p], maj3[p], rnd[p] = true[p] == top[0], true[p] in top[:3], cnt[r["cls"]] / tot
    base = {}
    for name, x in (("majority_top1", maj1), ("majority_top3", maj3), ("random_prop_top1_expected", rnd)):
        v = per_defect(x, rdef, rmode, nD)
        b = np.nanmean(np.stack([macro_w(v[mi], W, dcls, nC) for mi in range(len(MODES))]), 0)
        base[name] = {"by_mode": {MODES[mi]: _f(macro_w(v[mi], one, dcls, nC)[0]) for mi in range(len(MODES))},
                      "score_mean_modes": _f(np.nanmean([macro_w(v[mi], one, dcls, nC)[0] for mi in range(len(MODES))]))}
        if name != "majority_top3":
            dd = boot[chosen] - b
            base[name]["chosen_minus_baseline_ci95"] = [float(np.nanpercentile(dd, 2.5)), float(np.nanpercentile(dd, 97.5))]
    # chi tiet cau hinh chon (K = all): ma tran nham, recall, theo video, nearest anchors
    e, m = chosen
    kc = sc["coverage"]["k"]
    pc = pred[(e, m, kc, 0)]
    top1 = pc["top3"][:, 0]
    c1, c3 = top1 == true, (pc["top3"] == true[:, None]).any(1)
    detail = {}
    for mi, mode in enumerate(MODES):
        k = rmode == mi
        cmx = np.zeros((nC, nC), int)
        np.add.at(cmx, (true[k], top1[k]), 1)
        rec = {c: _f(cmx[j, j] / cmx[j].sum()) if cmx[j].sum() else None for j, c in enumerate(classes)}
        vid = defaultdict(list)
        for p in np.nonzero(k)[0]:
            vid[regions[oof[p]]["video"]].append(bool(c1[p]))
        detail[mode] = {"confusion_true_x_pred": cmx.tolist(), "recall_region": rec,
                        "balanced_accuracy": _f(np.mean([x for x in rec.values() if x is not None])),
                        "by_video": {v: {"n": len(x), "top1": float(np.mean(x))} for v, x in sorted(vid.items())}}
    # xao nhan anchors (sanity) — moi cau hinh, K = all
    sp, _, _, _, _ = run_grid(regions, E, roles, uf, guard, ["all"], 1, SEED, shuffle_seed=sc["shuffle_seed"])
    shuffled = {}
    for cfg in A.GRID:
        v = per_defect(sp[(cfg[0], cfg[1], "all", 0)]["top3"][:, 0] == true, rdef, rmode, nD)
        shuffled[_ckey(cfg)] = {MODES[mi]: _f(macro_w(v[mi], one, dcls, nC)[0]) for mi in range(len(MODES))}
    # coverage–accuracy
    cc = sc["coverage"]
    taus = [float(np.percentile(pc["s1"], p)) for p in cc["tau_percentiles"]]
    cov = coverage_table(pc["s1"], pc["gap"], c1, c3, rdef, rmode, taus, cc["deltas"])
    wps = working_points(cov, cc["target_coverage"], cc["target_accuracy"])
    for w in wps:
        sug = (pc["s1"] >= w["tau"]) & (pc["gap"] >= w["delta"])
        g = next(x for x in cov if x["tau"] == w["tau"] and x["delta"] == w["delta"])
        num = np.bincount(rdef[sug], c1[sug].astype(float), nD)
        den = np.bincount(rdef[sug], None, nD)
        acc_b = (W @ num) / np.maximum(W @ den, 1e-12)
        w.update({k: g[k] for k in ("coverage", "accuracy", "n_suggest", "n_suggest_defects", "n_wrong_suggest", "n_uncertain_known",
                                    "n_possible_new_class", "n_to_reviewer", "top3_in_uncertain_known", "by_mode")},
                 accuracy_ci95=[float(np.percentile(acc_b, 2.5)), float(np.percentile(acc_b, 97.5))])
    sugg = []
    ver = {(a["fold"], a["K"], a["draw"]): a["anchors_version"] for a in info["anchors"]}
    k_e = A.EMBEDDINGS.index(e)
    for p, i in enumerate(oof):
        r = regions[i]
        f = uf[r["unit"]]
        bank = banks[(f, e, kc, 0)]
        mt = (meta or {}).get(r["region_id"], {})
        sugg.append({"region_id": r["region_id"], "image_id": r["frame"], "region_source": "expert_" + r["mode"], "true_class": r["cls"],
                     "fold": f, "encoder": C["encoder"]["model"], "embedding_variant": e,
                     "embedding_fallback": mt.get("embedding_fallback") if e in ("E-mask", "E-early") else None, "score_method": m,
                     "anchors_version": ver[(f, kc, 0)],
                     "suggestions": [{"class_id": classes[j], "score": None} for j in pc["top3"][p]], "s1": _f(pc["s1"][p]),
                     "gap": _f(pc["gap"][p]), "status": None,
                     "nearest_anchors": A.nearest_anchors(E[i, k_e].astype(np.float32), bank, 3, ver[(f, kc, 0)]),
                     "patches_in_mask": mt.get("patches_in_mask"), "low_patch_count": mt.get("low_patch_count")})
    n_oof_def = len(defects)
    res = {"exp": EXP, "version": "v0.2", "classes": classes, "modes": MODES, "k_values": kv, "select_k": ks,
           "n_oof_regions": len(oof), "n_oof_defects": n_oof_def, "n_regions": len(regions),
           "n_defects_total": len({r["defect"] for r in regions}),
           "c0": {"oof_unique": len(set(oof)) == len(oof), "configs_x_K_x_draw": len(pred),
                  "expected": 15 * sum(sc["n_draws"] if k != "all" else 1 for k in kv)},
           "selection": {"rule": "trung binh top-1 macro 7 lop cap loi vat ly (OOF) o K {3, 5, all} x {mask, box}; tuong duong = KTC 95 % "
                                 "chenh ghep cap chua 0 -> cau hinh don gian nhat (S-proto < S-knn < S-multi; E-crop < E-mask < E-early; le nho)",
                         "point": {_ckey(c): v for c, v in point.items()},
                         "boot_ci95": {_ckey(c): [float(np.nanpercentile(boot[c], 2.5)), float(np.nanpercentile(boot[c], 97.5))] for c in A.GRID},
                         "diff_vs_best_ci95": {_ckey(c): v for c, v in ci.items()}, "best": _ckey(best),
                         "equivalent": [_ckey(c) for c in eq], "chosen": _ckey(chosen)},
           "rank_per_fold": ranks, "baselines": base, "chosen_detail_k_all": detail, "shuffled_anchor_labels_k_all": shuffled,
           "anchors_sets": info["anchors"], "s_multi_not_applicable_k_all": info["multi_na"], "per_config": cfg_res,
           "note": "So A-dev gop = ket qua chon lua, khong phai uoc luong doc lap (Gold moi la uoc luong). s1 la cosine, khong phai xac suat."}
    covj = {"exp": EXP, "config": _ckey(chosen), "K": kc, "tau_percentiles": cc["tau_percentiles"], "taus": taus, "deltas": cc["deltas"],
            "working_points": wps, "table": cov}
    heavy = {"pred": pred, "oof": oof, "suggestions": sugg}
    return res, table, covj, heavy


def load_embeddings(d):
    info = json.loads((d / "embeddings_index.json").read_text(encoding="utf-8"))
    if _sha_file(d / "embeddings.npy") != info["embeddings_sha256"]:
        raise SystemExit("DUNG: sha256 embeddings.npy lech index")
    return np.load(d / "embeddings.npy"), info


def cmd_score(a):
    ctx = load_ctx()
    guard = gold_guard(ctx)
    F, regions = load_split()
    src = {"full": RUNS, "dry": RUNS / "dry", "fake": RUNS / "fake", "fake_dry": RUNS / "fake" / "dry"}[a.src]
    E, info = load_embeddings(src)
    byid = {r["region_id"]: r for r in regions}
    sub = [byid[i] for i in info["region_ids"]]
    assert_no_gold(sub, guard)
    if a.src == "full" and len(sub) != len(regions):
        raise SystemExit(f"DUNG: embedding {len(sub)} / {len(regions)} vung")
    res, table, covj, heavy = score_all(sub, E, F, guard, meta=info["meta"])
    res["embeddings"] = {"path": str((src / "embeddings.npy").relative_to(ROOT)), "sha256": info["embeddings_sha256"],
                         "encoder": info["header"]["encoder"]}
    out_res = RES if a.src == "full" else src
    tag = "" if a.src == "full" else f"{a.src}_"
    _write(out_res / f"{tag}a1.json", res)
    _write(out_res / f"{tag}coverage_accuracy.json", covj)
    with (out_res / f"{tag}a1_table.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["cfg", "K", "mode", "n_draws", "top1_defect_macro7", "top1_defect_macro7_std", "top3_defect_macro7", "top3_defect_macro7_std",
                "top1_region_macro7", "top1_defect_macro5"]
        w = csv.writer(fh)
        w.writerow(cols + ["ci95_lo", "ci95_hi"])
        for r in table:
            w.writerow([r[c] for c in cols] + r["top1_defect_macro7_ci95"])
    np.savez_compressed(src / f"{tag}oof_predictions.npz", oof=np.array(heavy["oof"]),
                        **{f"{e}|{m}|{K}|{d}|{k}": v[k] for (e, m, K, d), v in heavy["pred"].items() for k in ("top3", "s1", "gap")})
    (src / f"{tag}suggestions_chosen.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in heavy["suggestions"]),
                                                       encoding="utf-8")
    s = res["selection"]
    print(f"chon {s['chosen']} (best {s['best']}, {s['point'][s['chosen']]:.3f}); tuong duong {len(s['equivalent'])}; "
          f"moc lop dong nhat {res['baselines']['majority_top1']['score_mean_modes']:.3f}", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("split")
    sp.add_parser("patches")
    e = sp.add_parser("embed")
    e.add_argument("--limit", type=int, default=0, help="thu kho: so vung (ghi runs/LVL-EXP-034/dry/)")
    e.add_argument("--fake", action="store_true")
    e.add_argument("--stop-after", type=int, default=None, help="gia lap ngat sau N part (kiem chay tiep)")
    s = sp.add_parser("score")
    s.add_argument("--src", choices=("full", "dry", "fake", "fake_dry"), default="full")
    a = ap.parse_args(argv)
    {"split": cmd_split, "patches": cmd_patches, "embed": cmd_embed, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
