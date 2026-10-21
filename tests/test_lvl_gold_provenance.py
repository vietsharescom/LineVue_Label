"""@verifies SRS-CS-002 SRS-P1-006 — LVL-FID-008 v1.2 §3.10f P22 (QD 82 / 83): gold.freeze bat buoc provenance
(gold_assisted ...); gold_final: xem 100 %, >= 20 anh Good, ung vien khong tu cau hinh dang cham (Q18); manifest ghi lai."""
import pytest
from _lvl_world import CHECK, LIMITS, PROV, coco_for, world

from lvl import gold
from lvl.store import GOLD_KEY

FINAL = {**PROV, "data_role": "gold_final", "gold_assisted": True, "reviewer_saw_suggestions": True, "n_good": 20,
         "candidate_sources": {"GPT S2": "EXP-038"}, "shown_sources": [{"name": "GPT S2", "config_hash": "gpt"}],
         "reviewed_fraction": 1.0, "ops": {"kept": 10, "edited": 3, "deleted": 4, "added": 2}}


def kw(w):
    anns, _ = gold.import_coco(coco_for(w["frames"], w["boxes"]), project_cfg=w["cfg"], class_id="crack", image_index=w["index"])
    return dict(annotations=anns, units_doc=w["units_doc"], images={f: w["index"][f]["sha256"] for f in w["frames"]},
                gold_role="decision", source="cvat", annotator="andy", checklist=CHECK, checked_by="andy", limitations=LIMITS)


@pytest.mark.parametrize("bad,match", [
    (None, "thieu khoi provenance"),
    ({k: v for k, v in FINAL.items() if k != "gold_assisted"}, "thieu"),
    ({**FINAL, "gold_assisted": "co"}, "true / false"),
    ({**FINAL, "data_role": "validation"}, "data_role"),
    ({**FINAL, "shown_sources": []}, "shown_sources"),
    ({**FINAL, "reviewed_fraction": 0.85}, "100 %"),
    ({**FINAL, "n_good": 5}, ">= 20"),
])
def test_p22_freeze_requires_provenance(tmp_path, bad, match):
    w = world(tmp_path)
    with pytest.raises(gold.GoldError, match=match):
        gold.freeze(w["store"], "crack", 1, **kw(w), provenance=bad)


def test_p22_q18_evaluated_config_not_candidate_and_manifest(tmp_path):
    w = world(tmp_path)
    with pytest.raises(gold.GoldError, match="vong tron"):
        gold.freeze(w["store"], "crack", 1, **kw(w), provenance=FINAL, evaluated_config_hash="gpt")
    v = gold.freeze(w["store"], "crack", 1, **kw(w), provenance=FINAL, evaluated_config_hash="qwen_a3")
    man = w["store"].read_json("gold", f"crack/v{v}/gold_manifest.json", key=GOLD_KEY)
    assert man["gold_assisted"] is True and man["data_role"] == "gold_final"
    assert man["provenance"]["reviewer_saw_suggestions"] is True and man["provenance"]["ops"]["kept"] == 10
