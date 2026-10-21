"""Vai tro du lieu + khoa cau hinh — LVL-FID-008 v1.2 §3.10a (QD 82 / 83; CONS-037 Pilot / Grok / GPT).
Ghi vao CUNG so `state/events.jsonl` (chuoi hash FID-002) voi class_id = None -> KHONG chuyen trang thai lop (nhu su kien
taxonomy §3.7). Luat:
  - `gold_dev` (gold_andy, da lo) = phat trien / chon cau hinh; `gold_final` (tach tu `hold` theo don vi) = danh gia cuoi.
  - `gold_final` chi cham MOT cau hinh da khoa (`CONFIG_LOCKED`), chon truoc tren gold_dev; cham cau hinh khac sau khi da co
    so -> phai ghi `GOLD_DOWNGRADED` (bo do thanh gold_final_exposed, khong con doc lap).
  - Moi luot model tren anh gold_final truoc khi cau hinh duoc khoa -> anh `GOLD_EXPOSED`, loai khoi gold_final.
  - O 16: `keep_candidate` chi tren gold_dev · `final_evaluate` chi tren gold_final.
  - Anh vai tro chia `hold` chua ghi vai tro -> khong model nao duoc chay.
@req SRS-P1-005 SRS-P1-006"""
import hashlib
import json

ROLES = ("gold_dev", "gold_final")
EVENTS = ("DATA_ROLES_SET", "CONFIG_LOCKED", "GOLD_EXPOSED", "GOLD_FINAL_SCORED", "GOLD_DOWNGRADED", "DRAFT_GATE")
GATE_OUTCOMES = ("PASS", "FAIL", "INCONCLUSIVE")
PURPOSES = {"keep_candidate": "gold_dev", "final_evaluate": "gold_final"}
CONFIG_KEYS = ("source", "prep", "prompt", "model", "revision", "sam3")   # sam3 gom ket qua K6 (cach thu anh)
GATE_KEYS = ("p_min", "r_min", "kind")


class RolesError(ValueError):
    """Sai luat vai tro du lieu / khoa cau hinh -> chan (pipeline coi nhu Blocked)."""


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def _need(by, reason):
    if not str(by or "").strip() or not str(reason or "").strip():
        raise RolesError("can --by + ly do")


def _append(statelog, kind, by, reason, **fields):
    return statelog._append({"class_id": None, "definition_version": None, "from": None, "to": kind, "kind": kind,
                             "origin": "pipeline", "by": by, "reason": reason, **fields})


def _events(statelog, kind):
    return [e for e in statelog.events if e.get("kind") == kind]


# ------------------------------------------------------------------ doc
def roles(statelog) -> dict:
    """{image_id: (role, gold_version)} — su kien moi nhat thang."""
    out = {}
    for e in _events(statelog, "DATA_ROLES_SET"):
        for i in e["images"]:
            out[i] = (e["role"], e["gold_version"])
    return out


def exposed(statelog) -> set:
    return {i for e in _events(statelog, "GOLD_EXPOSED") for i in e["images"]}


def locked(statelog, config_hash):
    return next((e for e in reversed(_events(statelog, "CONFIG_LOCKED")) if e["config_hash"] == config_hash), None)


def downgraded(statelog, gold_version) -> bool:
    return any(e["gold_version"] == gold_version for e in _events(statelog, "GOLD_DOWNGRADED"))


def summary(statelog) -> dict:
    r = roles(statelog)
    return {"roles": {ro: sum(1 for v in r.values() if v[0] == ro) for ro in ROLES},
            "exposed_gold_final": len({i for i in exposed(statelog) if r.get(i, ("",))[0] == "gold_final"}),
            "configs_locked": [e["config_hash"][:12] for e in _events(statelog, "CONFIG_LOCKED")],
            "gold_final_scored": [(e["gold_version"], e["config_hash"][:12]) for e in _events(statelog, "GOLD_FINAL_SCORED")],
            "downgraded": sorted({e["gold_version"] for e in _events(statelog, "GOLD_DOWNGRADED")})}


# ------------------------------------------------------------------ ghi
def set_roles(statelog, role, gold_version, images: dict, units: dict, by, reason, *, split_version, forbid_units=()):
    """images {image_id: sha256}, units {image_id: physical_unit_id}. Ngoai le tren phep chia (Q11) — khong chia lai.
    gold_final: khong anh da lo, khong don vi chung voi vai tro khac / `forbid_units` (vd phan hold giu cho FID-012 V — Q17)."""
    _need(by, reason)
    if role not in ROLES:
        raise RolesError(f"vai tro la {role!r}")
    cur = roles(statelog)
    if role == "gold_final":
        ex = sorted(set(images) & exposed(statelog))
        if ex:
            raise RolesError(f"{len(ex)} anh da lo khong vao gold_final: {ex[:3]}")
    clash = sorted(i for i in images if i in cur and cur[i] != (role, gold_version))
    if clash:
        raise RolesError(f"{len(clash)} anh da co vai tro khac: {clash[:3]}")
    if role == "gold_final":
        other = {units.get(i) for i, (ro, _) in cur.items() if ro != "gold_final"} | set(forbid_units)
        bad = sorted(i for i in images if units.get(i) in other)
        if bad:
            raise RolesError(f"{len(bad)} anh gold_final chung don vi voi vai tro khac / phan giu lai: {bad[:3]}")
    return _append(statelog, "DATA_ROLES_SET", by, reason, role=role, gold_version=gold_version, split_version=split_version,
                   images=sorted(images), images_sha256=_h(images), units=sorted({units.get(i) for i in images} - {None}))


def lock_config(statelog, config: dict, gate: dict, gold_version, by, reason) -> str:
    """CONFIG_LOCKED: hash {nguon · prep · prompt · model + revision · SAM 3 + cach thu anh (K6)} + nguong cong (chot TRUOC
    khi cham). Thieu ket qua K6 / truong -> chan (P24). Khoa != dat."""
    _need(by, reason)
    miss = [k for k in CONFIG_KEYS if config.get(k) in (None, "", {})]
    if miss:
        raise RolesError(f"cau hinh thieu {miss} (sam3 phai co ket qua K6)")
    if not (config["sam3"] or {}).get("resize_mode"):
        raise RolesError("cau hinh sam3 thieu resize_mode (K6: giu ti le / letterbox / ep meo)")
    if any(gate.get(k) is None for k in GATE_KEYS) or gate["kind"] != "pilot_threshold":
        raise RolesError("nguong cong can p_min, r_min, kind = pilot_threshold")
    ch = _h(config)
    _append(statelog, "CONFIG_LOCKED", by, reason, config_hash=ch, config=config, gate=gate, gold_version=gold_version)
    return ch


def guard_model_run(statelog, image_ids, split_role_of: dict, *, config_hash=None, prep_only=False, by="", reason="",
                    accept_exposure=False):
    """Truoc moi luot model tren anh: anh `hold` chua co vai tro -> chan; anh gold_final + cau hinh chua khoa (tru buoc chuan bi
    co dinh S0, prep_only) -> chan, tru khi accept_exposure (+ nguoi) -> ghi GOLD_EXPOSED (anh bi loai khoi gold_final)."""
    cur = roles(statelog)
    nohold = sorted(i for i in image_ids if split_role_of.get(i) == "hold" and i not in cur)
    if nohold:
        raise RolesError(f"{len(nohold)} anh hold chua ghi vai tro — khong chay model: {nohold[:3]}")
    if prep_only:
        return []
    fin = sorted(i for i in image_ids if cur.get(i, ("",))[0] == "gold_final")
    if not fin or (config_hash and locked(statelog, config_hash)):
        return []
    if not accept_exposure:
        raise RolesError(f"{len(fin)} anh gold_final: cau hinh chua CONFIG_LOCKED — chay se lam lo anh")
    _need(by, reason)
    _append(statelog, "GOLD_EXPOSED", by, reason, images=fin, config_hash=config_hash)
    return fin


def check_gold_use(statelog, purpose, gold_role, gold_version, *, config_hash=None):
    """O 5 / o 16: keep_candidate <-> gold_dev · final_evaluate <-> gold_final (mot lan / cau hinh da khoa).
    Tra {independent, label}. Cham gold_final cau hinh khac sau khi da co so ma chua GOLD_DOWNGRADED -> chan (P28)."""
    if PURPOSES.get(purpose) != gold_role:
        raise RolesError(f"{purpose} chi dung {PURPOSES.get(purpose)}, khong dung {gold_role}")
    if gold_role == "gold_dev":
        return {"independent": False, "label": "gold_dev (da lo)"}
    if not config_hash or not locked(statelog, config_hash):
        raise RolesError("final_evaluate can cau hinh da CONFIG_LOCKED")
    prev = [e for e in _events(statelog, "GOLD_FINAL_SCORED") if e["gold_version"] == gold_version]
    if any(e["config_hash"] == config_hash for e in prev):
        raise RolesError("cau hinh nay da cham gold_final — khong cham lan 2")
    down = downgraded(statelog, gold_version)
    if prev and not down:
        raise RolesError("gold_final da co so cua cau hinh khac — muon cham tiep phai GOLD_DOWNGRADED (mat doc lap)")
    ex = sorted(i for i, (ro, gv) in roles(statelog).items() if ro == "gold_final" and gv == gold_version and i in exposed(statelog))
    if ex and not down:
        raise RolesError(f"{len(ex)} anh gold_final da lo — loai khoi bo hoac GOLD_DOWNGRADED")
    return {"independent": not down, "label": "gold_final_exposed" if down else "gold_final"}


def record_final_scored(statelog, gold_version, config_hash, result_sha256, by, reason):
    """Moi lan cham gold_final deu ghi (ke ca ket qua xau) — bao cao liet ke tat ca."""
    _need(by, reason)
    return _append(statelog, "GOLD_FINAL_SCORED", by, reason, gold_version=gold_version, config_hash=config_hash,
                   result_sha256=result_sha256)


def record_gate(statelog, config_hash, gate_result: dict, gold_role, gold_version, by, reason, *, pilot=False):
    """§3.10d: ghi ket qua cong GP5 (region_score.gate) cho cau hinh DA KHOA. Nguong phai trung nguong da chot trong
    CONFIG_LOCKED (chot truoc khi cham). gold_dev chi co gia tri cho push khi pilot = True (Andy cho)."""
    _need(by, reason)
    lk = locked(statelog, config_hash)
    if not lk:
        raise RolesError("cong GP5 chi ghi cho cau hinh da CONFIG_LOCKED")
    if gate_result.get("outcome") not in GATE_OUTCOMES:
        raise RolesError(f"ket qua cong la {gate_result.get('outcome')!r}")
    if (gate_result.get("p_min"), gate_result.get("r_min")) != (lk["gate"]["p_min"], lk["gate"]["r_min"]):
        raise RolesError("nguong cong khac nguong da chot khi CONFIG_LOCKED — khong doi nguong sau khi cham")
    if gold_role not in ROLES:
        raise RolesError(f"vai tro gold la {gold_role!r}")
    return _append(statelog, "DRAFT_GATE", by, reason, config_hash=config_hash, gate=gate_result, gold_role=gold_role,
                   gold_version=gold_version, pilot=bool(pilot))


def gate_allows_push(statelog, config_hash) -> dict:
    """Push nhap cua nguon tim vung: can DRAFT_GATE PASS moi nhat cua cau hinh, tren gold_final hoac gold_dev + pilot."""
    gs = [e for e in _events(statelog, "DRAFT_GATE") if e["config_hash"] == config_hash]
    if not gs:
        return {"ok": False, "why": "chua co ket qua cong GP5 cho cau hinh nay"}
    g = gs[-1]
    if g["gate"]["outcome"] != "PASS":
        return {"ok": False, "why": f"cong GP5 = {g['gate']['outcome']} (INCONCLUSIVE xu ly nhu FAIL)"}
    if g["gold_role"] == "gold_dev" and not g.get("pilot"):
        return {"ok": False, "why": "PASS tren gold_dev chi dung khi Andy cho pilot"}
    return {"ok": True, "why": f"PASS tren {g['gold_role']}" + (" (pilot)" if g.get("pilot") else "")}


def downgrade(statelog, gold_version, by, reason):
    _need(by, reason)
    return _append(statelog, "GOLD_DOWNGRADED", by, reason, gold_version=gold_version, new_label="gold_final_exposed")


__all__ = ["ROLES", "EVENTS", "PURPOSES", "RolesError", "roles", "exposed", "locked", "downgraded", "summary", "set_roles",
           "lock_config", "guard_model_run", "check_gold_use", "record_final_scored", "downgrade", "record_gate",
           "gate_allows_push", "GATE_OUTCOMES"]
