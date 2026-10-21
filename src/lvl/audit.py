"""Kiem xuyen suot K9 — LVL-FID-008 v1.2 §3.10e (QD 82 / 83; CONS-037 Pilot / Grok / GPT). Cong KY THUAT (duong di anh /
toa do), KHONG phai bang chung chat luong tim vung.
  - Bo anh gold_dev CO DINH (chon mot lan, ghi danh sach + hash): 2 vet nho · 2 vet lon · 1 Good · 1 vet sat mep o cat ·
    1 anh nhieu vet (5-7 anh, trung loai thi gop).
  - Moi anh, cac lop toa do (anh goc): qwen_raw (o -> goc) · after_filter · sam_input (toa do o -> quy lai goc) · sam_mask ·
    cvat_readback (mask doc lai tu CVAT sau push) · gold. Cac chang BIEN DOI phai trung nhau (<= 2 px / IoU mask >= 0,99) —
    lech -> AuditError (blocked).
  - Hinh: mot hinh / anh chong moi lop.
@req SRS-P1-005 SRS-P1-006"""
import hashlib
import json

import numpy as np

TOL_PX = 2.0
MASK_IOU_MIN = 0.99
EDGE_PX = 10


class AuditError(ValueError):
    """Lech toa do / mask giua cac chang bien doi -> chan truoc GPU."""


def _short(b):
    return min(b[2], b[3])


def select_set(gold_ann, images, tiles_of):
    """gold_ann [{image_id, bbox}], images {image_id: andy_label}, tiles_of(image_id) -> [(x0,y0,x1,y1)].
    -> [{image_id, kind}] co dinh (sap xep on dinh) + hash danh sach. Thieu loai nao -> ghi `missing`."""
    by = {}
    for a in gold_ann:
        by.setdefault(a["image_id"], []).append(a["bbox"])
    pick, used = [], set()

    def add(i, kind):
        if i is not None and i not in used:
            used.add(i)
            pick.append({"image_id": i, "kind": kind})

    defects = sorted(((_short(b), i) for i, bs in by.items() for b in bs), key=lambda t: (t[0], t[1]))
    for _, i in defects:
        if sum(p["kind"] == "small" for p in pick) >= 2:
            break
        add(i, "small")
    for _, i in sorted(((b[2] * b[3], i) for i, bs in by.items() for b in bs), key=lambda t: (-t[0], t[1])):
        if sum(p["kind"] == "large" for p in pick) >= 2:
            break
        add(i, "large")
    add(next((i for i in sorted(images) if str(images[i]).lower() == "good" and not by.get(i)), None), "good")
    edge = None
    for i in sorted(by):
        ts = tiles_of(i)
        cuts = [t[3] for t in ts[:-1]] + [t[1] for t in ts[1:]]          # bien o theo truc dai (o doc)
        if any(any(abs(b[1] - c) <= EDGE_PX or abs(b[1] + b[3] - c) <= EDGE_PX or b[1] < c < b[1] + b[3] for c in cuts)
               for b in by[i]) and i not in used:
            edge = i
            break
    add(edge, "tile_edge")
    multi = max((i for i in sorted(by) if i not in used), key=lambda i: len(by[i]), default=None)
    add(multi if multi and len(by[multi]) >= 3 else None, "multi")
    kinds = {p["kind"] for p in pick}
    missing = [k for k in ("small", "large", "good", "tile_edge", "multi") if k not in kinds]
    h = hashlib.sha256(json.dumps(pick, sort_keys=True).encode()).hexdigest()
    return {"images": pick, "missing": missing, "set_sha256": h}


def _box_dev(a, b):
    return max(abs(a[k] - b[k]) for k in range(4))


def _mask_iou(a, b):
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    u = (a | b).sum()
    return 1.0 if not u else float((a & b).sum() / u)


def check(layers, tile_to_image):
    """layers: {after_filter: [xywh goc], sam_input: [(tile, xyxy o)], sam_mask: [mask goc], cvat_readback: [mask goc]}
    (cung thu tu). -> {max_box_dev_px, min_mask_iou}; lech -> AuditError."""
    devs, ious = [], []
    for b, (tile, xyxy) in zip(layers["after_filter"], layers["sam_input"]):
        back = [xyxy[0] + tile[0], xyxy[1] + tile[1], xyxy[2] - xyxy[0], xyxy[3] - xyxy[1]]
        devs.append(_box_dev(b, back))
    for m, r in zip(layers["sam_mask"], layers["cvat_readback"]):
        ious.append(_mask_iou(m, r))
    if len(layers["after_filter"]) != len(layers["sam_input"]) or len(layers["sam_mask"]) != len(layers["cvat_readback"]):
        raise AuditError("so phan tu giua cac chang khac nhau (mat box / mask khi chuyen)")
    md = max(devs) if devs else 0.0
    mi = min(ious) if ious else 1.0
    if md > TOL_PX:
        raise AuditError(f"K9: box dua SAM 3 quy lai anh goc lech {md:.1f} px > {TOL_PX} — loi bien doi toa do")
    if mi < MASK_IOU_MIN:
        raise AuditError(f"K9: mask doc lai tu CVAT khac mask SAM 3 (IoU {mi:.3f} < {MASK_IOU_MIN})")
    return {"max_box_dev_px": round(md, 2), "min_mask_iou": round(mi, 4)}


def render(image, layers, gold_boxes, path, title=""):
    """Mot hinh chong lop: xam = qwen_raw · cam = after_filter · xanh duong = mask SAM 3 · tim = CVAT doc lai · xanh la = gold."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, ax = plt.subplots(figsize=(6, 6 * image.shape[0] / image.shape[1] + 0.4))
    ax.imshow(image)
    for m, col in [(m, (0.1, 0.4, 1.0, 0.35)) for m in layers.get("sam_mask", [])] + \
                  [(m, (0.6, 0.1, 0.8, 0.25)) for m in layers.get("cvat_readback", [])]:
        ov = np.zeros((*np.asarray(m).shape, 4))
        ov[np.asarray(m, bool)] = col
        ax.imshow(ov)
    for key, col, lw in (("qwen_raw", "0.6", 0.8), ("after_filter", "orange", 1.4)):
        for b in layers.get(key, []):
            ax.add_patch(Rectangle((b[0], b[1]), b[2], b[3], fill=False, ec=col, lw=lw))
    for b in gold_boxes:
        ax.add_patch(Rectangle((b[0], b[1]), b[2], b[3], fill=False, ec="lime", lw=1.2, ls="--"))
    for t in layers.get("tiles", []):
        ax.add_patch(Rectangle((t[0], t[1]), t[2] - t[0], t[3] - t[1], fill=False, ec="white", lw=0.6, ls=":"))
    ax.set_title(title, fontsize=8)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return str(path)


def view_box(tiles, W, H, margin=40):
    """Vung phong to = hop bao cac o cat + le (x0,y0,x1,y1 anh goc)."""
    x0 = max(0, min(t[0] for t in tiles) - margin)
    y0 = max(0, min(t[1] for t in tiles) - margin)
    return x0, y0, min(W, max(t[2] for t in tiles) + margin), min(H, max(t[3] for t in tiles) + margin)


def render_panels(image, layers, gold, path, title="", view=None, region_name="vung_nghi"):
    """Hinh K9 3 o canh nhau, phong vao dai cap (`view` xyxy; None = ca anh) — moi chang mot o de nhin tung lop:
      1 · qwen_raw (xam, TRUOC NMS) + filtered (do net dut, box ca o bi loc) + o cat (trang cham)
      2 · after_filter (cam, nhan `region_name #k`) + sam_input quy ve goc (vang cham) + sam_mask (xanh duong)
      3 · cvat_readback (tim) + after_filter mo + gold (xanh la net dut, ten lop)
    gold = [(xywh, ten_lop)]. Dai cap ngang (view rong > cao) -> xep 3 o theo hang doc."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    H, W = image.shape[:2]
    vx0, vy0, vx1, vy1 = view or (0, 0, W, H)
    vw, vh = vx1 - vx0, vy1 - vy0
    tall = vh >= vw
    pw = 5.0 if tall else 11.0
    ph = pw * vh / vw
    fig, axes = plt.subplots(1 if tall else 3, 3 if tall else 1, figsize=((pw * 3, ph + 0.9) if tall else (pw, ph * 3 + 1.4)))
    crop = image[vy0:vy1, vx0:vx1]

    def mask(ax, m, rgb, alpha):
        m = np.asarray(m, bool)
        if m.shape != (H, W) or not m.any():
            return
        c = m[vy0:vy1, vx0:vx1]
        ov = np.zeros((*c.shape, 4))
        ov[c] = (*rgb, alpha)
        ax.imshow(ov, extent=(vx0, vx1, vy1, vy0))
        ax.contour(np.arange(vx0, vx1), np.arange(vy0, vy1), c.astype(float), levels=[0.5], colors=[rgb], linewidths=1.0)

    def box(ax, b, ec, lw, ls="-", text=None, alpha=1.0):
        ax.add_patch(Rectangle((b[0], b[1]), b[2], b[3], fill=False, ec=ec, lw=lw, ls=ls, alpha=alpha))
        if text:
            ax.text(b[0], b[1] - 4, text, color="black", fontsize=7, va="bottom",
                    bbox={"fc": ec, "ec": "none", "pad": 1.2, "alpha": 0.85})

    titles = ["1 · Qwen thô trước NMS (xám) · box cả ô bị lọc (đỏ) · ô cắt (trắng)",
              f"2 · sau lọc / NMS (cam, `{region_name}`) · box vào SAM 3 (vàng) · mask SAM 3 (xanh dương)",
              "3 · mask CVAT đọc lại (tím) · gold Andy (xanh lá + tên lớp)"]
    for k, ax in enumerate(axes):
        ax.imshow(crop, extent=(vx0, vx1, vy1, vy0))
        ax.set_xlim(vx0, vx1)
        ax.set_ylim(vy1, vy0)
        ax.set_title(titles[k], fontsize=7.5)
        ax.axis("off")
    a1, a2, a3 = axes
    for t in layers.get("tiles", []):
        a1.add_patch(Rectangle((t[0], t[1]), t[2] - t[0], t[3] - t[1], fill=False, ec="white", lw=0.8, ls=":"))
    for b in layers.get("qwen_raw", []):
        box(a1, b, "0.75", 1.0)
    for b in layers.get("filtered", []):
        box(a1, b, "red", 1.2, "--")
    for m in layers.get("sam_mask", []):
        mask(a2, m, (0.1, 0.45, 1.0), 0.40)
    for tile, xyxy in layers.get("sam_input", []):
        box(a2, [xyxy[0] + tile[0], xyxy[1] + tile[1], xyxy[2] - xyxy[0], xyxy[3] - xyxy[1]], "yellow", 1.0, ":")
    for k, b in enumerate(layers.get("after_filter", [])):
        box(a2, b, "orange", 1.4, text=f"{region_name} #{k}")
        box(a3, b, "orange", 0.8, alpha=0.5)
    for m in layers.get("cvat_readback", []):
        mask(a3, m, (0.7, 0.15, 0.9), 0.40)
    for b, name in gold:
        box(a3, b, "lime", 1.2, "--", text=name)
    if not gold:
        a3.text(vx0 + 8, vy0 + 8, "gold: không có vết (Good)", color="black", fontsize=8, va="top",
                bbox={"fc": "lime", "ec": "none", "pad": 1.5})
    fig.suptitle(title, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return str(path)


__all__ = ["TOL_PX", "MASK_IOU_MIN", "AuditError", "select_set", "check", "render", "view_box", "render_panels"]
