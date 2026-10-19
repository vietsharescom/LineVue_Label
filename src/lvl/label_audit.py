"""Kiem nhan Good / Anomaly: bang nhom -> vai tro, rut nhom du tru Gold (Thiet ke A), kiem giao nhau, kiem quyen + nhat ky.
LVL-FID-014 v1.0 APPROVED §2.1 / §2.2 / §2.3 / §2.6 / §5 (giai doan 1). Chi CPU, khong doc anh, khong doc diem model.
Gold o day moi la "nhom du tru" — chua phai Gold (SRS-CS-002 "do nguoi gan"); gan mu + dong bang di qua lvl.gold.
@req SRS-CS-002 SRS-CS-003 SRS-CS-004"""
import csv
import hashlib
import io
import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .gold import GoldLeakError
from .split import AccessError

ROLES = ("audit-train", "gold", "dev-select", "calib", "locked", "excluded")
LABEL_SIDES = ("anomaly", "good")
# thao tac -> vai tro duoc phep (§2.6). "locked" (hold / test) khong co trong bat ky thao tac nao.
ALLOWED = {
    "review": {"audit-train", "dev-select"},           # nguoi xem dot 0 / dot 1..
    "score": {"audit-train", "dev-select"},            # model cham diem xep hang (OOF)
    "memory": {"audit-train"},                         # dung bo nho good / train
    "gold_label": {"gold"},                            # gan mu Gold (sau khi rubric khoa)
    "rubric_example": {"audit-train", "dev-select"},   # anh vi du rubric — khong tu nhom Gold (QD 45 c)
    "calib": {"calib"},                                # nguong FID-012 §3.4 (heldout_good)
}
MANIFEST_ROLE = {"train_dev": "dev-select", "hold": "locked", "test": "locked"}


class AuditError(ValueError):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def group_table(manifest):
    """Gom manifest theo physical_unit_id. Nhom lan nhan (co ca good lan anomaly) xep phia anomaly, co co `mixed_label`."""
    g = defaultdict(lambda: {"images": [], "labels": set(), "runs": set(), "roles": set()})
    for r in manifest:
        d = g[r["physical_unit_id"]]
        d["images"].append(r["image_id"])
        d["labels"].add(r["label"])
        d["runs"].add(r["run"])
        d["roles"].add(r["role"])
    out = {}
    for gid, d in g.items():
        if len(d["roles"]) > 1:
            raise AuditError(f"nhom {gid} nam o nhieu vai tro split {sorted(d['roles'])} — chia nhom hong")
        out[gid] = {"images": sorted(d["images"]), "side": "anomaly" if "anomaly" in d["labels"] else "good",
                    "mixed_label": len(d["labels"]) > 1, "run": sorted(d["runs"])[0], "split_role": d["roles"].pop()}
    return out


def _allocate(counts: dict, target: int, rng: random.Random) -> dict:
    """Phan bo `target` nhom cho cac luot ti le voi so nhom du dieu kien (du lon nhat; hoa chia ngau nhien co seed)."""
    total = sum(counts.values())
    if target > total:
        raise AuditError(f"can {target} nhom nhung chi co {total} nhom du dieu kien")
    raw = {k: target * n / total for k, n in counts.items()} if total else {}
    alloc = {k: int(v) for k, v in raw.items()}
    rest = sorted(raw, key=lambda k: (-(raw[k] - alloc[k]), rng.random()))
    for k in rest[: target - sum(alloc.values())]:
        alloc[k] += 1
    return alloc


def _systematic(order: list, k: int, rng: random.Random) -> list:
    """Rut he thong k phan tu tu `order` (da xep theo luot): moi phan tu xac suat chon dung k / n — khong tang nao pi = 0
    (FID-014 v1.1 R8; phan bien agent #896 C3: lam tron theo luot cho 4 nhom pi = 0)."""
    n = len(order)
    if k <= 0 or n == 0:
        return []
    step = n / k
    start = rng.random() * step
    return [order[int(start + i * step)] for i in range(k)]


def assign_roles(manifest, *, calib_ids, exposed_ids, gold_frac: dict, seed: int, sampling: str = "systematic"):
    """§2.1–§2.3 + §5 giai doan 1 (Thiet ke A — QD 45): vai tro cho ca nhom; Gold rut ngau nhien theo nhom trong
    `train_fit` tru nhom calib / exposed, phan tang CHI theo bien biet truoc (luot x phia nhan goc).
    gold_frac = {"anomaly": 0.20..0.25, "good": 0.10..0.15} (QD 46) — ti le tren so nhom du dieu kien moi phia.
    sampling: "systematic" (mac dinh, v1.1: xep theo luot, rut he thong — pi deu = k / n, phan tang ngam theo luot)
    | "by_run" (v1.0: phan bo theo luot lam tron — co the pi = 0 o luot it nhom).
    Tra {group_id: {role, side, run, n_images, mixed_label, exposed, p_select, reason}}."""
    if set(gold_frac) != set(LABEL_SIDES) or not all(0 <= v < 1 for v in gold_frac.values()):
        raise AuditError(f"gold_frac phai co dung {LABEL_SIDES}, gia tri trong [0, 1)")
    calib_ids, exposed_ids = set(calib_ids), set(exposed_ids)
    groups = group_table(manifest)
    roles, eligible = {}, defaultdict(lambda: defaultdict(list))
    for gid, d in sorted(groups.items()):
        rec = {"side": d["side"], "run": d["run"], "n_images": len(d["images"]), "mixed_label": d["mixed_label"],
               "exposed": bool(exposed_ids & set(d["images"])), "p_select": 0.0, "reason": ""}
        sr = d["split_role"]
        if sr != "train_fit":
            rec["role"] = MANIFEST_ROLE.get(sr, "excluded")
            rec["reason"] = f"split:{sr}"
        elif calib_ids & set(d["images"]):
            rec["role"], rec["reason"] = "calib", "chua anh heldout_good (FID-012 §3.4)"
        elif exposed_ids & set(d["images"]):
            rec["role"], rec["reason"] = "audit-train", "anh da lo — ngoai quan the Gold (QD 45 b)"
        else:
            rec["role"], rec["reason"] = "audit-train", "quan the Gold, khong duoc rut"
            eligible[d["side"]][d["run"]].append(gid)
        roles[gid] = rec
    rng = random.Random(seed)
    if sampling not in ("systematic", "by_run"):
        raise AuditError(f"sampling {sampling!r} khong ro")
    for side in LABEL_SIDES:
        by_run = eligible[side]
        n_total = sum(len(v) for v in by_run.values())
        target = round(gold_frac[side] * n_total)
        if sampling == "systematic":
            order = [g for run in sorted(by_run) for g in sorted(by_run[run])]
            for gid in order:
                roles[gid]["p_select"] = target / n_total if n_total else 0.0
            for gid in _systematic(order, target, rng):
                roles[gid]["role"], roles[gid]["reason"] = "gold", f"rut he thong {side} ({target}/{n_total}, xep theo luot)"
            continue
        alloc = _allocate({run: len(v) for run, v in sorted(by_run.items())}, target, rng)
        for run in sorted(by_run):
            pool = sorted(by_run[run])
            k = alloc.get(run, 0)
            p = k / len(pool)
            for gid in pool:
                roles[gid]["p_select"] = p
            for gid in rng.sample(pool, k):
                roles[gid]["role"], roles[gid]["reason"] = "gold", f"rut ngau nhien {side} luot {run} ({k}/{len(pool)})"
    return roles


def gold_images(manifest, roles: dict, *, max_per_group: int, seed: int):
    """§5 gioi han anh moi nhom: rut ngau nhien toi da `max_per_group` anh trong moi nhom gold.
    p_image = p_select nhom x min(1, m / so anh nhom) — dung trong so nguoc khi uoc luong."""
    if max_per_group < 1:
        raise AuditError("max_per_group >= 1")
    rng = random.Random(seed)
    by_group = defaultdict(list)
    for r in manifest:
        if roles.get(r["physical_unit_id"], {}).get("role") == "gold":
            by_group[r["physical_unit_id"]].append(r["image_id"])
    out = []
    for gid in sorted(by_group):
        imgs = sorted(by_group[gid])
        pick = sorted(rng.sample(imgs, min(max_per_group, len(imgs))))
        frac = len(pick) / len(imgs)
        out += [{"image_id": i, "group": gid, "p_image": roles[gid]["p_select"] * frac, "pi_g": roles[gid]["p_select"],
                 "m_g": len(pick), "N_g": len(imgs)} for i in pick]
    return out


def check_disjoint(roles: dict, manifest, *, memory_ids=(), calib_ids=(), exposed_ids=(), dev_ids=()):
    """§2.3: Gold ∩ (bo nho good moi fold ∪ calib ∪ anh da lo ∪ dev-select) = ∅ — co giao -> dung (GoldLeakError)."""
    gold_groups = {g for g, r in roles.items() if r["role"] == "gold"}
    img_group = {r["image_id"]: r["physical_unit_id"] for r in manifest}
    bad = {}
    for name, ids in (("memory", memory_ids), ("calib", calib_ids), ("exposed", exposed_ids), ("dev", dev_ids)):
        hit = sorted({img_group[i] for i in ids if img_group.get(i) in gold_groups})
        if hit:
            bad[name] = hit
    if bad:
        raise GoldLeakError(f"nhom Gold giao voi {', '.join(f'{k} {v[:3]}' for k, v in bad.items())} — dung, chia lai co truy vet")
    return True


def roles_csv(roles: dict) -> str:
    cols = ("group_id", "role", "side", "run", "n_images", "mixed_label", "p_select", "reason", "exposed")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for gid in sorted(roles):
        r = roles[gid]
        w.writerow([gid, r["role"], r["side"], r["run"], r["n_images"], int(r["mixed_label"]), f"{r['p_select']:.6f}", r["reason"],
                    int(r.get("exposed", False))])
    return buf.getvalue()


def lock_roles(roles: dict, path) -> str:
    """Ghi group_role.csv + tra sha256 — khoa truoc khi xem anh nao (§2.1). Khong ghi de tep da khoa."""
    path = Path(path)
    if path.exists():
        raise AuditError(f"{path} da khoa — tao phien ban moi, khong ghi de")
    text = roles_csv(roles)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class RoleGuard:
    """§2.6 kiem quyen theo vai tro truoc moi lan doc anh / tao mask / embedding / anh xem truoc / cache + nhat ky jsonl.
    Vai tro khong ro, thao tac khong ro hay vai tro khong duoc phep -> AccessError (dung, khong doan)."""

    def __init__(self, roles: dict, manifest, log_path, *, by: str = "lvl.label_audit"):
        self.group_of = {r["image_id"]: r["physical_unit_id"] for r in manifest}
        self.roles, self.log_path, self.by = roles, Path(log_path), by
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def _log(self, **rec):
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": _now(), "by": self.by, **rec}, ensure_ascii=False) + "\n")

    def check(self, image_id: str, op: str, purpose: str = ""):
        gid = self.group_of.get(image_id)
        role = self.roles.get(gid, {}).get("role") if gid else None
        ok = op in ALLOWED and role in ALLOWED[op]
        self._log(image_id=image_id, group=gid, role=role, op=op, purpose=purpose, allowed=ok)
        if not ok:
            raise AccessError(f"{op} bi tu choi: anh {image_id} nhom {gid} vai tro {role}")
        return role

    def filter(self, image_ids, op: str, purpose: str = ""):
        """Kiem ca danh sach, dung o anh dau tien bi tu choi."""
        return [i for i in image_ids if self.check(i, op, purpose)]


__all__ = ["ROLES", "ALLOWED", "AuditError", "group_table", "assign_roles", "gold_images", "check_disjoint",
           "roles_csv", "lock_roles", "RoleGuard"]
