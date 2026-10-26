"""@verifies SRS-CS-005 SRS-CS-009 SRS-P1-004 — LVL-FID-018 v1.2 §5 / LVL-EXP-053 v0.2 (QD 128-130): thuoc GT3 (defect /
nuisance / ignore, quy lop yaml), ghep tam mot-nhieu (CA-051), KTC bootstrap, hieu ghep cap, luat gop N3, cham co lop +
annotation hoan chinh, quy ten tu do 4 trang thai, o 5 thoi diem A (luat + ghi so). Khong GPU / API."""
import copy
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lvl import stage0_e2e as s0  # noqa: E402
from lvl.class_card import normalize_name  # noqa: E402
from lvl.decide import DecisionError, record_signal, stage0_signal  # noqa: E402
from lvl.store import ProjectStore, StateLog  # noqa: E402

CFG = {"class_card": {"label_renames": {"bong_ram": "shadow"}, "ontology_map_1_0_to_1_1": {"spaced_strand": "other"}},
       "non_defect": [{"class_id": "shadow", "old_id": "bong_ram", "aliases": ["shadow", "shade"]}],
       "classes": [{"class_id": "crushed", "name": "crushed", "aliases": ["dent", "flattened strand"]},
                   {"class_id": "long_scratch", "name": "long scratch", "aliases": ["longitudinal scratch"]},
                   {"class_id": "mold", "name": "mold", "aliases": ["mould", "dirt"]},
                   {"class_id": "deposit", "name": "deposit", "aliases": ["paint spot", "dirt"]},
                   {"class_id": "other", "name": "other", "aliases": ["spaced strand"]}]}


def _gt(tmp_path, boxes, name="gt.json"):
    p = tmp_path / name
    p.write_text(json.dumps({"version": "t", "gt3": boxes}), encoding="utf-8")
    return p


GT = {"a": [{"bbox": [0, 0, 10, 10], "lop": "crushed", "box_id": "b1", "chac": "sure"},
            {"bbox": [50, 0, 10, 10], "lop": "bong_ram", "box_id": "b2", "chac": "sure"},
            {"bbox": [100, 0, 10, 10], "lop": "long_scratch", "box_id": "b3", "chac": "unsure"}],
      "b": [{"bbox": [0, 0, 10, 10], "lop": "spaced_strand", "box_id": "b4", "chac": "sure"},
            {"bbox": [30, 30, 10, 10], "lop": "mold", "chac": "sure"}]}


def test_load_gt3_kinds_renames_and_sha(tmp_path):
    g = s0.load_gt3(_gt(tmp_path, GT), CFG)
    kinds = {b.get("box_id"): (b["lop"], b["kind"]) for v in g["boxes"].values() for b in v}
    assert kinds["b2"] == ("shadow", "nuisance") and kinds["b3"] == ("long_scratch", "ignore")
    assert kinds["b4"] == ("other", "defect") and kinds["b1"] == ("crushed", "defect")
    with pytest.raises(s0.Stage0Error):
        s0.load_gt3(_gt(tmp_path, GT), CFG, expect_sha256="deadbeef")
    assert s0.load_gt3(_gt(tmp_path, GT), CFG, expect_sha256=g["sha256"][:8])["sha256"] == g["sha256"]


def test_touch_both_ways_and_image_counts(tmp_path):
    assert s0.touch([2, 2, 4, 4], [0, 0, 10, 10]) and s0.touch([0, 0, 100, 100], [40, 40, 5, 5])
    assert not s0.touch([200, 200, 5, 5], [0, 0, 10, 10])
    g = s0.load_gt3(_gt(tmp_path, GT), CFG)
    preds = [{"box": [1, 1, 5, 5]}, {"box": [51, 1, 5, 5]}, {"box": [101, 1, 5, 5]}, {"box": [300, 300, 5, 5]}, {"box": [0, 0, 0, 5]}]
    c = s0.image_counts(preds, g["boxes"]["a"])
    # tam: 1 trung vet · 1 tren bong (FP + dem rieng) · 1 chi cham ignore (bo) · 1 FP · 1 box rong (bo)
    assert c == {"p_hit": 1, "p_n": 3, "g_hit": 1, "g_n": 1, "fp_on_shadow": 1, "n_drafts": 4}


def test_score_source_totals_ci_and_class(tmp_path):
    g = s0.load_gt3(_gt(tmp_path, GT), CFG)
    preds = {"a": [{"box": [1, 1, 5, 5]}], "b": [{"box": [1, 1, 5, 5]}, {"box": [500, 500, 5, 5]}]}
    r = s0.score_source(preds, g, {"a": "u1", "b": "u2"}, n_boot=200, seed=0)
    t = r["tam"]
    assert (t["p_hit"], t["p_n"], t["g_hit"], t["g_n"]) == (2, 3, 2, 3) and t["p"] == round(2 / 3, 4)
    assert r["recall_by_class"]["mold"] == {"r": 0.0, "n": 1} and r["recall_by_class"]["other"]["r"] == 1.0
    assert r["n_units"] == 2 and t["p_ci95"][0] <= t["p"] <= t["p_ci95"][1]
    assert r == s0.score_source(preds, g, {"a": "u1", "b": "u2"}, n_boot=200, seed=0)          # tat dinh
    assert r["drafts_per_image"] == {"mean": 1.5, "max": 2}


def test_paired_delta_zero_and_clear(tmp_path):
    g = s0.load_gt3(_gt(tmp_path, GT), CFG)
    good = s0.score_source({"a": [{"box": [1, 1, 5, 5]}], "b": [{"box": [1, 1, 5, 5]}, {"box": [31, 31, 5, 5]}]}, g, n_boot=50)
    d0 = s0.paired_delta(good["per_image"], good["per_image"], {}, g["images"], n_boot=100)
    assert d0["dR"]["obs"] == 0 and not d0["dR"]["clear"]
    bad = s0.score_source({}, g, n_boot=50)
    d = s0.paired_delta(bad["per_image"], good["per_image"], {}, g["images"], n_boot=100)
    assert d["dR"]["obs"] == 1.0 and d["dR"]["clear"]


def test_merge_n3_rule_provenance_deterministic():
    n1 = {"a": [{"box": [0, 0, 10, 10]}, {"box": [100, 100, 10, 10]}]}
    n2 = {"a": [{"box": [2, 2, 10, 10]}, {"box": [1, 1, 8, 8]}, {"box": [300, 300, 5, 5]}], "b": [{"box": [0, 0, 5, 5]}]}
    m = s0.merge_n3(n1, n2)
    src = [(p["box"], p["source"]) for p in m["a"]]
    assert src[0] == ([0, 0, 10, 10], "both") and m["a"][0]["n2_box"] == [2, 2, 10, 10]   # giu hinh hoc N1
    assert ([1, 1, 8, 8], "N2") in src                    # box N2 thu hai cung vet: giu rieng, khong gop 2 box N2
    assert ([300, 300, 5, 5], "N2") in src and ([100, 100, 10, 10], "N1") in src
    assert [p["source"] for p in m["b"]] == ["N2"] and m == s0.merge_n3(n1, n2)


def test_common_box_ids_and_restrict(tmp_path):
    a = s0.load_gt3(_gt(tmp_path, GT, "a.json"), CFG)
    gb = copy.deepcopy(GT)
    gb["a"][0]["bbox"] = [0, 0, 12, 10]                    # b1 doi hinh -> khong chung
    b = s0.load_gt3(_gt(tmp_path, gb, "b.json"), CFG)
    ids = s0.common_box_ids(a, b)
    assert "b1" not in ids and "b4" in ids
    r = s0.restrict(b, ids)
    assert [x["box_id"] for x in r["boxes"]["a"] if x["kind"] == "defect"] == []
    assert any(x["kind"] == "nuisance" for x in r["boxes"]["a"])


def test_score_named_class_and_complete(tmp_path):
    g = s0.load_gt3(_gt(tmp_path, GT), CFG)
    preds = {"a": [{"box": [1, 1, 5, 5], "class_id": "crushed", "mask_ok": True, "obb_ok": True}],
             "b": [{"box": [1, 1, 5, 5], "class_id": "crushed"}, {"box": [31, 31, 5, 5], "class_id": "mold", "mask_ok": True, "obb_ok": False}]}
    r = s0.score_named(preds, g)
    assert r["n_defects"] == 3 and r["tp_vi_tri_va_lop"] == 2 and r["annotation_hoan_chinh"] == 1
    assert r["recall_by_class"] == {"crushed": 1.0, "mold": 1.0, "other": 0.0}


def test_normalize_name_four_states():
    cl, nd = CFG["classes"], CFG["non_defect"]
    assert normalize_name("Dents", cl, nd) == ("matched", "crushed")
    assert normalize_name("long scratch along the strand", cl, nd) == ("matched", "long_scratch")
    assert normalize_name("Long scratches", cl, nd) == ("matched", "long_scratch")              # so nhieu -es (EXP-053 #1774)
    assert normalize_name("gouge", cl, nd) == ("needs_visual_classification", None)
    assert normalize_name("dirt", cl, nd) == ("needs_visual_classification", None)           # alias thuoc 2 lop
    assert normalize_name("bird nest", cl, nd) == ("other_flag", "other")
    assert normalize_name("tree shade", cl, nd) == ("non_defect", "shadow")
    boiler = [{"class_id": "crack", "aliases": ["fissure"]}, {"class_id": "corrosion", "aliases": ["rust"]},
              {"class_id": "steam_leak", "aliases": ["steam"]}]
    assert normalize_name("Rust patch", boiler) == ("matched", "corrosion")                  # doi khach khong sua code


def test_alias_r9_scrape_scraping_long_scratch_ontology_kept():                 # FID-018 §3.4.3 R9 · QD 141 / 143
    import yaml
    P = yaml.safe_load((Path(__file__).resolve().parents[1] / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))
    cl, nd = P["classes"], P.get("non_defect") or []
    for t in ("scrape", "Scraping", "scraping marks", "scrape along strand"):
        assert normalize_name(t, cl, nd) == ("matched", "long_scratch"), t
    assert normalize_name("gouge", cl, nd)[0] != "matched"                                   # mo ho — khong them
    assert P["class_card"]["ontology_version"] == "1.5"                                      # alias dong nghia khong tang ontology


def test_yaml_linevue_maps():
    p = yaml.safe_load((ROOT / "configs/projects/linevue.project.yaml").read_text(encoding="utf-8"))
    ren, nd = s0.class_maps(p)
    assert ren.get("bong_ram") == "shadow" and {"shadow", "bong_ram"} <= nd and ren.get("spaced_strand") == "other"
    # prompt gui model khong duoc dinh ghi chu yaml (loi #1754: `# Andy ...` nam trong khoi `>-` thanh chu cua domain)
    for k in ("domain", "roi_prompt", "detect_prompt"):
        assert "#" not in p[k], k
    assert all("#" not in t for c in p["classes"] + p["non_defect"] for t in c.get("prompts") or [])


def _src(p, r, n=1.0):
    return {"p": p, "r": r, "drafts_per_image": n}


def _d(lo, hi):
    return {"dP": {"obs": 0, "ci95": [lo, hi]}, "dR": {"obs": 0, "ci95": [lo, hi]}}


def test_stage0_signal_rules():
    assert stage0_signal({"N1": _src(0.4, 0.5), "N2": _src(0.6, 0.1)}, {})["signal"] == "PILOT_MANUAL"
    out = stage0_signal({"N1": _src(0.6, 0.3, 3), "N2": _src(0.55, 0.25, 2)}, {("N1", "N2"): _d(-0.1, 0.1)})
    assert out["signal"] == "PILOT_WITH_DRAFTS" and out["source"] == "N2" and out["candidates"] == ["N1", "N2"]
    # N1 qua nguong nhung thua ro N2 (N2 truot nguong P) -> khong ung vien -> TECH_INCONCLUSIVE
    out = stage0_signal({"N1": _src(0.6, 0.25), "N2": _src(0.45, 0.6)}, {("N1", "N2"): _d(0.05, 0.3)})
    assert out["signal"] == "TECH_INCONCLUSIVE"
    out = stage0_signal({"N1": _src(0.6, 0.25), "N2": _src(0.7, 0.6)}, {("N2", "N1"): _d(-0.4, -0.1)})
    assert out["signal"] == "PILOT_WITH_DRAFTS" and out["source"] == "N2"                     # chieu hieu nguoc lai


def test_record_signal_event_chain(tmp_path):
    cfg = {"schema_version": 1, "project_id": "pa", "independence_unit": "defect_id",
           "classes": [{"class_id": "crack", "name": "crack", "prompts": ["crack"]}]}
    st = ProjectStore(tmp_path, "pa")
    v = st.load_config(cfg)
    log = StateLog(st, v)
    log.define_all("andy")
    before = log.state("crack", v["classes"][0]["definition_version"])
    sc = tmp_path / "score.json"
    sc.write_text("{}", encoding="utf-8")
    e = record_signal(log, "PILOT_WITH_DRAFTS", "N1-P1", "andy", "tin hieu som", "GT3 v1.3", sc, "run1")
    assert e["kind"] == "STAGE0_SIGNAL_A" and e["to"] == "PILOT_WITH_DRAFTS" and e["evidence"][0]["sha256"]
    assert StateLog(st, v).state("crack", v["classes"][0]["definition_version"]) == before    # khong doi trang thai lop
    for bad in (("STAGE1_WITH_DRAFTS", "N1"), ("PILOT_WITH_DRAFTS", None)):
        with pytest.raises(DecisionError):
            record_signal(log, bad[0], bad[1], "andy", "x", "y", sc, "r")
    with pytest.raises(DecisionError):
        record_signal(log, "PILOT_MANUAL", None, "andy", "x", "y", tmp_path / "khong_co.json", "r")
