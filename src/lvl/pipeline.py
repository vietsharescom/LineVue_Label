"""Pipeline mot nguoi dung (slide 3 o 3, SL3-3): mot lenh chay vong slide James, nho trang thai du an / lop / model,
dung o cho nguoi, cam duoc nguon nhap. LVL-FID-008 v1.1 APPROVED (QD 63 / 74 — v1.1 §3.9: import_model, nhap thu,
lo do M / D, nhan pipeline thay expert_import cung khung, excluded_from_train). Chi DIEU PHOI — goi module da co, khong viet lai:
project / store (FID-002) · gold (003) · decide (005) · stage1 (006) · stage2 (007) · class_card (016).
Trang thai lop chi doi qua StateLog; nhat ky chay o reports/pipeline/runs.jsonl (§3.4).
Dung: python -m lvl.pipeline <project_id> status
      python -m lvl.pipeline <project_id> <buoc> --args args.json --by "Andy Phan"
@req SRS-P1-005 SRS-P1-006 SRS-P1-007"""
import argparse
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import batch_select, data_roles, decide, monitor, promotion, provenance, stage1, stage2
from .store import ProjectStore, StateLog, StoreError, _Lock, sha256_file

PIPELINE_VERSION = "lvl-pipeline-v1"
ORIGINS = ("pipeline", "experiment", "expert_import")          # §3.2
RUNS = "pipeline/runs.jsonl"
EXPERT_DIR = "labels/expert_import"
EXCLUDED_REL = "labels/excluded_from_train.json"               # v1.1 §3.9f — append-only, khong xoa dong
STAGE1_STATES = ("STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH")
MODEL_DECISIONS = ("MODEL_KEPT", "MODEL_REJECTED", "MODEL_INCONCLUSIVE", "NO_VALID_BASELINE")
MONITOR_LOG = "pipeline/monitor.jsonl"                         # FID-019 §3.6 — moi lo mot dong (noi tiep)
STOP_AFTER = 2                                                 # FID-019 §3.4 luat dung: 2 vong lien tiep REJECTED / INCONCLUSIVE


class PipelineError(ValueError):
    pass


class Blocked(PipelineError):
    """Thieu dieu kien cong (P1): ghi runs.jsonl exit=blocked, KHONG doi trang thai."""


class RecoveryRequired(PipelineError):
    pass


def _h(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _git_commit(root=None):
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=root, timeout=10).stdout.strip() or None
    except Exception:
        return None


# ----------------------------------------------------------------------------- §3.4 so chay
class RunLog:
    """reports/pipeline/runs.jsonl: dong `started` -> lam viec -> luu dau ra -> su kien trang thai -> dong `ended`.
    Co `started` khong `ended` = recovery_required."""

    def __init__(self, store):
        self.store = store
        self.path = store.path("reports", RUNS)
        self.lock = store.path("reports", "pipeline/run.lock")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def rows(self):
        if not self.path.exists():
            return []
        return [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines() if x.strip()]

    def _write(self, row):
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    def pending(self, step=None, class_id=None):
        ended = {r["run_id"] for r in self.rows() if r["event"] == "ended"}
        return [r for r in self.rows() if r["event"] == "started" and r["run_id"] not in ended
                and (step is None or r["step"] == step) and (class_id is None or r.get("class_id") == class_id)]

    def done(self, key):
        """Lan chay ok cung khoa dau vao (moi nhat) hoac None."""
        ok = {r["run_id"]: r for r in self.rows() if r["event"] == "ended" and r["exit"] == "ok"}
        st = [r for r in self.rows() if r["event"] == "started" and r["key"] == key and r["run_id"] in ok]
        return ok[st[-1]["run_id"]] if st else None


# ----------------------------------------------------------------------------- nguon nhap §3.3
class StoredSam3Source:
    """Nguon (a) Hydro tu du doan SAM 3 DA LUU (projects/<p>/preds/<lop>/sam3_*.jsonl). Moi dong mang `input_image_hash`
    -> image_sha256 (prepare_drafts so voi lo — P9). Chi dung tep chay tren khung TRAIN (FID-008 §3.3a)."""

    score_kind = "sam3_iou_pred"

    def __init__(self, files: dict, meta: dict):
        self.files, self.meta = files, meta                          # files {class_id: duong dan .jsonl}

    @staticmethod
    def _v(x):
        return ast.literal_eval(x) if isinstance(x, str) and x[:1] in "{[(" else x

    def drafts(self, batch, classes):
        out = []
        for cid in classes:
            p = self.files.get(cid)
            if not p:
                continue
            lines = Path(p).read_text(encoding="utf-8").splitlines()
            head = json.loads(lines[0])
            for ln in lines[1:]:
                r = json.loads(ln)
                if r.get("image_id") not in batch["images"] or r.get("mask_status") != "valid":
                    continue
                rle = self._v(r["mask_rle"])
                out.append({"image_id": r["image_id"], "image_sha256": r.get("input_image_hash"), "class_id": cid,
                            "box": [float(v) for v in self._v(r["mask_aabb"])], "mask_rle": rle,
                            "score": float(r.get("sam3_iou_score") or 0), "score_kind": self.score_kind,
                            "source_run_id": head.get("run_id")})
        return out, {**self.meta, "source_status": "ready", "proposal_method": "qwen->sam3 (stored)",
                     "evidence_level": "experiment_dev20", "limitations": "du doan luu tu EXP, chi 20 khung DEV TRAIN"}


class StoredStage2Source:
    """Nguon (b) — FID-008 v1.1 §3.9c: du doan model Stage 2 DA LUU (.jsonl, dong dau co the la header {"type": "header"}):
    moi dong {image_id, image_sha256, class_id, box xywh, mask_rle?, score}. `model_id` -> `draft` kiem DRAFTS_ENABLED
    hoac che do thu (trial)."""

    score_kind = "stage2_conf"

    def __init__(self, file, model_id: str, meta: dict):
        self.files, self.model_id = {"*": str(file)}, model_id
        self.meta = {**meta, "model_id": model_id}

    def drafts(self, batch, classes):
        out = []
        for ln in Path(self.files["*"]).read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("type") == "header" or r.get("image_id") not in batch["images"] or r.get("class_id") not in classes:
                continue
            out.append({"image_id": r["image_id"], "image_sha256": r.get("image_sha256"), "class_id": r["class_id"],
                        "box": [float(v) for v in r["box"]], "mask_rle": r.get("mask_rle"), "score": float(r.get("score") or 0),
                        "score_kind": self.score_kind, "source_run_id": self.model_id})
        return out, {**self.meta, "source_status": "ready", "proposal_method": "stage2 model (stored)"}


class StoredRegionSource:
    """Nguon LineVue "tim vung truoc, gan lop sau" — FID-008 v1.2 §3.10c: doc .jsonl do script EXP ghi (region.to_drafts;
    dong dau co the la header). Nhap class `_region` -> CVAT `vung_nghi`. P25: moi dong phai cung `model` voi meta (cau hinh
    da khoa) — khac / thieu -> blocked (khong tu doi model du phong, vd 4B -> 2B nhu b001 RPT-020)."""

    score_kind = "qwen_region"

    def __init__(self, file, meta: dict):
        self.files, self.meta = {"*": str(file)}, dict(meta)

    def drafts(self, batch, classes):
        out, other = [], set()
        for ln in Path(self.files["*"]).read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("type") == "header" or r.get("image_id") not in batch["images"]:
                continue
            if r.get("model") != self.meta.get("model"):
                other.add(str(r.get("model")))
                continue
            out.append({k: r.get(k) for k in ("image_id", "image_sha256", "class_id", "box", "mask_rle", "score", "score_kind",
                                              "source_run_id", "merged_from", "prep_hash", "degraded")})
        if other:
            raise Blocked(f"nguon region: du doan cua model {sorted(other)} khac cau hinh {self.meta.get('model')!r} — "
                          f"khong tu doi model (P25); muon dung model khac -> cau hinh moi + CONFIG_LOCKED")
        n_deg = sum(1 for d in out if d.get("degraded"))
        return out, {**self.meta, "source_status": "ready", "proposal_method": "qwen open question on cable tiles -> SAM 3 on tile",
                     "n_degraded": n_deg}


class EmptySource:
    """Nhanh D (ve tu dau) cua lo do M / D — FID-008 v1.1 §3.9d: khong nhap nao."""

    meta = {k: "none (D: ve tu dau)" for k in stage1.DRAFT_META}

    def drafts(self, batch, classes):
        return [], dict(self.meta)


def split_md(frames: dict, seed: int) -> dict:
    """FID-008 v1.1 §3.9d — chia lo do M / D: GHEP CAP khung tuong duong theo (co / khong loi, lop chinh, so loi, video)
    roi moi cap 1 khung vao M, 1 vao D ngau nhien (seed). frames {image_id: {positive, main_class, n_defects, video}}.
    Tra {M, D, pairs, seed}. Khoa TRUOC khi suy luan model (README EXP-039 §3.3)."""
    import random
    rng = random.Random(seed)
    key = lambda i: (str(frames[i].get("main_class")), frames[i].get("n_defects", 0), str(frames[i].get("video")), i)  # noqa: E731
    pairs, M, D = [], [], []
    for pos in (True, False):                                      # chi ghep TRONG cung tang co / khong loi
        order = sorted((i for i in frames if bool(frames[i].get("positive", False)) == pos), key=key)
        for a, b in zip(order[0::2], order[1::2]):
            m, d = (a, b) if rng.random() < 0.5 else (b, a)
            pairs.append([m, d])
            M.append(m)
            D.append(d)
        if len(order) % 2:                                         # khung le cua tang -> nhanh dang it hon (hoa: ngau nhien)
            arm = M if len(M) < len(D) else D if len(D) < len(M) else (M if rng.random() < 0.5 else D)
            arm.append(order[-1])
    return {"M": sorted(M), "D": sorted(D), "pairs": pairs, "seed": seed}


class LineVueStage0Source:
    """Nguon (c) — FID-008 §3.3c: blocked toi khi W6 co EXP dat + Class Card >= provisional + Gold LineVue. Khong gia nhap."""

    def __init__(self, w6_done=False, n_provisional=0, gold_ready=False):
        self.w6, self.np, self.g = w6_done, n_provisional, gold_ready

    def drafts(self, batch, classes):
        why = [m for ok, m in ((self.w6, "W6 vung nghi -> box chua co EXP"), (self.np > 0, "0 Class Card >= provisional"),
                               (self.g, "chua co Gold LineVue")) if not ok]
        if why:
            raise Blocked("linevue_stage0: " + "; ".join(why))
        raise Blocked("linevue_stage0: chua code chuoi S0 -> W6 -> SAM 3 -> ten (can EXP W6 truoc)")


# ----------------------------------------------------------------------------- pipeline
class Pipeline:
    def __init__(self, store: ProjectStore, statelog: StateLog, cfg: dict, stage2_cfg: dict = None):
        """stage2_cfg = khoi `stage2` da kiem (promotion.load_cfg) — co thi o 16 di qua so ung vien + tran doc (FID-019)."""
        self.store, self.log, self.cfg, self.s2 = store, statelog, cfg, stage2_cfg
        self.runs = RunLog(store)

    def _need_s2(self, step):
        if self.s2 is None:
            raise PipelineError(f"{step}: du an khong co khoi stage2 trong project.yaml (FID-019 §3.5b)")
        return self.s2

    # ---------------------------------------------------------------- khung chay chung §3.4
    def _class_state(self, class_id):
        if class_id is None:
            return None
        dv = self._dv(class_id)
        return self.log.state(class_id, dv)

    def _dv(self, class_id):
        for c in self.cfg["classes"]:
            if c["class_id"] == class_id:
                return c["definition_version"]
        raise PipelineError(f"lop {class_id} khong co trong khai bao")

    def run(self, step, fn, *, class_id=None, inputs=None, by="", recover=False):
        """inputs = dict gia tri / hash dau vao + cau hinh -> khoa lan chay. Cung khoa + lan truoc ok + trang thai lop khong doi
        -> bo qua (P3). started khong ended -> RecoveryRequired tru khi recover=True (danh dau abandoned roi chay lai; module ben
        duoi tu kiem toan ven: save_reviewed khong ghi de noi dung khac, transition idempotent, push tim task trung ten)."""
        key = _h({"project": self.store.project_id, "step": step, "class_id": class_id, "inputs": inputs or {},
                  "pipeline_version": PIPELINE_VERSION})
        try:
            lock = _Lock(self.runs.lock, timeout=2.0)                 # P8: 2 lenh cung luc -> lenh sau bao ban
            lock.__enter__()
        except StoreError as e:
            raise PipelineError(f"pipeline dang ban (lenh khac dang chay): {e}") from e
        try:
            return self._run_locked(step, fn, class_id, inputs, by, recover, key)
        finally:
            lock.__exit__()

    def _run_locked(self, step, fn, class_id, inputs, by, recover, key):
        if True:
            prev = self.runs.done(key)
            if prev is not None and prev.get("state_after") == self._class_state(class_id):
                self.runs._write({"event": "skipped", "run_id": uuid.uuid4().hex, "step": step, "class_id": class_id,
                                  "key": key, "same_as": prev["run_id"], "at": _now(), "by": by})
                return {"skipped": True, "same_as": prev["run_id"], "result": prev.get("result")}
            pend = self.runs.pending(step, class_id)
            if pend:
                if not recover:
                    raise RecoveryRequired(f"{step} / {class_id}: lan chay {pend[-1]['run_id']} co started khong ended — "
                                           f"kiem dau ra roi chay lai voi recover=True")
                for p in pend:
                    self.runs._write({"event": "ended", "run_id": p["run_id"], "exit": "abandoned", "at": _now(),
                                      "reason": "recovery: chay lai, khong coi la thanh cong"})
            rid = uuid.uuid4().hex
            self.runs._write({"event": "started", "run_id": rid, "step": step, "class_id": class_id, "key": key,
                              "inputs": inputs or {}, "state_before": self._class_state(class_id), "by": by, "at": _now(),
                              "git_commit": _git_commit(), "pipeline_version": PIPELINE_VERSION})
        try:
            res = fn()
        except Blocked as e:
            self.runs._write({"event": "ended", "run_id": rid, "exit": "blocked", "reason": str(e), "at": _now()})
            raise
        except Exception as e:
            self.runs._write({"event": "ended", "run_id": rid, "exit": "error", "reason": f"{type(e).__name__}: {e}", "at": _now()})
            raise
        outs = {str(p): sha256_file(p) for p in (res or {}).get("_outputs", []) if Path(p).exists()}
        self.runs._write({"event": "ended", "run_id": rid, "exit": "ok", "outputs": outs, "at": _now(),
                          "state_after": self._class_state(class_id),
                          "result": {k: v for k, v in (res or {}).items() if not k.startswith("_")}})
        return {"skipped": False, "run_id": rid, **{k: v for k, v in (res or {}).items() if not k.startswith("_")}}

    @staticmethod
    def _need_person(by, reason="x"):
        if not str(by or "").strip() or not str(reason or "").strip():
            raise PipelineError("buoc can nguoi: thieu --by hoac ly do (P2)")

    # ---------------------------------------------------------------- buoc
    def init(self, by):
        self._need_person(by)
        return self.run("init", lambda: {"defined": len(self.log.define_all(by))}, inputs={"cfg": _h(self.cfg)}, by=by)

    def decide(self, class_id, decision, by, reason, basis, evaluation_id):
        self._need_person(by, reason)

        def f():
            if self._class_state(class_id) not in ("SCORED",) + STAGE1_STATES:
                raise Blocked(f"decide: lop {class_id} o {self._class_state(class_id)}, can SCORED")
            decide.record(self.log, class_id, self._dv(class_id), decision, by, reason, basis, evaluation_id)
            return {"decision": decision}
        return self.run("decide", f, class_id=class_id, inputs={"d": decision, "e": evaluation_id}, by=by)

    def batch(self, batch_id, images, protected, by, unit_roles=None):
        def f():
            modes = stage1.gate(self.log, self.cfg["classes"])
            if not any(m != "blocked" for m in modes.values()):
                raise Blocked("batch: chua lop nao co quyet dinh o 5 (YES / NO)")
            man = stage1.check_batch(batch_id, images, protected, unit_roles)
            rel = f"batches/{batch_id}.json"
            if self.store.path("data", rel).exists() and self.store.read_json("data", rel)["images"] != man["images"]:
                raise PipelineError(f"lo {batch_id} da co voi anh khac — dat batch_id moi (khong ghi de)")
            p = self.store.write_json("data", rel, man)
            return {"manifest_hash": man["manifest_hash"], "n_images": len(man["images"]), "_outputs": [p]}
        return self.run("batch", f, inputs={"batch_id": batch_id, "images": _h(images), "protected": _h(
            {k: sorted(v) if isinstance(v, (set, list)) else v for k, v in protected.items()})}, by=by)

    def _batch(self, batch_id):
        rel = f"batches/{batch_id}.json"
        if not self.store.path("data", rel).exists():
            raise Blocked(f"chua co lo {batch_id} (chay batch truoc)")
        return {k: v for k, v in self.store.read_json("data", rel).items() if k != "project_id"}

    def _enabled(self, class_id, model_id):
        return any(e.get("to") == "DRAFTS_ENABLED" and e.get("for_class_id") == class_id and e.get("model_id") == model_id
                   for e in self.log.events)

    def draft(self, batch_id, source, by, *, inject_rate=0.0, seed=0, sizes=None, trial=False, reason="", inject_kinds=None):
        """v1.1 §3.9c: nguon model Stage 2 (co `model_id`) chi chay cho lop da DRAFTS_ENABLED, hoac trial=True + nguoi + ly do
        (nhap mang co `trial`; khong vao kho nhan, khong doi trang thai lop). §3.9e: inject_kinds = cac kieu nhap cai sai."""
        mid = getattr(source, "model_id", None)
        if trial:
            self._need_person(by, reason)
        if inject_rate and isinstance(source, StoredRegionSource):          # v1.2 §3.10d: cai sai tat mac dinh tren du lieu khach
            self._need_person(by, reason)

        def f():
            b = self._batch(batch_id)
            modes = stage1.gate(self.log, self.cfg["classes"])
            cls = [c for c, m in modes.items() if m == "drafts"]
            if not cls:
                raise Blocked("draft: khong lop nao o che do nhap")
            if mid and not trial:
                off = [c for c in cls if not self._enabled(c, mid)]
                if off:
                    raise Blocked(f"draft: model {mid} chua enable cho {off} — chi chay che do thu (trial + --by + ly do)")
            pv = (getattr(source, "meta", None) or {}).get("provenance")
            if pv:                                                   # FID-019 §3.7: thieu truong -> tu choi dung artefact
                try:
                    provenance.load(pv, "draft_source")
                except (provenance.ProvenanceError, OSError, ValueError) as e:
                    raise Blocked(f"draft: provenance nguon nhap khong dung duoc ({e})") from e
            raw, meta = source.drafts(b, cls)
            dv = {c["class_id"]: c["definition_version"] for c in self.cfg["classes"]}
            out = stage1.prepare_drafts(b, raw, modes, meta, dv)
            nat = [dict(x, trial=True) for x in out["drafts"]] if trial else out["drafts"]
            has = {x["image_id"] for x in nat}
            d = stage1.inject_errors(nat, inject_rate, seed, sizes or {}, kinds=tuple(inject_kinds or ("shift",)),
                                     classes={c: dv[c] for c in cls},
                                     negatives={i: s for i, s in b["images"].items() if i not in has}) if inject_rate else nat
            p = self.store.write_json("data", f"drafts/{batch_id}.json",
                                      {"drafts": d, "dropped": out["dropped"], "meta": meta, "inject_rate": inject_rate, "seed": seed,
                                       "inject_kinds": list(inject_kinds or ("shift",)), "n_injected": sum(x["injected_error"] for x in d),
                                       "trial": bool(trial), "trial_by": by if trial else None, "trial_reason": reason if trial else None,
                                       "model_id": mid})
            return {"n_drafts": len(d), "n_injected": sum(x["injected_error"] for x in d), "trial": bool(trial), "_outputs": [p]}
        spec = {"type": type(source).__name__, "meta": getattr(source, "meta", None),          # khoa gom ca NOI DUNG tep nguon (P3)
                "files": {k: (v, sha256_file(v) if Path(v).exists() else None) for k, v in (getattr(source, "files", None) or {}).items()}}
        return self.run("draft", f, inputs={"batch_id": batch_id, "src": _h(spec), "rate": inject_rate, "seed": seed, "trial": bool(trial),
                                            "kinds": list(inject_kinds or ("shift",))}, by=by)

    def _drafts(self, batch_id):
        rel = f"drafts/{batch_id}.json"
        if not self.store.path("data", rel).exists():
            raise Blocked(f"chua co nhap lo {batch_id} (chay draft truoc)")
        return self.store.read_json("data", rel)["drafts"]

    def task_name(self, batch_id):
        return f"{self.store.project_id}-{batch_id}"

    def _canary(self, batch_id):
        return {i for i, d in batch_select.ledger(self.store).items() if "canary" in d["roles"] and d.get("batch_id") == batch_id}

    def push(self, batch_id, client, image_paths: dict, by, classes=None, blind=()):
        """image_paths {image_id: duong dan}. Ten task <project>-<batch>; co task trung ten -> dung lai (chong tao trung khi timeout).
        classes = pham vi lop cua lo (mac dinh moi lop du an; pilot 1 lop — Q1 = A); checklist chi gom cac lop nay.
        FID-019 §3.4: anh `blind` + canary cua lo (so vai tro) day KHONG nhap (ve mu); nhap cua ung vien SHADOW -> blocked."""
        blind = set(blind or ()) | self._canary(batch_id)

        def f():
            b, d = self._batch(batch_id), self._drafts(batch_id)
            mid = self.store.read_json("data", f"drafts/{batch_id}.json").get("model_id")
            if mid and promotion.is_shadow(self.store, mid):
                raise Blocked(f"push: nhap cua ung vien SHADOW {mid} — chi luu so, khong hien cho nguoi (QD 149)")
            d = [x for x in d if x["image_id"] not in blind]
            order = sorted(b["images"])
            frame_of = {i: k for k, i in enumerate(order)}
            name = self.task_name(batch_id)
            found = [t for t in client.tasks.list() if getattr(t, "name", None) == name]
            allc = [c["class_id"] for c in self.cfg["classes"]]
            cls = list(classes) if classes else allc
            if set(cls) - set(allc):
                raise PipelineError(f"lop ngoai du an: {sorted(set(cls) - set(allc))}")
            d = [x for x in d if x["class_id"] in cls or x["class_id"] == stage1.REGION]     # v1.2: nhap khong lop di theo lo
            if any(x["class_id"] == stage1.REGION and not x.get("injected_error") for x in d):   # v1.2 §3.10d cong GP5
                ch = self.store.read_json("data", f"drafts/{batch_id}.json")["meta"].get("config_hash")
                ok = data_roles.gate_allows_push(self.log, ch)
                if not ok["ok"]:
                    raise Blocked(f"push: nhap tim vung bi cong GP5 chan ({ok['why']}) — chi tao task ve tu dau (nguon rong)")
            if found:
                rec = {"task_id": found[0].id, "reused": True}
            else:
                rec = {**stage1.push_task(client, name, [image_paths[i] for i in order], cls, stage1.cvat_shapes(d, frame_of)),
                       "reused": False}
            rec.update(task_name=name, frame_of=frame_of, classes=cls)
            if blind:
                rec["blind"] = sorted(blind)
            p = self.store.write_json("reports", f"pipeline/cvat/{batch_id}.json", rec)
            return {"task_id": rec["task_id"], "reused": rec["reused"], "n_blind": len(blind), "_outputs": [p]}
        return self.run("push", f, inputs={"batch_id": batch_id, "drafts": self._sha("data", f"drafts/{batch_id}.json"),
                                           "classes": sorted(classes or []), "blind": sorted(blind)}, by=by)

    def _sha(self, kind, rel):
        p = self.store.path(kind, rel)
        return sha256_file(p) if p.exists() else None

    def pull(self, batch_id, client, sizes: dict, by, timing=None, recover=False):
        def f():
            b, d = self._batch(batch_id), self._drafts(batch_id)
            rel = f"pipeline/cvat/{batch_id}.json"
            if not self.store.path("reports", rel).exists():
                raise Blocked(f"chua push lo {batch_id}")
            rec = self.store.read_json("reports", rel)
            got = stage1.pull_task(client, rec["task_id"])
            image_of = {v: k for k, v in rec["frame_of"].items()}
            dv = {c["class_id"]: c["definition_version"] for c in self.cfg["classes"]}
            d = [x for x in d if (x["class_id"] in rec["classes"] or x["class_id"] == stage1.REGION)
                 and x["image_id"] not in set(rec.get("blind", []))]               # anh ve mu: nhap khong len CVAT -> khong 'deleted'
            out = stage1.from_cvat(b, d, got["shapes"], image_of, sizes, dv, by)
            cl = stage1.Checklist(list(b["images"]), rec["classes"])
            cl.from_tags(got["tags"], image_of, by)
            ops = stage1.classify_ops(d, out["labels"], rec["classes"])
            labels = [dict(l, origin="pipeline", label_revision=0) for l in out["labels"]]
            r = stage1.save_reviewed(self.store, b, labels, cl, ops=ops, timing=timing)
            return {"labels": r["labels"], "deleted": len(out["deleted"]), "reused": r["reused"], "_outputs": [r["path"]]}
        return self.run("pull", f, inputs={"batch_id": batch_id, "drafts": self._sha("data", f"drafts/{batch_id}.json")}, by=by,
                        recover=recover)

    def import_expert(self, name, labels, by, reason):
        """Q8 (QD 63): nhan chuyen gia co san -> origin = expert_import (KHONG goi la nguoi sua nhap)."""
        self._need_person(by, reason)

        def f():
            labs = [dict(l, origin="expert_import", review_status="reviewed", label_revision=l.get("label_revision", 0),
                         project_id=self.store.project_id) for l in labels]
            rel = f"{EXPERT_DIR}/{name}.json"
            if self.store.path("data", rel).exists():
                raise PipelineError(f"{rel} da co — khong ghi de")
            p = self.store.write_json("data", rel, {"labels": labs, "by": by, "reason": reason, "origin": "expert_import"})
            return {"labels": len(labs), "_outputs": [p]}
        return self.run("import_expert", f, inputs={"name": name, "labels": _h(labels)}, by=by)

    def _pipeline_covered(self):
        """(image_id, class_id) da qua nguoi duyet trong Stage 1 (checklist co / khong vat) — v1.1 §3.9f."""
        d = self.store.path("data", stage1.REVIEWED_DIR)
        cov = set()
        for p in sorted(d.glob("*.json")) if d.exists() else []:
            for k, v in self.store.read_json("data", f"{stage1.REVIEWED_DIR}/{p.name}").get("checklist", {}).items():
                if v.get("status") in ("object_present", "no_object_confirmed"):
                    cov.add(tuple(k.split("|", 1)))
        return cov

    def labels(self):
        """Nhan da duyet (origin pipeline) + nhap chuyen gia (expert_import), tach nguon. v1.1 §3.9f: khung + lop da qua
        nguoi duyet pipeline -> bo nhan expert_import cung khung cung lop; khung excluded_from_train -> bo khoi moi nguon."""
        pipe, clean = stage1.load_reviewed(self.store)
        pipe = [dict(l, origin=l.get("origin", "pipeline")) for l in pipe]
        d = self.store.path("data", EXPERT_DIR)
        exp = []
        for p in sorted(d.glob("*.json")) if d.exists() else []:
            exp += self.store.read_json("data", f"{EXPERT_DIR}/{p.name}")["labels"]
        cov = self._pipeline_covered()
        exp = [l for l in exp if (l["image_id"], l["class_id"]) not in cov]
        ex = self.excluded()
        return [l for l in pipe + exp if l["image_id"] not in ex], [i for i in clean if i not in ex]

    # ---------------------------------------------------------------- v1.1 §3.9f khung loai khoi train (append-only)
    def _excl_rows(self):
        return self.store.read_json("data", EXCLUDED_REL)["entries"] if self.store.path("data", EXCLUDED_REL).exists() else []

    def excluded(self):
        last = {}
        for r in self._excl_rows():
            last[r["image_id"]] = r["action"]
        return {i for i, a in last.items() if a == "exclude"}

    def _excl(self, image_id, action, by, reason):
        self._need_person(by, reason)

        def f():
            rows = self._excl_rows() + [{"image_id": image_id, "action": action, "by": by, "reason": reason, "at": _now()}]
            p = self.store.write_json("data", EXCLUDED_REL, {"entries": rows})
            return {"excluded": sorted(self.excluded()), "_outputs": [p]}
        return self.run(action, f, inputs={"image_id": image_id, "reason": reason, "n": len(self._excl_rows())}, by=by)

    def exclude(self, image_id, by, reason):
        """Loai khung khoi train (vd bat dong nguoi <-> chuyen gia cho phan xu — QD 73)."""
        return self._excl(image_id, "exclude", by, reason)

    def release(self, image_id, by, reason):
        """Go khung khoi danh sach loai (sau khi phan xu, ghi nhan sua revision moi)."""
        return self._excl(image_id, "release", by, reason)

    # ---------------------------------------------------------------- v1.2 §3.10a vai tro du lieu + khoa cau hinh
    def _roles_step(self, step, fn, by, reason, inputs):
        self._need_person(by, reason)

        def f():
            try:
                return fn()
            except data_roles.RolesError as e:
                raise Blocked(f"{step}: {e}") from e
        return self.run(step, f, inputs=inputs, by=by)

    def set_roles(self, role, gold_version, images, units, by, reason, *, split_version, forbid_units=()):
        return self._roles_step("roles", lambda: {"event": data_roles.set_roles(
            self.log, role, gold_version, images, units, by, reason, split_version=split_version,
            forbid_units=forbid_units)["hash"], "n_images": len(images)}, by, reason,
            {"role": role, "gold_version": gold_version, "images": _h(images), "forbid": _h(sorted(forbid_units))})

    def lock_config(self, config, gate, gold_version, by, reason):
        return self._roles_step("lock", lambda: {"config_hash": data_roles.lock_config(self.log, config, gate, gold_version, by,
                                                                                       reason)},
                                by, reason, {"config": _h(config), "gate": _h(gate), "gold_version": gold_version})

    def record_gate(self, config_hash, gate_result, gold_role, gold_version, by, reason, pilot=False):
        return self._roles_step("gate", lambda: {"event": data_roles.record_gate(
            self.log, config_hash, gate_result, gold_role, gold_version, by, reason, pilot=pilot)["hash"],
            "outcome": gate_result.get("outcome")}, by, reason,
            {"config": config_hash, "gate": _h(gate_result), "gold": gold_version, "pilot": pilot})

    def downgrade(self, gold_version, by, reason):
        return self._roles_step("downgrade", lambda: {"event": data_roles.downgrade(self.log, gold_version, by, reason)["hash"]},
                                by, reason, {"gold_version": gold_version, "reason": reason})

    CANCEL_DIRS = (("models", "stage2/runs"), ("cache", "stage2"))      # chi xoa dau ra TAM trong cac thu muc nay

    def cancel(self, run_id, by, reason, delete=(), logs=()):
        """v1.2 §3.10g (QD 82 / 83): huy lan chay `started` khong `ended` (vd train bi dung giua chung). Ghi `ended`
        exit=cancelled + nguoi + ly do + log goc + danh sach tep da xoa (duong dan + sha256); KHONG su kien trang thai.
        delete = thu muc dau ra tam (tuong doi trong du an, chi trong CANCEL_DIRS); log khong bao gio xoa."""
        self._need_person(by, reason)
        rows = self.runs.rows()
        st = [r for r in rows if r["event"] == "started" and str(r["run_id"]).startswith(str(run_id))]
        if len(st) != 1:
            raise PipelineError(f"cancel: run_id {run_id!r} khop {len(st)} lan chay started (can dung 1)")
        rid = st[0]["run_id"]
        if any(r["event"] == "ended" and r["run_id"] == rid for r in rows):
            raise PipelineError(f"cancel: lan chay {rid} da ended — khong huy duoc")
        targets = []
        for d in delete:
            p = self.store.check(self.store.root / d)
            if not any(p.is_relative_to(self.store.path(k, sub)) for k, sub in self.CANCEL_DIRS):
                raise PipelineError(f"cancel: chi xoa dau ra tam trong {self.CANCEL_DIRS}, khong xoa {d}")
            if p.exists():
                targets.append(p)
        removed = []
        for p in targets:
            files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
            removed += [{"path": str(f.relative_to(self.store.root)), "sha256": sha256_file(f), "bytes": f.stat().st_size}
                        for f in files]
        for p in targets:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
        self.runs._write({"event": "ended", "run_id": rid, "exit": "cancelled", "by": by, "reason": reason, "at": _now(),
                          "logs": [str(x) for x in logs], "deleted": removed})
        return {"run_id": rid, "step": st[0]["step"], "deleted_files": len(removed)}

    def run_outcomes(self):
        """§3.10g: tach ket qua lan chay — completed / blocked / failed / cancelled (+ abandoned = chay lai sau phuc hoi)."""
        m = {"ok": "completed", "blocked": "blocked", "error": "failed", "cancelled": "cancelled", "abandoned": "abandoned"}
        out = {v: 0 for v in m.values()}
        for r in self.runs.rows():
            if r["event"] == "ended":
                out[m.get(r.get("exit"), "failed")] += 1
        return out

    def enough(self, class_id, by, reason, basis):
        self._need_person(by, reason)

        def f():
            if self._class_state(class_id) not in STAGE1_STATES:
                raise Blocked(f"enough: lop {class_id} o {self._class_state(class_id)}, can Stage 1")
            labs, clean = self.labels()
            rep = stage1.enough_report([l for l in labs if l["class_id"] == class_id], clean)
            if class_id not in rep["classes"]:
                raise Blocked(f"enough: lop {class_id} chua co nhan nao")
            stage1.record_enough(self.store, self.log, class_id, self._dv(class_id), rep, by, reason, basis)
            return {"report": rep["classes"][class_id]}
        return self.run("enough", f, class_id=class_id, inputs={"reason": reason}, by=by)

    def train(self, adapter, *, images, protected, buffer_frames, pretrain, family, seed, config, by, client_project):
        def f():
            labs, _ = self.labels()
            if not any(self._class_state(c["class_id"]) == "ENOUGH_LABELS" for c in self.cfg["classes"]):
                raise Blocked("train: khong lop nao o ENOUGH_LABELS")
            ex = self.excluded()                                                   # v1.1 §3.9f
            man = stage2.build_manifest(self.store, self.log, labs, {k: v for k, v in images.items() if k not in ex}, protected,
                                        buffer_frames=buffer_frames)
            r = stage2.train(self.store, self.log, man["manifest_hash"], adapter, pretrain=pretrain, client_project=client_project,
                             family=family, seed=seed, config=config, by=by)
            used = set(man["manifest"]["box_branch"]["annotations"])
            rev = sorted(f"{l['annotation_id']}#r{l.get('label_revision', 0)}" for l in labs if l["annotation_id"] in used)
            origins = sorted({l.get("origin", "pipeline") for l in labs if l["annotation_id"] in used})
            p = self.store.write_json("models", f"stage2/{family}/{r['model_id'].rsplit('/', 1)[-1]}/trained_labels.json",
                                      {"label_revisions": rev, "origins": origins})
            return {"model_id": r["model_id"], "moved_to_stage2": r["moved_to_stage2"], "origins": origins,
                    "_outputs": [r["record"], p]}
        return self.run("train", f, inputs={"family": family, "seed": seed, "config": _h(config)}, by=by)

    def _model_record(self, model_id):
        try:
            _, fam, ver = model_id.split("/")
        except (AttributeError, ValueError):
            return None
        rel = f"stage2/{fam}/{ver}/record.json"
        return self.store.read_json("models", rel) if self.store.path("models", rel).exists() else None

    def import_model(self, *, exp_id, family, weights: dict, record: dict, trained_on: str, by, reason):
        """v1.1 §3.9a (QD 70): nhap model DA TRAIN o thi nghiem vao so (khong train lai). Ghi record cung khuon stage2.train
        + origin = experiment, exp_id, trained_on; hash trong so TAI CHO (khong chep tep). Lop ENOUGH_LABELS -> STAGE2.
        Quyet dinh keep sau do van qua cong pipeline (nguoi xac nhan)."""
        self._need_person(by, reason)
        if not str(trained_on or "").strip():
            raise PipelineError("import_model: thieu trained_on (model hoc tren nhan nao)")
        miss = [k for k in ("conf_threshold", "seed", "config") if record.get(k) is None]
        if miss:
            raise PipelineError(f"import_model: record thieu {miss}")

        def f():
            w = {}
            for name, p in sorted(weights.items()):
                if not Path(p).exists():
                    raise Blocked(f"import_model: thieu tep trong so {name}: {p}")
                w[name] = {"path": str(p), "sha256": sha256_file(p)}
            elig = [c for c in self.cfg["classes"] if self._class_state(c["class_id"]) == "ENOUGH_LABELS"]
            if not elig:
                raise Blocked("import_model: khong lop nao o ENOUGH_LABELS")
            base, k = f"stage2/{family}", 1
            while self.store.path("models", f"{base}/v{k}/record.json").exists():
                k += 1
            model_id = f"{self.store.project_id}/{family}/v{k}"
            rec = {**record, "model_id": model_id, "family": family, "version": k, "origin": "experiment", "exp_id": exp_id,
                   "trained_on": trained_on, "weights": w, "weights_sha256": _h({n: v["sha256"] for n, v in w.items()}),
                   "config_hash": _h(record["config"]), "imported_by": by, "import_reason": reason, "imported_at": _now(),
                   "classes": [{"class_id": c["class_id"], "definition_version": c["definition_version"]} for c in elig]}
            rp = self.store.write_json("models", f"{base}/v{k}/record.json", rec)
            moved = []
            for c in elig:
                cid, dv = c["class_id"], c["definition_version"]
                ev = self.store.write_json("models", f"{base}/v{k}/class_{cid}.json", {"model_id": model_id, "record_sha256": sha256_file(rp)},
                                           class_id=cid, definition_version=dv)
                self.log.transition(cid, dv, "STAGE2", by, reason=f"import_model {model_id} ({exp_id})", evidence=[ev])
                moved.append(cid)
            return {"model_id": model_id, "moved_to_stage2": moved, "_outputs": [rp]}
        return self.run("import_model", f, inputs={"exp": exp_id, "family": family, "record": _h(record),
                                                   "weights": {n: (str(p), Path(p).stat().st_size if Path(p).exists() else None)
                                                               for n, p in sorted(weights.items())}}, by=by)

    def keep(self, *, cfg, frames, candidate, current, class_groups, reason, by, n_boot=2000, scope=None, claim=None,
             purpose=None, gold_role=None, gold_version=None, config_hash=None):
        """Danh gia (evaluate_keep) roi NGUOI xac nhan ghi (record_keep). Theo lop < 5 don vi -> INSUFFICIENT (stage2.MIN_GROUPS).
        v1.1: su kien ghi model_origin (pipeline / experiment) + keep_scope / model_quality_claim (vd pipeline_pilot /
        development_evidence_only) de khong doc nham thanh duyet model san xuat.
        v1.2 §3.10a (P28): purpose = keep_candidate (chi gold_dev) | final_evaluate (chi gold_final, mot lan / cau hinh khoa);
        sai -> blocked; final_evaluate ghi GOLD_FINAL_SCORED (moi lan cham deu ghi).
        FID-019 (du an co khoi stage2): cong lay tu project.yaml (cfg truyen vao phai trung hoac rong), ung vien phai co trong so
        ung vien, mot lan doc / ung vien, het tran -> MAX_READS_REACHED + blocked (promotion.evaluate)."""
        self._need_person(by, reason)
        if self.s2 is not None and cfg and any(cfg.get(k) != self.s2[k] for k in stage2.REQUIRED_CFG):
            raise PipelineError(f"keep: cong khoa trong project.yaml stage2 ({ {k: self.s2[k] for k in stage2.REQUIRED_CFG} }) — "
                                f"khong doi qua tham so")

        def f():
            gold_use = None
            if purpose is not None:
                try:
                    gold_use = data_roles.check_gold_use(self.log, purpose, gold_role, gold_version, config_hash=config_hash)
                except data_roles.RolesError as e:
                    raise Blocked(f"keep: {e}") from e
            if self.s2 is not None:
                try:
                    res = promotion.evaluate(self.store, self.log, self.s2, candidate=candidate, current=current, frames=frames,
                                             class_groups=class_groups, reason=reason, by=by, n_boot=n_boot)
                except promotion.PromotionError as e:
                    raise Blocked(f"keep: {e}") from e
            else:
                res = stage2.evaluate_keep(self.store, cfg=cfg, frames=frames, candidate=candidate, current=current,
                                           class_groups=class_groups, reason=reason, n_boot=n_boot)
            rec = self._model_record(candidate["model_id"]) or {}
            extra = {"model_origin": rec.get("origin", "pipeline"), "keep_scope": scope, "model_quality_claim": claim,
                     "keep_purpose": purpose, "gold_role": gold_role, "gold_version": gold_version,
                     "gold_label": (gold_use or {}).get("label")}
            ev = stage2.record_keep(self.store, self.log, res, by, extra=extra)
            if purpose == "final_evaluate":
                data_roles.record_final_scored(self.log, gold_version, config_hash, ev["hash"], by, reason)
            out = {"outcome": res["outcome"], "classes": {k: v.get("status") for k, v in res.get("classes", {}).items()},
                   "event": ev["hash"], "model_origin": extra["model_origin"]}
            if self.s2 is not None:                                    # FID-019 §3.5b ba trang thai (lop: chua bat lop nao)
                st = promotion.statuses(res, pipeline_ok=res["outcome"] != "NO_VALID_BASELINE")
                out.update(candidate_model_status=st["candidate_model_status"], class_enablement=st["class_enablement"],
                           not_validated_for_class=st["not_validated_for_class"])
            return out
        return self.run("keep", f, inputs={"candidate": candidate["model_id"], "reason": reason, "scope": scope}, by=by)

    def enable(self, class_id, model_id, timing: dict, by, reason):
        """Bat nguon nhap (b) cho MOT lop: lop STAGE2 + model co MODEL_KEPT origin pipeline + do thoi gian FID-006 dung lop."""
        self._need_person(by, reason)

        def f():
            dv = self._dv(class_id)
            kept = [e for e in self.log.events if e.get("to") == "MODEL_KEPT" and e.get("model_id") == model_id
                    and e.get("origin", "pipeline") == "pipeline"]
            if not kept:
                raise Blocked(f"enable: {model_id} chua co MODEL_KEPT qua pipeline (su kien experiment khong mo cong)")
            ev_keep = kept[-1].get("evidence") or []                                  # v1.1 §3.9c: khong bat lop INSUFFICIENT
            if ev_keep:
                res = json.loads((self.store.root / ev_keep[0]["path"]).read_text(encoding="utf-8"))
                if res.get("classes", {}).get(class_id, {}).get("status") == "INSUFFICIENT_CLASS_EVIDENCE":
                    raise Blocked(f"enable: lop {class_id} INSUFFICIENT_CLASS_EVIDENCE o quyet dinh keep — khong bat (QD 72)")
            if not stage2.drafts_enabled(self.log, class_id, dv, timing):
                raise Blocked(f"enable: lop {class_id} can STAGE2 + do thoi gian 'faster_same_quality' cho dung lop")
            # class_id = None: su kien phu KHONG phai chuyen trang thai lop (StateLog.state doc moi su kien co class_id)
            ev = self.log._append({"class_id": None, "definition_version": None, "for_class_id": class_id, "for_definition_version": dv,
                                   "from": None, "to": "DRAFTS_ENABLED", "kind": "DRAFTS_ENABLED", "origin": "pipeline",
                                   "model_id": model_id, "by": by,
                                   "reason": reason, "timing": timing})
            return {"event": ev["hash"]}
        return self.run("enable", f, class_id=class_id, inputs={"model": model_id, "timing": _h(timing)}, by=by)

    def import_experiment(self, exp_id, kind, payload: dict, by, reason):
        """Q7: ket qua lich su tu EXP -> su kien origin = experiment. KHONG phai MODEL_* (khong mo cong nao)."""
        self._need_person(by, reason)

        def f():
            p = self.store.write_json("reports", f"pipeline/experiment/{exp_id}_{kind}.json", payload)
            ev = self.log._append({"class_id": None, "definition_version": None, "from": None, "to": f"EXPERIMENT_{kind}",
                                   "kind": "EXPERIMENT_IMPORT", "origin": "experiment", "exp_id": exp_id, "by": by, "reason": reason,
                                   "evidence": [{"path": str(p.relative_to(self.store.root)).replace("\\", "/"), "sha256": sha256_file(p)}]})
            return {"event": ev["hash"], "_outputs": [p]}
        return self.run("import_experiment", f, inputs={"exp": exp_id, "kind": kind, "payload": _h(payload)}, by=by)

    # ---------------------------------------------------------------- FID-019 v1.1 §3.4 / §3.6 / §3.7 (LineVue, khoi stage2)
    def select(self, batch_id, rows, images, protected, *, round_no, seed, excluded_ids, train_count_by_video, by,
               targeted=None, reserve_n=0, unit_roles=None):
        """Chon lo Stage 1 (batch_select: vong 1 ngau nhien phan tang video, targeted <= 30 % tu vong 2, canary) -> so vai tro
        -> `batch` (check_batch chan gold / test). rows = manifest; images {image_id: {sha256, split, units}} cho check_batch."""
        cb = self._need_s2("select")["batch"]

        def f():
            try:
                sel = batch_select.select_batch(rows, round_no=round_no, n=cb["size"], n_canary=cb["canary_per_batch"], seed=seed,
                                                excluded_ids=excluded_ids, train_count_by_video=train_count_by_video,
                                                targeted=targeted, targeted_max_frac=cb["targeted_max_frac"], reserve_n=reserve_n)
            except batch_select.BatchError as e:
                raise Blocked(f"select: {e}") from e
            ids = {x["image_id"] for x in sel["batch"]}
            have = {i for i, d in batch_select.ledger(self.store).items() if d.get("batch_id") == batch_id and "batch" in d["roles"]}
            if have and have != ids:                                    # ghi so do dang -> nguoi kiem, khong tu sua
                raise PipelineError(f"select: so vai tro co lo {batch_id} voi {len(have)} anh khac lua chon — kiem so roi dat batch_id moi")
            if not have:
                batch_select.record_batch(self.store, batch_id, sel, by)
            p = self.store.write_json("data", f"batches/{batch_id}.selection.json", sel)
            return {"n": len(sel["batch"]), "n_canary": sum(1 for x in sel["batch"] if x.get("canary")),
                    "n_targeted": sel["n_targeted"], "videos": sel["videos"], "_outputs": [p]}
        r = self.run("select", f, inputs={"batch_id": batch_id, "rows": _h(rows), "round": round_no, "seed": seed,
                                          "excluded": _h(sorted(excluded_ids)), "targeted": _h(targeted or []), "reserve": reserve_n},
                     by=by)
        chosen = self.store.read_json("data", f"batches/{batch_id}.selection.json")["batch"]
        miss = [x["image_id"] for x in chosen if x["image_id"] not in images]
        if miss:
            raise PipelineError(f"select: thieu thong tin anh (sha256 / split / units) cho {miss[:5]}")
        b = self.batch(batch_id, {x["image_id"]: images[x["image_id"]] for x in chosen}, protected, by, unit_roles)
        return {**r, "batch": b}

    def register(self, model_id, *, hypothesis, detector_version, classifier_version, prov: dict, by):
        """Dang ky ung vien TRUOC khi doc gold + ghi provenance.json cua model (thieu truong -> tu choi). Tran het -> shadow."""
        s2 = self._need_s2("register")
        self._need_person(by, hypothesis)

        def f():
            rec = self._model_record(model_id)
            if rec is None:
                raise Blocked(f"register: chua co record model {model_id} (train / import_model truoc)")
            if prov.get("model_id") != model_id or prov.get("weights_sha256") != rec.get("weights_sha256"):
                raise Blocked("register: provenance khong khop model (model_id / weights_sha256)")
            if prov.get("detector_version") != detector_version:
                raise Blocked("register: provenance detector_version khac tham so")
            _, fam, ver = model_id.split("/")
            try:
                p = provenance.write(self.store.path("models", f"stage2/{fam}/{ver}/provenance.json"),
                                     provenance.build("model", **{k: v for k, v in prov.items() if k != "kind"}))
                status = promotion.register(self.store, self.log, s2, model_id=model_id, hypothesis=hypothesis,
                                            detector_version=detector_version, classifier_version=classifier_version, by=by)
            except (provenance.ProvenanceError, promotion.PromotionError) as e:
                raise Blocked(f"register: {e}") from e
            return {"model_id": model_id, "status": status, "_outputs": [p]}
        return self.run("register", f, inputs={"model": model_id, "hyp": hypothesis, "prov": _h(prov)}, by=by)

    def rollback(self, by, reason):
        """Tra active_model ve model giu truoc (su kien MODEL_ROLLBACK; khong xoa model, khong dong nhan nguoi da duyet)."""
        self._need_person(by, reason)

        def f():
            try:
                return promotion.rollback(self.log, by, reason)
            except promotion.PromotionError as e:
                raise Blocked(str(e)) from e
        return self.run("rollback", f, inputs={"active": stage2.active_model(self.log), "n_events": len(self.log.events),
                                               "reason": reason}, by=by)

    def _monitor_rows(self):
        p = self.store.path("reports", MONITOR_LOG)
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []

    def monitor(self, batch_id, per_image, by, safety_flags=None):
        """§3.6: so lo (batch_stats) noi vao so giam sat + drift so lo dau + safety trigger. Cung lo hai lan -> loi (khong ghi de)."""
        cm = self._need_s2("monitor")["monitor"]

        def f():
            rows = self._monitor_rows()
            if any(r["batch_id"] == batch_id for r in rows):
                raise PipelineError(f"monitor: lo {batch_id} da ghi so giam sat — khong ghi de")
            try:
                s = monitor.batch_stats(per_image)
                saf = monitor.safety(safety_flags or {})
                dr = monitor.drift([r["stats"] for r in rows] + [s], cm)
            except monitor.MonitorError as e:
                raise Blocked(f"monitor: {e}") from e
            p = self.store.path("reports", MONITOR_LOG)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"batch_id": batch_id, "at": _now(), "by": by, "stats": s, "safety": saf, "drift": dr},
                                    ensure_ascii=False) + "\n")
            return {"stats": s, "safety": saf, "drift": dr,
                    "manual_first": saf["manual_first_now"] or dr["manual_first_next_batch"]}
        return self.run("monitor", f, inputs={"batch_id": batch_id, "per_image": _h(per_image), "flags": _h(safety_flags or {})},
                        by=by)

    def stop_check(self):
        """§3.4 luat dung: STOP_AFTER quyet dinh pipeline lien tiep REJECTED / INCONCLUSIVE hoac MAX_READS_REACHED -> tam dung,
        can nguoi ghi stop_reason (het_gold / du_lieu_khong_cai_thien / het_loi_ich_cong). Khong ket luan 'bao hoa'."""
        dec = [e["to"] for e in self.log.events if e.get("to") in MODEL_DECISIONS and e.get("origin", "pipeline") == "pipeline"]
        why = []
        if any(e.get("to") == "MAX_READS_REACHED" for e in self.log.events):
            why.append("MAX_READS_REACHED")
        if len(dec) >= STOP_AFTER and all(x in ("MODEL_REJECTED", "MODEL_INCONCLUSIVE") for x in dec[-STOP_AFTER:]):
            why.append(f"{STOP_AFTER} quyet dinh lien tiep {dec[-STOP_AFTER:]}")
        rec = next((e for e in reversed(self.log.events) if e.get("to") == "PIPELINE_PAUSED"), None)
        return {"paused": bool(why), "why": why, "stop_reason": rec.get("stop_reason") if rec else None}

    STOP_REASONS = ("het_gold", "du_lieu_khong_cai_thien", "het_loi_ich_cong")

    def stop(self, stop_reason, by, reason):
        """Nguoi ghi ly do tam dung khi luat dung bat (su kien PIPELINE_PAUSED, khong doi trang thai lop)."""
        self._need_person(by, reason)
        if stop_reason not in self.STOP_REASONS:
            raise PipelineError(f"stop_reason phai thuoc {self.STOP_REASONS}")

        def f():
            chk = self.stop_check()
            if not chk["paused"]:
                raise Blocked("stop: luat dung chua bat (FID-019 §3.4)")
            ev = self.log._append({"class_id": None, "definition_version": None, "from": None, "to": "PIPELINE_PAUSED",
                                   "kind": "STAGE2_STOP", "by": by, "stop_reason": stop_reason, "reason": reason, "why": chk["why"]})
            return {"event": ev["hash"], "why": chk["why"]}
        return self.run("stop", f, inputs={"stop_reason": stop_reason, "n_events": len(self.log.events)}, by=by)

    def due(self, triggers: dict):
        """o 15: nhan moi / SUA LAI sau lan train gan nhat (khoa annotation_id + label_revision). Chi doc, khong doi trang thai."""
        labs, _ = self.labels()
        model = stage2.active_model(self.log)
        since = []
        if model:
            fam, ver = model.split("/")[1], model.split("/")[2]
            rel = f"stage2/{fam}/{ver}/trained_labels.json"
            if self.store.path("models", rel).exists():
                since = self.store.read_json("models", rel)["label_revisions"]
        rv = [dict(l, annotation_id=f"{l['annotation_id']}#r{l.get('label_revision', 0)}") for l in labs]
        return stage2.count_new(rv, {}, since, triggers)

    # ---------------------------------------------------------------- §3.5 status
    def status(self):
        rows, pending = [], self.runs.pending()
        reviewed, _ = self.labels()
        for c in self.cfg["classes"]:
            cid, dv = c["class_id"], c["definition_version"]
            st = self.log.state(cid, dv)
            card_ev = [e for e in self.log.events if e.get("card_class_id") == cid and str(e.get("kind", "")).startswith("CLASS_CARD")]
            en = next((e for e in reversed(self.log.events) if e.get("class_id") == cid and e.get("definition_version") == dv
                       and e.get("to") == "ENOUGH_LABELS"), None)
            mode = (en.get("basis") or {}).get("mode") if en and isinstance(en.get("basis"), dict) else None
            rows.append({"class_id": cid, "definition_version": dv, "state": st, "enough_mode": mode,
                         "class_card": card_ev[-1]["card_status"] if card_ev else c.get("status"),
                         "next": self.next_step(cid, st, reviewed),
                         "labels": {o: sum(1 for l in reviewed if l["class_id"] == cid and l.get("origin", "pipeline") == o)
                                    for o in ORIGINS if o != "experiment"},
                         "enabled_model": next((e["model_id"] for e in reversed(self.log.events)
                                                if e.get("to") == "DRAFTS_ENABLED" and e.get("for_class_id") == cid), None)})
        models = [{"model_id": e.get("model_id"), "decision": e["to"], "origin": e.get("origin", "pipeline"),
                   "model_origin": e.get("model_origin", "pipeline"), "keep_scope": e.get("keep_scope"), "at": e["at"]}
                  for e in self.log.events if e.get("to") in MODEL_DECISIONS]
        exper = [{"exp_id": e.get("exp_id"), "to": e["to"], "at": e["at"]} for e in self.log.events if e.get("origin") == "experiment"]
        cvat = []
        d = self.store.path("reports", "pipeline/cvat")
        for p in sorted(d.glob("*.json")) if d.exists() else []:
            bid = p.stem
            pulled = self.store.path("data", f"{stage1.REVIEWED_DIR}/{bid}.json").exists()
            cvat.append({"batch_id": bid, "task_id": self.store.read_json("reports", f"pipeline/cvat/{p.name}")["task_id"],
                         "pulled": pulled})
        out = {"project": {"project_id": self.store.project_id, "n_classes": len(self.cfg["classes"]), "n_events": len(self.log.events),
                           "recovery_required": [{"step": r["step"], "class_id": r.get("class_id"), "run_id": r["run_id"]} for r in pending],
                           "run_outcomes": self.run_outcomes(), "data_roles": data_roles.summary(self.log)},
               "classes": rows, "models": models, "experiment": exper, "cvat_tasks": cvat}
        if self.s2 is not None:                                         # FID-019: so ung vien + tran doc + luat dung
            out["stage2"] = {"active_model": stage2.active_model(self.log), "gold_reads": promotion.budget(self.store, self.s2),
                             "candidates": {k: v["status"] for k, v in promotion.candidates(self.store).items() if k != "__classifier__"},
                             "classifier_locked": promotion.active_classifier(self.store), "stop": self.stop_check(),
                             "monitor_batches": len(self._monitor_rows())}
        return out

    def next_step(self, class_id, st, reviewed):
        """Buoc tiep tu MAY TRANG THAI + dieu kien (khong tu su kien cuoi)."""
        if st is None:
            return "init"
        if st == "DEFINED":
            return "gold (Andy gan + xac nhan)"
        if st in ("GOLD_READY", "DRAFTED"):
            return "coldstart"
        if st == "SCORED":
            return "decide (Andy YES / NO)"
        if st in STAGE1_STATES:
            cdir = self.store.path("reports", "pipeline/cvat")
            open_tasks = [p.stem for p in (sorted(cdir.glob("*.json")) if cdir.exists() else [])
                          if not self.store.path("data", f"{stage1.REVIEWED_DIR}/{p.stem}.json").exists()
                          and class_id in self.store.read_json("reports", f"pipeline/cvat/{p.name}").get("classes", [])]
            if open_tasks:
                return f"Andy sua CVAT + checklist lo {open_tasks[0]} roi pull"
            if any(l["class_id"] == class_id for l in reviewed):
                return "enough (Andy quyet) hoac batch lo moi"
            return "batch -> draft -> push"
        if st == "ENOUGH_LABELS":
            return "train"
        if st == "STAGE2":
            if not any(e.get("to") in MODEL_DECISIONS and e.get("origin", "pipeline") == "pipeline" for e in self.log.events):
                return "keep (Andy xac nhan ghi)"
            if not any(e.get("to") == "DRAFTS_ENABLED" and e.get("for_class_id") == class_id for e in self.log.events):
                return "do thoi gian sua nhap (FID-006) roi enable"
            return "due -> train lai khi den han"
        if st == "FROZEN":
            return "— (FROZEN)"
        return "?"


# ----------------------------------------------------------------------------- CLI
def open_project(project_id, root=None):
    import yaml
    root = Path(root or Path(__file__).resolve().parents[2])
    cfg_raw = yaml.safe_load((root / "configs" / "projects" / f"{project_id}.project.yaml").read_text(encoding="utf-8"))
    store = ProjectStore(root / "projects", project_id)
    cfg = store.load_config(cfg_raw)
    s2 = promotion.load_cfg(cfg_raw) if "stage2" in cfg_raw else None          # FID-019 §3.5b: khoi stage2 khoa -> kiem ngay
    return Pipeline(store, StateLog(store, cfg), cfg, stage2_cfg=s2)


def _print_status(s):
    p = s["project"]
    print(f"DU AN {p['project_id']} — {p['n_classes']} lop · {p['n_events']} su kien")
    for r in p["recovery_required"]:
        print(f"  !! recovery_required: {r['step']} / {r['class_id']} (run {r['run_id'][:8]})")
    print("LAN CHAY: " + " · ".join(f"{k} {v}" for k, v in p.get("run_outcomes", {}).items()))
    d = p.get("data_roles") or {}
    if d:
        print(f"VAI TRO DU LIEU: gold_dev {d['roles']['gold_dev']} · gold_final {d['roles']['gold_final']} "
              f"(lo {d['exposed_gold_final']}) · cau hinh khoa {len(d['configs_locked'])} · cham gold_final "
              f"{len(d['gold_final_scored'])} · ha muc {d['downgraded'] or '-'}")
    print(f"{'lop':<16} {'dv':>2}  {'trang thai':<20} {'Class Card':<12} {'nhan p/e':<9} buoc tiep")
    for r in s["classes"]:
        lab = f"{r['labels']['pipeline']}/{r['labels']['expert_import']}"
        st = str(r["state"]) + (" (pilot)" if r.get("enough_mode") == "pilot_pipeline_validation" else "")
        print(f"{r['class_id']:<16} {r['definition_version']:>2}  {st:<20} {str(r['class_card']):<12} {lab:<9} {r['next']}")
    print("MODEL (quyet dinh qua pipeline): " + (", ".join(
        f"{m['model_id']} {m['decision']}" + (f" [model {m['model_origin']}]" if m["model_origin"] != "pipeline" else "")
        + (f" [{m['keep_scope']}]" if m.get("keep_scope") else "") for m in s["models"] if m["origin"] == "pipeline") or "chua co"))
    print("MUC THI NGHIEM (khong mo cong): " + (", ".join(f"{e['exp_id']} {e['to']}" for e in s["experiment"]) or "chua nhap"))
    for t in s["cvat_tasks"]:
        print(f"CVAT lo {t['batch_id']}: task {t['task_id']} — {'da pull' if t['pulled'] else 'CHO Andy sua'}")
    s2 = s.get("stage2")
    if s2:
        g, st = s2["gold_reads"], s2["stop"]
        print(f"STAGE 2: active_model {s2['active_model'] or '-'} · doc gold {g['used']} / {g['max']} · classifier khoa "
              f"{s2['classifier_locked'] or '-'} · ung vien " + (", ".join(f"{k} {v}" for k, v in s2["candidates"].items()) or "-")
              + f" · lo giam sat {s2['monitor_batches']}")
        if st["paused"]:
            print(f"  !! TAM DUNG (luat dung): {'; '.join(st['why'])} — stop_reason: {st['stop_reason'] or 'CHUA GHI (lenh stop)'}")


def make_source(spec, project_cfg=None):
    """Tham so JSON -> nguon nhap: {"type": "stored_sam3", "files": {lop: tep}, "meta": {...}} | {"type": "linevue_stage0"} |
    {"type": "linevue", ...spec linevue_models.build} (FID-019 D9 buoc 9 — nap model that, GPU; tra (nguon, unload))."""
    if spec["type"] == "linevue":
        from . import linevue_models
        src, desc, unload = linevue_models.build(spec, project_cfg or {})
        src.unload, src.describe = unload, desc
        return src
    if spec["type"] == "stored_sam3":
        return StoredSam3Source(spec["files"], spec["meta"])
    if spec["type"] == "linevue_stage0":
        return LineVueStage0Source()
    if spec["type"] == "stored_stage2":
        return StoredStage2Source(spec["file"], spec["model_id"], spec["meta"])
    if spec["type"] == "stored_region":
        return StoredRegionSource(spec["file"], spec["meta"])
    if spec["type"] == "empty":
        return EmptySource()
    raise PipelineError(f"nguon nhap la: {spec['type']}")


def _sets(protected):
    return {k: set(v) if isinstance(v, list) else v for k, v in protected.items()}


STEPS = ("status", "init", "decide", "batch", "draft", "push", "pull", "import_expert", "enough", "enable", "import_experiment", "due",
         "import_model", "exclude", "release", "cancel", "roles", "lock", "downgrade", "gate",
         "select", "train", "register", "keep", "rollback", "monitor", "stop")          # FID-019 v1.1 §3.4


def make_adapter(pl, spec):
    """Tham so JSON -> adapter train: {"type": "rfdetr_tile", "image_paths", "sizes", "crops", "negatives"} (FID-019 §3.4 `train`)."""
    if spec.get("type") != "rfdetr_tile":
        raise PipelineError(f"adapter la: {spec.get('type')} (CLI chi co rfdetr_tile; adapter khac goi qua Python)")
    from .stage2_rfdetr_tile import RFDetrTileAdapter
    labs, _ = pl.labels()
    return RFDetrTileAdapter(pl.store, labs, spec["image_paths"], {k: tuple(v) for k, v in spec["sizes"].items()},
                             {k: list(v) for k, v in spec["crops"].items()}, negatives=spec.get("negatives", ()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m lvl.pipeline", description="Pipeline mot nguoi dung LVL (FID-008 + FID-019). keep "
                                 "nhan bang dem (tp, fp, fn) theo khung da cham san (--args); train qua CLI chi adapter rfdetr_tile.")
    ap.add_argument("project")
    ap.add_argument("step", choices=STEPS)
    ap.add_argument("--args", help="tep JSON tham so buoc")
    ap.add_argument("--by", default="")
    ap.add_argument("--recover", action="store_true", help="chay lai buoc co started khong ended (sau khi kiem dau ra)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    pl = open_project(a.project)
    if a.step == "status":
        s = pl.status()
        print(json.dumps(s, ensure_ascii=False, indent=1, default=str)) if a.json else _print_status(s)
        return 0
    g = json.loads(Path(a.args).read_text(encoding="utf-8")) if a.args else {}
    sizes = {k: tuple(v) for k, v in g.get("sizes", {}).items()}
    try:
        if a.step == "init":
            r = pl.init(a.by)
        elif a.step == "decide":
            r = pl.decide(g["class_id"], g["decision"], a.by, g["reason"], g["basis"], g["evaluation_id"])
        elif a.step == "batch":
            r = pl.batch(g["batch_id"], g["images"], _sets(g["protected"]), a.by, g.get("unit_roles"))
        elif a.step == "draft":
            import yaml
            raw = yaml.safe_load((Path(__file__).resolve().parents[2] / "configs" / "projects" / f"{a.project}.project.yaml")
                                 .read_text(encoding="utf-8"))
            src = make_source(g["source"], raw)
            try:
                r = pl.draft(g["batch_id"], src, a.by, inject_rate=g.get("inject_rate", 0.0), seed=g.get("seed", 0),
                             sizes=sizes, trial=g.get("trial", False), reason=g.get("reason", ""), inject_kinds=g.get("inject_kinds"))
            finally:
                getattr(src, "unload", lambda: None)()
        elif a.step in ("push", "pull"):
            from .cvat_client import connect
            client, org, ver = connect()
            if a.step == "push":
                r = pl.push(g["batch_id"], client, g["image_paths"], a.by, classes=g.get("classes"), blind=g.get("blind", ()))
            else:
                r = pl.pull(g["batch_id"], client, sizes, a.by, timing=g.get("timing"), recover=a.recover)
            r = {**r, "cvat_org": org, "cvat_server": ver}
        elif a.step == "import_expert":
            r = pl.import_expert(g["name"], g["labels"], a.by, g["reason"])
        elif a.step == "enough":
            r = pl.enough(g["class_id"], a.by, g["reason"], g["basis"])
        elif a.step == "enable":
            r = pl.enable(g["class_id"], g["model_id"], g["timing"], a.by, g["reason"])
        elif a.step == "import_experiment":
            r = pl.import_experiment(g["exp_id"], g["kind"], g["payload"], a.by, g["reason"])
        elif a.step == "import_model":
            r = pl.import_model(exp_id=g["exp_id"], family=g["family"], weights=g["weights"], record=g["record"],
                                trained_on=g["trained_on"], by=a.by, reason=g["reason"])
        elif a.step == "roles":
            r = pl.set_roles(g["role"], g["gold_version"], g["images"], g["units"], a.by, g["reason"],
                             split_version=g["split_version"], forbid_units=g.get("forbid_units", ()))
        elif a.step == "lock":
            r = pl.lock_config(g["config"], g["gate"], g["gold_version"], a.by, g["reason"])
        elif a.step == "gate":
            r = pl.record_gate(g["config_hash"], g["gate"], g["gold_role"], g["gold_version"], a.by, g["reason"],
                               pilot=g.get("pilot", False))
        elif a.step == "downgrade":
            r = pl.downgrade(g["gold_version"], a.by, g["reason"])
        elif a.step == "cancel":
            r = pl.cancel(g["run_id"], a.by, g["reason"], delete=g.get("delete", ()), logs=g.get("logs", ()))
        elif a.step in ("exclude", "release"):
            r = getattr(pl, a.step)(g["image_id"], a.by, g["reason"])
        elif a.step == "select":
            r = pl.select(g["batch_id"], g["rows"], g["images"], _sets(g["protected"]), round_no=g["round"], seed=g["seed"],
                          excluded_ids=g["excluded_ids"], train_count_by_video=g.get("train_count_by_video", {}), by=a.by,
                          targeted=[tuple(x) for x in g.get("targeted", [])], reserve_n=g.get("reserve_n", 0),
                          unit_roles=g.get("unit_roles"))
        elif a.step == "train":
            r = pl.train(make_adapter(pl, g["adapter"]), images=g["images"], protected=_sets(g["protected"]),
                         buffer_frames=g["buffer_frames"], pretrain=g["pretrain"], family=g["family"], seed=g["seed"],
                         config=g["config"], by=a.by, client_project=g.get("client_project", True))
        elif a.step == "register":
            r = pl.register(g["model_id"], hypothesis=g["hypothesis"], detector_version=g["detector_version"],
                            classifier_version=g["classifier_version"], prov=g["provenance"], by=a.by)
        elif a.step == "keep":
            r = pl.keep(cfg=g.get("cfg"), frames=g["frames"], candidate=g["candidate"], current=g.get("current"),
                        class_groups=g["class_groups"], reason=g["reason"], by=a.by, n_boot=g.get("n_boot", 2000),
                        scope=g.get("scope"), claim=g.get("claim"), purpose=g.get("purpose"), gold_role=g.get("gold_role"),
                        gold_version=g.get("gold_version"), config_hash=g.get("config_hash"))
        elif a.step == "rollback":
            r = pl.rollback(a.by, g["reason"])
        elif a.step == "monitor":
            r = pl.monitor(g["batch_id"], g["per_image"], a.by, safety_flags=g.get("safety"))
        elif a.step == "stop":
            r = pl.stop(g["stop_reason"], a.by, g["reason"])
        else:
            r = pl.due(g.get("triggers", {}))
    except Blocked as e:
        print(f"BLOCKED: {e}")
        return 2
    except ValueError as e:                                   # PipelineError + loi cong cua module (Stage1Error, Stage2Error, CardError…)
        print(f"LOI ({type(e).__name__}): {e}")
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    sys.exit(main())


__all__ = ["Pipeline", "PipelineError", "Blocked", "RecoveryRequired", "RunLog", "StoredSam3Source", "StoredStage2Source", "EmptySource",
           "LineVueStage0Source", "split_md", "open_project", "main", "ORIGINS", "PIPELINE_VERSION"]
