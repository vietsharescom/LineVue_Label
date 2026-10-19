"""Pipeline mot nguoi dung (slide 3 o 3, SL3-3): mot lenh chay vong slide James, nho trang thai du an / lop / model,
dung o cho nguoi, cam duoc nguon nhap. LVL-FID-008 v1.0 APPROVED (QD 63). Chi DIEU PHOI — goi module da co, khong viet lai:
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
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import decide, stage1, stage2
from .store import ProjectStore, StateLog, StoreError, _Lock, sha256_file

PIPELINE_VERSION = "lvl-pipeline-v1"
ORIGINS = ("pipeline", "experiment", "expert_import")          # §3.2
RUNS = "pipeline/runs.jsonl"
EXPERT_DIR = "labels/expert_import"
STAGE1_STATES = ("STAGE1_WITH_DRAFTS", "STAGE1_FROM_SCRATCH")
MODEL_DECISIONS = ("MODEL_KEPT", "MODEL_REJECTED", "MODEL_INCONCLUSIVE", "NO_VALID_BASELINE")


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
    def __init__(self, store: ProjectStore, statelog: StateLog, cfg: dict):
        self.store, self.log, self.cfg = store, statelog, cfg
        self.runs = RunLog(store)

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

    def draft(self, batch_id, source, by, *, inject_rate=0.0, seed=0, sizes=None):
        def f():
            b = self._batch(batch_id)
            modes = stage1.gate(self.log, self.cfg["classes"])
            cls = [c for c, m in modes.items() if m == "drafts"]
            if not cls:
                raise Blocked("draft: khong lop nao o che do nhap")
            raw, meta = source.drafts(b, cls)
            out = stage1.prepare_drafts(b, raw, modes, meta, {c["class_id"]: c["definition_version"] for c in self.cfg["classes"]})
            d = stage1.inject_errors(out["drafts"], inject_rate, seed, sizes or {}) if inject_rate else out["drafts"]
            p = self.store.write_json("data", f"drafts/{batch_id}.json",
                                      {"drafts": d, "dropped": out["dropped"], "meta": meta, "inject_rate": inject_rate, "seed": seed,
                                       "n_injected": sum(x["injected_error"] for x in d)})
            return {"n_drafts": len(d), "n_injected": sum(x["injected_error"] for x in d), "_outputs": [p]}
        spec = {"type": type(source).__name__, "meta": getattr(source, "meta", None),          # khoa gom ca NOI DUNG tep nguon (P3)
                "files": {k: (v, sha256_file(v) if Path(v).exists() else None) for k, v in (getattr(source, "files", None) or {}).items()}}
        return self.run("draft", f, inputs={"batch_id": batch_id, "src": _h(spec), "rate": inject_rate, "seed": seed}, by=by)

    def _drafts(self, batch_id):
        rel = f"drafts/{batch_id}.json"
        if not self.store.path("data", rel).exists():
            raise Blocked(f"chua co nhap lo {batch_id} (chay draft truoc)")
        return self.store.read_json("data", rel)["drafts"]

    def task_name(self, batch_id):
        return f"{self.store.project_id}-{batch_id}"

    def push(self, batch_id, client, image_paths: dict, by, classes=None):
        """image_paths {image_id: duong dan}. Ten task <project>-<batch>; co task trung ten -> dung lai (chong tao trung khi timeout).
        classes = pham vi lop cua lo (mac dinh moi lop du an; pilot 1 lop — Q1 = A); checklist chi gom cac lop nay."""
        def f():
            b, d = self._batch(batch_id), self._drafts(batch_id)
            order = sorted(b["images"])
            frame_of = {i: k for k, i in enumerate(order)}
            name = self.task_name(batch_id)
            found = [t for t in client.tasks.list() if getattr(t, "name", None) == name]
            allc = [c["class_id"] for c in self.cfg["classes"]]
            cls = list(classes) if classes else allc
            if set(cls) - set(allc):
                raise PipelineError(f"lop ngoai du an: {sorted(set(cls) - set(allc))}")
            d = [x for x in d if x["class_id"] in cls]
            if found:
                rec = {"task_id": found[0].id, "reused": True}
            else:
                rec = {**stage1.push_task(client, name, [image_paths[i] for i in order], cls, stage1.cvat_shapes(d, frame_of)),
                       "reused": False}
            rec.update(task_name=name, frame_of=frame_of, classes=cls)
            p = self.store.write_json("reports", f"pipeline/cvat/{batch_id}.json", rec)
            return {"task_id": rec["task_id"], "reused": rec["reused"], "_outputs": [p]}
        return self.run("push", f, inputs={"batch_id": batch_id, "drafts": self._sha("data", f"drafts/{batch_id}.json"),
                                           "classes": sorted(classes or [])}, by=by)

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
            d = [x for x in d if x["class_id"] in rec["classes"]]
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

    def labels(self):
        """Nhan da duyet (origin pipeline) + nhap chuyen gia (expert_import), tach nguon."""
        pipe, clean = stage1.load_reviewed(self.store)
        pipe = [dict(l, origin=l.get("origin", "pipeline")) for l in pipe]
        d = self.store.path("data", EXPERT_DIR)
        exp = []
        for p in sorted(d.glob("*.json")) if d.exists() else []:
            exp += self.store.read_json("data", f"{EXPERT_DIR}/{p.name}")["labels"]
        return pipe + exp, clean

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
            man = stage2.build_manifest(self.store, self.log, labs, images, protected, buffer_frames=buffer_frames)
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

    def keep(self, *, cfg, frames, candidate, current, class_groups, reason, by, n_boot=2000):
        """Danh gia (evaluate_keep) roi NGUOI xac nhan ghi (record_keep). Theo lop < 5 don vi -> INSUFFICIENT (stage2.MIN_GROUPS)."""
        self._need_person(by, reason)

        def f():
            res = stage2.evaluate_keep(self.store, cfg=cfg, frames=frames, candidate=candidate, current=current,
                                       class_groups=class_groups, reason=reason, n_boot=n_boot)
            ev = stage2.record_keep(self.store, self.log, res, by)
            return {"outcome": res["outcome"], "classes": {k: v.get("status") for k, v in res.get("classes", {}).items()},
                    "event": ev["hash"]}
        return self.run("keep", f, inputs={"candidate": candidate["model_id"], "reason": reason}, by=by)

    def enable(self, class_id, model_id, timing: dict, by, reason):
        """Bat nguon nhap (b) cho MOT lop: lop STAGE2 + model co MODEL_KEPT origin pipeline + do thoi gian FID-006 dung lop."""
        self._need_person(by, reason)

        def f():
            dv = self._dv(class_id)
            kept = [e for e in self.log.events if e.get("to") == "MODEL_KEPT" and e.get("model_id") == model_id
                    and e.get("origin", "pipeline") == "pipeline"]
            if not kept:
                raise Blocked(f"enable: {model_id} chua co MODEL_KEPT qua pipeline (su kien experiment khong mo cong)")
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
            rows.append({"class_id": cid, "definition_version": dv, "state": st,
                         "class_card": card_ev[-1]["card_status"] if card_ev else c.get("status"),
                         "next": self.next_step(cid, st, reviewed),
                         "labels": {o: sum(1 for l in reviewed if l["class_id"] == cid and l.get("origin", "pipeline") == o)
                                    for o in ORIGINS if o != "experiment"},
                         "enabled_model": next((e["model_id"] for e in reversed(self.log.events)
                                                if e.get("to") == "DRAFTS_ENABLED" and e.get("for_class_id") == cid), None)})
        models = [{"model_id": e.get("model_id"), "decision": e["to"], "origin": e.get("origin", "pipeline"), "at": e["at"]}
                  for e in self.log.events if e.get("to") in MODEL_DECISIONS]
        exper = [{"exp_id": e.get("exp_id"), "to": e["to"], "at": e["at"]} for e in self.log.events if e.get("origin") == "experiment"]
        cvat = []
        d = self.store.path("reports", "pipeline/cvat")
        for p in sorted(d.glob("*.json")) if d.exists() else []:
            bid = p.stem
            pulled = self.store.path("data", f"{stage1.REVIEWED_DIR}/{bid}.json").exists()
            cvat.append({"batch_id": bid, "task_id": self.store.read_json("reports", f"pipeline/cvat/{p.name}")["task_id"],
                         "pulled": pulled})
        return {"project": {"project_id": self.store.project_id, "n_classes": len(self.cfg["classes"]), "n_events": len(self.log.events),
                            "recovery_required": [{"step": r["step"], "class_id": r.get("class_id"), "run_id": r["run_id"]} for r in pending]},
                "classes": rows, "models": models, "experiment": exper, "cvat_tasks": cvat}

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
    return Pipeline(store, StateLog(store, cfg), cfg)


def _print_status(s):
    p = s["project"]
    print(f"DU AN {p['project_id']} — {p['n_classes']} lop · {p['n_events']} su kien")
    for r in p["recovery_required"]:
        print(f"  !! recovery_required: {r['step']} / {r['class_id']} (run {r['run_id'][:8]})")
    print(f"{'lop':<16} {'dv':>2}  {'trang thai':<20} {'Class Card':<12} {'nhan p/e':<9} buoc tiep")
    for r in s["classes"]:
        lab = f"{r['labels']['pipeline']}/{r['labels']['expert_import']}"
        print(f"{r['class_id']:<16} {r['definition_version']:>2}  {str(r['state']):<20} {str(r['class_card']):<12} {lab:<9} {r['next']}")
    print("MODEL (qua pipeline): " + (", ".join(f"{m['model_id']} {m['decision']}" for m in s["models"] if m["origin"] == "pipeline") or "chua co"))
    print("MUC THI NGHIEM (khong mo cong): " + (", ".join(f"{e['exp_id']} {e['to']}" for e in s["experiment"]) or "chua nhap"))
    for t in s["cvat_tasks"]:
        print(f"CVAT lo {t['batch_id']}: task {t['task_id']} — {'da pull' if t['pulled'] else 'CHO Andy sua'}")


def make_source(spec):
    """Tham so JSON -> nguon nhap: {"type": "stored_sam3", "files": {lop: tep}, "meta": {...}} | {"type": "linevue_stage0"}."""
    if spec["type"] == "stored_sam3":
        return StoredSam3Source(spec["files"], spec["meta"])
    if spec["type"] == "linevue_stage0":
        return LineVueStage0Source()
    raise PipelineError(f"nguon nhap la: {spec['type']}")


def _sets(protected):
    return {k: set(v) if isinstance(v, list) else v for k, v in protected.items()}


STEPS = ("status", "init", "decide", "batch", "draft", "push", "pull", "import_expert", "enough", "enable", "import_experiment", "due")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m lvl.pipeline", description="Pipeline mot nguoi dung LVL (FID-008). train / keep "
                                 "goi qua Python (adapter GPU + bang cham gold — README EXP P12).")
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
            r = pl.draft(g["batch_id"], make_source(g["source"]), a.by, inject_rate=g.get("inject_rate", 0.0), seed=g.get("seed", 0),
                         sizes=sizes)
        elif a.step in ("push", "pull"):
            from .cvat_client import connect
            client, org, ver = connect()
            if a.step == "push":
                r = pl.push(g["batch_id"], client, g["image_paths"], a.by, classes=g.get("classes"))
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


__all__ = ["Pipeline", "PipelineError", "Blocked", "RecoveryRequired", "RunLog", "StoredSam3Source", "LineVueStage0Source",
           "open_project", "main", "ORIGINS", "PIPELINE_VERSION"]
