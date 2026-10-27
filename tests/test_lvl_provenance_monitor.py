"""Test src/lvl/provenance.py (FID-019 v1.1 §3.7) + src/lvl/monitor.py (§3.6) — khong GPU."""
from pathlib import Path

import pytest
import yaml

import _lvl_world  # noqa: F401,E402 — them src vao sys.path
from lvl import monitor as M
from lvl import provenance as P

ROOT = Path(__file__).resolve().parents[1]
MON = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))["stage2"]["monitor"]


def _handover(**kw):
    d = dict(video_scope="single-video (inspection_14)", ontology_version="1.5", source="o5A", detector_version="rfdetr-tile-v1",
             weights_sha256="ab", classifier_version="k1", anchor_set_version="a1", cable_segmentation="qwen+sam3 v1",
             sam3_mode="M0", crop_policy="tile512", preprocessing="none", score_threshold=0.3, top_k=10,
             full_strip_rule={"frac": 0.8, "applied": True}, split_sha256="c8143a54", read_budget_used=1,
             ontology16_status="INCONCLUSIVE", pipeline_validated=True, model_validated=False,
             reason_for_source="Stage 2 candidate not promoted", locked_at="2026-11-01")
    d.update(kw)
    return d


def test_provenance_required_and_roundtrip(tmp_path):
    p = P.build("handover_config", root=ROOT, **_handover())
    assert p["git_sha"]                                  # repo co git
    out = P.write(tmp_path / "prov.json", p)
    assert P.load(out, "handover_config")["source"] == "o5A"
    with pytest.raises(P.ProvenanceError, match="N3"):
        P.build("handover_config", **_handover(source="N3"))
    with pytest.raises(P.ProvenanceError, match="thieu"):
        P.build("handover_config", **_handover(split_sha256=None))
    with pytest.raises(P.ProvenanceError, match="kind"):
        P.validate({"kind": "cache"})
    m = dict(video_scope="10 nguon train", ontology_version="1.5", model_id="linevue/rfdetr_tile/v1", weights_sha256="x",
             detector_version="d1", train_images=["a"], train_videos=["v"], train_blocks=["b"], experiment_config_hash="h",
             anchor_set_version="a1", checkpoint="last.ckpt", checkpoint_history=["epoch15 last"], n_negative=0,
             selection_source_counts={"random_video": 50}, eval_reads={"VALID": 1})
    assert P.build("model", **m)["n_negative"] == 0      # 0 mau am van hop le
    with pytest.raises(P.ProvenanceError, match="checkpoint_history"):
        P.build("model", **{**m, "checkpoint_history": []})


def img(**kw):
    d = dict(n_draft=5, n_kept=3, n_edited=1, n_deleted=1, n_added=1, n_renamed=0, n_mask_redrawn=0, fp_shadow=0)
    d.update(kw)
    return d


def test_monitor_safety_and_drift():
    s = M.safety({"crop_lost": ["i1"], "new_video": [], "major_miss": ["i2", "i1"]})
    assert s["manual_first_now"] and s["images"] == ["i1", "i2"] and "new_video" not in s["triggers"]
    with pytest.raises(M.MonitorError):
        M.safety({"dirt": ["i"]})
    b0 = M.batch_stats([img(canary=True, canary_n_vet=10, canary_n_tp=6), img(fp_shadow=1)] + [img() for _ in range(8)])
    assert b0["n_canary"] == 1 and b0["canary_recall"] == 0.6 and 0 < b0["add_pct"] < 0.4
    assert not M.drift([b0], MON)["manual_first_next_batch"]
    b1 = M.batch_stats([img(canary=True, canary_n_vet=10, canary_n_tp=4, n_added=6)] + [img(fp_shadow=2, n_added=4) for _ in range(9)])
    assert b1["add_pct"] > 0.40                          # 42 / 82
    d = M.drift([b0, b1], MON)
    assert d["manual_first_next_batch"] and d["uncalibrated"]
    assert any("add_pct" in a for a in d["alerts"]) and any("canary" in a for a in d["alerts"]) and any("FP bong" in a for a in d["alerts"])
