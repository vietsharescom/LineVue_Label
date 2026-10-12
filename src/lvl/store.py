"""ProjectStore — MOT lop truy cap du lieu duy nhat cua mot du an + so trang thai tung lop. LVL-FID-002 v1.0 §3.2–3.3.
Moi doc / ghi anh, nhan, gold, du doan, tep cham, model, cache, log, bao cao, so trang thai deu di qua day.
@req SRS-CS-001 SRS-CS-011 SRS-CS-012"""
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from .project import ProjectError, validate_project

KINDS = ("data", "gold", "preds", "scores", "models", "cache", "logs", "reports", "state", "split")
STATES = ("DEFINED", "GOLD_READY", "DRAFTED", "SCORED", "STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH", "ENOUGH_LABELS",
          "STAGE2", "FROZEN")
ALLOWED = {                                    # bang chuyen trang thai cho phep (FID-002 §3.2); FROZEN tu bat ky
    None: {"DEFINED"},
    "DEFINED": {"GOLD_READY"},
    "GOLD_READY": {"DRAFTED"},
    "DRAFTED": {"SCORED"},
    "SCORED": {"STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH"},
    "STAGE1_WITH_DRAFTS": {"ENOUGH_LABELS"},
    "STAGE1_FROM_SCRATCH": {"ENOUGH_LABELS"},
    "ENOUGH_LABELS": {"STAGE2"},
    "STAGE2": set(),                           # khong lui (Kept if better, SL2-2e)
    "FROZEN": set(),
}
DECISIONS = {"STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH", "ENOUGH_LABELS"}      # can nguoi + ly do + basis
NEEDS_FALLBACK_OK = {"STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH", "ENOUGH_LABELS", "STAGE2"}
EVIDENCE_REQUIRED = {"DEFINED": False, "GOLD_READY": True, "DRAFTED": True, "SCORED": True, "STAGE1_WITH_DRAFTS": True,
                     "STAGE1_FROM_SCRATCH": True, "ENOUGH_LABELS": True, "STAGE2": True, "FROZEN": False}


GOLD_KEY = object()                            # chi gold.py giu: thu muc gold/ chi mo qua gold.read_for_scoring (FID-003 §3.5)


class StoreError(ValueError):
    pass


class IsolationError(StoreError):
    pass


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class _Lock:
    """Khoa tep bang O_EXCL (ca Windows lan POSIX). Cho toi `timeout` giay roi bao loi — khong mat su kien."""

    def __init__(self, path: Path, timeout=30.0):
        self.path, self.timeout, self.fd = path, timeout, None

    def __enter__(self):
        t0 = time.monotonic()
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except (FileExistsError, PermissionError):     # Windows: tep khoa dang bi xoa -> PermissionError, cung la "ban"
                if time.monotonic() - t0 > self.timeout:
                    raise StoreError(f"khong lay duoc khoa {self.path} sau {self.timeout}s")
                time.sleep(0.01)

    def __exit__(self, *a):
        os.close(self.fd)
        os.remove(self.path)


def _replace(src, dst, tries=50):
    """os.replace co thu lai: Windows tu choi thay tep dang co tien trinh khac mo doc (PermissionError)."""
    for i in range(tries):
        try:
            return os.replace(src, dst)
        except PermissionError:
            if i == tries - 1:
                raise
            time.sleep(0.01)


def _read_text(p, tries=50):
    for i in range(tries):
        try:
            return Path(p).read_text(encoding="utf-8")
        except PermissionError:
            if i == tries - 1:
                raise
            time.sleep(0.01)


class ProjectStore:
    def __init__(self, root, project_id: str):
        if not project_id or any(ch in project_id for ch in "/\\:") or project_id in (".", ".."):
            raise IsolationError(f"project_id khong hop le: {project_id!r}")
        self.project_id = project_id
        self.root = (Path(root) / project_id).resolve()
        for k in KINDS:
            (self.root / k).mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ duong dan
    def path(self, kind: str, *parts, key=None) -> Path:
        if kind not in KINDS:
            raise StoreError(f"loai thu muc khong biet: {kind}")
        if kind == "gold" and key is not GOLD_KEY:
            raise IsolationError("gold/ chi doc / ghi qua lvl.gold (read_for_scoring) — FID-003 §3.5")
        p = (self.root / kind).joinpath(*[str(x) for x in parts])
        r = self.check(p)
        if kind != "gold" and r.is_relative_to(self.root / "gold"):
            raise IsolationError(f"{p} tro vao gold/ — FID-003 §3.5")
        return r

    def check(self, p) -> Path:
        """resolve() roi is_relative_to(goc du an): bat '..', duong dan tuyet doi, o khac, symlink / junction, UNC tro ra ngoai."""
        r = Path(p).resolve()
        if not r.is_relative_to(self.root):
            raise IsolationError(f"{p} nam ngoai du an {self.project_id} ({self.root})")
        return r

    # ------------------------------------------------------------------ doc / ghi
    def write_bytes(self, kind, name, data: bytes, key=None) -> Path:
        p = self.path(kind, name, key=key)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + f".tmp{os.getpid()}")
        tmp.write_bytes(data)
        _replace(tmp, p)                       # ghi nguyen tu
        return p

    def read_bytes(self, kind, name, key=None) -> bytes:
        return self.path(kind, name, key=key).read_bytes()

    def write_json(self, kind, name, obj: dict, class_id=None, definition_version=None, key=None) -> Path:
        """Moi tep ket qua ghi project_id (+ class_id + definition_version neu co)."""
        o = dict(obj, project_id=self.project_id)
        if class_id is not None:
            o["class_id"] = class_id
        if definition_version is not None:
            o["definition_version"] = definition_version
        return self.write_bytes(kind, name, json.dumps(o, ensure_ascii=False, indent=2).encode("utf-8"), key=key)

    def read_json(self, kind, name, key=None) -> dict:
        o = json.loads(self.read_bytes(kind, name, key=key).decode("utf-8"))
        if o.get("project_id") not in (None, self.project_id):
            raise IsolationError(f"tep {kind}/{name} thuoc du an {o.get('project_id')!r}, khong phai {self.project_id!r}")
        return o

    # ------------------------------------------------------------------ cau hinh du an
    def load_config(self, cfg: dict, metadata_fields=None) -> dict:
        v = validate_project(cfg, metadata_fields)
        if v["project_id"] != self.project_id:
            raise IsolationError(f"project.yaml khai {v['project_id']!r}, store la {self.project_id!r}")
        for key in ("gold_dir", "data_dir"):          # cau hinh tro sang thu muc du an khac -> loi
            if cfg.get(key):
                self.check(self.root / cfg[key])
        self.config = v
        return v


class StateLog:
    """So su kien trang thai lop `state/events.jsonl` — noi tiep, chuoi hash, ghi nguyen tu, khoa tep (FID-002 §3.2)."""

    def __init__(self, store: ProjectStore, project_cfg: dict):
        self.store = store
        self.cfg = project_cfg                         # ket qua validate_project
        self.path = store.path("state", "events.jsonl")
        self.lock_path = store.path("state", "events.lock")
        self.events = self._load()

    @staticmethod
    def _digest(prev, body):
        return hashlib.sha256((prev + json.dumps(body, sort_keys=True, ensure_ascii=False)).encode()).hexdigest()

    def _load(self):
        if not self.path.exists():
            return []
        try:
            evs = [json.loads(x) for x in _read_text(self.path).splitlines() if x.strip()]
        except json.JSONDecodeError as e:
            raise StoreError(f"so trang thai hong (JSON): {e}") from e
        prev = ""
        for i, e in enumerate(evs):
            body = {k: v for k, v in e.items() if k not in ("prev", "hash")}
            if e.get("prev") != prev or e.get("hash") != self._digest(prev, body):
                raise StoreError(f"so trang thai hong o dong {i} (chuoi hash gay) — dung, khong ve mac dinh")
            prev = e["hash"]
        return evs

    def _append(self, body: dict):
        with _Lock(self.lock_path):
            self.events = self._load()                 # doc lai trong khoa: tien trinh khac co the vua ghi
            prev = self.events[-1]["hash"] if self.events else ""
            body = {"schema_version": 1, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "project_id": self.store.project_id, **body}
            ev = {**body, "prev": prev, "hash": self._digest(prev, body)}
            lines = [json.dumps(e, ensure_ascii=False) for e in self.events + [ev]]
            tmp = self.path.with_name(f"events.tmp{os.getpid()}")
            tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
            _replace(tmp, self.path)
            self.events.append(ev)
        return ev

    # ------------------------------------------------------------------ doc trang thai
    def state(self, class_id: str, definition_version: int):
        cur = None
        for e in self.events:
            if e.get("class_id") == class_id and e.get("definition_version") == definition_version:
                cur = e["to"]
        return cur

    def last(self, class_id, definition_version, to):
        return next((e for e in reversed(self.events) if e.get("class_id") == class_id
                     and e.get("definition_version") == definition_version and e.get("to") == to), None)

    def fallback_accepted(self) -> bool:
        return any(e.get("to") == "UNIT_FALLBACK_ACCEPTED" for e in self.events)

    # ------------------------------------------------------------------ chuyen trang thai
    def define_all(self, by: str):
        """Ghi DEFINED cho moi (class_id, definition_version) chua co — thoi diem do he thong ghi, khong nhap tay."""
        out = []
        for cl in self.cfg["classes"]:
            if self.state(cl["class_id"], cl["definition_version"]) is None:
                out.append(self._append({"class_id": cl["class_id"], "definition_version": cl["definition_version"],
                                         "from": None, "to": "DEFINED", "by": by, "reason": "khai bao hop le",
                                         "config_hash": cl["config_hash"]}))
        return out

    def accept_unit_fallback(self, by: str, reason: str):
        if not self.cfg["unit_fallback"]:
            raise StoreError("du an da khai independence_unit — khong can UNIT_FALLBACK_ACCEPTED")
        if not by or not str(reason).strip():
            raise StoreError("UNIT_FALLBACK_ACCEPTED can ten nguoi + ly do (quyet dinh 19)")
        if self.fallback_accepted():
            return next(e for e in self.events if e.get("to") == "UNIT_FALLBACK_ACCEPTED")
        return self._append({"class_id": None, "definition_version": None, "from": None, "to": "UNIT_FALLBACK_ACCEPTED",
                             "by": by, "reason": reason})

    def _evidence(self, class_id, dv, ev_paths):
        out = []
        for p in ev_paths or []:
            rp = self.store.check(p)
            if not rp.exists():
                raise StoreError(f"bang chung khong ton tai: {p}")
            item = {"path": str(rp.relative_to(self.store.root)).replace("\\", "/"), "sha256": sha256_file(rp)}
            if rp.suffix == ".json":
                o = json.loads(rp.read_text(encoding="utf-8"))
                for k, want in (("project_id", self.store.project_id), ("class_id", class_id), ("definition_version", dv)):
                    if o.get(k) != want:
                        raise StoreError(f"bang chung {item['path']}: {k} = {o.get(k)!r}, can {want!r}")
                item["json"] = o
            out.append(item)
        return out

    def transition(self, class_id: str, definition_version: int, to: str, by: str, reason: str = "", basis=None,
                   evidence=()):
        if to not in STATES:
            raise StoreError(f"trang thai khong biet: {to}")
        known = {(c["class_id"], c["definition_version"]) for c in self.cfg["classes"]}
        if (class_id, definition_version) not in known:
            raise StoreError(f"lop {class_id} v{definition_version} khong co trong khai bao hien tai")
        cur = self.state(class_id, definition_version)
        ev = self._evidence(class_id, definition_version, evidence)
        if cur == to:                                   # goi lai cung thao tac -> khong sinh chuyen mau thuan
            last = self.last(class_id, definition_version, to)
            if [e["sha256"] for e in ev] == [e["sha256"] for e in last.get("evidence", [])]:
                return last
            raise StoreError(f"lop {class_id} da o {to} voi bang chung khac")
        if to != "FROZEN" and to not in ALLOWED.get(cur, set()):
            raise StoreError(f"chuyen {cur} -> {to} khong nam trong bang cho phep")
        if cur == "FROZEN":
            raise StoreError("lop da FROZEN")
        if not by:
            raise StoreError("thieu ten nguoi chuyen")
        if to in DECISIONS and (not str(reason).strip() or not basis):
            raise StoreError(f"{to} can ten nguoi + ly do + basis")
        if to == "FROZEN" and not str(reason).strip():
            raise StoreError("FROZEN can ly do")
        if EVIDENCE_REQUIRED[to] and not ev:
            raise StoreError(f"{to} can bang chung")
        if to in NEEDS_FALLBACK_OK and self.cfg["unit_fallback"] and not self.fallback_accepted():
            raise StoreError("du an dung 'don vi lui — so tam': can UNIT_FALLBACK_ACCEPTED truoc khi chuyen " + to)
        if to == "SCORED":
            self._check_score(class_id, definition_version, ev)
        body = {"class_id": class_id, "definition_version": definition_version, "from": cur, "to": to, "by": by,
                "reason": reason, "basis": basis,
                "evidence": [{k: v for k, v in e.items() if k != "json"} for e in ev]}
        return self._append(body)

    def _check_score(self, class_id, dv, ev):
        """Tep cham FID-005 phai tro dung nhap + dung gold (hash khop bang chung DRAFTED / GOLD_READY) + co co unit_fallback."""
        drafted = self.last(class_id, dv, "DRAFTED")
        gold = self.last(class_id, dv, "GOLD_READY")
        dsha = {e["sha256"] for e in drafted.get("evidence", [])}
        gsha = {e["sha256"] for e in gold.get("evidence", [])}
        for e in ev:
            o = e.get("json") or {}
            if o.get("draft_sha256") not in dsha:
                raise StoreError("tep cham khong tro dung tep nhap (draft_sha256)")
            if o.get("gold_sha256") not in gsha:
                raise StoreError("tep cham khong tro dung gold (gold_sha256)")
            if self.cfg["unit_fallback"] and o.get("unit_fallback") is not True:
                raise StoreError("du an khong khai don vi -> tep cham phai co unit_fallback: true (quyet dinh 19)")
