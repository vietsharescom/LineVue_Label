"""LVL-FID-019 v1.1 §3.7 (CONS-045 G-9 · CONS-046 K-11 / G-8g · EXP-060 v1.0 §2.4 / CONS-047 GPT P1-7) — `provenance.json`
cho moi artefact khoa. Thieu truong bat buoc -> TU CHOI dung artefact (khong tai dung cache khong truy vet duoc).
Loai:
  model             — RF-DETR train trong pipeline (ung vien Stage 2)
  draft_source      — cau hinh nguon nhap khoa o o 5 A (moc o 16 + nguon ban giao khi Stage 2 khong giu model)
  handover_config   — `handover_config_manifest` EXP-060 (khoa TRUOC khi mo I-handover)
  split             — tep chia (I-gold / I-handover / VALID)"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

COMMON = ("kind", "created_at", "git_sha", "video_scope", "ontology_version")
REQUIRED = {
    "model": COMMON + ("model_id", "weights_sha256", "detector_version", "train_images", "train_videos", "train_blocks",
                       "experiment_config_hash", "anchor_set_version", "checkpoint", "checkpoint_history", "n_negative",
                       "selection_source_counts", "eval_reads"),
    "draft_source": COMMON + ("source_id", "detector_version", "weights_sha256", "classifier_version", "anchor_set_version",
                              "prompt_version", "experiment_config_hash", "checkpoint", "checkpoint_history", "full_strip_rule",
                              "tile", "top_k", "score_threshold", "sam3_mode", "cable_segmentation"),
    "handover_config": COMMON + ("source", "detector_version", "weights_sha256", "classifier_version", "anchor_set_version",
                                 "cable_segmentation", "sam3_mode", "crop_policy", "preprocessing", "score_threshold", "top_k",
                                 "full_strip_rule", "split_sha256", "read_budget_used", "ontology16_status",
                                 "pipeline_validated", "model_validated", "reason_for_source", "locked_at"),
    "split": COMMON + ("manifest_sha256", "seed", "file_sha256", "n_items", "n_blocks"),
}
SOURCES = ("stage2_kept", "o5A")


class ProvenanceError(ValueError):
    pass


def git_sha(root=None):
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=10).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def validate(prov: dict) -> dict:
    kind = prov.get("kind")
    if kind not in REQUIRED:
        raise ProvenanceError(f"kind {kind!r} khong biet ({sorted(REQUIRED)})")
    miss = [k for k in REQUIRED[kind] if prov.get(k) in (None, "", [])]
    if kind == "model" and prov.get("n_negative") == 0:
        miss = [k for k in miss if k != "n_negative"]          # 0 mau am la gia tri hop le
    if kind == "handover_config":
        miss = [k for k in miss if k not in ("pipeline_validated", "model_validated", "read_budget_used")
                or prov.get(k) is None]
        if prov.get("source") not in SOURCES:
            raise ProvenanceError(f"handover_config.source phai thuoc {SOURCES} (N3 khong dung cho ban giao — EXP-060 §2.4)")
    if miss:
        raise ProvenanceError(f"provenance {kind} thieu {miss} — tu choi dung artefact (FID-019 §3.7)")
    return prov


def build(kind, root=None, **fields) -> dict:
    p = {"kind": kind, "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "git_sha": git_sha(root), **fields}
    return validate(p)


def write(path, prov: dict) -> Path:
    validate(prov)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(prov, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(path)
    return path


def load(path, kind=None) -> dict:
    prov = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(prov)
    if kind and prov["kind"] != kind:
        raise ProvenanceError(f"{path}: kind {prov['kind']!r} != {kind!r}")
    return prov


__all__ = ["ProvenanceError", "REQUIRED", "SOURCES", "git_sha", "sha256_file", "validate", "build", "write", "load"]
