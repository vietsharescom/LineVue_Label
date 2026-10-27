"""Stage 1 (slide 2 tren, o 7-11): lo anh moi -> nhap VLM + SAM 3 -> nguoi sua trong CVAT -> kho nhan da duyet -> "du nhan?".
LVL-FID-006 v1.2 APPROVED §3.1-§3.6, T1-T9. Chi LOGIC + so ghi, khong GPU: nhap (Qwen / SAM 3) do buoc truoc tao san;
CVAT chi la moi truong gan — checklist lop + chan dong lo do LVL quan ly (GPT r2 P0-4). Moi doc / ghi qua ProjectStore;
trang thai lop chi doi qua StateLog. Dau ra `load_reviewed` dung dang nhan stage2.build_manifest nhan.
@req SRS-ST1-001 SRS-ST1-002 SRS-ST1-003 SRS-ST1-004 SRS-ST1-005 SRS-ST1-006 SRS-ST1-007"""
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np
from scipy.optimize import linear_sum_assignment

from .geometry import decode_rle, encode_rle
from .score import iou as box_iou

PIPELINE_VERSION = "lvl-stage1-v1"
DRAFT_META = ("model", "revision", "prompt_version", "config_hash", "sam_version")       # §3.2 T3 (+ definition_version)
SOURCES = ("draft_accepted", "draft_edited", "human_new")                                 # §3.3 annotation_source
CHECK = ("not_reviewed", "object_present", "no_object_confirmed")                         # §3.3 T6
STAGE1 = {"STAGE1_WITH_DRAFTS": "drafts", "STAGE1_FROM_SCRATCH": "scratch"}
SLOWER = "slower"                                     # ma tran §3.4: "tang thoi gian / nhieu DELETE" -> lop gan tu dau
MIN_GROUPS = 5                                        # lop it don vi -> REPORTABLE_LOW_N (FID-009, luat Andy #70)
IOU_BINS = ((0.0, 0.3), (0.3, 0.7), (0.7, 0.9), (0.9, 1.01))
CHECKLIST_LABEL = "lvl_checklist"
REGION = "_region"                 # FID-008 v1.2 §3.10c: nhap KHONG lop (tim vung truoc, gan lop sau) — khong phai lop du an
OPTIONAL_DRAFT_KEYS = ("ten_goi_y", "needs_review", "nguon", "obb", "lop_goi_y_top1")   # FID-019 v1.1 §3.4 (tuy chon, giu nguyen)
REGION_LABEL = "vung_nghi"         # nhan CVAT cua nhap REGION; Andy doi sang lop dung hoac xoa; pull chan neu con
REVIEWED_DIR = "labels/reviewed"


class Stage1Error(ValueError):
    pass


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- T1 cong o 5 + ma tran
def gate(statelog, classes, matrix=None) -> dict:
    """{class_id: 'drafts' | 'scratch' | 'blocked'} theo quyet dinh o 5 MOI NHAT trong so (STAGE1_WITH_DRAFTS / FROM_SCRATCH;
    lop da sang ENOUGH_LABELS / STAGE2 giu che do Stage 1 cu). matrix {class_id: verdict} = quyet dinh Andy theo §3.4 —
    'slower' -> gan tu dau. Chua co quyet dinh -> 'blocked' (khong nhap)."""
    out = {}
    for c in classes:
        cid, dv = c["class_id"], c["definition_version"]
        ev = next((e for e in reversed(statelog.events) if e.get("class_id") == cid and e.get("definition_version") == dv
                   and e.get("to") in STAGE1), None)
        mode = STAGE1[ev["to"]] if ev else "blocked"
        if mode == "drafts" and (matrix or {}).get(cid) == SLOWER:
            mode = "scratch"
        out[cid] = mode
    return out


# ----------------------------------------------------------------------------- T2 chan ro truoc moi lo
def check_batch(batch_id: str, images: dict, protected: dict, unit_roles: dict = None) -> dict:
    """images {image_id: {sha256, split, units}} cua lo. protected {image_sha256: set, units: set} = gold + TEST.
    unit_roles {unit_id: set(vai tro)} tren TOAN du an. Sai -> Stage1Error, dung ca lo. Tra manifest lo (co hash)."""
    if not images:
        raise Stage1Error("lo rong")
    errs = []
    for i, im in sorted(images.items()):
        if im.get("split") != "train":
            errs.append(f"{i}: vai tro {im.get('split')!r}, chi 'train' vao Stage 1")
        if im.get("sha256") in protected.get("image_sha256", set()):
            errs.append(f"{i}: trung hash gold / TEST")
        if set(im.get("units", [])) & set(protected.get("units", set())):
            errs.append(f"{i}: mang don vi gold / TEST")
        for u in im.get("units", []):
            if len((unit_roles or {}).get(u, set())) > 1:
                errs.append(f"{i}: don vi {u} o 2 vai tro {sorted(unit_roles[u])}")
    if errs:
        raise Stage1Error(f"DUNG lo {batch_id} — {len(errs)} loi: {errs[:5]}")
    body = {"batch_id": batch_id, "images": {i: images[i]["sha256"] for i in sorted(images)},
            "units": {i: sorted(images[i].get("units", [])) for i in sorted(images)},
            "pipeline_version": PIPELINE_VERSION, "created_at": _now()}
    return {**body, "manifest_hash": _h(body)}


# ----------------------------------------------------------------------------- T3 nhap truy vet + T9 cai nhap sai
def prepare_drafts(batch: dict, drafts, modes: dict, meta: dict, dv: dict) -> dict:
    """drafts [{image_id, class_id, box xywh, mask_rle?, score?}] tu Qwen + SAM 3. Chi giu lop che do 'drafts'.
    meta = DRAFT_META (bat buoc, thieu -> loi); dv {class_id: definition_version}. Gan annotation_id on dinh theo lo."""
    miss = [k for k in DRAFT_META if meta.get(k) in (None, "")]
    if miss:
        raise Stage1Error(f"nhap thieu truong truy vet {miss} (T3)")
    out, dropped = [], Counter()
    any_drafts = any(m == "drafts" for m in modes.values())
    for d in drafts:
        if d["image_id"] not in batch["images"]:
            raise Stage1Error(f"nhap cho anh ngoai lo: {d['image_id']}")
        if d.get("image_sha256") != batch["images"][d["image_id"]]:      # FID-008 P9: du doan phai chay tren DUNG anh cua lo
            raise Stage1Error(f"{d['image_id']}: image_sha256 nhap {str(d.get('image_sha256'))[:12]} khac / thieu so voi lo — "
                              f"du doan gan nham anh / source_run_id")
        if d["class_id"] == REGION:                                      # v1.2 §3.10c: nhap khong lop, can >= 1 lop che do nhap
            if not any_drafts:
                dropped[f"{REGION}:khong lop nao che do nhap"] += 1
                continue
        elif modes.get(d["class_id"]) != "drafts":
            dropped[f"{d['class_id']}:{modes.get(d['class_id'], 'unknown')}"] += 1
            continue
        out.append({**{k: d.get(k) for k in ("image_id", "image_sha256", "class_id", "box", "mask_rle", "score", "score_kind",
                                             "source_run_id", "merged_from", "prep_hash", "degraded")},
                    **{k: d[k] for k in OPTIONAL_DRAFT_KEYS if k in d},          # FID-019 v1.1 §3.4: giu goi y ten / co

                    "annotation_id": f"{batch['batch_id']}-d{len(out):05d}",
                    "definition_version": None if d["class_id"] == REGION else dv[d["class_id"]],
                    **{k: meta[k] for k in DRAFT_META}, "pipeline_version": PIPELINE_VERSION,
                    "annotation_source": "model_draft", "injected_error": False})
    return {"drafts": out, "dropped": dict(dropped)}


INJECT_KINDS = ("shift", "whole_cable", "wrong_class", "fake_negative")      # FID-008 v1.1 §3.9e


def _shift_box(x, y, w, h, W, H):
    """Box sai KHONG chong len vat that: dich ngang / doc 1 canh; box rong gan het khung (khong dich duoc — loi CT-038)
    -> box nho 1/3 canh o goc xa tam box nhat (IoU voi box goc <= 1/9 < 0,3)."""
    for nx, ny, ok in ((x + w, y, x + 2 * w <= W), (x - w, y, x - w >= 0), (x, y + h, y + 2 * h <= H), (x, y - h, y - h >= 0)):
        if ok:
            return [float(nx), float(ny), float(w), float(h)], "shift"
    sw, sh = w / 3, h / 3
    cx, cy = x + w / 2, y + h / 2
    nx = 0.0 if cx > W / 2 else W - sw
    ny = 0.0 if cy > H / 2 else H - sh
    return [float(nx), float(ny), float(sw), float(sh)], "shift_small"


def inject_errors(drafts, rate: float, seed: int, sizes: dict, kinds=("shift",), classes: dict = None, negatives: dict = None) -> list:
    """§3.3 (b) + FID-008 v1.1 §3.9e: them nhap SAI co chu dich cho ~rate so nhap that, chon bang seed; kieu xoay vong
    theo `kinds`: shift (box doi sang cho trong, khong mask) · whole_cable (box ca be ngang khung) · wrong_class (cung cho,
    lop khac — can classes {class_id: dv} >= 2 lop) · fake_negative (nhap gia tren khung khong co nhap — negatives
    {image_id: sha256}). Thieu dieu kien -> lui ve shift. Danh dau injected_error = True + inject_kind CHI trong manifest —
    `cvat_shapes` khong dua co nay len CVAT. sizes {image_id: (W, H)}."""
    bad = [k for k in kinds if k not in INJECT_KINDS]
    if bad:
        raise Stage1Error(f"kieu nhap sai la: {bad}")
    rng = random.Random(seed)
    nat = [d for d in drafts if not d["injected_error"]]
    k = int(round(rate * len(nat)))
    extra = []
    for n, d in enumerate(rng.sample(nat, k) if k else []):
        kind = kinds[n % len(kinds)]
        W, H = sizes[d["image_id"]]
        x, y, w, h = d["box"]
        e = {**d, "mask_rle": None, "score": None, "annotation_id": d["annotation_id"].rsplit("-d", 1)[0] + f"-x{n:05d}",
             "injected_error": True}
        others = sorted(set(classes or {}) - {d["class_id"]})
        if kind == "whole_cable":
            e["box"] = [0.0, float(y), float(W), float(h)]
        elif kind == "wrong_class" and others:
            c = others[rng.randrange(len(others))]
            e.update(class_id=c, definition_version=classes[c], mask_rle=d.get("mask_rle"))
        elif kind == "fake_negative" and negatives:
            img = sorted(negatives)[rng.randrange(len(negatives))]
            W, H = sizes[img]
            fw, fh = min(w, W / 4), min(h, H / 4)
            e.update(image_id=img, image_sha256=negatives[img], box=[float((W - fw) / 2), float((H - fh) / 2), float(fw), float(fh)])
        else:
            e["box"], kind = _shift_box(x, y, w, h, W, H)
        e["inject_kind"] = kind
        extra.append(e)
    return drafts + extra


# ----------------------------------------------------------------------------- CVAT <-> LVL (dinh dang CVAT 1.1, T4 dat)
def cvat_mask_points(m) -> list:
    """CVAT shape 'mask': RLE dem xen ke 0 / 1 (bat dau bang 0) theo hang trong khung bao + [left, top, right, bottom]."""
    ys, xs = np.nonzero(m)
    if not len(xs):
        raise Stage1Error("mask rong — khong dua len CVAT (invalid)")
    l, t, r, b = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    flat = np.asarray(m[t:b + 1, l:r + 1], np.uint8).ravel()
    edges = np.flatnonzero(np.diff(np.concatenate([[0], flat, [1 - flat[-1]]])))
    runs = np.diff(np.concatenate([[0], edges])).tolist()
    return [float(x) for x in runs] + [float(l), float(t), float(r), float(b)]


def cvat_points_mask(points, h: int, w: int):
    *runs, l, t, r, b = [int(round(p)) for p in points]
    flat = np.concatenate([np.full(n, i % 2, np.uint8) for i, n in enumerate(runs)])
    m = np.zeros((h, w), np.uint8)
    m[t:b + 1, l:r + 1] = flat[:(b - t + 1) * (r - l + 1)].reshape(b - t + 1, r - l + 1)
    return m


HINT_ATTRS = ("ten_goi_y", "needs_review", "nguon")   # FID-019 v1.1 §3.4 `push` — chi khi nhap co khoa tuy chon
UNSUPPORTED = "chua_ho_tro"                          # H24: box lop chua bat nhap -> hien, needs_review, KHONG top-3


def _hint_attrs(d) -> dict:
    if not any(k in d for k in OPTIONAL_DRAFT_KEYS):
        return {}
    if d["class_id"] == REGION and d.get("needs_review"):
        ten = UNSUPPORTED
    else:
        ten = "; ".join(f"{t['class_id']} {float(t['p']):.2f}" for t in d.get("ten_goi_y") or [])
    return {"ten_goi_y": ten, "needs_review": "true" if d.get("needs_review") else "false", "nguon": str(d.get("nguon") or "")}


def cvat_shapes(drafts, frame_of: dict) -> list:
    """Nhap -> shape CVAT (dict trung tinh SDK): co mask -> 'mask', khong -> 'rectangle'. Chi annotation_id +
    annotation_source di len CVAT (KHONG co injected_error, KHONG model / score — nguoi sua khong thay).
    FID-019 v1.1: nhap co goi y ten -> them `ten_goi_y` (top-3 + diem; lop chua bat -> `chua_ho_tro`) · `needs_review` · `nguon`."""
    out = []
    for d in drafts:
        if d.get("mask_rle"):
            typ, pts = "mask", cvat_mask_points(decode_rle(d["mask_rle"]))
        else:
            x, y, w, h = d["box"]
            typ, pts = "rectangle", [float(x), float(y), float(x + w), float(y + h)]
        out.append({"frame": frame_of[d["image_id"]], "label": REGION_LABEL if d["class_id"] == REGION else d["class_id"],
                    "type": typ, "points": pts, "rotation": 0.0,
                    "attributes": {"annotation_id": d["annotation_id"], "annotation_source": "model_draft", **_hint_attrs(d)}})
    return out


def _shape_geom(s, h, w):
    """-> (box xywh, mask np | None) tu shape CVAT."""
    if s["type"] == "mask":
        m = cvat_points_mask(s["points"], h, w)
        ys, xs = np.nonzero(m)
        if not len(xs):
            return None, None
        return [float(xs.min()), float(ys.min()), float(xs.max() + 1 - xs.min()), float(ys.max() + 1 - ys.min())], m
    if s["type"] == "rectangle":
        x1, y1, x2, y2 = s["points"]
        return [float(x1), float(y1), float(x2 - x1), float(y2 - y1)], None
    if s["type"] == "polygon":
        xs, ys = s["points"][0::2], s["points"][1::2]
        return [float(min(xs)), float(min(ys)), float(max(xs) - min(xs)), float(max(ys) - min(ys))], None
    raise Stage1Error(f"loai shape chua ho tro: {s['type']}")


def from_cvat(batch: dict, drafts, shapes, image_of: dict, sizes: dict, dv: dict, by: str) -> dict:
    """Shape CVAT da sua -> nhan da duyet (T7). annotation_id cua nhap con, trung lop + hinh -> draft_accepted; khac ->
    draft_edited; shape khong co annotation_id -> human_new (id moi). Nhap khong con -> 'deleted'. image_of {frame: image_id}."""
    by_id = {d["annotation_id"]: d for d in drafts}
    left = sorted({image_of[s["frame"]] for s in shapes if s["label"] == REGION_LABEL})
    if left:                                                            # v1.2 §3.10c: nhan kho luon mang lop du an
        raise Stage1Error(f"con {sum(s['label'] == REGION_LABEL for s in shapes)} vung '{REGION_LABEL}' chua gan lop o "
                          f"{len(left)} anh: {left[:10]} — doi sang lop dung hoac xoa trong CVAT roi pull lai")
    labels, seen, n_new = [], set(), 0
    for s in shapes:
        img = image_of[s["frame"]]
        W, H = sizes[img]
        box, m = _shape_geom(s, H, W)
        if box is None:
            raise Stage1Error(f"{img}: mask rong sau khi sua (invalid) — sua lai trong CVAT")
        aid = (s.get("attributes") or {}).get("annotation_id") or ""
        d = by_id.get(aid)
        if d is None:
            if aid:
                raise Stage1Error(f"annotation_id {aid} khong thuoc nhap lo nay — CVAT doi ID? can bang anh xa (P0-3)")
            aid, src = f"{batch['batch_id']}-h{n_new:05d}", "human_new"
            n_new += 1
        else:
            if aid in seen:
                raise Stage1Error(f"annotation_id {aid} xuat hien 2 lan")
            same = d["class_id"] == s["label"] and np.allclose(d["box"], box, atol=0.5)
            if same and d.get("mask_rle"):
                same = m is not None and np.array_equal(decode_rle(d["mask_rle"]).astype(bool), m.astype(bool))
            src = "draft_accepted" if same else "draft_edited"
        seen.add(aid)
        unit = (batch["units"].get(img) or [None])[0]
        hint = {k: d[k] for k in OPTIONAL_DRAFT_KEYS if k in d} if d else {}
        extra = {"draft_hint": hint} if hint else {}                   # FID-019 §4 (i): round-trip top-3 / OBB khong mat
        if "needs_review" in (s.get("attributes") or {}):
            extra["needs_review_cvat"] = str(s["attributes"]["needs_review"]).lower() == "true"
        labels.append({**extra,"annotation_id": aid, "project_id": None, "image_id": img, "unit_id": unit, "class_id": s["label"],
                       "definition_version": dv[s["label"]], "bbox": box,
                       "mask_rle": encode_rle(m) if m is not None else None,
                       "mask_status": "verified" if m is not None else "unknown",
                       "mask_source": "human_cvat" if m is not None else None,
                       "review_status": "reviewed", "annotation_source": src, "reviewed_by": by,
                       "injected_error": bool(d and d["injected_error"]),
                       "region_class_assigned": bool(d and d["class_id"] == REGION),
                       "draft_meta": {k: d[k] for k in DRAFT_META} if d else None,
                       "pipeline_version": PIPELINE_VERSION, "batch_id": batch["batch_id"]})
    deleted = sorted(set(by_id) - seen)
    return {"labels": labels, "deleted": deleted}


# ----------------------------------------------------------------------------- T6 checklist lop (LVL quan ly)
class Checklist:
    """Moi (anh, lop) mot trang thai CHECK. Khoi tao not_reviewed; no_object_confirmed chi khi NGUOI danh dau (co ten),
    khong suy ra tu viec khong co nhap. Khong dong lo khi con not_reviewed."""

    def __init__(self, images, classes):
        self.s = {(i, c): {"status": "not_reviewed", "by": None} for i in images for c in classes}

    def mark(self, image_id, class_id, status, by):
        if (image_id, class_id) not in self.s:
            raise Stage1Error(f"({image_id}, {class_id}) khong thuoc lo")
        if status not in CHECK or status == "not_reviewed":
            raise Stage1Error(f"trang thai checklist khong hop le: {status!r}")
        if not str(by or "").strip():
            raise Stage1Error("checklist can ten nguoi kiem")
        self.s[(image_id, class_id)] = {"status": status, "by": by}

    def from_tags(self, tags, image_of: dict, by: str):
        """Tag CVAT `lvl_checklist` moi anh: thuoc tinh <class_id> = object_present / no_object_confirmed / not_reviewed."""
        for t in tags:
            if t["label"] != CHECKLIST_LABEL:
                continue
            for cid, v in (t.get("attributes") or {}).items():
                if v != "not_reviewed":
                    self.mark(image_of[t["frame"]], cid, v, by)

    def close(self, labels) -> dict:
        """Chan dong lo (T6) + kiem nhat quan voi nhan: object_present phai co nhan lop do, no_object_confirmed thi khong."""
        open_ = sorted(k for k, v in self.s.items() if v["status"] == "not_reviewed")
        if open_:
            raise Stage1Error(f"con {len(open_)} (anh, lop) not_reviewed — khong dong lo: {open_[:5]}")
        have = {(l["image_id"], l["class_id"]) for l in labels}
        bad = [k for k, v in self.s.items() if (v["status"] == "object_present") != (k in have)]
        if bad:
            raise Stage1Error(f"checklist lech nhan o {len(bad)} (anh, lop): {sorted(bad)[:5]}")
        return {f"{i}|{c}": v for (i, c), v in sorted(self.s.items())}


# ----------------------------------------------------------------------------- T5 thao tac + T9 tach nhap cai sai
def _hung(D, G, sim, thr):
    if not D or not G:
        return []
    m = np.array([[sim(d, g) for g in G] for d in D])
    valid = m >= thr
    r, c = linear_sum_assignment(np.where(valid, min(m.shape) + 1 + m, 0.0), maximize=True)
    return [(i, j, float(m[i, j])) for i, j in zip(r, c) if valid[i, j]]


def _mask(x):
    r = x.get("mask_rle")
    return None if not r else decode_rle(r).astype(bool)


def classify_ops(drafts, finals, classes, thr: float = 0.3, ok: float = 0.9) -> dict:
    """§3.4, CUNG LUAT HAI NHANH (nhu EXP-005): ghep 1-1 trong lop theo IoU box >= thr -> ACCEPT (box >= ok VA mask >= ok
    neu nhan cuoi co mask) / EDIT (EDIT_box, EDIT_mask); nhap con lai ghep CHEO lop -> EDIT_class; con lai DELETE / ADD.
    Cap da ghep = EDIT, khong DELETE + ADD. Nhap mask rong khi cuoi co mask = invalid_mask. Theo anh (khong ghep cheo anh).
    T9: chi nhap injected_error = False vao 'natural_draft'; nhap cai sai bao rieng 'injected_error_audit'."""
    res = {c: Counter() for c in list(classes) + [REGION]}
    bins = {c: Counter() for c in classes}
    nat = [d for d in drafts if not d.get("injected_error")]
    by_img = defaultdict(lambda: ([], []))
    for d in nat:
        by_img[d["image_id"]][0].append(d)
    for f in finals:
        if not f.get("injected_error"):
            by_img[f["image_id"]][1].append(f)
    for _, (Ds, Gs) in sorted(by_img.items()):
        # v1.2 §3.10c: nhap REGION ghep KHONG xet lop truoc; gan lop dem rieng (REGION_ASSIGNED), khong tinh la sai nhap
        R = [d for d in Ds if d["class_id"] == REGION]
        Ds = [d for d in Ds if d["class_id"] != REGION]
        rp = _hung(R, Gs, lambda d, g: box_iou(d["box"], g["bbox"]), thr)
        for i, j, bi in rp:
            gm, dm = _mask(Gs[j]), _mask(R[i])
            mask_ok = gm is None or (dm is not None and dm.any() and (gm & dm).sum() / max(1, (gm | dm).sum()) >= ok)
            res[Gs[j]["class_id"]]["REGION_ASSIGNED"] += 1
            res[Gs[j]["class_id"]]["REGION_GEOM_OK" if bi >= ok and mask_ok else "REGION_GEOM_EDIT"] += 1
        res[REGION]["DELETE"] += len(R) - len(rp)
        used = {j for _, j, _ in rp}
        Gs = [g for k, g in enumerate(Gs) if k not in used]
        left_d, left_g = [], []
        for c in classes:
            D = [d for d in Ds if d["class_id"] == c]
            G = [g for g in Gs if g["class_id"] == c]
            pairs = _hung(D, G, lambda d, g: box_iou(d["box"], g["bbox"]), thr)
            for i, j, bi in pairs:
                for lo, hi in IOU_BINS:
                    if lo <= bi < hi:
                        bins[c][f"{lo}-{min(hi, 1.0)}"] += 1
                gm, dm = _mask(G[j]), _mask(D[i])
                mask_ok = True
                if gm is not None:
                    if dm is None or not dm.any():
                        res[c]["invalid_mask"] += 1
                        mask_ok = False
                    else:
                        u = (gm | dm).sum()
                        mask_ok = bool(u) and (gm & dm).sum() / u >= ok
                if bi >= ok and mask_ok:
                    res[c]["ACCEPT"] += 1
                else:
                    res[c]["EDIT_box"] += bi < ok
                    res[c]["EDIT_mask"] += not mask_ok
                    res[c]["EDIT_any"] += 1
            md, mg = {i for i, _, _ in pairs}, {j for _, j, _ in pairs}
            left_d += [D[i] for i in range(len(D)) if i not in md]
            left_g += [G[j] for j in range(len(G)) if j not in mg]
        cross = _hung(left_d, left_g, lambda d, g: box_iou(d["box"], g["bbox"]) if d["class_id"] != g["class_id"] else 0.0, thr)
        cd, cg = {i for i, _, _ in cross}, {j for _, j, _ in cross}
        for _, j, _ in cross:
            res[left_g[j]["class_id"]]["EDIT_class"] += 1
        for i, d in enumerate(left_d):
            res[d["class_id"]]["DELETE"] += i not in cd
        for j, g in enumerate(left_g):
            res[g["class_id"]]["ADD"] += j not in cg
    inj = [d for d in drafts if d.get("injected_error")]
    kept = {f["annotation_id"] for f in finals}
    audit = {"n": len(inj), "accepted_or_kept": sum(d["annotation_id"] in kept for d in inj)}
    audit["deleted"] = audit["n"] - audit["accepted_or_kept"]
    return {"natural_draft": {c: dict(v) for c, v in res.items()}, "iou_bins": {c: dict(v) for c, v in bins.items()},
            "injected_error_audit": audit}


# ----------------------------------------------------------------------------- T7 kho nhan da duyet
def save_reviewed(store, batch: dict, labels, checklist: Checklist, ops: dict = None, timing: dict = None) -> dict:
    """Dong lo (checklist T6) roi ghi data/labels/reviewed/<batch>.json — KHONG bao gio vao gold/ (store chan). Ghi mot lan:
    tep da co ma noi dung khac -> loi (khong ghi de)."""
    cl = checklist.close(labels)
    for l in labels:
        if l["annotation_source"] not in SOURCES or l["review_status"] != "reviewed":
            raise Stage1Error(f"{l['annotation_id']}: annotation_source / review_status khong hop le (T7)")
    labs = [{**l, "project_id": store.project_id} for l in labels if not l.get("injected_error")]
    clean = sorted({i for i in batch["images"]} - {l["image_id"] for l in labs})
    clean_confirmed = sorted(i for i in clean if all(v["status"] == "no_object_confirmed"
                                                     for k, v in cl.items() if k.split("|")[0] == i))
    body = {"batch_manifest": batch, "labels": labs, "no_object_confirmed_images": clean_confirmed, "checklist": cl,
            "ops": ops, "timing": timing, "n_injected_removed": len(labels) - len(labs), "pipeline_version": PIPELINE_VERSION}
    rel = f"{REVIEWED_DIR}/{batch['batch_id']}.json"
    p = store.path("data", rel)
    if p.exists():
        old = store.read_json("data", rel)
        if _h({k: v for k, v in old.items() if k not in ("saved_at", "project_id")}) != _h(body):
            raise Stage1Error(f"lo {batch['batch_id']} da luu voi noi dung khac — khong ghi de")
        return {"path": p, "labels": len(labs), "reused": True}
    store.write_json("data", rel, {**body, "saved_at": _now()})
    return {"path": p, "labels": len(labs), "reused": False}


def load_reviewed(store):
    """Moi nhan da duyet cua du an (moi lo) + anh sach da xac nhan -> dau vao stage2.build_manifest / count_new."""
    d = store.path("data", REVIEWED_DIR)
    labels, clean = [], set()
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        o = store.read_json("data", f"{REVIEWED_DIR}/{p.name}")
        labels += o["labels"]
        clean |= set(o["no_object_confirmed_images"])
    return labels, sorted(clean)


# ----------------------------------------------------------------------------- T8 o 11 "du nhan?"
def enough_report(labels, clean_images=()) -> dict:
    """Chi BAO SO theo lop (§3.6): don vi doc lap, anh, vat, mask da xac minh; lop < MIN_GROUPS don vi -> REPORTABLE_LOW_N.
    Khong nguong, khong tu chuyen."""
    out = defaultdict(lambda: {"images": set(), "units": set(), "objects": 0, "verified_masks": 0})
    for l in labels:
        c = out[l["class_id"]]
        c["images"].add(l["image_id"])
        c["units"].add(l["unit_id"])
        c["objects"] += 1
        c["verified_masks"] += l.get("mask_status") == "verified"
    rep = {cid: {"images": len(v["images"]), "units": len(v["units"]), "objects": v["objects"],
                 "verified_masks": int(v["verified_masks"]),
                 "flag": "REPORTABLE_LOW_N" if len(v["units"]) < MIN_GROUPS else None} for cid, v in sorted(out.items())}
    return {"classes": rep, "clean_images_confirmed": len(set(clean_images))}


def record_enough(store, statelog, class_id: str, definition_version: int, report: dict, by: str, reason: str, basis) -> dict:
    """Nguoi quyet o 11 -> ENOUGH_LABELS qua FID-002 (bang chung = bao cao so cua dung lop). Khong co ham tu quyet."""
    if class_id not in report["classes"]:
        raise Stage1Error(f"bao cao khong co lop {class_id}")
    ev = store.write_json("reports", f"stage1/enough/{class_id}_{_h(report)[:12]}.json",
                          {"report": report["classes"][class_id], "clean_images_confirmed": report["clean_images_confirmed"]},
                          class_id=class_id, definition_version=definition_version)
    return statelog.transition(class_id, definition_version, "ENOUGH_LABELS", by, reason=reason,
                               basis=basis if isinstance(basis, dict) else {"note": basis}, evidence=[ev])


# ----------------------------------------------------------------------------- CVAT I/O (kiem that o buoc thu, khong unit test)
def cvat_labels_spec(classes, region=False, hints=False):
    """Nhan task: moi lop 1 label 'any' (annotation_id text + annotation_source select) + tag lvl_checklist (1 thuoc tinh / lop).
    region=True (v1.2 §3.10c): them label `vung_nghi` cho nhap khong lop — KHONG co o checklist (khong phai lop du an).
    hints=True (FID-019 v1.1 §3.4): them `ten_goi_y` (text) · `needs_review` (select) · `nguon` (text)."""
    attrs = [("annotation_id", "text", [""]), ("annotation_source", "select", ["model_draft", *SOURCES])]
    if hints:
        attrs += [("ten_goi_y", "text", [""]), ("needs_review", "select", ["false", "true"]), ("nguon", "text", [""])]
    labs = [{"name": c, "type": "any", "attributes": attrs} for c in classes]
    if region:
        labs.append({"name": REGION_LABEL, "type": "any", "attributes": attrs})
    labs.append({"name": CHECKLIST_LABEL, "type": "tag", "attributes": [(c, "select", list(CHECK)) for c in classes]})
    return labs


def push_task(client, name: str, image_paths: list, classes, shapes) -> dict:
    """Tao task CVAT (thu tu khung = image_paths), dat nhap. Tra {task_id, frames}."""
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType
    labs = [models.PatchedLabelRequest(name=l["name"], type=l["type"], attributes=[
        models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=v[0], values=v) for n, t, v in l["attributes"]])
        for l in cvat_labels_spec(classes, region=any(s["label"] == REGION_LABEL for s in shapes),
                                  hints=any("needs_review" in s["attributes"] for s in shapes))]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=labs), resource_type=ResourceType.LOCAL,
                                         resources=[str(p) for p in image_paths],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    lab = {l.name: l for l in task.get_labels()}
    req = []
    for s in shapes:
        L = lab[s["label"]]
        aid = {a.name: a.id for a in L.attributes}
        req.append(models.LabeledShapeRequest(type=s["type"], frame=s["frame"], label_id=L.id, points=s["points"],
                                              rotation=s["rotation"], attributes=[
                                                  models.AttributeValRequest(spec_id=aid[k], value=v) for k, v in s["attributes"].items()]))
    task.set_annotations(models.LabeledDataRequest(shapes=req))
    return {"task_id": task.id, "frames": [f.name for f in task.get_frames_info()]}


def pull_task(client, task_id: int) -> dict:
    """Doc shape + tag tu CVAT -> dict trung tinh (label = ten, attributes = {ten: gia tri})."""
    task = client.tasks.retrieve(task_id)
    labs = {l.id: l for l in task.get_labels()}
    an = {a.id: a.name for l in labs.values() for a in l.attributes}
    ann = task.get_annotations()
    conv = lambda x: {"frame": x.frame, "label": labs[x.label_id].name,                       # noqa: E731
                      "attributes": {an[a.spec_id]: a.value for a in x.attributes}}
    shapes = [{**conv(s), "type": s.type.value if hasattr(s.type, "value") else str(s.type), "points": list(s.points),
               "rotation": float(s.rotation or 0)} for s in ann.shapes]
    return {"shapes": shapes, "tags": [conv(t) for t in ann.tags]}


__all__ = ["Stage1Error", "gate", "check_batch", "prepare_drafts", "inject_errors", "cvat_shapes", "from_cvat", "Checklist",
           "classify_ops", "save_reviewed", "load_reviewed", "enough_report", "record_enough", "cvat_labels_spec",
           "push_task", "pull_task", "cvat_mask_points", "cvat_points_mask"]
