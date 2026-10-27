"""LVL-FID-019 v1.1 §3.6 (CONS-045 G-15 / K15 · CONS-046 G-7 · QD 149) — giam sat nguoi-may moi lo Stage 1 / Stage 2.
Hai co che TACH NHAU:
  (1) SAFETY TRIGGER tuc thoi -> `manual-first` ngay cho anh / lo do: crop mat cap (vet nguoi ve ngoai khung cap) · sot vet nang ·
      mask khong sua duoc · lop moi chua ho tro · video chua co trong train
  (2) DRIFT THONG KE gom nhieu lo -> canh bao `manual-first` cho lo ke tiep: % box nguoi THEM > add_pct_max · R canary giam
      >= canary_recall_drop so lo dau · FP bong > fp_shadow_ratio x trung vi (va > fp_shadow_abs khi da chot)
Nguong = VAN HANH V3 (`calibrated: false`) — moi canh bao ghi `uncalibrated` cho toi khi replay lo cu + QD khoa.
Dau vao moi lo (nguoi goi tinh tu nhap + nhan da pull): xem `batch_stats`."""
from statistics import median

SAFETY = ("crop_lost", "major_miss", "mask_unfixable", "unsupported_class", "new_video")


class MonitorError(ValueError):
    pass


def batch_stats(per_image: list) -> dict:
    """per_image: [{n_draft, n_kept, n_edited, n_deleted, n_added, n_renamed, n_mask_redrawn, fp_shadow, minutes?,
    canary: bool, canary_n_vet, canary_n_tp}] -> so lo."""
    s = {k: sum(int(r.get(k, 0)) for r in per_image) for k in
         ("n_draft", "n_kept", "n_edited", "n_deleted", "n_added", "n_renamed", "n_mask_redrawn", "fp_shadow")}
    final = s["n_kept"] + s["n_edited"] + s["n_added"]
    s["n_images"] = len(per_image)
    s["add_pct"] = s["n_added"] / final if final else 0.0
    s["edit_delete_pct"] = (s["n_edited"] + s["n_deleted"]) / s["n_draft"] if s["n_draft"] else 0.0
    s["fp_shadow_per_image"] = s["fp_shadow"] / len(per_image) if per_image else 0.0
    can = [r for r in per_image if r.get("canary")]
    nv = sum(int(r.get("canary_n_vet", 0)) for r in can)
    s["canary_recall"] = (sum(int(r.get("canary_n_tp", 0)) for r in can) / nv) if nv else None
    s["n_canary"] = len(can)
    mins = [r["minutes"] for r in per_image if r.get("minutes") is not None]
    s["minutes_per_image"] = sum(mins) / len(mins) if mins else None
    return s


def safety(flags: dict) -> dict:
    """flags {trigger: [image_id]} -> manual-first ngay cho anh co co. Trigger la -> loi."""
    bad = [k for k in flags if k not in SAFETY]
    if bad:
        raise MonitorError(f"safety trigger khong biet {bad} (co {SAFETY})")
    hit = {k: sorted(v) for k, v in flags.items() if v}
    return {"manual_first_now": bool(hit), "triggers": hit, "images": sorted({i for v in hit.values() for i in v})}


def drift(history: list, cfg_monitor: dict) -> dict:
    """history = [batch_stats theo thu tu lo]; lo cuoi = lo vua xong; lo dau = baseline. Tra canh bao cho lo KE TIEP."""
    if not history:
        raise MonitorError("chua co lo nao")
    cur, base = history[-1], history[0]
    alerts = []
    if cur["add_pct"] > cfg_monitor["add_pct_max"]:
        alerts.append(f"add_pct {cur['add_pct']:.2f} > {cfg_monitor['add_pct_max']}")
    if len(history) > 1 and cur.get("canary_recall") is not None and base.get("canary_recall") is not None:
        if base["canary_recall"] - cur["canary_recall"] >= cfg_monitor["canary_recall_drop"]:
            alerts.append(f"R canary {base['canary_recall']:.2f} -> {cur['canary_recall']:.2f} (giam >= {cfg_monitor['canary_recall_drop']})")
    prev = [h["fp_shadow_per_image"] for h in history[:-1]]
    if prev:
        med = median(prev)
        ratio_hit = med > 0 and cur["fp_shadow_per_image"] > cfg_monitor["fp_shadow_ratio"] * med
        abs_thr = cfg_monitor.get("fp_shadow_abs")
        if (ratio_hit and (abs_thr is None or cur["fp_shadow_per_image"] > abs_thr)) or \
           (med == 0 and abs_thr is not None and cur["fp_shadow_per_image"] > abs_thr):
            alerts.append(f"FP bong / anh {cur['fp_shadow_per_image']:.2f} (trung vi truoc {med:.2f})")
    return {"manual_first_next_batch": bool(alerts), "alerts": alerts,
            "uncalibrated": not cfg_monitor.get("calibrated", False), "n_batches": len(history)}


__all__ = ["MonitorError", "SAFETY", "batch_stats", "safety", "drift"]
