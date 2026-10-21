"""@verifies SRS-P1-005 SRS-P1-006 — LVL-FID-008 v1.2 §3.10c P19 (nguon tim vung: cau hoi mo, loc ca cap, NMS giu
merged_from, dem mau so, K5 tren co thuc nhan, mask o -> anh goc) + P27 (merged_from) — phan khong GPU."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np
import pytest

from lvl import prep, region
from lvl.prep import PrepError
from lvl.stage1 import REGION

T0, T1 = (800, 0, 1150, 400), (800, 360, 1150, 760)             # 2 o doc chong 40 px
D = (1050, 1200)                                                 # co thiet ke


def ans(tile, raw, resized=D, run="r1"):
    return {"tile": tile, "design_wh": D, "rec": {"raw": raw, "img_wh": list(D), "resized_wh": list(resized)}, "run_id": run}


def test_prompt_has_no_class_names_and_negatives():
    p = region.build_prompt(["shadows of trees or wires are not defects"])
    assert "welded" not in p and "spaced" not in p and "crushed" not in p and "Shadows of trees" in p and "[]" in p


def test_postprocess_filter_nms_counts():
    whole = '[{"bbox_2d": [100, 0, 600, 980], "label": "defect"}]'                        # 98 % chieu dai o -> loc
    a = '[{"bbox_2d": [400, 950, 500, 1000], "label": "defect"}, {"bbox_2d": [100, 100, 200, 200], "label": "defect"}]'
    b = '[{"bbox_2d": [400, 50, 500, 100], "label": "defect"}]'                           # cung vet o vung chong (y 380-400)
    r = region.postprocess("img", [ans(T0, whole), ans(T0, a), ans(T1, b, run="r2"), ans(T1, "toi khong chac")])
    c = r["counts"]
    assert c["raw"] == 4 and c["filtered_whole"] == 1 and c["unreadable"] == 1 and c["after_nms"] == 2
    merged = [x for x in r["boxes"] if len(x["merged_from"]) == 2][0]
    assert {m["tile"] for m in merged["merged_from"]} == {1, 2} and {m["run_id"] for m in merged["merged_from"]} == {"r1", "r2"}
    small = [x for x in r["boxes"] if len(x["merged_from"]) == 1][0]["box"]           # [100,100,200,200] o T0 -> anh goc
    assert small == pytest.approx([835.0, 40.0, 35.0, 40.0])


def test_postprocess_k5_blocks():
    with pytest.raises(PrepError, match="K5"):
        region.postprocess("img", [ans(T0, "[]", resized=(840, 960))])


def test_paste_tile_mask_and_drafts():
    m = np.zeros((400, 350), bool)
    m[10:20, 30:40] = True
    full = region.paste_tile_mask(m, T0, 1920, 1080)
    ys, xs = np.nonzero(full)
    assert (xs.min(), ys.min()) == (830, 10) and full.sum() == 100
    with pytest.raises(PrepError):
        region.paste_tile_mask(np.zeros((5, 5), bool), T0, 1920, 1080)
    d = region.to_drafts("img", "sha", [{"box": [1, 2, 3, 4], "merged_from": [{"tile": 0}]}], prep_hash="ph", degraded=False,
                         model="Qwen/Qwen3-VL-4B-Instruct", source_run_id="run")
    assert d[0]["class_id"] == REGION and d[0]["score"] is None and d[0]["score_kind"] == "qwen_region"
    assert prep.tile_to_image([0, 0, 1000, 1000], T0) == [800, 0, 350, 400]
