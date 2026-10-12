"""@verifies SRS-CS-009 SRS-CS-010 — LVL-FID-005 T4 (quyet dinh), T5 (gold khong vao train), T7 (lien ket FID-002)."""
import copy
import re
from pathlib import Path

import pytest
from _lvl_world import CFG, frozen, world

from lvl import decide, gold
from lvl.score_mask import MaskPred, load_gold, score_masks, write_evaluation
from lvl.store import ProjectStore, StateLog


def scored(w, unit_fallback=False):
    v, _ = frozen(w)
    gold.confirm_gold_ready(w["log"], w["store"], "crack", 1, v, "andy")
    st = w["store"]
    golds, meta = load_gold(st, "crack", v, "cham", "andy")
    d = st.write_json("preds", "crack_draft.json", {"preds": []}, class_id="crack", definition_version=1)
    w["log"].transition("crack", 1, "DRAFTED", "andy", evidence=[d])
    res = score_masks(meta["frame_units"], [MaskPred(g.frame_id, "crack", g.mask) for g in golds], golds, n_boot=50)
    e = write_evaluation(st, w["cfg"]["classes"][0], meta, results=res, model={"id": "qwen3vl-2b"}, prompt="crack",
                         selection_set="dev", draft_path=d, unit_fallback=unit_fallback)
    w["log"].transition("crack", 1, "SCORED", "andy", evidence=[e["path"]])
    return e["evaluation_id"], v


# ---------------------------------------------------------------- T4
def test_t4_decision_checks(tmp_path):
    w = world(tmp_path)
    eid, _ = scored(w)
    log = w["log"]
    bad = [dict(by=""), dict(evaluation_id="khong-co"), dict(model_id="model-khac"), dict(basis="  "), dict(decision="MAYBE")]
    for b in bad:
        kw = dict(decision="YES", by="andy", reason="nhap du tot", basis="mask F1 0,8", evaluation_id=eid)
        kw.update(b)
        with pytest.raises(decide.DecisionError):
            decide.record(log, "crack", 1, **kw)
    with pytest.raises(decide.DecisionError):
        decide.record(log, "crack", 2, "YES", "andy", "x", "y", eid)                         # sai phien ban
    ev = decide.record(log, "crack", 1, "YES", "andy", "nhap du tot",
                       {"note": "mask F1 cao", "primary_metric": "mask_f1", "value": 0.8, "ci95": [0.7, 0.9]}, eid,
                       model_id="qwen3vl-2b")
    assert ev["to"] == "STAGE1_WITH_DRAFTS"
    n = len(log.events)
    again = decide.record(log, "crack", 1, "YES", "andy", "xem lai, giu YES", "van tot", eid)
    assert len(log.events) == n + 1 and again["kind"] == "DECISION_REVISED"                 # su kien moi, khong ghi de
    assert log.state("crack", 1) == "STAGE1_WITH_DRAFTS"
    with pytest.raises(decide.DecisionError):
        decide.record(log, "crack", 1, "NO", "andy", "doi y", "x", eid)                      # bang FID-002 khong cho doi


def test_t4_gold_role_and_fallback(tmp_path):
    w = world(tmp_path)
    eid, _ = scored(w)
    p = w["store"].path("scores", f"crack/{eid}.json")
    txt = p.read_text(encoding="utf-8").replace('"gold_role": "decision"', '"gold_role": "holdout"')
    alt = w["store"].write_bytes("scores", "crack/alt.json", txt.encode("utf-8"))
    assert alt.exists()
    with pytest.raises(decide.DecisionError):
        decide.record(w["log"], "crack", 1, "YES", "andy", "x", "y", "alt")                # gold_role != decision
    cfg = copy.deepcopy(CFG)
    cfg.pop("independence_unit")
    w2 = world(tmp_path / "fb")
    st2 = ProjectStore(tmp_path / "fb", "pw")
    v2 = st2.load_config(cfg)
    w2["cfg"], w2["log"] = v2, StateLog(st2, v2)
    eid2, _ = scored(w2, unit_fallback=True)
    with pytest.raises(decide.DecisionError):
        decide.record(w2["log"], "crack", 1, "NO", "andy", "kem", "mask F1 0,1", eid2)     # chua UNIT_FALLBACK_ACCEPTED
    w2["log"].accept_unit_fallback("andy", "khach khong co ma loi")
    assert decide.record(w2["log"], "crack", 1, "NO", "andy", "kem", "mask F1 0,1", eid2)["to"] == "STAGE1_FROM_SCRATCH"


# ---------------------------------------------------------------- T5
def test_t5_gold_hashes_exported_and_checked(tmp_path):
    w = world(tmp_path)
    _, v = scored(w)
    gh = gold.hashes_for_training(w["store"], "crack", v)
    assert gh["image_sha256"] and gh["units"]
    with pytest.raises(gold.GoldLeakError):
        gold.check_no_gold_in_train([{"image_sha256": gh["image_sha256"][0], "unit": "x"}], gh)
    with pytest.raises(gold.GoldLeakError):
        gold.check_no_gold_in_train([{"image_sha256": "y", "unit": gh["units"][-1]}], gh)


# ---------------------------------------------------------------- T7
def test_t7_state_only_via_fid002(tmp_path):
    src = (Path(__file__).resolve().parents[1] / "src" / "lvl" / "decide.py").read_text(encoding="utf-8")
    assert "events.jsonl" not in src and not re.search(r"\bopen\(", src)                    # khong ghi so truc tiep
    w = world(tmp_path)
    eid, _ = scored(w)
    decide.record(w["log"], "crack", 1, "YES", "andy", "ok", "mask F1 0,8", eid)
    reloaded = StateLog(w["store"], w["cfg"])                                                # doc lai tu so FID-002
    last = reloaded.last("crack", 1, "STAGE1_WITH_DRAFTS")
    assert last and any(e["path"].startswith("reports/decisions/") for e in last["evidence"])
