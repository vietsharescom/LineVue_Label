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


# ----------------------------------------------------------------------------- o 5 thoi diem A (FID-018 v1.2 §3.2 o 5, W5)
# "Tin hieu som tren thuoc dev khoa" sau GT3 — CHUA phai YES / NO chinh thuc (STAGE1_* chi sau lo M0). Ghi la SU KIEN rieng
# trong cung so hash (class_id = None — khong doi trang thai lop FID-002), giong su kien Class Card.
SIGNALS_A = ("PILOT_WITH_DRAFTS", "PILOT_MANUAL", "TECH_INCONCLUSIVE")
MANUAL_P, MANUAL_R = 0.5, 0.2          # README EXP-053 §6 (QD 130 muc 3): moi nguon P tam < 0,5 HOAC R tam < 0,2 -> PILOT_MANUAL


def stage0_signal(sources, deltas, p_min=MANUAL_P, r_min=MANUAL_R):
    """sources {ten: {p, r, drafts_per_image, usd_per_image?}} (ghep tam, gop 1 lop) · deltas {(a, b): {dP, dR}} = b - a voi
    {obs, ci95}. Luat README §6, theo dung thu tu:
      1. moi nguon P < p_min HOAC R < r_min -> PILOT_MANUAL
      2. nguon du P >= p_min VA R >= r_min, KHONG thua ro (KTC 95 % hieu khong chua 0) nguon nao khac ve P hay R -> ung vien;
         co ung vien -> PILOT_WITH_DRAFTS, chon it nhap / anh nhat, roi re nhat, roi ten (tat dinh)
      3. con lai -> TECH_INCONCLUSIVE
    -> {signal, source | None, candidates, reasons}. Chi tinh — NGUOI ghi so bang record_signal."""
    def worse(s, o):                      # s thua ro o?
        d = deltas.get((s, o))
        if d:                             # d = o - s
            return any(d[k]["ci95"][0] > 0 for k in ("dP", "dR"))
        d = deltas.get((o, s))            # d = s - o
        return bool(d) and any(d[k]["ci95"][1] < 0 for k in ("dP", "dR"))
    ok = {s for s, v in sources.items() if v["p"] >= p_min and v["r"] >= r_min}
    if not ok:
        return {"signal": "PILOT_MANUAL", "source": None, "candidates": [],
                "reasons": [f"moi nguon P < {p_min} hoac R < {r_min} (ghep tam)"]}
    cand = sorted(s for s in ok if not any(worse(s, o) for o in sources if o != s))
    if cand:
        best = min(cand, key=lambda s: (sources[s].get("drafts_per_image", 0), sources[s].get("usd_per_image", 0), s))
        return {"signal": "PILOT_WITH_DRAFTS", "source": best, "candidates": cand,
                "reasons": [f"{best}: P >= {p_min}, R >= {r_min}, khong thua ro nguon khac; it nhap / anh nhat trong ung vien"]}
    return {"signal": "TECH_INCONCLUSIVE", "source": None, "candidates": [],
            "reasons": ["nguon qua nguong deu thua ro mot nguon khac — khong nguon nao ro"]}


def record_signal(statelog: StateLog, signal: str, source, by: str, reason: str, basis, score_path, run_id: str) -> dict:
    """Ghi o 5 thoi diem A vao so (su kien STAGE0_SIGNAL_A, chuoi hash). Can nguoi + ly do + basis + tep cham ton tai."""
    if signal not in SIGNALS_A:
        raise DecisionError(f"tin hieu thoi diem A phai thuoc {SIGNALS_A} (STAGE1_* chi sau lo M0)")
    if signal == "PILOT_WITH_DRAFTS" and not source:
        raise DecisionError("PILOT_WITH_DRAFTS can ten nguon nhap")
    if not str(by or "").strip() or not str(reason or "").strip():
        raise DecisionError("thieu ten nguoi quyet / ly do")
    basis = _basis(basis)
    from pathlib import Path
    p = Path(score_path)
    if not p.exists():
        raise DecisionError(f"tep cham {score_path} khong ton tai")
    return statelog._append({"class_id": None, "definition_version": None, "from": None, "to": signal, "kind": "STAGE0_SIGNAL_A",
                             "source": source, "by": by, "reason": reason, "basis": basis, "run_id": run_id,
                             "evidence": [{"path": str(p).replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}]})


__all__ = ["record", "DecisionError", "SIGNALS_A", "stage0_signal", "record_signal"]
