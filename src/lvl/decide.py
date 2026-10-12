"""Ghi quyet dinh cua NGUOI cho "Good enough?" (slide 1 o 5) — LVL-FID-005 v1.0 §3.7.
Phan mem chi ghi + kiem hop le; khong tu quyet, khong dat nguong. Trang thai chi doi qua StateLog.transition (FID-002).
@req SRS-CS-009 SRS-CS-010"""
import hashlib
from datetime import datetime, timezone

from .store import StateLog, StoreError

TARGET = {"YES": "STAGE1_WITH_DRAFTS", "NO": "STAGE1_FROM_SCRATCH"}


class DecisionError(ValueError):
    pass


def _basis(basis):
    """basis = ghi chu tu do BAT BUOC + cau truc tuy chon {primary_metric, value, ci95}. Khong bat buoc la nguong so."""
    if isinstance(basis, str):
        basis = {"note": basis}
    if not isinstance(basis, dict) or not str(basis.get("note", "")).strip():
        raise DecisionError("basis can ghi chu tu do (note) khong rong")
    extra = set(basis) - {"note", "primary_metric", "value", "ci95"}
    if extra:
        raise DecisionError(f"basis co truong la: {sorted(extra)}")
    return basis


def record(statelog: StateLog, class_id: str, definition_version: int, decision: str, by: str, reason: str, basis,
           evaluation_id: str, model_id: str = None) -> dict:
    store = statelog.store
    if decision not in TARGET:
        raise DecisionError("quyet dinh phai la YES hoac NO")
    if not str(by or "").strip():
        raise DecisionError("thieu ten nguoi quyet")
    if not str(reason or "").strip():
        raise DecisionError("thieu ly do")
    basis = _basis(basis)
    rel = f"{class_id}/{evaluation_id}.json"
    if not store.path("scores", rel).exists():
        raise DecisionError(f"evaluation_id {evaluation_id} khong ton tai")
    ev = store.read_json("scores", rel)
    if ev.get("class_id") != class_id or ev.get("definition_version") != definition_version:
        raise DecisionError("tep cham sai lop / sai definition_version")
    if ev.get("gold_role") != "decision":
        raise DecisionError(f"tep cham dung gold_role = {ev.get('gold_role')!r}, can 'decision'")
    if model_id is not None and (ev.get("model") or {}).get("id") != model_id:
        raise DecisionError("tep cham la cua model khac")
    gold_ev = statelog.last(class_id, definition_version, "GOLD_READY")
    if not gold_ev or ev.get("gold_sha256") not in {e["sha256"] for e in gold_ev.get("evidence", [])}:
        raise DecisionError("gold hash trong tep cham khong khop gold GOLD_READY hien tai")
    cur = statelog.state(class_id, definition_version)
    target = TARGET[decision]
    if cur in TARGET.values() and cur != target:
        raise DecisionError(f"lop dang o {cur}; bang chuyen FID-002 khong cho doi {cur} -> {target} — can Andy quyet ngoai FID")
    now = datetime.now(timezone.utc)
    did = f"{class_id}-{decision}-{now.strftime('%Y%m%dT%H%M%S%f')}"
    dec = {"decision_id": did, "decision": decision, "by": by, "reason": reason, "basis": basis,
           "evaluation_id": evaluation_id, "decided_at": now.isoformat(timespec="seconds"),
           "revision_of": (statelog.last(class_id, definition_version, target) or {}).get("hash")}
    dpath = store.write_json("reports", f"decisions/{class_id}/{did}.json", dec, class_id=class_id,
                             definition_version=definition_version)
    if cur == target:
        # quyet dinh lai cung ket qua = su kien MOI (khong ghi de), trang thai giu nguyen
        return statelog._append({"class_id": class_id, "definition_version": definition_version, "from": cur, "to": cur,
                                 "kind": "DECISION_REVISED", "by": by, "reason": reason, "basis": basis,
                                 "evidence": [_ev(store, dpath)]})
    try:
        return statelog.transition(class_id, definition_version, target, by, reason=reason, basis=basis,
                                   evidence=[dpath, store.path("scores", rel)])
    except StoreError as e:
        raise DecisionError(str(e)) from e


def _ev(store, p):
    return {"path": str(store.check(p).relative_to(store.root)).replace("\\", "/"),
            "sha256": hashlib.sha256(store.check(p).read_bytes()).hexdigest()}


__all__ = ["record", "DecisionError"]
