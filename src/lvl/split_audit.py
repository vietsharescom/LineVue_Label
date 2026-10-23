"""LVL-FID-017 v1.2 §3.0 F0 — kiem + khoa phan tach du lieu va quyen chay nguon (CPU, test duoc — T0).
  - luat khong giao nhau 3 tang: (1) {normal_bank, normal_calibration} vs {gold_dev, gold_final} khac `run`, hoac lui ve
    khac `group_id` + khong cap gan trung dHash · (2) normal_bank ∩ normal_calibration = ∅ theo `group_id` ·
    (3) train_fit vs gold theo `group_id` + dHash
  - co SPLIT_UNVERIFIED cho gold_final: tat CHI khi tang (1) dat bang `run` va co ban ghi kiem lang gieng N >= 30 cap,
    0 `same_physical`, <= 2 `unsure` (FID-008 v1.5 §3.11c; QD 101: gold_final = test / inspection_14)
  - danh sach cap lang gieng gan nhat (dHash; embedding tuy chon) cho Andy xem
  - quyen chay nguon: TRAIN_DRAFT (train_fit) · EVAL_LOCKED (gold_final + config_hash khoa) · DEV_EXPLORE (gold_dev)
@req SRS-CS-002 SRS-CS-003 SRS-CS-004"""
import hashlib
import json

ROLES = ("train_fit", "normal_bank", "normal_calibration", "gold_dev", "hold", "gold_final", "test")
DHASH_THR = 6
NEIGHBOR_N = 30
MAX_UNSURE = 2
TIER1_A = ("normal_bank", "normal_calibration")
TIER1_B = ("gold_dev", "gold_final")
GOLD = ("gold_dev", "gold_final")


class SplitError(ValueError):
    pass


def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def assign(manifest, roles):
    """manifest: [{image_id, run, group_id, dhash, independence_status, ...}] · roles: {image_id: role} hoac [(image_id, role)].
    -> {image_id: role}. Loi neu: anh khong co trong manifest · role la · mot anh hai role."""
    known = {r["image_id"] for r in manifest}
    items = roles.items() if isinstance(roles, dict) else roles
    out = {}
    for i, role in items:
        if i not in known:
            raise SplitError(f"anh khong co trong manifest: {i}")
        if role not in ROLES:
            raise SplitError(f"role la: {role}")
        if i in out and out[i] != role:
            raise SplitError(f"mot anh hai role: {i} ({out[i]} / {role})")
        out[i] = role
    return out


def roles_hash(roles):
    return hashlib.sha256(json.dumps(sorted(roles.items()), ensure_ascii=False).encode()).hexdigest()


def _by_role(manifest, roles):
    idx = {r["image_id"]: r for r in manifest}
    by = {}
    for i, role in roles.items():
        by.setdefault(role, []).append(idx[i])
    return by


def _near_pairs(A, B, thr):
    """Cap (a, b, d) giua hai tap anh co dHash <= thr."""
    out = []
    for a in A:
        for b in B:
            d = hamming(a["dhash"], b["dhash"])
            if d <= thr:
                out.append((a["image_id"], b["image_id"], d))
    return out


def check(manifest, roles, dhash_thr=DHASH_THR):
    """-> {violations: [{tier, roles, kind, n, examples}], fallback: [(roleA, roleB)], ok: bool}."""
    by = _by_role(manifest, roles)
    viol, fallback = [], []

    def add(tier, ra, rb, kind, pairs):
        if pairs:
            viol.append({"tier": tier, "roles": [ra, rb], "kind": kind, "n": len(pairs), "examples": pairs[:5]})

    for ra in TIER1_A:
        for rb in TIER1_B:
            A, B = by.get(ra, []), by.get(rb, [])
            if not A or not B:
                continue
            shared = {a["run"] for a in A} & {b["run"] for b in B}
            if not shared:
                continue
            fallback.append((ra, rb))                                      # lui ve group_id + dHash
            gA = {a["group_id"] for a in A}
            add(1, ra, rb, "same_group", [(b["image_id"], b["group_id"], 0) for b in B if b["group_id"] in gA])
            add(1, ra, rb, "near_dhash", _near_pairs(A, B, dhash_thr))
    A, B = by.get("normal_bank", []), by.get("normal_calibration", [])
    gA = {a["group_id"] for a in A}
    add(2, "normal_bank", "normal_calibration", "same_group", [(b["image_id"], b["group_id"], 0) for b in B if b["group_id"] in gA])
    T = by.get("train_fit", [])
    gT = {t["group_id"] for t in T}
    for rb in GOLD:
        B = by.get(rb, [])
        add(3, "train_fit", rb, "same_group", [(b["image_id"], b["group_id"], 0) for b in B if b["group_id"] in gT])
        add(3, "train_fit", rb, "near_dhash", _near_pairs(T, B, dhash_thr))
    return {"violations": viol, "fallback": fallback, "ok": not viol, "dhash_thr": dhash_thr}


def neighbor_pairs(manifest, roles, target="gold_final", others=("train_fit", "normal_bank", "normal_calibration",
                                                                   "gold_dev", "hold"), n=NEIGHBOR_N, emb=None):
    """N cap gan nhat qua ranh gioi `target` <-> `others` de Andy xem (same_physical / different / unsure).
    Moi anh target lay lang gieng gan nhat; xep theo dHash tang dan (emb {image_id: vector chuan hoa}: them cosine,
    xep theo (dhash, -cosine)). -> [{target, other, other_role, dhash, cosine}]."""
    by = _by_role(manifest, roles)
    Tg = by.get(target, [])
    O = [(o, r) for r in others for o in by.get(r, [])]
    rows = []
    for t in Tg:
        best = None
        for o, r in O:
            d = hamming(t["dhash"], o["dhash"])
            c = None
            if emb is not None and t["image_id"] in emb and o["image_id"] in emb:
                c = float(sum(x * y for x, y in zip(emb[t["image_id"]], emb[o["image_id"]])))
            key = (d, -(c if c is not None else 0.0))
            if best is None or key < best[0]:
                best = (key, {"target": t["image_id"], "other": o["image_id"], "other_role": r, "dhash": d,
                              "cosine": None if c is None else round(c, 4)})
        if best:
            rows.append(best)
    rows.sort(key=lambda x: x[0])
    return [r for _, r in rows[:n]]


def review_ok(record, n_min=NEIGHBOR_N, max_unsure=MAX_UNSURE):
    """record: {pairs: [{target, other, decision in {same_physical, different, unsure}}], by, at} -> (ok, ly do)."""
    if not record or not record.get("pairs"):
        return False, "chua co ban ghi kiem lang gieng"
    dec = [p.get("decision") for p in record["pairs"]]
    if any(d not in ("same_physical", "different", "unsure") for d in dec):
        return False, "cap chua quyet / quyet la"
    if len(dec) < n_min:
        return False, f"moi {len(dec)} / {n_min} cap"
    if dec.count("same_physical") > 0:
        return False, f"{dec.count('same_physical')} cap same_physical"
    if dec.count("unsure") > max_unsure:
        return False, f"{dec.count('unsure')} cap unsure > {max_unsure}"
    return True, "ok"


def split_unverified(manifest, roles, check_result, neighbor_record=None, eval_role="gold_final"):
    """Co SPLIT_UNVERIFIED cho vai tro danh gia. -> {on: bool, reasons: [...]}. Tat CHI khi: khong anh `unknown`,
    tang (1) dat bang `run` (khong lui), khong vi pham lien quan, va ban ghi kiem lang gieng hop le."""
    by = _by_role(manifest, roles)
    E = by.get(eval_role, [])
    reasons = []
    if not E:
        reasons.append(f"khong co anh {eval_role}")
    unk = [e["image_id"] for e in E if e.get("independence_status") == "unknown"]
    if unk:
        reasons.append(f"{len(unk)} anh {eval_role} independence_status = unknown")
    if any(eval_role in fb for fb in check_result["fallback"]):
        reasons.append("tang (1) lui ve group_id + dHash (chung run) — khong bao gio du de tat co")
    if any(eval_role in v["roles"] for v in check_result["violations"]):
        reasons.append("co vi pham phan tach lien quan")
    ok, why = review_ok(neighbor_record)
    if not ok:
        reasons.append(f"kiem lang gieng: {why}")
    return {"on": bool(reasons), "reasons": reasons}


def permission(mode, image_role, config_hash=None, locked_hash=None):
    """Quyen chay mot nguon nhap tren mot anh. -> 'allowed' | 'blocked'."""
    if mode == "TRAIN_DRAFT":
        return "allowed" if image_role == "train_fit" else "blocked"
    if mode == "EVAL_LOCKED":
        ok = image_role == "gold_final" and config_hash is not None and config_hash == locked_hash
        return "allowed" if ok else "blocked"
    if mode == "DEV_EXPLORE":
        return "allowed" if image_role == "gold_dev" else "blocked"
    return "blocked"


__all__ = ["ROLES", "DHASH_THR", "NEIGHBOR_N", "MAX_UNSURE", "SplitError", "hamming", "assign", "roles_hash", "check",
           "neighbor_pairs", "review_ok", "split_unverified", "permission"]
