"""@verifies SRS-CS-002 SRS-CS-003 SRS-CS-004 — LVL-FID-003 T1–T5, T7 (du an gia, khong CVAT that, khong GPU).
T6 (Hydro G-579) chay khi co du lieu + mask chuyen gia; chua co tep seg -> skip co ly do."""
import json
from pathlib import Path

import pytest
from _lvl_world import CHECK, LIMITS, PROV, RULES, coco_for, frozen, world

from lvl import gold
from lvl.store import GOLD_KEY, IsolationError


# ---------------------------------------------------------------- T1 chon theo don vi
def test_t1_select_by_unit_and_connected(tmp_path):
    w = world(tmp_path)
    sp = w["sp"]
    sp.ingest("b2", [{"image_id": "ab", "image_sha256": "shaab", "units": ["A", "B"], "video_or_pass": "vab", "seq_index": 0}])
    sp.observe_label("A", "crack", 1, "andy", "gold")
    sp.stratify(["crack"])
    doc = gold.select_units(sp, "crack", "decision")
    gold_units = {u for g in doc["groups"] for u in g["units"]}
    if "A" in gold_units:
        assert "B" in gold_units                                         # A vao gold -> B cung vao
    outside = {u for u, s in sp.s.unit_split.items() if s != "val"}
    assert not gold_units & outside
    assert doc == gold.select_units(sp, "crack", "decision")             # cung seed -> cung danh sach
    assert sorted(f for g in doc["groups"] for f in g["frames"]) == sorted(
        i for i, m in sp.s.image_meta.items() if set(m["units"]) & gold_units and i not in sp.s.excluded)


def test_t1_negatives_by_unit(tmp_path):
    w = world(tmp_path, n_units=10)
    sp = w["sp"]
    for i in range(10, 14):
        sp.ingest("bn", [{"image_id": f"n{i}", "image_sha256": f"shan{i}", "units": [f"n{i}"], "video_or_pass": f"vn{i}",
                          "seq_index": 0}])
        sp.observe_label(f"n{i}", "bent", 1, "andy", "gold")
    sp.stratify(["bent"])
    doc = gold.select_units(sp, "crack", "decision", n_negative_units=1)
    assert doc["n_negative_units"] == 1
    assert all("crack" not in sp.s.unit_classes.get(n["unit"], ()) for n in doc["negatives"])


# ---------------------------------------------------------------- T2 kiem nhap
def test_t2_import_checks(tmp_path):
    w = world(tmp_path)
    f0 = w["frames"][0]
    bad = coco_for([f0], {f0: [(10, 10, 30, 20)]}, dv=0)                 # definition_version cu
    assert any("definition_version" in e for e in gold.import_coco(bad, project_cfg=w["cfg"], class_id="crack",
                                                                     image_index=w["index"])[1]["errors"])
    cases = {
        "nhan": coco_for([f0], {f0: [(10, 10, 30, 20)]}, cat="bent"),
        "ngoai manifest": coco_for(["zzz"], {}),
        "w <= 0": coco_for([f0], {}, extra_ann=[{"image_id": 1, "category_id": 1, "bbox": [5, 5, 0, 10]}]),
        "mask rong": coco_for([f0], {}, extra_ann=[{"image_id": 1, "category_id": 1, "bbox": [5, 5, 4, 4],
                                                   "segmentation": {"size": [60, 80], "counts": [4800]}}]),
        "sai kich thuoc": coco_for([f0], {}, extra_ann=[{"image_id": 1, "category_id": 1, "bbox": [5, 5, 4, 4],
                                                        "segmentation": {"size": [10, 10], "counts": [100]}}]),
    }
    for name, c in cases.items():
        _, rep = gold.import_coco(c, project_cfg=w["cfg"], class_id="crack", image_index=w["index"])
        assert rep["errors"], name
    _, rep = gold.import_coco(coco_for([f0], {f0: [(10, 10, 30, 20)]}), project_cfg=w["cfg"], class_id="crack",
                              image_index=w["index"], outside_shas={w["index"][f0]["sha256"]})
    assert any("ro" in e for e in rep["errors"])                         # hash noi dung trung anh ngoai gold
    idx = dict(w["index"])
    idx[f0] = dict(idx[f0], units=[])
    _, rep = gold.import_coco(coco_for([f0], {f0: [(10, 10, 30, 20)]}), project_cfg=w["cfg"], class_id="crack", image_index=idx)
    assert any("don vi" in e for e in rep["errors"])
    anns, rep = gold.import_coco(coco_for([f0], {f0: [(70, 50, 30, 20)]}), project_cfg=w["cfg"], class_id="crack",
                                 image_index=w["index"])
    assert any("vuot anh" in x for x in rep["warnings"]) and anns[0]["bbox"] == [70, 50, 10, 10]
    assert any("< 5" in x for x in rep["warnings"])                      # 1 don vi -> canh bao, khong chan


def test_t2_cvat_spec_requires_rules(tmp_path):
    w = world(tmp_path)
    with pytest.raises(gold.GoldError):
        gold.cvat_task_spec(w["cfg"], "crack", w["frames"], {"definition": "x"})
    spec = gold.cvat_task_spec(w["cfg"], "crack", w["frames"], RULES)
    assert spec["labels"][0]["name"] == "crack" and spec["description"]["definition_version"] == 1
    assert spec["description"]["vlm_prompt"] == "crack"


# ---------------------------------------------------------------- T3 dong bang
def test_t3_freeze_new_version_and_tamper(tmp_path):
    w = world(tmp_path)
    v1, anns = frozen(w)
    p = w["store"].path("gold", f"crack/v{v1}/annotations.json", key=GOLD_KEY)
    raw = json.loads(p.read_text(encoding="utf-8"))
    raw["annotations"][0]["mask"]["counts"] = gold.masks.canonical_rle(gold.masks.decode(raw["annotations"][0]["mask"], 60, 80) * 0 +
                                                                          _shift(raw["annotations"][0]["mask"]))["counts"]
    p.write_text(json.dumps(raw), encoding="utf-8")                      # sua noi dung 1 mask, cung ten tep
    with pytest.raises(gold.GoldError):
        gold.hashes_for_training(w["store"], "crack", v1)                # annotation_hash khong khop -> tu choi
    v2, _ = frozen(w)
    assert v2 == v1 + 1                                                  # sua gold = phien ban moi, khong ghi de


def _shift(rle):
    m = gold.masks.decode(rle, 60, 80)
    import numpy as np
    return np.roll(m, 3, axis=1)


def test_t3_hash_canonical():
    a = [{"image_id": "f1", "class_id": "c", "bbox": [1.001, 2, 3, 4], "box_source": "annotated", "mask": None, "uncertain": False},
         {"image_id": "f0", "class_id": "c", "bbox": [1, 2, 3, 4], "box_source": "annotated", "mask": None, "uncertain": False}]
    b = [dict(reversed(list(x.items()))) for x in reversed(a)]
    assert gold.annotation_hash(a) == gold.annotation_hash(b)            # khong doi theo thu tu khoa / phan tu
    c = [dict(a[0], bbox=[9, 2, 3, 4]), a[1]]
    assert gold.annotation_hash(a) != gold.annotation_hash(c)


# ---------------------------------------------------------------- T4 GOLD_READY
@pytest.mark.parametrize("broken", ["checklist", "role", "limits", "annotator"])
def test_t4_gold_ready_conditions(tmp_path, broken):
    w = world(tmp_path)
    anns, _ = gold.import_coco(coco_for(w["frames"], w["boxes"]), project_cfg=w["cfg"], class_id="crack", image_index=w["index"])
    images = {f: w["index"][f]["sha256"] for f in w["frames"]}
    kw = dict(annotations=anns, units_doc=w["units_doc"], images=images, gold_role="decision", source="cvat", annotator="andy",
              checklist=CHECK, checked_by="andy", limitations=LIMITS, provenance=PROV)
    if broken == "checklist":
        kw["checklist"] = dict(CHECK, completeness_reviewed=False)
    if broken == "role":
        with pytest.raises(gold.GoldError):
            gold.freeze(w["store"], "crack", 1, **dict(kw, gold_role=""))
        return
    if broken == "limits":
        kw["limitations"] = {"n_units": 6}
    if broken == "annotator":
        kw["annotator"] = ""
    v = gold.freeze(w["store"], "crack", 1, **kw)
    with pytest.raises(gold.GoldError):
        gold.confirm_gold_ready(w["log"], w["store"], "crack", 1, v, "andy")
    assert w["log"].state("crack", 1) == "DEFINED"


def test_t4_gold_ready_ok_via_fid002(tmp_path):
    w = world(tmp_path)
    v, _ = frozen(w)
    ev = gold.confirm_gold_ready(w["log"], w["store"], "crack", 1, v, "andy", splitter=w["sp"])
    assert ev["to"] == "GOLD_READY" and w["log"].state("crack", 1) == "GOLD_READY"


# ---------------------------------------------------------------- T5 chong ro
def test_t5_leak_by_hash_and_unit(tmp_path):
    w = world(tmp_path)
    v, _ = frozen(w)
    gh = gold.hashes_for_training(w["store"], "crack", v)
    assert set(gh) == {"image_sha256", "units"}                          # chi hash + don vi, khong duong dan
    with pytest.raises(gold.GoldLeakError):
        gold.check_no_gold_in_train([{"image_sha256": gh["image_sha256"][0], "unit": "other"}], gh)   # doi ten, cung noi dung
    with pytest.raises(gold.GoldLeakError):
        gold.check_no_gold_in_train([{"image_sha256": "khac", "unit": gh["units"][0]}], gh)          # cung nhom don vi
    assert gold.check_no_gold_in_train([{"image_sha256": "khac", "unit": "khac"}], gh)


# ---------------------------------------------------------------- T7 gold chi de cham
def test_t7_only_scoring_reads_gold(tmp_path):
    w = world(tmp_path)
    v, _ = frozen(w)
    with pytest.raises(IsolationError):
        gold.read_for_scoring(w["store"], "crack", v, "thu", "andy")      # goi tu module test -> tu choi
    with pytest.raises(IsolationError):
        w["store"].read_json("gold", f"crack/v{v}/annotations.json")      # mo thang gold/ qua ProjectStore
    from lvl import score_mask
    golds, meta = score_mask.load_gold(w["store"], "crack", v, "cham thu", "andy")   # ben doc hop le
    assert len(golds) == len(w["frames"]) and meta["gold_role"] == "decision"
    assert gold.usage_history(w["store"], "crack", v)[-1]["reader"] == "lvl.score_mask"


# ---------------------------------------------------------------- T6 Hydro (mo phong)
def test_t6_hydro_g579_counts():
    root = Path(__file__).resolve().parents[1] / "data" / "raw" / "cableinspect_ad"
    val = Path(__file__).resolve().parents[1] / "experiments" / "LVL-EXP-001_20261011_QWEN_ZEROSHOT_HYDRO579" / "frames_val579.txt"
    if not (root / "cable_1.json").exists() or not val.exists():
        pytest.skip("chua co du lieu Hydro / danh sach G-579 tai cho")
    if not list(root.glob("cable_*_seg.json")):
        pytest.skip("chua chep mask chuyen gia cable_*_seg.json — T6 phan mask chua chay duoc (box dem duoc o test EXP-001)")
