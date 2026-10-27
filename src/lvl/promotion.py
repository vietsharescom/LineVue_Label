"""LVL-FID-019 v1.1 §3.4 / §3.5b (QD 149 / 150, CONS-046 GPT r2 P0-2 / P0-3) — giu / bo model Stage 2 cho LineVue, BO SUNG
(khong thay) luat o 16 FID-007 trong `stage2.evaluate_keep`:
  - doc + kiem khoi `stage2` trong project.yaml (cong, min_gain, gold_decision_max_reads, ... — khoa truoc khi ve I-gold)
  - SO UNG VIEN (`models/stage2/candidate_registry.jsonl`): moi lan doc gold = MOT quyet dinh cho MOT ung vien da dang ky
    voi gia thuyet khoa truoc; khong doc lai cung ung vien; cach dem khong phu thuoc ket qua
  - tran doc: dat `gold_decision_max_reads` -> su kien MAX_READS_REACHED, giu model hien hanh, ung vien sau = SHADOW
    (sinh nhap luu so, khong day CVAT, khong promote) — khong tu tang tran
  - ROLLBACK active_model ve model giu truoc (su kien MODEL_ROLLBACK, khong xoa model, khong dong nhan nguoi)
  - BA TRANG THAI tach nhau: candidate_model_status · class_enablement[lop] · pipeline_validation_status;
    MODEL_KEPT khong co nghia moi lop tot hon -> NOT_VALIDATED_FOR_CLASS cho lop thieu bang chung."""
import json
from datetime import datetime, timezone

from lvl import stage2

GATE = "box_f1_iou03_class_aware"
AFTER_MAX = ("keep_active_shadow_candidates",)
REG = "stage2/candidate_registry.jsonl"


class PromotionError(ValueError):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- cau hinh
def load_cfg(project: dict) -> dict:
    """Khoi `stage2` cua project.yaml -> cfg da kiem. Thieu / sai -> loi (khong gia tri mac dinh — FID-007 v0.5)."""
    c = project.get("stage2")
    if not isinstance(c, dict):
        raise PromotionError("project.yaml thieu khoi stage2 — tu choi cham gold")
    if c.get("gate_metric") != GATE:
        raise PromotionError(f"gate_metric {c.get('gate_metric')!r} != {GATE!r} (FID-019 Q2 / FID-007 §3.5)")
    mg, mr = c.get("min_gain"), c.get("gold_decision_max_reads")
    if not isinstance(mg, (int, float)) or isinstance(mg, bool) or mg < 0:
        raise PromotionError("min_gain phai la so >= 0")
    if not isinstance(mr, int) or isinstance(mr, bool) or mr < 1:
        raise PromotionError("gold_decision_max_reads phai la so nguyen >= 1")
    if c.get("after_max_reads") not in AFTER_MAX:
        raise PromotionError(f"after_max_reads phai thuoc {AFTER_MAX}")
    if c.get("bootstrap_unit") != "block" or not isinstance(c.get("gap_frames"), int):
        raise PromotionError("bootstrap_unit phai la 'block' + gap_frames so nguyen (QD 149)")
    return {**c, "min_gain": mg, "gold_decision_max_reads": mr}


# ----------------------------------------------------------------------------- so ung vien
def _reg_rows(store):
    p = store.path("models", REG)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def _reg_append(store, row):
    p = store.path("models", REG)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": _now(), **row}, ensure_ascii=False) + "\n")


def candidates(store) -> dict:
    """{model_id: {..., status: registered | shadow | evaluating | evaluated}} — dong cuoi moi model quyet dinh."""
    out = {}
    for r in _reg_rows(store):
        out[r["model_id"]] = {**out.get(r["model_id"], {}), **r}
    return out


def budget(store, cfg) -> dict:
    used = stage2.gold_reads(store)
    mx = cfg["gold_decision_max_reads"]
    return {"used": used, "max": mx, "remaining": max(0, mx - used), "exhausted": used >= mx}


def register(store, statelog, cfg, *, model_id, hypothesis, detector_version, classifier_version, by):
    """Dang ky ung vien TRUOC khi doc gold. Tran da het -> ung vien vao SHADOW (khong doc gold, khong promote)."""
    if not str(hypothesis or "").strip():
        raise PromotionError("thieu gia thuyet khoa truoc (vd 'v1 hon moc o 5 tren I-gold')")
    if model_id in candidates(store):
        raise PromotionError(f"{model_id} da dang ky — khong dang ky lai")
    locked = active_classifier(store)
    if cfg.get("classifier_locked_until_kept") and locked and classifier_version != locked and not _any_kept(statelog):
        raise PromotionError(f"classifier {classifier_version} != classifier khoa {locked} — chi doi sau khi mot detector "
                             "MODEL_KEPT; classifier moi cham tren tap phat trien rieng, khong tren I-gold (FID-019 §3.5b)")
    status = "shadow" if budget(store, cfg)["exhausted"] else "registered"
    _reg_append(store, {"model_id": model_id, "hypothesis": hypothesis, "detector_version": detector_version,
                        "classifier_version": classifier_version, "status": status, "by": by})
    return status


def lock_classifier(store, classifier_version, by):
    if active_classifier(store):
        raise PromotionError("classifier da khoa — doi = QD moi")
    _reg_append(store, {"model_id": "__classifier__", "classifier_version": classifier_version, "status": "classifier_locked", "by": by})


def active_classifier(store):
    r = candidates(store).get("__classifier__")
    return r["classifier_version"] if r else None


def _any_kept(statelog):
    return any(e.get("to") == "MODEL_KEPT" for e in statelog.events)


def evaluate(store, statelog, cfg, *, candidate, current, frames, class_groups, reason, by, n_boot=2000, seed=0):
    """Mot lan doc I-gold cho MOT ung vien da dang ky. Kiem truoc: dang ky · chua doc · khong shadow · con tran.
    Het tran -> ghi MAX_READS_REACHED (mot lan) va tu choi. Ket qua = stage2.evaluate_keep (luat FID-007 nguyen van)."""
    mid = candidate["model_id"]
    reg = candidates(store).get(mid)
    if not reg:
        raise PromotionError(f"{mid} chua dang ky trong so ung vien — khong doc gold")
    if reg["status"] == "shadow":
        raise PromotionError(f"{mid} la ung vien SHADOW (sau MAX_READS_REACHED) — khong doc gold, khong promote")
    if reg["status"] in ("evaluating", "evaluated"):
        raise PromotionError(f"{mid} da doc gold mot lan ({reg['status']}) — khong doc lai (cach dem khong phu thuoc ket qua; "
                             "'evaluating' = lan doc truoc bi ngat truoc khi ghi ket qua -> Andy quyet)")
    b = budget(store, cfg)
    if b["exhausted"]:
        record_max_reads(statelog, b, by)
        raise PromotionError(f"MAX_READS_REACHED ({b['used']} / {b['max']}) — giu model hien hanh, ung vien moi = shadow")
    _reg_append(store, {"model_id": mid, "status": "evaluating", "by": by})    # FID-019 §4 (i): keep bi ngat -> khong doc lai
    res = stage2.evaluate_keep(store, cfg=cfg, frames=frames, candidate=candidate, current=current,
                               class_groups=class_groups, reason=reason, n_boot=n_boot, seed=seed)
    _reg_append(store, {"model_id": mid, "status": "evaluated", "outcome": res["outcome"], "by": by})
    if budget(store, cfg)["exhausted"]:
        record_max_reads(statelog, budget(store, cfg), by)
    return res


def record_max_reads(statelog, b, by):
    if any(e.get("to") == "MAX_READS_REACHED" for e in statelog.events):
        return None
    return statelog._append({"class_id": None, "definition_version": None, "from": None, "to": "MAX_READS_REACHED",
                             "kind": "STAGE2_BUDGET", "by": by, "used": b["used"], "max": b["max"],
                             "reason": "het tran doc gold — giu model hien hanh, ung vien sau = shadow (QD 149)"})


def is_shadow(store, model_id) -> bool:
    return candidates(store).get(model_id, {}).get("status") == "shadow"


# ----------------------------------------------------------------------------- active_model + rollback
def active_model(statelog):
    """MODEL_KEPT theo thu tu, MODEL_ROLLBACK bo model dang dung -> tro ve model giu truoc do (None khi het) — dung chung
    stage2.active_model (pipeline.due / push doc cung mot nguon)."""
    return stage2.active_model(statelog)


def rollback(statelog, by, reason):
    """Tra active_model ve model giu truoc (su kien, khong xoa model / nhan). Khong co model -> loi."""
    cur = active_model(statelog)
    if cur is None:
        raise PromotionError("rollback: khong co active_model")
    if not str(reason or "").strip():
        raise PromotionError("rollback: thieu ly do")
    ev = statelog._append({"class_id": None, "definition_version": None, "from": None, "to": "MODEL_ROLLBACK",
                           "kind": "STAGE2_ROLLBACK", "by": by, "model_id": cur, "reason": reason})
    return {"rolled_back": cur, "active_model": active_model(statelog), "event": ev["hash"]}


# ----------------------------------------------------------------------------- ba trang thai
def statuses(keep_result: dict, *, enabled_classes=(), pipeline_ok: bool):
    """candidate_model_status (cap model) · class_enablement (cap lop) · pipeline_validation_status (FID-019 §4)."""
    out = keep_result.get("outcome")
    model = {"KEPT": "KEPT", "REJECTED": "REJECTED", "INCONCLUSIVE": "INCONCLUSIVE",
             "NO_VALID_BASELINE": "NO_VALID_BASELINE"}.get(out)
    if model is None:
        raise PromotionError(f"outcome {out!r} khong hop le")
    ce, not_val = {}, []
    for cid, c in (keep_result.get("classes") or {}).items():
        if c.get("status") == "INSUFFICIENT_CLASS_EVIDENCE":
            ce[cid] = "INSUFFICIENT_EVIDENCE"
            not_val.append(cid)
        else:
            ce[cid] = "ENABLED" if cid in set(enabled_classes) else "DISABLED"
    for cid in enabled_classes:
        if ce.get(cid) == "INSUFFICIENT_EVIDENCE":
            raise PromotionError(f"lop {cid} INSUFFICIENT_EVIDENCE nhung dang ENABLED — khong hop le (QD 72)")
    return {"candidate_model_status": model, "class_enablement": ce,
            "pipeline_validation_status": "PASS" if pipeline_ok else "FAIL",
            "not_validated_for_class": sorted(not_val),
            "model_validated": model == "KEPT", "pipeline_validated": bool(pipeline_ok)}


__all__ = ["PromotionError", "GATE", "load_cfg", "candidates", "budget", "register", "lock_classifier", "active_classifier",
           "evaluate", "record_max_reads", "is_shadow", "active_model", "rollback", "statuses"]
