"""LVL-FID-019 v1.1 §3.2 / §3.4 `batch` / §3.6 (QD 149, CONS-046 G-5, CONS-047) + EXP-059 v1.0 §2.1 / §2.2 — chon lo Stage 1
LineVue + SO VAI TRO ANH (`data/roles/role_ledger.jsonl`, noi tiep, khong ghi de):
  - vong 1: ngau nhien PHAN TANG THEO VIDEO, uu tien video it anh trong train; tu vong 2: them phan TARGETED <= 30 %
    (theo bang nguyen nhan FN / FP — danh sach do nguoi goi dua, KHONG chon theo du doan model o vong 1)
  - moi anh ghi `selection_source` (random_video / targeted:<nguyen_nhan> / canary) · 8 anh CANARY dau lo (ve mu truoc nhap)
  - lo 2 = kho du phong chon cung luc (chi mo khi o 11 chua du) — ghi so anh thuc te
  - chi lay `train_fit` chua ve; anh giao I-gold / I-handover / VALID / GT3 / M0 / vai tro khac -> loai
  - ledger: `canary_round` (canary chi vao train SAU khi do xong vong cua no) · `negative` (anh 0 vet da kiem toan anh)
  - `check_before_train`: assertion truoc `train` (EXP-059 §2.2) — vi pham -> loi, khong tu sua"""
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone

LEDGER = "roles/role_ledger.jsonl"
SOURCES = ("random_video", "canary", "reserve")        # + "targeted:<nguyen_nhan>"
POOL_ROLE = "train_fit"


class BatchError(ValueError):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------- chon lo
def stratified(pool, n, train_count_by_video, rng):
    """Vong tron theo video: video it anh train truoc (hoa -> ten), moi luot 1 anh ngau nhien moi video."""
    by_v = defaultdict(list)
    for r in pool:
        by_v[r["run"]].append(r)
    for v in by_v:
        by_v[v].sort(key=lambda r: r["image_id"])
        rng.shuffle(by_v[v])
    order = sorted(by_v, key=lambda v: (train_count_by_video.get(v, 0), v))
    out = []
    while len(out) < n and any(by_v[v] for v in order):
        for v in order:
            if len(out) >= n:
                break
            if by_v[v]:
                out.append(by_v[v].pop())
    return out


def select_batch(rows, *, round_no, n, n_canary, seed, excluded_ids, train_count_by_video, targeted=None,
                 targeted_max_frac=0.30, reserve_n=0):
    """rows = manifest (dict anh: image_id, role, run). excluded_ids = da ve / I-gold / I-handover / VALID / GT3 / M0 / lo truoc.
    targeted = [(image_id, nguyen_nhan)] — chi tu vong 2. Tra {batch: [...], reserve: [...]} moi muc co selection_source."""
    if targeted and round_no < 2:
        raise BatchError("targeted chi tu vong 2 (vong 1 ngau nhien phan tang video — QD 149)")
    targeted = list(targeted or [])
    if len(targeted) > int(targeted_max_frac * n):
        raise BatchError(f"targeted {len(targeted)} > {targeted_max_frac:.0%} x {n} (QD 149)")
    ex = set(excluded_ids)
    pool = [r for r in rows if r.get("role") == POOL_ROLE and r["image_id"] not in ex]
    pool_ids = {r["image_id"] for r in pool}
    bad = [i for i, _ in targeted if i not in pool_ids]
    if bad:
        raise BatchError(f"targeted ngoai pool train_fit chua ve: {bad[:5]}")
    rng = random.Random(seed)
    tset = {i for i, _ in targeted}
    rest = [r for r in pool if r["image_id"] not in tset]
    rnd = stratified(rest, n - len(targeted) + reserve_n, train_count_by_video, rng)
    main, reserve = rnd[:n - len(targeted)], rnd[n - len(targeted):]
    by_id = {r["image_id"]: r for r in pool}
    batch = [{"image_id": r["image_id"], "run": r["run"], "selection_source": "random_video"} for r in main]
    batch += [{"image_id": i, "run": by_id[i]["run"], "selection_source": f"targeted:{why}"} for i, why in targeted]
    rng.shuffle(batch)
    if n_canary > len(batch):
        raise BatchError("n_canary > co lo")
    for b in batch[:n_canary]:
        b["selection_source_base"] = b["selection_source"]
        b["canary"] = True
    if len(batch) < n:
        raise BatchError(f"pool chi con {len(batch)} anh < {n}")
    return {"round": round_no, "seed": seed, "batch": batch,
            "reserve": [{"image_id": r["image_id"], "run": r["run"], "selection_source": "reserve"} for r in reserve],
            "videos": dict(Counter(b["run"] for b in batch)), "n_targeted": len(targeted)}


# ----------------------------------------------------------------------------- so vai tro
def _rows(store):
    p = store.path("data", LEDGER)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def _append(store, row):
    p = store.path("data", LEDGER)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": _now(), **row}, ensure_ascii=False) + "\n")


def ledger(store) -> dict:
    """{image_id: {roles: set, selection_source, batch_id, canary_round, canary_measured, negative}} — dong sau bo sung."""
    out = {}
    for r in _rows(store):
        d = out.setdefault(r["image_id"], {"roles": set()})
        d["roles"].add(r["role"])
        for k in ("selection_source", "batch_id", "canary_round"):
            if r.get(k) is not None:
                d[k] = r[k]
        if r["role"] == "canary_measured":
            d["canary_measured"] = True
        if r["role"] == "negative":
            d["negative"] = True
    return out


def record_batch(store, batch_id, sel: dict, by):
    seen = ledger(store)
    dup = [b["image_id"] for b in sel["batch"] if b["image_id"] in seen and "batch" in seen[b["image_id"]]["roles"]]
    if dup:
        raise BatchError(f"anh da thuoc lo khac: {dup[:5]}")
    for b in sel["batch"]:
        _append(store, {"image_id": b["image_id"], "role": "batch", "batch_id": batch_id,
                        "selection_source": b.get("selection_source_base", b["selection_source"]), "by": by})
        if b.get("canary"):
            _append(store, {"image_id": b["image_id"], "role": "canary", "batch_id": batch_id, "canary_round": sel["round"], "by": by})
    for r in sel["reserve"]:
        _append(store, {"image_id": r["image_id"], "role": "reserve", "batch_id": batch_id, "selection_source": "reserve", "by": by})


def mark_canary_measured(store, image_id, round_no, by):
    d = ledger(store).get(image_id)
    if not d or "canary" not in d["roles"] or d.get("canary_round") != round_no:
        raise BatchError(f"{image_id} khong phai canary vong {round_no}")
    _append(store, {"image_id": image_id, "role": "canary_measured", "canary_round": round_no, "by": by})


def mark_negative(store, image_id, *, whole_image_checked, n_defects, by):
    if not whole_image_checked or n_defects != 0:
        raise BatchError(f"{image_id}: mau am chi khi da kiem toan anh va 0 vet (FID-019 Q11)")
    _append(store, {"image_id": image_id, "role": "negative", "by": by})


# ----------------------------------------------------------------------------- assertion truoc train (EXP-059 §2.2)
def check_before_train(store, train_ids, *, role_of: dict, annotation_complete: dict, protected_ids, blind_before_draft: dict,
                       anchor_videos=(), gold_videos=()):
    """Tra [] khi sach; nguoc lai danh sach vi pham (nguoi goi tu choi train). role_of = vai tro chia manifest.
    blind_before_draft = {image_id: True} cho canary da ve mu TRUOC khi day nhap (timestamp do nguoi goi kiem)."""
    led, errs = ledger(store), []
    prot = set(protected_ids)
    for i in train_ids:
        d = led.get(i, {"roles": set()})
        if role_of.get(i) != POOL_ROLE:
            errs.append(f"{i}: vai tro {role_of.get(i)!r} khong phai train_fit")
        if i in prot:
            errs.append(f"{i}: thuoc tap bao ve (I-gold / I-handover / VALID / GT3 / M0)")
        if not annotation_complete.get(i):
            errs.append(f"{i}: chua annotation_complete")
        if "canary" in d["roles"]:
            if not blind_before_draft.get(i):
                errs.append(f"{i}: canary chua co ban ve mu truoc nhap")
            if not d.get("canary_measured"):
                errs.append(f"{i}: canary vong {d.get('canary_round')} chua do xong — chua duoc vao train")
    clash = set(anchor_videos) & set(gold_videos)
    if clash:
        errs.append(f"video anh mau giao video I-gold: {sorted(clash)}")
    return errs


__all__ = ["BatchError", "LEDGER", "stratified", "select_batch", "ledger", "record_batch", "mark_canary_measured",
           "mark_negative", "check_before_train"]
