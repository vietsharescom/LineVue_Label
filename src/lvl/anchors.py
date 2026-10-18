"""Goi y nhan lop bang anh mau (anchors): vung loi -> embedding -> so voi anchors tung lop -> top-3 + trang thai.
LVL-FID-015 v1.0 APPROVED (QD 48). Ham thuan (CPU, khong nap encoder): cat khung giu ti le, to nen (E-early), gop patch trong
mask (E-mask), chia A-anchor / A-dev theo loi vat ly + chuyen loi do dHash, rut K anchors, prototype / kNN / nhieu prototype,
trang thai suggest / uncertain_known / possible_new_class, duong cong coverage–accuracy, kiem anchors khong giao gold.
Encoder (DINOv2-small) chay o EXP-034, khong o day.
@req SRS-CS-001 SRS-CS-009"""
import hashlib
import json
import random
from collections import defaultdict

import numpy as np

EMBEDDINGS = ("E-crop0", "E-crop25", "E-crop50", "E-mask", "E-early")      # dung 5 (FID §3.2, GP1)
METHODS = ("S-proto", "S-knn", "S-multi")
GRID = tuple((e, m) for e in EMBEDDINGS for m in METHODS)                   # dung 15 cau hinh A1 (FID §3.4)
CROP_MARGIN = {"E-crop0": 0.0, "E-crop25": 0.25, "E-crop50": 0.5, "E-mask": 0.25, "E-early": 0.25}
FALLBACK = "E-crop25"
MIN_PATCHES = 3                 # < 3 patch thuoc mask -> fallback E-crop25, van tinh chi so (GR1 / GP6)
PATCH_COVER = 0.5               # patch thuoc mask khi mask phu >= 50 % dien tich patch
K_VALUES = (1, 3, 5, "all")     # K = 10 bo (GP2)
N_DRAWS = 5
MULTI_MIN_UNITS = 8             # S-multi chi khi lop >= 8 loi vat ly (GR2)
MULTI_CLUSTERS = (4, 3, 2)      # lay so cum lon nhat thoa >= 2 anchors / cum
GRAY = 128
STATUSES = ("suggest", "uncertain_known", "possible_new_class")


class AnchorError(ValueError):
    pass


def l2n(x):
    x = np.asarray(x, dtype=np.float64)
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.where(n == 0, 1, n)


# ----------------------------------------------------------------------------- §3.2 vung -> anh vao encoder
def crop_square(img, box, margin, pad=GRAY):
    """Cat khung bao `box` (x, y, w, h) + le margin x canh box (moi phia, theo truc), cat trong anh, roi DEM XAM thanh hinh
    vuong (giu ti le — vet dai manh khong meo). Tra (anh vuong, (ox, oy)) — ox, oy = toa do anh goc cua goc trai tren."""
    img = np.asarray(img)
    H, W = img.shape[:2]
    x, y, w, h = box
    x0, y0 = int(max(0, np.floor(x - margin * w))), int(max(0, np.floor(y - margin * h)))
    x1, y1 = int(min(W, np.ceil(x + w + margin * w))), int(min(H, np.ceil(y + h + margin * h)))
    if x1 <= x0 or y1 <= y0:
        raise AnchorError(f"box rong sau khi cat: {box}")
    c = img[y0:y1, x0:x1]
    s = max(c.shape[0], c.shape[1])
    out = np.full((s, s) + img.shape[2:], pad, dtype=img.dtype)
    oy, ox = (s - c.shape[0]) // 2, (s - c.shape[1]) // 2
    out[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
    return out, (x0 - ox, y0 - oy)


def crop_mask_square(mask, box, margin):
    """Mask cat + dem cung hinh hoc voi crop_square (dem = False)."""
    m, _ = crop_square(np.asarray(mask).astype(np.uint8), box, margin, pad=0)
    return m.astype(bool)


def early_mask(crop, crop_mask, gray=GRAY):
    """E-early: to xam moi pixel ngoai mask TRUOC khi vao encoder (Aniraj et al., ICCVW 2023)."""
    out = np.array(crop, copy=True)
    out[~np.asarray(crop_mask, bool)] = gray
    return out


def patch_membership(mask, grid):
    """Mask (S, S) -> bool (gh, gw): patch thuoc mask khi mask phu >= PATCH_COVER dien tich patch. Tra (bool, so patch)."""
    m = np.asarray(mask, float)
    gh, gw = grid
    S0, S1 = m.shape
    cov = np.zeros((gh, gw))
    for i in range(gh):
        for j in range(gw):
            blk = m[i * S0 // gh:(i + 1) * S0 // gh, j * S1 // gw:(j + 1) * S1 // gw]
            cov[i, j] = blk.mean() if blk.size else 0.0
    sel = cov >= PATCH_COVER
    return sel, int(sel.sum())


def pool_patches(tokens, sel):
    """Trung binh patch token (gh, gw, d) thuoc mask. < MIN_PATCHES -> None (goi fallback E-crop25)."""
    if int(np.asarray(sel).sum()) < MIN_PATCHES:
        return None
    return np.asarray(tokens)[np.asarray(sel)].mean(0)


def region_embedding(variant, cls_token=None, tokens=None, sel=None):
    """Chon embedding theo bien the; E-mask / E-early it patch -> dung CLS cua E-crop25 (truyen qua cls_token fallback).
    Tra (vector, {embedding_variant, embedding_fallback, patches_in_mask, low_patch_count})."""
    if variant not in EMBEDDINGS:
        raise AnchorError(f"embedding la {variant!r}")
    if variant.startswith("E-crop"):
        return np.asarray(cls_token), {"embedding_variant": variant, "embedding_fallback": None,
                                       "patches_in_mask": None, "low_patch_count": False}
    n = int(np.asarray(sel).sum())
    v = pool_patches(tokens, sel)
    if v is None:
        if cls_token is None:
            raise AnchorError("it patch nhung khong co CLS E-crop25 de fallback")
        return np.asarray(cls_token), {"embedding_variant": variant, "embedding_fallback": FALLBACK,
                                       "patches_in_mask": n, "low_patch_count": True}
    return v, {"embedding_variant": variant, "embedding_fallback": None, "patches_in_mask": n, "low_patch_count": False}


# ----------------------------------------------------------------------------- §2 vai tro A-anchor / A-dev
def split_units(items, frac_anchor=0.8, seed=0):
    """items: [{unit, cls}] (moi frame mot dong). Chia THEO LOI VAT LY trong tung lop: 80 % unit -> A-anchor, con lai A-dev
    (lam tron, it nhat 1 unit moi phia khi lop >= 2 unit). Tra {unit: 'A-anchor' | 'A-dev'}."""
    by_cls = defaultdict(set)
    for it in items:
        by_cls[it["cls"]].add(it["unit"])
    unit_cls = {}
    for c, us in by_cls.items():
        for u in us:
            if unit_cls.setdefault(u, c) != c:
                raise AnchorError(f"loi vat ly {u} thuoc 2 lop {unit_cls[u]} / {c}")
    rng = random.Random(seed)
    roles = {}
    for c in sorted(by_cls):
        us = sorted(by_cls[c])
        rng.shuffle(us)
        n_a = len(us) if len(us) < 2 else min(len(us) - 1, max(1, round(frac_anchor * len(us))))
        for i, u in enumerate(us):
            roles[u] = "A-anchor" if i < n_a else "A-dev"
    return roles


def fix_near_dups(roles, pairs):
    """Cap frame gan trung (dHash <= 2 bit) giua 2 unit o 2 phia -> chuyen unit phia A-dev sang A-anchor; lap toi khi het.
    pairs: [(unit_a, unit_b)]. Tra (roles moi, [unit da chuyen]) — ghi so (GP5)."""
    roles = dict(roles)
    moved = []
    changed = True
    while changed:
        changed = False
        for a, b in pairs:
            ra, rb = roles.get(a), roles.get(b)
            if {ra, rb} == {"A-anchor", "A-dev"}:
                u = a if ra == "A-dev" else b
                roles[u] = "A-anchor"
                moved.append(u)
                changed = True
    return roles, moved


def check_disjoint(anchors, gold_shas=(), gold_units=(), dev_units=()):
    """Anchors chi tu A-anchor: khong trung anh gold (sha256), khong unit gold, khong unit A-dev."""
    gs, gu, du = set(gold_shas), set(gold_units), set(dev_units)
    bad = [a for a in anchors if a.get("sha256") in gs or a["unit"] in gu or a["unit"] in du]
    if bad:
        raise AnchorError(f"{len(bad)} anchor giao gold / A-dev (vd {bad[0].get('anchor_id', bad[0]['unit'])})")
    return True


# ----------------------------------------------------------------------------- §3.4 rut K anchors
def sample_k(anchors, k, draw, seed=0):
    """anchors cua MOT lop: [{anchor_id, unit, ...}]. K = 'all' -> moi frame, khong rut. K so -> moi anchor mot loi vat ly
    khac nhau (1 frame ngau nhien / loi), rut lan `draw` (seed khoa). Lop khong du loi -> None ('khong ap dung')."""
    if k == "all":
        return sorted(anchors, key=lambda a: a["anchor_id"])
    if k not in K_VALUES:
        raise AnchorError(f"K la {k!r}; K hop le {K_VALUES}")
    by_u = defaultdict(list)
    for a in anchors:
        by_u[a["unit"]].append(a)
    if len(by_u) < k:
        return None
    rng = random.Random(f"{seed}:{k}:{draw}")
    units = rng.sample(sorted(by_u), k)
    return [rng.choice(sorted(by_u[u], key=lambda a: a["anchor_id"])) for u in units]


# ----------------------------------------------------------------------------- §3.3 ngan hang + diem lop
def build_bank(anchors_by_cls, seed=0):
    """anchors_by_cls: {cls: [{anchor_id, unit, emb}]} -> {cls: {proto, embs, ids, centers | None, multi_note}}.
    S-multi: chi lop >= MULTI_MIN_UNITS loi vat ly; so cum = lon nhat trong (4, 3, 2) sao cho >= 2 anchors / cum."""
    from sklearn.cluster import KMeans
    bank = {}
    for c, an in sorted(anchors_by_cls.items()):
        if not an:
            continue
        E = l2n(np.stack([a["emb"] for a in an]))
        entry = {"proto": l2n(E.mean(0)), "embs": E, "ids": [a["anchor_id"] for a in an], "centers": None,
                 "multi_note": None}
        n_units = len({a["unit"] for a in an})
        k = next((k for k in MULTI_CLUSTERS if len(an) >= 2 * k), None)
        if n_units < MULTI_MIN_UNITS or k is None:
            entry["multi_note"] = f"S-multi khong ap dung: {n_units} loi vat ly / {len(an)} anchors"
        else:
            km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(E)
            entry["centers"] = l2n(km.cluster_centers_)
        bank[c] = entry
    return bank


def class_scores(q, bank, method):
    """Cosine (embedding da chuan hoa) -> {cls: diem}. S-multi lop khong ap dung -> dung prototype (ghi o bank.multi_note)."""
    if method not in METHODS:
        raise AnchorError(f"cach so la {method!r}")
    q = l2n(q)
    out = {}
    for c, b in bank.items():
        if method == "S-proto" or (method == "S-multi" and b["centers"] is None):
            out[c] = float(q @ b["proto"])
        elif method == "S-knn":
            out[c] = float((b["embs"] @ q).max())
        else:
            out[c] = float((b["centers"] @ q).max())
    return out


def nearest_anchors(q, bank, n=3, version=None):
    """3 anchors gan nhat (moi lop) — hien anh cho nguoi duyet, kem anchors_version (GP9)."""
    q = l2n(q)
    cand = [(float(s), c, aid) for c, b in bank.items() for s, aid in zip(b["embs"] @ q, b["ids"])]
    cand.sort(key=lambda t: (-t[0], t[1], t[2]))
    return [{"anchor_id": aid, "class_id": c, "anchors_version": version} for _, c, aid in cand[:n]]


def suggest(scores, tau, delta, k=3):
    """Top-k + s1 + gap + trang thai (FID §3.3). Diem luu de phan tich — KHONG hien cho nguoi duyet."""
    ranked = sorted(scores.items(), key=lambda t: (-t[1], t[0]))
    s1 = ranked[0][1]
    gap = s1 - ranked[1][1] if len(ranked) > 1 else float("inf")
    status = "possible_new_class" if s1 < tau else ("uncertain_known" if gap < delta else "suggest")
    return {"suggestions": [{"class_id": c, "score": s} for c, s in ranked[:k]], "s1": s1, "gap": gap, "status": status}


# ----------------------------------------------------------------------------- §3.4 coverage–accuracy
def coverage_accuracy(rows, taus, deltas):
    """rows: [{s1, gap, correct(bool top-1)}]. Moi (tau, delta): coverage = ti le `suggest`; accuracy = do dung top-1 tren
    phan `suggest` (None neu 0). Andy chon diem lam viec tren duong nay (khong chon tren gold)."""
    out = []
    n = len(rows)
    for t in taus:
        for d in deltas:
            sel = [r for r in rows if r["s1"] >= t and r["gap"] >= d]
            out.append({"tau": float(t), "delta": float(d), "coverage": len(sel) / n if n else 0.0,
                        "accuracy": (sum(r["correct"] for r in sel) / len(sel)) if sel else None})
    return out


def anchors_version(anchors):
    """sha256 cua bo anchors (id + sha256 anh + unit + lop, sap xep) — doi bo anchors -> doi phien ban."""
    key = sorted((a["anchor_id"], a.get("sha256", ""), a["unit"], a["cls"]) for a in anchors)
    return hashlib.sha256(json.dumps(key, ensure_ascii=False).encode("utf-8")).hexdigest()


__all__ = ["EMBEDDINGS", "METHODS", "GRID", "K_VALUES", "STATUSES", "AnchorError", "l2n", "crop_square", "crop_mask_square",
           "early_mask", "patch_membership", "pool_patches", "region_embedding", "split_units", "fix_near_dups",
           "check_disjoint", "sample_k", "build_bank", "class_scores", "nearest_anchors", "suggest", "coverage_accuracy",
           "anchors_version"]
