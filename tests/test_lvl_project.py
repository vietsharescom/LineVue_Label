"""@verifies SRS-CS-001 SRS-CS-011 — LVL-FID-002 v1.0 T1 (khai bao), T5 (tong quat), T7 (phien ban dinh nghia)."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl.project import ProjectError, check_definition_change, validate, validate_project  # noqa: E402

BASE = {"schema_version": 1, "project_id": "khach_a", "independence_unit": "defect_id",
        "classes": [{"class_id": "crack", "name": "Vết nứt", "definition_version": 1, "type": "box",
                     "prompts": ["a crack on the surface"], "anchors": []}]}


def cfg(**kw):
    c = copy.deepcopy(BASE)
    c.update(kw)
    return c


def cls(**kw):
    c = copy.deepcopy(BASE["classes"][0])
    c.update(kw)
    return c


# ---------------------------------------------------------------- T1
@pytest.mark.parametrize("bad", [
    cfg(classes=[cls(), cls(class_id="crack2", name="  vết   NỨT ")]),        # ten trung (hoa thuong / khoang trang)
    cfg(classes=[cls(), cls(class_id="CRACK")]),                             # class_id sai mau
    cfg(classes=[cls(), cls(name="Khac")]),                                  # class_id trung
    cfg(classes=[cls(prompts=["   "])]),                                     # prompt toan khoang trang
    cfg(classes=[cls(prompts=[])]),
    cfg(project_id="Khach A"),                                               # project_id sai mau
    cfg(classes=[cls(type="polygon")]),                                      # type ngoai danh sach
    cfg(classes=[]),
    {k: v for k, v in BASE.items() if k != "schema_version"},                # thieu schema_version
    cfg(schema_version=9),                                                   # khong ho tro
    cfg(classes=[cls(definition_version=0)]),
])
def test_t1_invalid(bad):
    with pytest.raises(ProjectError):
        validate_project(bad)


def test_t1_independence_unit_and_warnings():
    with pytest.raises(ProjectError):
        validate(cfg(), metadata_fields={"video", "seq"})                    # khai ma metadata khong co
    v = validate(cfg(), metadata_fields={"defect_id"})
    assert v["unit_fallback"] is False and v["warnings"] == []
    nofb = {k: val for k, val in BASE.items() if k != "independence_unit"}
    v2 = validate_project(nofb)
    assert v2["unit_fallback"] is True and any("lui ve group" in w for w in v2["warnings"])
    v3 = validate_project(cfg(classes=[cls(prompts=["a", "b"])]))
    assert any("prompts[0]" in w for w in v3["warnings"])


def test_t1_legacy_bench_path_still_one_validator():
    with pytest.raises(ProjectError):
        validate({})                                                          # FID-001: can >= 1 lop


# ---------------------------------------------------------------- T5
@pytest.mark.parametrize("n", [1, 5])
def test_t5_general(n):
    names = ["Vết nứt", "Sợi bị cong", "Mối hàn 🔧", "Spaced strands", "Ăn mòn  nặng"]
    c = cfg(classes=[cls(class_id=f"c{i}", name=names[i], prompts=[f"p{i}"]) for i in range(n)])
    v = validate_project(c)
    assert v["n_classes"] == n and [x["name"] for x in v["classes"]] == names[:n]


# ---------------------------------------------------------------- T7
def test_t7_definition_version():
    old = cfg()
    renamed = cfg(classes=[cls(name="Nứt bề mặt")])
    assert check_definition_change(old, renamed)
    assert validate_project(old)["classes"][0]["config_hash"] == validate_project(renamed)["classes"][0]["config_hash"]
    with pytest.raises(ProjectError):
        check_definition_change(old, cfg(classes=[cls(prompts=["a different prompt"])]))
    bumped = cfg(classes=[cls(prompts=["a different prompt"], definition_version=2)])
    assert check_definition_change(old, bumped)
    with pytest.raises(ProjectError):
        check_definition_change(bumped, old)                                  # khong giam phien ban


def test_type_list_box_point_298():
    """#298 / FID-002 v1.1: type [box, point] hop le; rong / trung / la -> loi; doi type phai tang definition_version (T7)."""
    import copy
    import pytest
    from lvl.project import ProjectError, check_definition_change, class_types, validate_project
    assert class_types({"type": "box"}) == ["box"] and class_types({"type": ["box", "point"]}) == ["box", "point"]
    for bad in ([], ["box", "box"], ["polygon"], 3):
        with pytest.raises(ProjectError):
            class_types({"class_id": "x", "type": bad})
    old = copy.deepcopy(BASE)
    new = copy.deepcopy(old)
    new["classes"][0]["type"] = ["box", "point"]
    with pytest.raises(ProjectError, match="definition_version"):
        check_definition_change(old, new)
    new["classes"][0]["definition_version"] = 2
    check_definition_change(old, new)
    assert validate_project(new)["classes"][0]["type"] == ["box", "point"]
