"""@verifies SRS-P1-005 SRS-P1-006 — LVL-FID-008 v1.2 §3.10d: P20 (hai thuoc + tran SAM 3) · P26 (cong PASS / FAIL /
INCONCLUSIVE theo KTC) · P27 (mau so gom box bi loc oan) · P28 (pheu tich luy: tang sau <= tang truoc; E10 doc lap)."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np

from lvl import region_score as rs


def m(x, y, w, h, H=100, W=100):
    a = np.zeros((H, W), bool)
    a[y:y + h, x:x + w] = True
    return a


GOLD = {"a": [{"bbox": [10, 10, 10, 10], "mask": m(10, 10, 10, 10), "class_id": "crushed", "unit": "u1"},
              {"bbox": [50, 50, 10, 30], "mask": m(50, 50, 10, 30), "class_id": "long_scratch", "unit": "u1"}],
        "b": [{"bbox": [20, 20, 8, 8], "mask": m(20, 20, 8, 8), "class_id": "deposit", "unit": "u2"}], "g": []}
IMGS = {"a": "Anomaly", "b": "Anomaly", "g": "Good"}
UNITS = {"a": "u1", "b": "u2", "g": "u3"}
PRED = {"a": [{"box": [10, 10, 10, 10], "mask": m(10, 10, 10, 10), "class_id": "crushed", "annotation_id": "x1"},
              {"box": [52, 48, 10, 30], "mask": m(70, 0, 10, 10), "class_id": "_region", "annotation_id": "x2"}],
        "b": [{"box": [60, 60, 10, 10], "class_id": "_region"}],
        "g": [{"box": [5, 5, 5, 5], "class_id": "_region"}]}


def test_p20_p27_denominators_and_two_rulers():
    r = rs.score(PRED, GOLD, IMGS, UNITS, counts_src={"raw": 9, "filtered_whole": 4, "after_nms": 4, "unreadable": 1},
                 filtered={"b": [[18, 18, 12, 12], [0, 0, 100, 100]], "g": [[0, 0, 100, 100]]}, n_boot=200)
    d = r["denominators"]
    assert (d["n_images"], d["n_anomaly"], d["n_good"], d["n_gold_defects"]) == (3, 2, 1, 3)
    assert d["gold_by_class"]["crushed"] == {"defects": 1, "units": 1}
    assert d["filtered_touching_gold"] == 1 and d["filtered_would_match_gold"] == 1    # box ca anh (tam 50,50) khong tinh
    assert d["raw"] == 9 and d["unreadable"] == 1 and d["matching"].startswith("hungarian")
    assert r["region"]["0.3"]["tp"] == 2 and r["region"]["0.3"]["fp"] == 2 and r["region"]["0.3"]["fn"] == 1
    assert r["region"]["0.5"]["tp"] == 2 and r["e10_class_aware"]["tp"] == 1               # E10 bao doc lap


def test_p28_funnel_cumulative():
    r = rs.score(PRED, GOLD, IMGS, UNITS, accepted_ids={"x1"}, n_boot=50)
    n = [f["n"] for f in r["funnel"]]
    assert n == [2, 2, 1, 1, 1] and all(n[k + 1] <= n[k] for k in range(4))
    assert r["masks"]["n"] == 2 and 0 < r["masks"]["miou_on_matched"] < 1
    assert rs.score(PRED, GOLD, IMGS, UNITS, n_boot=50)["funnel"][4]["n"] is None    # chua co CVAT


def test_p26_gate_three_outcomes():
    def res(pl, ph, rl, rh):
        return {"0.3": {"precision": (pl + ph) / 2, "recall": (rl + rh) / 2, "precision_ci95": [pl, ph],
                        "recall_ci95": [rl, rh], "n_units": 10}}
    assert rs.gate(res(0.6, 0.9, 0.35, 0.6), 0.5, 0.3)["outcome"] == "PASS"
    assert rs.gate(res(0.1, 0.4, 0.4, 0.6), 0.5, 0.3)["outcome"] == "FAIL"
    g = rs.gate(res(0.3, 0.8, 0.2, 0.5), 0.5, 0.3)
    assert g["outcome"] == "INCONCLUSIVE" and g["kind"] == "pilot_threshold"


def test_ceiling_conditional():
    c = rs.ceiling({"a": [m(10, 10, 10, 10), m(50, 50, 10, 20)]}, GOLD)
    assert c["n"] == 2 and c["miou"] == round((1 + 20 / 30) / 2, 4) and "dieu kien" in c["note"]
