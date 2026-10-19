"""Test LVL-FID-016 §8 — src/lvl/class_card.py (khong GPU, khong tep)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lvl import class_card as cc  # noqa: E402

ONTO = {"onto_id": "CABLE-SURF-SCR-001", "canonical_name": "long scratch", "physical_definition": "(nhap) vet xuoc dai doc soi",
        "inclusion_criteria": ["vet dai"], "exclusion_criteria": ["bong"],
        "vocabulary": [{"term": "long scratch", "relation": "preferred_term"}, {"term": "xuoc dai", "relation": "related_term"}],
        "source": ["taxonomy:hydro/long_scratch", "llm:gpt@2026-10-18"], "source_license": "internal_only",
        "technical_review": {"status": "unreviewed"}, "status": "candidate"}


def card(**kw):
    c = {"class_id": "long_scratch", "name": "Suoc dai", "onto_id": "CABLE-SURF-SCR-001", "status": "candidate",
         "localization_prompt_type": "box", "definition_version": 1, "prompt_version": 1, "acceptance_rule": "unknown", "anchors": []}
    c.update(kw)
    return c


def test_entry_ok_and_required():
    assert cc.validate_entry(ONTO) == []
    bad = dict(ONTO)
    del bad["source_license"]
    assert "thieu source_license" in cc.validate_entry(bad)


def test_entry_vocab_and_source_rules():
    e = dict(ONTO, vocabulary=[{"term": "deposit", "relation": "exact_synonym"}, {"term": "x", "relation": "giong"}],
             source=["wikipedia"])
    errs = cc.validate_entry(e)
    assert any("exact_synonym" in x and "nguoi duyet" in x for x in errs)
    assert any("quan he tu vung sai" in x for x in errs)
    assert any("source sai" in x for x in errs)


def test_entry_approved_needs_expert():
    e = dict(ONTO, status="approved", technical_review={"status": "approved", "authority_level": "project_owner"})
    assert any("technical_expert" in x for x in cc.validate_entry(e))
    e["technical_review"]["authority_level"] = "technical_expert"
    assert cc.validate_entry(e) == []


def test_card_ok():
    assert cc.validate_card(card(), ["CABLE-SURF-SCR-001"]) == ([], [])


def test_card_legacy_type_reads_with_warning():
    c = card()
    del c["localization_prompt_type"]
    c["type"] = "point"
    errs, warns = cc.validate_card(c, ["CABLE-SURF-SCR-001"])
    assert errs == [] and any("type" in w for w in warns)
    assert cc.localization_type(c) [0] == "point"


def test_card_unknown_onto_and_bad_type():
    errs, _ = cc.validate_card(card(onto_id="X-1", localization_prompt_type="mask"), ["CABLE-SURF-SCR-001"])
    assert any("khong co trong ontology" in e for e in errs) and any("localization_prompt_type" in e for e in errs)
    assert cc.validate_card(card(onto_id="customer_specific"), [])[0] == []


def test_card_blocks_internal_only_anchor_in_customer_project():
    a = [{"anchor_id": "a1", "unit": "u1", "source_license": "internal_only"}]
    assert any("internal_only" in e for e in cc.validate_card(card(anchors=a), ["CABLE-SURF-SCR-001"])[0])
    assert cc.validate_card(card(anchors=a), ["CABLE-SURF-SCR-001"], customer_project=False)[0] == []


def test_card_anchor_rules():
    a = [{"anchor_id": "a1", "unit": "u1", "source_license": "customer"}, {"anchor_id": "a2", "unit": "u1", "source_license": "customer"}]
    errs, warns = cc.validate_card(card(anchors=a, negative_examples=[{"anchor_id": "a2"}]), ["CABLE-SURF-SCR-001"])
    assert any("anchor am" in e for e in errs)
    assert any("D6" in w for w in warns)
    errs, _ = cc.validate_card(card(anchors=[{"anchor_id": "a3"}]), ["CABLE-SURF-SCR-001"])
    assert any("thieu unit" in e for e in errs)


def test_card_approved_and_acceptance_authority():
    c = card(status="approved", technical_approval={"authority_level": "project_owner"})
    assert any("technical_expert" in e for e in cc.validate_card(c, ["CABLE-SURF-SCR-001"])[0])
    c = card(status="approved", technical_approval={"authority_level": "technical_expert"}, acceptance_rule="xuoc > 5 mm loai",
             acceptance_rule_source="customer:QC-01")
    assert any("customer_acceptance" in e for e in cc.validate_card(c, ["CABLE-SURF-SCR-001"])[0])
    c["acceptance_approval"] = {"authority_level": "customer_acceptance"}
    assert cc.validate_card(c, ["CABLE-SURF-SCR-001"])[0] == []


def test_acceptance_rule_needs_source():
    assert any("acceptance_rule_source" in e for e in cc.validate_card(card(acceptance_rule="loai neu sau"), ["CABLE-SURF-SCR-001"])[0])


def test_transitions_and_authority():
    assert cc.check_transition("candidate", "provisional", "project_owner")
    with pytest.raises(cc.CardError):
        cc.check_transition("candidate", "approved", "technical_expert")          # phai qua provisional
    with pytest.raises(cc.CardError):
        cc.check_transition("provisional", "approved", "project_owner")           # Andy = project_owner (QD 56)
    with pytest.raises(cc.CardError):
        cc.check_transition("candidate", "provisional", "claude_draft")
    assert cc.check_transition("provisional", "approved", "technical_expert")
    assert cc.check_transition("approved", "deprecated", "technical_expert")


def test_version_rules():
    old = card(anchor_set_version="sha-a", acceptance_version=None)
    assert cc.check_versions(old, dict(old, name="Xuoc dai")) == []                       # metadata
    assert cc.check_versions(old, dict(old, anchors=[{"anchor_id": "a"}])) != []             # anchors doi, ver giu
    assert cc.check_versions(old, dict(old, anchors=[{"anchor_id": "a"}], anchor_set_version="sha-b")) == []
    assert cc.check_versions(old, dict(old, localization_prompt="the cable")) != []
    assert cc.check_versions(old, dict(old, localization_prompt="the cable", prompt_version=2)) == []
    assert cc.check_versions(old, dict(old, definition_overrides={"x": 1}, definition_version=2)) == []
    assert cc.check_versions(old, dict(old, acceptance_rule="r", acceptance_version=1)) == []
    why = {f: (v, w) for f, v, w in cc.classify_change(old, dict(old, anchors=[1], localization_prompt="c"))}
    assert why["anchors"][0] == "anchor_set_version" and "khong cold start" in why["anchors"][1]
    assert "cold start" in why["localization_prompt"][1]


def test_ids_unique_and_not_reused():
    assert cc.check_ids([card(), card()]) == ["class_id trung: long_scratch"]
    assert cc.check_ids([card(onto_id="B-1")], history=[{"class_id": "long_scratch", "onto_id": "CABLE-SURF-SCR-001"}])


def test_vote_physical_defect():
    assert cc.VOTE_THRESHOLD == 0.6
    assert cc.vote_physical_defect(["a", "a", "b"]) == ("a", pytest.approx(2 / 3))
    assert cc.vote_physical_defect(["a", "b"])[0] is None                                  # hoa -> uncertain
    assert cc.vote_physical_defect(["a", "a", "b", "b", "c"])[0] is None                   # 0,4 < 0,6
    assert cc.vote_physical_defect(["a", "b", "b"], weights=[3, 1, 1])[0] == "a"
    with pytest.raises(cc.CardError):
        cc.vote_physical_defect([])
