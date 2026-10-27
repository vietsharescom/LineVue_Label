"""Test src/lvl/promotion.py (FID-019 v1.1 §3.4 / §3.5b — QD 149 / 150, CONS-046 GPT r2 P0-2 / P0-3): cau hinh stage2 LineVue,
so ung vien (mot lan doc = mot quyet dinh), MAX_READS_REACHED + shadow, rollback, ba trang thai — khong GPU."""
import copy
from pathlib import Path

import pytest
import yaml
from _lvl_world import world
from test_lvl_stage2 import FR, cnt, side

from lvl import promotion as P
from lvl import stage2

ROOT = Path(__file__).resolve().parents[1]
LV = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))


def cfg(max_reads=3):
    c = P.load_cfg(LV)
    return {**c, "gold_decision_max_reads": max_reads}


def test_linevue_cfg_locked_values():
    c = P.load_cfg(LV)
    assert c["gate_metric"] == P.GATE and c["min_gain"] == 0 and c["gold_decision_max_reads"] == 3
    assert c["bootstrap_unit"] == "block" and c["gap_frames"] == 120
    assert c["batch"]["canary_per_batch"] == 8 and c["batch"]["targeted_max_frac"] == 0.30
    for k, bad in (("gate_metric", "center_1to1"), ("min_gain", None), ("gold_decision_max_reads", 0), ("after_max_reads", "manual")):
        d = copy.deepcopy(LV)
        d["stage2"][k] = bad
        with pytest.raises(P.PromotionError):
            P.load_cfg(d)
    with pytest.raises(P.PromotionError, match="thieu khoi stage2"):
        P.load_cfg({k: v for k, v in LV.items() if k != "stage2"})


def _ev(w, c, mid, cand, cur, **kw):
    return P.evaluate(w["store"], w["log"], c, candidate=side(mid, cand), current=side("o", cur), frames=FR,
                      class_groups={"crack": 9, "bent": 2}, reason="ung vien da dang ky", by="claude", n_boot=100, **kw)


def test_registry_one_read_per_candidate_and_budget(tmp_path):
    w = world(tmp_path)
    c = cfg(max_reads=2)
    good, bad = cnt(1, 0, 0), cnt(0, 1, 1)
    with pytest.raises(P.PromotionError, match="chua dang ky"):
        _ev(w, c, "v1", {"crack": good}, {"crack": bad})
    with pytest.raises(P.PromotionError, match="gia thuyet"):
        P.register(w["store"], w["log"], c, model_id="v1", hypothesis=" ", detector_version="d1", classifier_version="k1", by="c")
    assert P.register(w["store"], w["log"], c, model_id="v1", hypothesis="v1 > moc o 5", detector_version="d1",
                      classifier_version="k1", by="c") == "registered"
    r = _ev(w, c, "v1", {"crack": good}, {"crack": bad})
    assert r["outcome"] == "KEPT" and stage2.gold_reads(w["store"]) == 1
    with pytest.raises(P.PromotionError, match="khong doc lai"):
        _ev(w, c, "v1", {"crack": good}, {"crack": bad})
    assert stage2.gold_reads(w["store"]) == 1                     # tu choi TRUOC khi doc
    P.register(w["store"], w["log"], c, model_id="v2", hypothesis="v2 > v1", detector_version="d2", classifier_version="k1", by="c")
    _ev(w, c, "v2", {"crack": bad}, {"crack": good})              # lan doc 2 = tran
    assert [e["to"] for e in w["log"].events].count("MAX_READS_REACHED") == 1
    assert P.register(w["store"], w["log"], c, model_id="v3", hypothesis="v3", detector_version="d3",
                      classifier_version="k1", by="c") == "shadow"
    assert P.is_shadow(w["store"], "v3")
    with pytest.raises(P.PromotionError, match="SHADOW"):
        _ev(w, c, "v3", {"crack": good}, {"crack": bad})
    assert stage2.gold_reads(w["store"]) == 2


def test_classifier_locked_until_kept(tmp_path):
    w = world(tmp_path)
    c = cfg()
    P.lock_classifier(w["store"], "k1", "andy")
    with pytest.raises(P.PromotionError, match="classifier"):
        P.register(w["store"], w["log"], c, model_id="v1", hypothesis="h", detector_version="d1", classifier_version="k2", by="c")
    P.register(w["store"], w["log"], c, model_id="v1", hypothesis="h", detector_version="d1", classifier_version="k1", by="c")
    with pytest.raises(P.PromotionError, match="da khoa"):
        P.lock_classifier(w["store"], "k2", "andy")


def test_rollback_restores_previous_and_keeps_history(tmp_path):
    w = world(tmp_path)
    st, log = w["store"], w["log"]
    kw = dict(frames=FR, reason="x", n_boot=100, cfg={"min_gain": 0.0, "gold_decision_max_reads": 50}, class_groups={"crack": 9})
    with pytest.raises(P.PromotionError, match="khong co active_model"):
        P.rollback(log, "andy", "thu")
    stage2.record_keep(st, log, stage2.evaluate_keep(st, candidate=side("a", {"crack": cnt(1, 0, 0)}),
                                                     current=side("o", {"crack": cnt(0, 1, 1)}), **kw), "andy")
    stage2.record_keep(st, log, stage2.evaluate_keep(st, candidate=side("b", {"crack": cnt(1, 0, 0)}),
                                                     current=side("a", {"crack": cnt(0, 1, 1)}), **kw), "andy")
    assert stage2.active_model(log) == "b" and P.active_model(log) == "b"
    with pytest.raises(P.PromotionError, match="ly do"):
        P.rollback(log, "andy", "")
    r = P.rollback(log, "andy", "nhap v-b hong o lo 3")
    assert r["rolled_back"] == "b" and r["active_model"] == "a" and stage2.active_model(log) == "a"
    assert any(e.get("to") == "MODEL_KEPT" and e.get("model_id") == "b" for e in log.events)   # khong xoa lich su
    P.rollback(log, "andy", "tiep")
    assert stage2.active_model(log) is None


def test_three_statuses_kept_but_rare_class_not_validated():
    res = {"outcome": "KEPT", "classes": {"crushed": {"status": "OK"}, "mold": {"status": "INSUFFICIENT_CLASS_EVIDENCE"}}}
    s = P.statuses(res, enabled_classes=["crushed"], pipeline_ok=True)
    assert s["candidate_model_status"] == "KEPT" and s["model_validated"] and s["pipeline_validation_status"] == "PASS"
    assert s["class_enablement"] == {"crushed": "ENABLED", "mold": "INSUFFICIENT_EVIDENCE"}
    assert s["not_validated_for_class"] == ["mold"]
    with pytest.raises(P.PromotionError, match="QD 72"):
        P.statuses(res, enabled_classes=["mold"], pipeline_ok=True)
    s = P.statuses({"outcome": "REJECTED", "classes": {}}, pipeline_ok=True)
    assert s["pipeline_validated"] and not s["model_validated"]
    assert P.statuses({"outcome": "NO_VALID_BASELINE"}, pipeline_ok=False)["pipeline_validation_status"] == "FAIL"
