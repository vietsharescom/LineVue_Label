"""Nguon nhap ban do bat thuong da sua — LVL-FID-017 v1.2 §3.3 F3, test T3. Khong goi model: doc ban do luoi da tinh
(EXP-031 `maps_*.npz`, luoi 23 x 42 tren khung goc) -> vung de xuat.
  - Cach cu (EXP-038 `map_boxes`, de tai lap T3 b): nguong = phan vi 95 cua o tren cap **theo tung anh** -> anh lanh nao
    cung co de xuat.
  - Hai tang (FID §3.3): (1) **nguong anh** tren diem lon nhat trong cap, hieu chinh tren `normal_calibration` de ti le anh
    lanh co >= 1 de xuat ~ muc tieu (mac dinh 0,20); anh duoi nguong -> 0 de xuat · (2) **nguong o** = phan vi q (mac dinh
    99,5) cua o tren cap cua anh lanh hieu chinh -> noi vung -> top K / anh theo diem.
  - Loc dai (bien the bat / tat): bo box co canh dai > max_len_frac x nhip cap (nhu bo loc EXP-038 / EXP-041 `_heat_preds`).
@req SRS-CS-005 SRS-ST1-002"""
import numpy as np

LEGACY = {"percentile": 95, "max_regions": 3, "cable_cell_frac": 0.3}
DEFAULT = {"target_fpr": 0.20, "q_cell": 99.5, "top_k": 3, "max_len_frac": 0.6}


class AnomalyRegionError(ValueError):
    pass


def cable_grid(cab_mask, shape, frac=LEGACY["cable_cell_frac"]):
    """Mask cap pixel -> o luoi thuoc cap (giong exp038: stage0.mask_on_grid >= 50 % dien tich, roi > frac)."""
    from . import stage0 as s0
    return s0.mask_on_grid(cab_mask, shape) > frac


def _components(m, cg, thr):
    from scipy import ndimage
    lab, n = ndimage.label((m >= thr) & cg)
    regs = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        regs.append((float(m[ys, xs].max()), int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())))
    regs.sort(key=lambda r: -r[0])
    return regs


def _to_boxes(regs, shape, W, H):
    gh, gw = shape
    cw, ch = W / gw, H / gh
    return [{"box": [x0 * cw, y0 * ch, (x1 - x0 + 1) * cw, (y1 - y0 + 1) * ch], "score": s} for s, x0, y0, x1, y1 in regs]


def legacy_boxes(m, cab, W, H, percentile=LEGACY["percentile"], max_regions=LEGACY["max_regions"]):
    """= exp038.map_boxes (EXP-038 S3 / S4 / S5): nguong phan vi theo TUNG anh."""
    m = np.asarray(m, np.float32)
    cg = cable_grid(cab, m.shape)
    if cg.sum() < 3:
        return []
    return _to_boxes(_components(m, cg, np.percentile(m[cg], percentile))[:max_regions], m.shape, W, H)


def image_score(m, cg):
    v = np.asarray(m, np.float32)[np.asarray(cg, bool)]
    return float(v.max()) if v.size else float("-inf")


def calibrate(calib, q_cell=DEFAULT["q_cell"], target_fpr=DEFAULT["target_fpr"]):
    """calib: [(map, cable_grid)] anh lanh hieu chinh (khac nhom voi kho). -> {thr_cell, thr_img, n, target_fpr, q_cell}.
    thr_img dat sao cho ti le anh hieu chinh co diem > thr_img = target_fpr (phan vi 1 − target_fpr)."""
    if len(calib) < 10:
        raise AnomalyRegionError(f"tap hieu chinh qua nho ({len(calib)} < 10)")
    cells = np.concatenate([np.asarray(m, np.float32)[np.asarray(cg, bool)] for m, cg in calib])
    scores = np.array([image_score(m, cg) for m, cg in calib])
    return {"thr_cell": float(np.percentile(cells, q_cell)), "thr_img": float(np.quantile(scores, 1 - target_fpr)),
            "n": len(calib), "target_fpr": target_fpr, "q_cell": q_cell}


def length_ok(box, cab, max_len_frac=DEFAULT["max_len_frac"], dilate_px=20):
    """Tam box trong mask cap noi `dilate_px` va canh dai <= max_len_frac x nhip cap (nhu exp041._heat_preds)."""
    from scipy import ndimage
    cab = np.asarray(cab, bool)
    ys, xs = np.nonzero(cab)
    if not len(xs):
        return False
    span = max(xs.max() - xs.min(), ys.max() - ys.min())
    dil = ndimage.binary_dilation(cab, iterations=dilate_px)
    H, W = cab.shape
    x, y, w, h = box
    cx, cy = int(min(W - 1, max(0, x + w / 2))), int(min(H - 1, max(0, y + h / 2)))
    return bool(dil[cy, cx]) and max(w, h) <= max_len_frac * span


def propose(m, cab, W, H, cal, top_k=DEFAULT["top_k"], length_filter=False, max_len_frac=DEFAULT["max_len_frac"]):
    """Hai tang. -> {"image_score", "pass_image", "boxes": [{box, score}]} (boxes = [] neu duoi nguong anh)."""
    m = np.asarray(m, np.float32)
    cg = cable_grid(cab, m.shape)
    sc = image_score(m, cg)
    if sc <= cal["thr_img"]:
        return {"image_score": sc, "pass_image": False, "boxes": []}
    b = _to_boxes(_components(m, cg, cal["thr_cell"]), m.shape, W, H)
    if length_filter:
        b = [p for p in b if length_ok(p["box"], cab, max_len_frac)]
    return {"image_score": sc, "pass_image": True, "boxes": b[:top_k]}


def group_overlap(a_ids, b_ids, group_of):
    """Anh cua a co cung group_id voi bat ky anh b (luat tang 2 FID §3.0: kho ∩ hieu chinh = ∅ theo nhom)."""
    gb = {group_of[i] for i in b_ids}
    return sorted(i for i in a_ids if group_of[i] in gb)


B1_STATES = ("verified_good", "has_defect", "unsure", "conflict", "unreviewed")


def b1_verdicts(frame_images, pulled, good_tag="lanh", unsure_tag="khong_chac", defect_label="vet", defect_tag="co_vet"):
    """FID §3.3 B1 (QD 108): audit CVAT -> trang thai moi anh. frame_images[k] = image_id cua khung k; pulled = stage1.pull_task.
    box `vet` hoac tag `co_vet` (Andy #1548) -> has_defect · tag `khong_chac` -> unsure · tag `lanh` va 0 box -> verified_good ·
    `lanh` + (box / `co_vet` / `khong_chac`) -> conflict (khong vao kho) · khong gi -> unreviewed.
    Chi verified_good duoc vao kho B1 / normal_calibration."""
    boxes, tags = {}, {}
    for s in pulled.get("shapes", []):
        if s["label"] == defect_label:
            boxes.setdefault(s["frame"], []).append(s)
    for t in pulled.get("tags", []):
        tags.setdefault(t["frame"], set()).add(t["label"])
    out = {}
    for k, i in enumerate(frame_images):
        b, tg = boxes.get(k, []), tags.get(k, set())
        if good_tag in tg and (b or unsure_tag in tg or defect_tag in tg):
            out[i] = "conflict"
        elif b or defect_tag in tg:
            out[i] = "has_defect"
        elif unsure_tag in tg:
            out[i] = "unsure"
        elif good_tag in tg:
            out[i] = "verified_good"
        else:
            out[i] = "unreviewed"
    return out


def b2_keep(feats, image_ids, q=99.5, chunk=4096, device=None):
    """FID §3.3 B2 (v1.4, nguong ghi truoc): bo patch ngoai lai cua kho. feats [N, D] (da chuan hoa L2 hoac khong), image_ids [N].
    Moi patch: khoang cach L2 toi patch GAN NHAT cua ANH KHAC; nguong = phan vi `q` cua chinh phan bo do; giu patch <= nguong.
    -> (keep bool [N], thr, d [N]). Dung torch neu co (GPU khi device='cuda'), khong thi numpy."""
    ids = np.asarray(image_ids)
    if len(set(ids.tolist())) < 2:
        raise AnomalyRegionError("B2 can >= 2 anh trong kho")
    try:
        import torch
        X = torch.as_tensor(np.asarray(feats, np.float32), device=device or "cpu")
        n2 = (X * X).sum(1)
        codes = torch.as_tensor(np.unique(ids, return_inverse=True)[1], device=X.device)
        d = []
        for j in range(0, len(X), chunk):
            q_ = X[j:j + chunk]
            dist = (n2[j:j + chunk, None] - 2 * q_ @ X.T + n2[None]).clamp_min_(0)
            dist[codes[j:j + chunk, None] == codes[None]] = float("inf")
            d.append(dist.min(1).values.sqrt().cpu())
        d = torch.cat(d).numpy()
    except ImportError:
        X = np.asarray(feats, np.float32)
        n2 = (X * X).sum(1)
        d = np.empty(len(X), np.float32)
        for j in range(0, len(X), chunk):
            dist = np.maximum(n2[j:j + chunk, None] - 2 * X[j:j + chunk] @ X.T + n2[None], 0)
            dist[ids[j:j + chunk, None] == ids[None]] = np.inf
            d[j:j + chunk] = np.sqrt(dist.min(1))
    thr = float(np.percentile(d, q))
    return d <= thr, thr, d


__all__ = ["LEGACY", "DEFAULT", "AnomalyRegionError", "cable_grid", "legacy_boxes", "image_score", "calibrate", "length_ok",
           "propose", "group_overlap", "B1_STATES", "b1_verdicts", "b2_keep"]
