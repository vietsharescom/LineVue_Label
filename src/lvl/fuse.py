"""Gop nguon nhap cho CVAT — LVL-FID-017 v1.2 §3.4 F4, test T4 (phan luat trung + K_add + log). Khong goi model.
  - Giu TOAN BO box S2; them box ban do KHONG trung S2, toi da K_add / anh, theo thu tu diem ban do.
  - Luat trung (CONS-039 P1-05; CONS-040 §2e Y8): box ban do a trung box S2 s khi MOT trong:
      (1) IoU(a, s) >= 0,3 · (2) IoA (giao / dien tich box nho hon) >= 0,5 ·
      (3) khoang cach tam <= 0,5 x canh ngan cua box nho hon VA cung huong truc dai VA tam box nho nam tren duong truc
          dai cua box lon (doan tiep noi cung vet) — KHONG ap cho hai box song song canh nhau.
  - Log moi anh (CONS-039 K7): n_map_candidates · n_added · n_dropped_overlap · n_dropped_kadd.
@req SRS-ST1-002 SRS-ST1-003"""

IOU_DUP, IOA_DUP, CENTER_FRAC = 0.3, 0.5, 0.5


def _iou(a, b):
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u > 0 else 0.0


def _ioa(a, b):
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    m = min(a[2] * a[3], b[2] * b[3])
    return ix * iy / m if m > 0 else 0.0


def _axis_continuation(a, b, frac=CENTER_FRAC):
    """Luat (3): cung huong truc dai, tam gan, box nho nam tren duong truc dai cua box lon."""
    va, vb = a[3] >= a[2], b[3] >= b[2]
    if va != vb:
        return False
    small, big = (a, b) if a[2] * a[3] <= b[2] * b[3] else (b, a)
    cs = (small[0] + small[2] / 2, small[1] + small[3] / 2)
    cb = (big[0] + big[2] / 2, big[1] + big[3] / 2)
    if ((cs[0] - cb[0]) ** 2 + (cs[1] - cb[1]) ** 2) ** 0.5 > frac * min(small[2], small[3]):
        return False                                    # FID §3.4: tam cach <= 0,5 x canh ngan box nho
    if va:                                              # truc doc: tam box nho phai nam trong be ngang box lon
        return big[0] <= cs[0] <= big[0] + big[2]
    return big[1] <= cs[1] <= big[1] + big[3]


def is_duplicate(a, s, iou_thr=IOU_DUP, ioa_thr=IOA_DUP, frac=CENTER_FRAC):
    """a, s: xywh. True neu a trung s theo luat FID §3.4."""
    return _iou(a, s) >= iou_thr or _ioa(a, s) >= ioa_thr or _axis_continuation(a, s, frac)


def add_map(s2, mp, k_add):
    """s2, mp: [{box, ...}] mot anh (mp da xep theo diem giam dan). -> (fused, log). Box them mang sources = ['map']."""
    out = [{**b, "sources": ["S2"]} for b in s2]
    log = {"n_s2": len(s2), "n_map_candidates": len(mp), "n_added": 0, "n_dropped_overlap": 0, "n_dropped_kadd": 0}
    for p in mp:
        if any(is_duplicate(p["box"], s["box"]) for s in s2):
            log["n_dropped_overlap"] += 1
        elif log["n_added"] >= k_add:
            log["n_dropped_kadd"] += 1
        else:
            out.append({**p, "sources": ["map"]})
            log["n_added"] += 1
    return out, log


__all__ = ["IOU_DUP", "IOA_DUP", "CENTER_FRAC", "is_duplicate", "add_map"]
