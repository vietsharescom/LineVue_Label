"""Chia TRAIN / VAL (gold) / TEST chong ro tu dau, can theo lop khi co nhan — LVL-FID-009 v1.0 (APPROVED 2026-10-11).
Buoc A (luc nhan anh, chua biet lop): khoa mien TEST (>= 4 mien) -> hash nhom don vi vao be train / hold.
Buoc B (khi gan gold tung lop): phan tang da muc tieu trong be hold -> val / test, lop hiem truoc, lam tron ve gold.
Moi thay doi la mot su kien trong so chi noi them (chuoi hash); trang thai dung lai tu so.
@req SRS-CS-003 SRS-CS-004 SRS-CS-012 SRS-ST2-005"""
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

MIN_UNITS = 5                                 # luat tam >= 5 don vi / lop (Andy #70, FID-003 §3.2)
HOLDOUT_MIN_DOMAINS = 4                       # S6 (Andy #156): >= 4 mien moi giu 1 mien lam TEST
S6_LIMIT = ("Voi it mien, ket qua cua mot mien don le khong du de ket luan kha nang tong quat hoa tren cac mien khac. "
            "Nguong 4 mien la quy tac van hanh de xuat, khong phai chuan thong ke pho quat.")
EXCLUDE_REASONS = ("temporal_buffer", "similarity", "link_conflict", "duplicate")


def _crosses(a: str, b: str) -> bool:
    """Hai khung o hai tap khac nhau co tinh la vat ranh gioi khong. 'hold' chua biet se thanh val hay test ->
    chua tinh voi val / test; xet lai sau moi lan phan tang (buoc B)."""
    if a == b:
        return False
    return not ("hold" in (a, b) and {a, b} <= {"hold", "val", "test"})


class SplitError(ValueError):
    pass


class LeakError(SplitError):
    pass


class AccessError(PermissionError):
    pass


# ----------------------------------------------------------------------------- cau hinh
@dataclass(frozen=True)
class SplitConfig:
    """Khoi `split:` trong project.yaml (FID-009 §3.1). So mac dinh la V3, khai lai truoc lo dau."""
    salt: str
    stratify_seed: int
    split_version: int = 1
    unit_field: str = "unit_key"
    domain_fields: tuple = ()
    domain_field: str = ""
    holdout_domain: str = ""
    pool_ratio: tuple = (("train", 0.70), ("hold", 0.30))
    val_test_ratio: tuple = (("val", 0.5), ("test", 0.5))
    buffer_frames: int = 5
    similarity: tuple = (("model", "dinov2"), ("threshold", None), ("calibrated", False))
    mode: str = "customer"                     # customer = buoc A (hash) roi B; dataset = da co nhan, buoc B tren toan bo (FID-009 §3.5)
    dataset_ratio: tuple = (("test", 0.15), ("train", 0.70), ("val", 0.15))

    @classmethod
    def from_dict(cls, d: dict):
        if not d.get("salt"):
            raise SplitError("thieu split.salt (tao 1 lan cho moi phien ban split, khong tu sinh lai)")
        if d.get("stratify_seed") is None:
            raise SplitError("thieu split.stratify_seed (co dinh truoc khi xem ket qua model)")
        pr = dict(d.get("pool_ratio") or {"train": 0.70, "hold": 0.30})
        vt = dict(d.get("val_test_ratio") or {"val": 0.5, "test": 0.5})
        for name, r in (("pool_ratio", pr), ("val_test_ratio", vt)):
            if abs(sum(r.values()) - 1.0) > 1e-9 or any(v < 0 for v in r.values()):
                raise SplitError(f"{name} phai >= 0 va cong lai bang 1: {r}")
        sim = dict(d.get("similarity") or {})
        sim = {"model": sim.get("model", "dinov2"), "threshold": sim.get("threshold"), "calibrated": bool(sim.get("calibrated", False))}
        mode = str(d.get("mode") or "customer")
        if mode not in ("customer", "dataset"):
            raise SplitError(f"split.mode phai la customer | dataset: {mode!r}")
        dr = dict(d.get("dataset_ratio") or {"train": 0.70, "val": 0.15, "test": 0.15})
        if set(dr) != {"train", "val", "test"} or abs(sum(dr.values()) - 1.0) > 1e-9:
            raise SplitError(f"dataset_ratio phai co train / val / test cong lai bang 1: {dr}")
        return cls(salt=str(d["salt"]), stratify_seed=int(d["stratify_seed"]), split_version=int(d.get("split_version", 1)),
                   unit_field=str(d.get("unit_field") or "unit_key"), domain_fields=tuple(d.get("domain_fields") or ()),
                   domain_field=str(d.get("domain_field") or ""), holdout_domain=str(d.get("holdout_domain") or ""),
                   pool_ratio=tuple(sorted(pr.items())), val_test_ratio=tuple(sorted(vt.items())),
                   buffer_frames=int(d.get("buffer_frames", 5)), similarity=tuple(sorted(sim.items())),
                   mode=mode, dataset_ratio=tuple(sorted(dr.items())))

    def as_dict(self):
        return {"salt": self.salt, "stratify_seed": self.stratify_seed, "split_version": self.split_version,
                "unit_field": self.unit_field, "domain_fields": list(self.domain_fields), "domain_field": self.domain_field,
                "holdout_domain": self.holdout_domain, "pool_ratio": dict(self.pool_ratio),
                "val_test_ratio": dict(self.val_test_ratio), "buffer_frames": self.buffer_frames,
                "similarity": dict(self.similarity), "mode": self.mode, "dataset_ratio": dict(self.dataset_ratio)}

    def config_hash(self):
        """Hash dang chuan hoa (khoa sap xep, so thuc chuan hoa) — doi bat ky truong nao -> hash doi."""
        def norm(v):
            if isinstance(v, float):
                return format(v, ".12g")
            if isinstance(v, dict):
                return {k: norm(v[k]) for k in sorted(v)}
            if isinstance(v, (list, tuple)):
                return [norm(x) for x in v]
            return v
        return hashlib.sha256(json.dumps(norm(self.as_dict()), sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    def sim(self):
        return dict(self.similarity)


# ----------------------------------------------------------------------------- so su kien
class EventLog:
    """So su kien chi noi them, chuoi hash (FID-009 §3.3). Dong cu khong bao gio sua; `verify` bat sua tay."""

    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.events = []
        if self.path and self.path.exists():
            self.events = [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines() if x.strip()]
            self.verify()

    @staticmethod
    def _digest(prev, body):
        return hashlib.sha256((prev + json.dumps(body, sort_keys=True, ensure_ascii=False)).encode()).hexdigest()

    def append(self, etype, **data):
        prev = self.events[-1]["hash"] if self.events else ""
        body = {"seq": len(self.events), "type": etype, **data}
        ev = {**body, "prev": prev, "hash": self._digest(prev, body)}
        self.events.append(ev)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        return ev

    def verify(self):
        prev = ""
        for i, ev in enumerate(self.events):
            body = {k: v for k, v in ev.items() if k not in ("prev", "hash")}
            if ev.get("prev") != prev or ev.get("hash") != self._digest(prev, body) or body.get("seq") != i:
                raise SplitError(f"so su kien hong o dong {i} (chuoi hash khong khop)")
            prev = ev["hash"]
        return True

    def snapshot_id(self):
        return self.events[-1]["hash"] if self.events else ""

    def of(self, *types):
        return [e for e in self.events if e["type"] in types]


# ----------------------------------------------------------------------------- trang thai
@dataclass
class _State:
    image_split: dict = field(default_factory=dict)      # image_id -> train | hold | val | test
    image_meta: dict = field(default_factory=dict)       # image_id -> {sha, units, domain, video, seq}
    unit_split: dict = field(default_factory=dict)       # unit_key -> pool / split
    excluded: dict = field(default_factory=dict)         # image_id -> reason
    sha_owner: dict = field(default_factory=dict)        # image_sha256 -> image_id dau tien
    stage1_units: set = field(default_factory=set)
    train_started: bool = False
    unit_classes: dict = field(default_factory=lambda: defaultdict(set))
    plan: dict = field(default_factory=dict)             # split_plan: n_domains, holdout_domain
    open_conflicts: list = field(default_factory=list)
    test_views: list = field(default_factory=list)
    adapted_releases: set = field(default_factory=set)


def _unit_list(img: dict, unit_field: str):
    units = img.get("units")
    if units is None and img.get(unit_field):
        units = [img[unit_field]]
    units = [str(u) for u in (units or []) if str(u)]
    if units:
        return units, False
    if img.get("video_or_pass"):                        # quyet dinh 19: lui ve video / luot chup + canh bao
        return [f"vp:{img['video_or_pass']}"], True
    return [f"img:{img['image_id']}"], True


class Splitter:
    """Bo chia cua MOT du an (khong gop du lieu giua du an — SRS-CS-012)."""

    def __init__(self, project_id: str, config: SplitConfig, log: EventLog = None):
        self.project_id = project_id
        self.cfg = config
        self.log = log or EventLog()
        self.s = _State()
        self.warnings = []
        self._chash = config.config_hash()
        self._replay()

    # ------------------------------------------------------------------ dung lai trang thai tu so
    def _replay(self):
        self.log.verify()
        self.s = _State()
        for e in self.log.events:
            self._apply(e)

    def _apply(self, e):
        s = self.s
        t = e["type"]
        if t == "split_plan":
            s.plan = {"n_domains": e["n_domains"], "holdout_domain": e.get("holdout_domain", ""), "domains": e.get("domains", [])}
        elif t == "split_assignment":
            iid = e["image_id"]
            s.image_split[iid] = e["split"]
            s.image_meta.setdefault(iid, {"sha": e.get("image_sha256", ""), "units": e.get("units", []),
                                          "domain": e.get("domain_key", ""), "video": e.get("video", ""), "seq": e.get("seq_index")})
            for u in e.get("units", []):
                s.unit_split[u] = e["split"]
            if e.get("image_sha256"):
                s.sha_owner.setdefault(e["image_sha256"], iid)
        elif t == "excluded":
            s.excluded[e["image_id"]] = e["reason"]
            if e.get("meta"):
                s.image_meta.setdefault(e["image_id"], e["meta"])
        elif t == "stage1_batch":
            s.stage1_units.update(e["unit_keys"])
        elif t == "train_started":
            s.train_started = True
        elif t == "label_observed":
            s.unit_classes[e["unit_key"]].add(e["class_id"])
        elif t == "split_transition":
            for u in e["unit_keys"]:
                s.unit_split[u] = e["to"]
            for iid in e["image_ids"]:
                s.image_split[iid] = e["to"]
        elif t == "split_conflict":
            s.open_conflicts.append(e)
        elif t == "split_conflict_resolved":
            s.open_conflicts = [c for c in s.open_conflicts if c["hash"] != e["conflict_hash"]]
        elif t == "test_result_viewed":
            s.test_views.append(e)
        elif t == "test_adapted":
            s.adapted_releases.add(e["model_release_id"])

    def _emit(self, etype, **data):
        ev = self.log.append(etype, split_version=self.cfg.split_version, split_config_hash=self._chash, **data)
        self._apply(ev)
        return ev

    # ------------------------------------------------------------------ buoc A
    def _hash_pool(self, group_key: str) -> str:
        h = hashlib.sha256(f"{self.cfg.salt}|{self.project_id}|{group_key}".encode()).hexdigest()
        x = int(h[:15], 16) / 16 ** 15
        return "train" if x < dict(self.cfg.pool_ratio)["train"] else "hold"

    def _domain(self, img):
        if not self.cfg.domain_field:
            return ""
        d = img.get("domains") or {}
        return str(d.get(self.cfg.domain_field, img.get(self.cfg.domain_field, "")) or "")

    def _plan_domains(self, images):
        """Lan giao dau: dem mien, chon mien giu lai theo luat dinh truoc (khach chi dinh -> mien nhieu don vi thu hai)."""
        units_by_dom = defaultdict(set)
        for img in images:
            units_by_dom[self._domain(img)].update(_unit_list(img, self.cfg.unit_field)[0])
        doms = sorted(d for d in units_by_dom if d)
        hold = ""
        reason = ""
        if len(doms) >= HOLDOUT_MIN_DOMAINS:
            if self.cfg.holdout_domain:
                if self.cfg.holdout_domain not in doms:
                    raise SplitError(f"holdout_domain {self.cfg.holdout_domain!r} khong co trong du lieu: {doms}")
                hold, reason = self.cfg.holdout_domain, "khach chi dinh (muc tieu trien khai)"
            else:
                ranked = sorted(doms, key=lambda d: (-len(units_by_dom[d]), d))
                hold, reason = ranked[1], "quy tac mac dinh van hanh: mien co so don vi nhieu thu hai"
        self._emit("split_plan", n_domains=len(doms), domains=doms, holdout_domain=hold, reason=reason,
                   n_units_by_domain={d: len(units_by_dom[d]) for d in doms})

    def ingest(self, batch_id: str, images: list):
        """Nhan mot lo anh. Moi anh: image_id, image_sha256, units (hoac truong unit_field), domains {chieu: gia tri},
        video_or_pass, seq_index. Khong bao gio chia lai anh / don vi da gan (T2)."""
        if not self.s.plan:
            self._plan_domains(images)
        hold_dom = self.s.plan.get("holdout_domain", "")
        known_doms = set(self.s.plan.get("domains", []))
        new_doms = sorted({self._domain(i) for i in images} - known_doms - {""})
        late_holdout = set()
        if new_doms:
            # mien den sau = TEST mien-moi tu nhien neu luat S6 cho phep (tong so mien >= 4)
            if len(known_doms) + len(new_doms) >= HOLDOUT_MIN_DOMAINS:
                late_holdout = set(new_doms)
            self._emit("split_plan", n_domains=len(known_doms) + len(new_doms), domains=sorted(known_doms | set(new_doms)),
                       holdout_domain=hold_dom, late_holdout_domains=sorted(late_holdout),
                       reason="mien den sau" + (" -> TEST mien-moi" if late_holdout else " -> chia binh thuong (< 4 mien)"))

        prepared = []
        for img in images:
            iid = str(img["image_id"])
            if iid in self.s.image_split or iid in self.s.excluded:
                continue
            units, fallback = _unit_list(img, self.cfg.unit_field)
            if fallback:
                self.warnings.append(f"{iid}: khong co don vi doc lap -> lui ve {units[0]} (quyet dinh 19)")
            meta = {"sha": img.get("image_sha256", ""), "units": units, "domain": self._domain(img),
                    "video": str(img.get("video_or_pass") or ""), "seq": img.get("seq_index")}
            if img.get("force_pool"):
                meta["force_pool"] = str(img["force_pool"])
            sha = meta["sha"]
            if sha and sha in self.s.sha_owner:
                self._emit("excluded", image_id=iid, reason="duplicate", ref_image_id=self.s.sha_owner[sha], batch_id=batch_id, meta=meta)
                continue
            prepared.append((iid, meta))

        # nhom lien thong trong lo (union-find tren don vi cung anh)
        parent = {}

        def find(u):
            parent.setdefault(u, u)
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            return u

        for _, m in prepared:
            for u in m["units"][1:]:
                parent[find(u)] = find(m["units"][0])
            find(m["units"][0])
        comp = defaultdict(set)
        for u in list(parent):
            comp[find(u)].add(u)

        unit_target = {}
        holdout_units = {u for _, m in prepared if m["domain"] and (m["domain"] == hold_dom or m["domain"] in late_holdout) for u in m["units"]}
        # luat theo nhan (FID-003 v2.1, Andy #552: gold chi gom khung co loi): nhom MA MOI anh deu mang force_pool -> be do;
        # nhom tron (vd loi vat ly tam gop anh good + anh loi) -> hash nhu thuong
        forced, unforced = {}, set()
        for _, m in prepared:
            for u in m["units"]:
                if m.get("force_pool"):
                    forced.setdefault(u, set()).add(m["force_pool"])
                else:
                    unforced.add(u)
        for members in comp.values():
            old = {self.s.unit_split[u] for u in members if u in self.s.unit_split}
            new = [u for u in members if u not in self.s.unit_split]
            if not new:
                continue
            if members & holdout_units:
                tgt, by = "test", "domain_holdout"
            elif len(old) == 1:
                tgt, by = next(iter(old)), "group_join"            # don vi moi noi vao nhom da gan -> nhan be cua nhom
            elif members <= set(forced) and not (members & unforced) and len(set().union(*(forced[u] for u in members))) == 1:
                tgt, by = next(iter(forced[next(iter(members))])), "label_rule"
            elif self.cfg.mode == "dataset":
                tgt, by = "hold", "dataset"                         # da co nhan: chua chia, cho buoc B tren toan bo (FID-009 §3.5)
            else:
                tgt, by = self._hash_pool(min(members)), "hash"    # khoa nhom = min(unit_key) luc gan lan dau
            for u in new:
                unit_target[u] = (tgt, by, min(members))

        for iid, m in prepared:
            splits = {self.s.unit_split.get(u) or unit_target[u][0] for u in m["units"]}
            if len(splits) > 1:
                # lien thong phat hien muon: cach ly anh, KHONG doi tap don vi nao (FID-009 §3.1, Andy #161)
                self._emit("excluded", image_id=iid, reason="link_conflict", ref_units=sorted(m["units"]),
                           ref_splits=sorted(splits), batch_id=batch_id, meta=m)
                continue
            tgt = splits.pop()
            u0 = m["units"][0]
            by, gk = unit_target[u0][1:] if u0 in unit_target else ("group_join", u0)
            self._emit("split_assignment", image_id=iid, image_sha256=m["sha"], units=m["units"], group_key=gk,
                       domain_key=m["domain"], video=m["video"], seq_index=m["seq"], split=tgt, assigned_by=by, batch_id=batch_id)
        self.apply_temporal_buffer()

    # ------------------------------------------------------------------ vung dem thoi gian — moi ranh gioi tap
    def apply_temporal_buffer(self):
        b = self.cfg.buffer_frames
        if b <= 0:
            return
        by_video = defaultdict(list)
        for iid, sp in self.s.image_split.items():
            m = self.s.image_meta.get(iid, {})
            if iid not in self.s.excluded and m.get("video") and m.get("seq") is not None:
                by_video[m["video"]].append((m["seq"], iid, sp))
        for frames in by_video.values():
            frames.sort()
            kept = []
            for seq, iid, sp in frames:
                ref = next((k for k in reversed(kept) if seq - k[0] <= b and _crosses(k[2], sp)), None)
                if ref:
                    self._emit("excluded", image_id=iid, reason="temporal_buffer", ref_image_id=ref[1],
                               ref_split=ref[2], gap_frames=seq - ref[0])
                else:
                    kept.append((seq, iid, sp))

    # ------------------------------------------------------------------ vung dem do giong (chi khi da hieu chinh)
    def apply_similarity(self, pairs):
        """pairs: [(image_a, image_b, cosine)] do noi khac tinh. Chua hieu chinh -> tat, tra 'off' (FID-009 §3.2, S9)."""
        sim = self.cfg.sim()
        if not sim["calibrated"] or sim["threshold"] is None:
            return "off"
        thr = float(sim["threshold"])
        n = 0
        for a, b, cos in pairs:
            if cos < thr:
                continue
            sa, sb = self.s.image_split.get(a), self.s.image_split.get(b)
            for x, sx, y, sy in ((a, sa, b, sb), (b, sb, a, sa)):
                # chi truc tiep, khong bac cau: loai anh train / val giong mot anh test
                if sy == "test" and sx in ("train", "val", "hold") and x not in self.s.excluded:
                    self._emit("excluded", image_id=x, reason="similarity", ref_image_id=y, cosine=cos)
                    n += 1
        return n

    # ------------------------------------------------------------------ tiep xuc trong quy trinh / train
    def mark_stage1(self, batch_id: str, unit_keys):
        bad = [u for u in unit_keys if self.s.unit_split.get(u) != "train"]
        if bad:
            raise AccessError(f"Stage 1 chi lay don vi be train; tu choi {bad[:3]}")
        self._emit("stage1_batch", batch_id=batch_id, unit_keys=sorted(set(unit_keys)))

    def mark_train_started(self, run_id: str):
        self._emit("train_started", run_id=run_id)

    def observe_label(self, unit_key: str, class_id: str, definition_version: int, by: str, source: str):
        if unit_key not in self.s.unit_split:
            raise SplitError(f"don vi {unit_key!r} chua duoc gan tap")
        self._emit("label_observed", unit_key=unit_key, class_id=class_id, definition_version=int(definition_version),
                   by=by, source=source)

    def _component(self, unit_key):
        """Cac don vi lien thong voi unit_key qua anh (khong tinh anh bi loai)."""
        adj = defaultdict(set)
        for iid, m in self.s.image_meta.items():
            if iid in self.s.image_split and iid not in self.s.excluded:
                for u in m["units"]:
                    adj[u].update(m["units"])
        seen, todo = set(), [unit_key]
        while todo:
            u = todo.pop()
            if u not in seen:
                seen.add(u)
                todo.extend(adj[u] - seen)
        return seen

    def move_to_hold(self, unit_key: str, reason: str, by: str):
        """Chuyen train -> hold cho lop hiem: chi khi CHUA co luot train nao VA nhom don vi CHUA tung vao lo Stage 1 (S3)."""
        if self.s.train_started:
            raise SplitError("da co luot train -> khoa, khong chuyen be (bao REPORTABLE_LOW_N)")
        units = self._component(unit_key)
        if any(self.s.unit_split.get(u) != "train" for u in units):
            raise SplitError(f"nhom {sorted(units)} khong nam tron trong be train")
        touched = units & self.s.stage1_units
        if touched:
            raise SplitError(f"don vi da vao lo Stage 1 (tiep xuc trong quy trinh) -> cam chuyen: {sorted(touched)}")
        imgs = sorted(i for i, m in self.s.image_meta.items() if set(m["units"]) & units and i in self.s.image_split)
        self._emit("split_transition", unit_keys=sorted(units), image_ids=imgs, **{"from": "train"}, to="hold", reason=reason, by=by)
        self.apply_temporal_buffer()

    # ------------------------------------------------------------------ buoc B
    def _groups_in(self, split):
        """Nhom lien thong cua cac don vi dang o `split`."""
        done, groups = set(), []
        for u in sorted(u for u, sp in self.s.unit_split.items() if sp == split):
            if u not in done:
                g = {x for x in self._component(u) if self.s.unit_split.get(x) == split}
                done |= g
                groups.append(sorted(g))
        return groups

    def _class_units(self, cls, splits):
        return {u for u, cs in self.s.unit_classes.items() if cls in cs and self.s.unit_split.get(u) in splits}

    def stratify(self, class_ids):
        """Buoc B: chia nhom co lop trong `class_ids` dang o hold thanh val / test. Lop hiem xep truoc; muc tieu moi lop
        val = ceil(n / 2), test = n - val (lam tron ve gold; TEST >= 1 chi khi n >= 2); nhom nhieu lop gan theo tong lech
        nho nhat; khong tach nhom; don vi da gan val / test khong doi."""
        rng = random.Random(self.cfg.stratify_seed)
        classes = sorted(set(class_ids), key=lambda c: (len(self._class_units(c, ("hold", "val", "test"))), c))
        target, cnt = {}, {}
        for c in classes:
            n = len(self._class_units(c, ("hold", "val", "test")))
            v = math.ceil(n * dict(self.cfg.val_test_ratio)["val"]) if n else 0
            target[c] = {"val": v, "test": n - v}
            cnt[c] = {sp: len(self._class_units(c, (sp,))) for sp in ("val", "test")}
        free = self._groups_in("hold")
        rng.shuffle(free)
        order = []
        for c in classes:                                       # lop hiem truoc; trong lop: nhom LON truoc (tham lam chia nhom)
            mine = [g for g in free if g not in order and any(c in self.s.unit_classes.get(u, ()) for u in g)]
            mine.sort(key=lambda g: -sum(c in self.s.unit_classes.get(u, ()) for u in g))   # sort on dinh -> giu thu tu seed
            order += mine
        rank = {c: i for i, c in enumerate(classes)}                 # 0 = lop hiem nhat
        for g in order:
            gc = Counter(c for u in g for c in self.s.unit_classes.get(u, ()) if c in target)

            def cost(sp):
                # lech tang them cua tung lop, xep theo do hiem: lop hiem nhat quyet truoc (tu dien), roi tong lech
                d = {c: abs(cnt[c][sp] + k - target[c][sp]) - abs(cnt[c][sp] - target[c][sp]) for c, k in gc.items()}
                return tuple(d[c] for c in sorted(d, key=rank.get)) + (sum(d.values()),)
            sp = min(("val", "test"), key=lambda x: (cost(x), x != "val"))   # hoa -> val (gold uu tien)
            for c, k in gc.items():
                cnt[c][sp] += k
            imgs = sorted(i for i, m in self.s.image_meta.items() if set(m["units"]) & set(g) and i in self.s.image_split)
            self._emit("split_transition", unit_keys=g, image_ids=imgs, **{"from": "hold"}, to=sp, reason="stratify",
                       by="split.stratify", classes=sorted(gc))
        self.apply_temporal_buffer()
        return {c: dict(cnt[c], target=target[c]) for c in classes}

    def stratify_dataset(self, class_ids):
        """FID-009 §3.5 (Hydro / dataset da co nhan): buoc B tren TOAN BO nhom trong be hold -> train / val / test.
        Muc tieu moi lop n don vi: val = max(1, lam tron 0,15 n), test = max(1, lam tron 0,15 n) khi n >= 2, train = phan con lai
        (RPT-022 Annex A: 12 -> 8 / 2 / 2, 9 -> 7 / 1 / 1). Lop hiem truoc, nhom lon truoc, so lech lop hiem truoc (tu dien),
        khong tach nhom. Nhom khong co lop (video sach) -> chia tat dinh theo ty le bang hash."""
        if self.cfg.mode != "dataset":
            raise SplitError("stratify_dataset chi cho split.mode = dataset (khach moi dung buoc A + stratify)")
        r = dict(self.cfg.dataset_ratio)
        rng = random.Random(self.cfg.stratify_seed)
        classes = sorted(set(class_ids), key=lambda c: (len(self._class_units(c, ("hold", "train", "val", "test"))), c))
        rank = {c: i for i, c in enumerate(classes)}
        target, cnt = {}, {}

        def rnd(x):
            return int(math.floor(x + 0.5))
        for c in classes:
            n = len(self._class_units(c, ("hold", "train", "val", "test")))
            v = max(1, rnd(r["val"] * n)) if n >= 1 else 0
            t = max(1, rnd(r["test"] * n)) if n >= 2 else 0
            v, t = min(v, n), min(t, max(0, n - v))
            target[c] = {"train": n - v - t, "val": v, "test": t}
            cnt[c] = {sp: len(self._class_units(c, (sp,))) for sp in ("train", "val", "test")}
        free = self._groups_in("hold")
        rng.shuffle(free)
        order = []
        for c in classes:
            mine = [g for g in free if g not in order and any(c in self.s.unit_classes.get(u, ()) for u in g)]
            mine.sort(key=lambda g: -sum(c in self.s.unit_classes.get(u, ()) for u in g))
            order += mine
        unlabeled = [g for g in free if g not in order]
        for g in order:
            gc = Counter(c for u in g for c in self.s.unit_classes.get(u, ()) if c in target)

            def cost(sp):
                d = {c: abs(cnt[c][sp] + k - target[c][sp]) - abs(cnt[c][sp] - target[c][sp]) for c, k in gc.items()}
                return tuple(d[c] for c in sorted(d, key=rank.get)) + (sum(d.values()),)
            sp = min(("val", "test", "train"), key=lambda x: (cost(x), ("val", "test", "train").index(x)))
            for c, k in gc.items():
                cnt[c][sp] += k
            self._move_group(g, sp, "stratify_dataset", sorted(gc))
        # nhom khong co lop (khung sach, vd don vi video) = "lop gia" rieng, cung muc tieu -> VAL / TEST co am tinh
        # (split v2 dung hash: 18 video sach -> 13 train / 5 test / 0 val -> gold khong co khung sach)
        n = len(unlabeled)
        uv = max(1, rnd(r["val"] * n)) if n >= 1 else 0
        ut = max(1, rnd(r["test"] * n)) if n >= 2 else 0
        quota = {"val": min(uv, n), "test": min(ut, max(0, n - uv))}
        unlabeled.sort(key=lambda g: hashlib.sha256(f"{self.cfg.salt}|{self.project_id}|{min(g)}".encode()).hexdigest())
        for i, g in enumerate(unlabeled):
            sp = "val" if i < quota["val"] else ("test" if i < quota["val"] + quota["test"] else "train")
            self._move_group(g, sp, "stratify_dataset_unlabeled", [])
        self.apply_temporal_buffer()
        return {c: dict(cnt[c], target=target[c]) for c in classes}

    def _move_group(self, g, sp, reason, classes):
        imgs = sorted(i for i, m in self.s.image_meta.items() if set(m["units"]) & set(g) and i in self.s.image_split)
        self._emit("split_transition", unit_keys=list(g), image_ids=imgs, **{"from": "hold"}, to=sp, reason=reason,
                   by="split.stratify_dataset", classes=classes)

    # ------------------------------------------------------------------ xung dot
    def report_conflict(self, unit_keys, evidence: str, by: str):
        """Nghi hai unit_key la cung mot vat (khai trung) -> dung cham / train cac tap lien quan toi khi nguoi quyet."""
        return self._emit("split_conflict", unit_keys=sorted(unit_keys), evidence=evidence, by=by)

    def resolve_conflict(self, conflict_hash: str, decision: str, by: str, new_split_version: bool):
        return self._emit("split_conflict_resolved", conflict_hash=conflict_hash, decision=decision, by=by,
                          new_split_version=bool(new_split_version))

    def report_late_duplicate(self, image_a: str, image_b: str, by: str):
        """Anh trung noi dung phat hien MUON giua hai anh da khoa o hai tap -> split_conflict, khong tu chuyen tap."""
        ua = self.s.image_meta.get(image_a, {}).get("units", [])
        ub = self.s.image_meta.get(image_b, {}).get("units", [])
        return self.report_conflict(set(ua) | set(ub), f"trung noi dung {image_a} / {image_b}", by)

    # ------------------------------------------------------------------ TEST
    def record_test_labeled(self, image_ids, class_id: str, by: str):
        bad = [i for i in image_ids if self.s.image_split.get(i) != "test"]
        if bad:
            raise SplitError(f"khong phai anh test: {bad[:3]}")
        self._emit("test_labeled", image_ids=sorted(image_ids), class_id=class_id, by=by)

    def record_test_result_viewed(self, model_release_id, class_id, by, reason, test_annotation_snapshot_id,
                                  test_manifest_hash, metric_config_hash):
        for k, v in (("model_release_id", model_release_id), ("test_annotation_snapshot_id", test_annotation_snapshot_id),
                     ("test_manifest_hash", test_manifest_hash), ("metric_config_hash", metric_config_hash)):
            if not v:
                raise SplitError(f"su kien test_result_viewed thieu {k}")
        prior = [v for v in self.s.test_views if v["model_release_id"] == model_release_id]
        independent = not self.s.adapted_releases and not prior
        return self._emit("test_result_viewed", model_release_id=model_release_id, class_id=class_id, by=by, reason=reason,
                          test_annotation_snapshot_id=test_annotation_snapshot_id, test_manifest_hash=test_manifest_hash,
                          metric_config_hash=metric_config_hash, view_index=len(prior) + 1, independent=independent)

    def record_test_adapted(self, model_release_id: str, change: str, by: str):
        """Da sua model / prompt / quy trinh theo ket qua TEST -> moi lan cham TEST sau ghi 'khong con doc lap' (S8)."""
        self._emit("test_adapted", model_release_id=model_release_id, change=change, by=by)

    def test_view_count(self, model_release_id=None):
        return len([v for v in self.s.test_views if model_release_id in (None, v["model_release_id"])])

    # ------------------------------------------------------------------ quyen doc (FID-009 §3.3, dung boi ProjectStore)
    def access(self, role: str, image_id: str):
        sp = self.s.image_split.get(image_id)
        if image_id in self.s.excluded or sp is None:
            raise AccessError(f"{image_id}: bi loai hoac chua gan tap")
        allowed = {"stage1": {"train"}, "dev": {"train"}, "gold_annotator": {"hold", "val", "test"},
                   "scoring_gold": {"val"}, "scoring_holdout": {"test"}}.get(role)
        if allowed is None:
            raise AccessError(f"vai tro khong biet: {role}")
        if sp not in allowed:
            raise AccessError(f"vai tro {role} khong duoc doc anh tap {sp} ({image_id})")
        return sp

    # ------------------------------------------------------------------ k-fold theo nhom — CHI tren TRAIN
    def group_kfold(self, image_ids, k: int):
        bad = [i for i in image_ids if self.s.image_split.get(i) != "train" or i in self.s.excluded]
        if bad:
            raise LeakError(f"group k-fold chi chay tren TRAIN (VAL = gold, SRS-CS-003); tu choi {bad[:3]}")
        groups = defaultdict(list)
        for i in image_ids:
            u0 = self.s.image_meta[i]["units"][0]
            groups[min(self._component(u0))].append(i)
        keys = sorted(groups)
        random.Random(self.cfg.stratify_seed).shuffle(keys)
        if k < 2 or k > len(keys):
            raise SplitError(f"k = {k} khong hop le voi {len(keys)} nhom")
        folds = [[] for _ in range(k)]
        for j, g in enumerate(keys):
            folds[j % k].extend(sorted(groups[g]))
        return folds

    # ------------------------------------------------------------------ kiem ro
    def check_leaks(self, gold_ids=(), holdout_ids=(), train_label_ids=()):
        v = []
        live = {i: sp for i, sp in self.s.image_split.items() if i not in self.s.excluded}
        unit_sp = defaultdict(set)
        sha_sp = defaultdict(set)
        for i, sp in live.items():
            m = self.s.image_meta.get(i, {})
            for u in m.get("units", []):
                unit_sp[u].add(sp)
            if m.get("sha"):
                sha_sp[m["sha"]].add(sp)
        v += [f"don vi {u} o nhieu tap {sorted(s)}" for u, s in unit_sp.items() if len(s) > 1]
        v += [f"noi dung anh {h[:12]} o nhieu tap {sorted(s)}" for h, s in sha_sp.items() if len(s) > 1]
        v += [f"gold {i} khong thuoc val ({live.get(i)})" for i in gold_ids if live.get(i) != "val"]
        v += [f"holdout {i} khong thuoc test ({live.get(i)})" for i in holdout_ids if live.get(i) != "test"]
        v += [f"nhan train {i} khong thuoc train ({live.get(i)})" for i in train_label_ids if live.get(i) != "train"]
        b = self.cfg.buffer_frames
        by_video = defaultdict(list)
        for i, sp in live.items():
            m = self.s.image_meta.get(i, {})
            if m.get("video") and m.get("seq") is not None:
                by_video[m["video"]].append((m["seq"], i, sp))
        for frames in by_video.values():
            frames.sort()
            for j, y in enumerate(frames):
                for x in frames[max(0, j - b):j]:
                    if y[0] - x[0] <= b and _crosses(x[2], y[2]):
                        v.append(f"vung dem thoi gian: {x[1]} ({x[2]}) / {y[1]} ({y[2]}) cach {y[0] - x[0]} khung")
        v += [f"split_conflict dang mo: {c['unit_keys']}" for c in self.s.open_conflicts]
        return v

    def assert_no_leaks(self, **kw):
        v = self.check_leaks(**kw)
        if v:
            raise LeakError("; ".join(v[:5]) + (f" (+{len(v) - 5})" if len(v) > 5 else ""))

    # ------------------------------------------------------------------ bao cao
    def report(self, train_group_cv_status=None):
        s = self.s
        live = {i: sp for i, sp in s.image_split.items() if i not in s.excluded}
        img_cnt = Counter(live.values())
        unit_cnt = Counter(sp for u, sp in s.unit_split.items())
        classes = sorted({c for cs in s.unit_classes.values() for c in cs})
        table, status = {}, {}
        hold_dom = s.plan.get("holdout_domain", "")
        for c in classes:
            row = {}
            for sp in ("train", "hold", "val", "test"):
                us = self._class_units(c, (sp,))
                groups = {min(self._component(u)) for u in us}
                imgs = {i for i, m in s.image_meta.items() if i in live and live[i] == sp and set(m["units"]) & us}
                row[sp] = {"units": len(us), "groups": len(groups), "images": len(imgs)}
            table[c] = row
            nv, nt = row["val"]["units"], row["test"]["units"]
            if nv + nt == 0:
                gold = test = "NOT_RUN"                          # chua phan tang lop nay
            else:
                gold = "SPLIT_INFEASIBLE" if nv == 0 else ("REPORTABLE_LOW_N" if nv < MIN_UNITS else "OK")
                test = "REPORTABLE_LOW_N" if nt < MIN_UNITS else "OK"    # TEST trong (S7) cung la REPORTABLE_LOW_N
            status[c] = {"gold_evaluation_status": gold, "test_evaluation_status": test,
                         "train_group_cv_status": (train_group_cv_status or {}).get(c, "NOT_RUN")}
            if hold_dom:
                in_dom = any(s.image_meta[i]["domain"] == hold_dom and set(s.image_meta[i]["units"]) & self._class_units(c, ("test",))
                             for i in live)
                status[c]["class_not_present_in_test_domain"] = not in_dom
        n_units = sum(unit_cnt.values()) or 1
        return {
            "project_id": self.project_id, "split_version": self.cfg.split_version, "split_config_hash": self.cfg.config_hash(),
            "events_snapshot_id": self.log.snapshot_id(), "n_events": len(self.log.events),
            "algorithm": "lvl.split FID-009 v1.0",
            "images": dict(img_cnt), "units": dict(unit_cnt),
            "unit_ratio_actual": {k: round(v / n_units, 4) for k, v in unit_cnt.items()},
            "unit_ratio_target": {"pool": dict(self.cfg.pool_ratio), "val_test": dict(self.cfg.val_test_ratio),
                                  "note": "muc tieu, khong bao dam (FID-009 §3.2)"},
            "excluded": dict(Counter(s.excluded.values())),
            "transitions": [{k: e[k] for k in ("unit_keys", "from", "to", "reason", "by")} for e in self.log.of("split_transition")],
            "open_conflicts": [c["unit_keys"] for c in s.open_conflicts],
            "class_split_table": table, "class_status": status,
            "domains": s.plan, "similarity_buffer": "on" if self.cfg.sim()["calibrated"] else "off (chua hieu chinh)",
            "limits": [S6_LIMIT] if hold_dom else [], "warnings": list(self.warnings),
        }

    def write_report(self, root, **kw):
        out = Path(root) / self.project_id / "split" / f"v{self.cfg.split_version}" / "split_report.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.report(**kw), ensure_ascii=False, indent=2), encoding="utf-8")
        return out
