"""@verifies SRS-CS-004 SRS-CS-008 — LVL-FID-005 T2 (cham mask), T3 (hash), T6 (SAM 3 giup / hai + nhap sai lop) + OBB."""
import math

import numpy as np
import pytest
from _lvl_world import H, W, frozen, rect, world

from lvl import masks
from lvl.score_mask import (MaskGold, MaskPred, ScoreError, compare_evaluations, confusion_table, evaluation_config,
                            load_gold, paired_bootstrap, sam_helps, score_masks, write_evaluation)

FR = {"f1": "u1", "f2": "u2", "f3": "u3"}


def G(f, m, unit=None, label="c"):
    return MaskGold(f, label, m, unit or FR.get(f, f))


def P(f, m, label="c", box=None):
    return MaskPred(f, label, m, box)


# ---------------------------------------------------------------- T2
def test_t2_iou_known_values():
    a = rect(0, 0, 20, 10)
    assert masks.mask_iou(a, a) == 1.0
    assert math.isclose(masks.mask_iou(a, rect(10, 0, 20, 10)), 1 / 3)


def test_t2_cases():
    g = rect(0, 0, 20, 10)
    r = score_masks({"f1": "u1"}, [P("f1", g)], [G("f1", g)], n_boot=50)
    assert r["mask"]["tp"] == 1 and r["mask"]["e2e_iou"] == 1.0
    # IoU dung 0,3 -> TP: gold 30 cot, du doan 9 cot nam trong -> 9/30 = 0,3
    r = score_masks({"f1": "u1"}, [P("f1", rect(0, 0, 9, 10))], [G("f1", rect(0, 0, 30, 10))], n_boot=50)
    assert r["mask"]["tp"] == 1
    # du doan thua -> FP; 1 du doan phu 2 gold -> 1 TP + 1 FN
    r = score_masks({"f1": "u1"}, [P("f1", rect(0, 0, 40, 10))], [G("f1", rect(0, 0, 20, 10)), G("f1", rect(20, 0, 20, 10))], n_boot=50)
    assert (r["mask"]["tp"], r["mask"]["fn"]) == (1, 1)
    r = score_masks({"f1": "u1"}, [P("f1", g), P("f1", rect(50, 40, 10, 10))], [G("f1", g)], n_boot=50)
    assert r["mask"]["fp"] == 1
    # mask du doan rong -> invalid_pred + gold FN
    r = score_masks({"f1": "u1"}, [P("f1", np.zeros((H, W), np.uint8))], [G("f1", g)], n_boot=50)
    assert r["counts"]["invalid_pred"] == 1 and r["mask"]["fn"] == 1 and r["mask"]["e2e_iou"] == 0.0
    # mask gold rong -> loi du lieu
    with pytest.raises(ScoreError):
        score_masks({"f1": "u1"}, [], [G("f1", np.zeros((H, W), np.uint8))])
    # nhieu manh = 1 vat
    two = rect(0, 0, 10, 10) | rect(30, 0, 10, 10)
    r = score_masks({"f1": "u1"}, [P("f1", two)], [G("f1", two)], n_boot=50)
    assert (r["mask"]["tp"], r["mask"]["fp"], r["mask"]["fn"]) == (1, 0, 0)
    # sai kich thuoc -> loi
    with pytest.raises(ScoreError):
        score_masks({"f1": "u1"}, [P("f1", np.ones((5, 5), np.uint8))], [G("f1", g)])
    # anh am tinh khong sinh TP
    r = score_masks({"f1": "u1", "f2": "u2"}, [P("f2", g)], [G("f1", g)], n_boot=50)
    assert (r["mask"]["tp"], r["mask"]["fp"]) == (0, 1)


def test_t2_low_n_warning_and_obb():
    g = rect(10, 10, 40, 10)
    r = score_masks({"f1": "u1"}, [P("f1", g)], [G("f1", g)], n_boot=50)
    assert "warning" in r and r["obb"]["tp"] == 1 and r["obb"]["angle_err_deg_median"] == 0.0
    sq = rect(10, 10, 10, 10)                                             # vuong -> angle_unstable, khong bao goc
    r = score_masks({"f1": "u1"}, [P("f1", sq)], [G("f1", sq)], n_boot=50)
    assert r["obb"]["tp"] == 1 and r["obb"]["n_angle_pairs"] == 0
    assert masks.angle_diff(179, 1) == 2


def test_t2_bootstrap_by_unit_recomputes():
    fr = {f"f{i}": f"u{i}" for i in range(6)}
    golds = [G(f, rect(0, 0, 20, 10), u) for f, u in fr.items()]
    preds = [P(f, rect(0, 0, 20, 10)) for f in list(fr)[:3]]
    r1 = score_masks(fr, preds, golds, n_boot=300, seed=1)
    r2 = score_masks(fr, preds, golds, n_boot=300, seed=1)
    assert r1["mask"]["f1_ci95"] == r2["mask"]["f1_ci95"]                 # tat dinh
    lo, hi = r1["mask"]["f1_ci95"]
    assert lo < r1["mask"]["f1"] < hi


# ---------------------------------------------------------------- T6
def test_t6_sam_helps_delta_signs():
    fr = {"f1": "u1", "f2": "u2"}
    gb = [("f1", (10, 10, 20, 10)), ("f2", (10, 10, 20, 10))]
    good, bad = rect(10, 10, 20, 10), rect(40, 40, 5, 5)
    loose = (0, 0, 60, 40)                                                # box VLM long leo -> IoU thap
    up = sam_helps(fr, [MaskPred("f1", "c", good, loose), MaskPred("f2", "c", good, loose)], gb, n_boot=100)
    assert up["delta"] > 0
    same = sam_helps(fr, [MaskPred("f1", "c", good, (10, 10, 20, 10))], gb, n_boot=100)
    assert same["delta"] == 0
    down = sam_helps(fr, [MaskPred("f1", "c", bad, (10, 10, 20, 10))], gb, n_boot=100)
    assert down["delta"] < 0
    err = sam_helps(fr, [MaskPred("f1", "c", None, (10, 10, 20, 10))], gb, n_boot=100)
    assert err["sam_branch_errors"] == 1
    none = sam_helps(fr, [], gb, n_boot=100)                              # nhanh khong co du doan
    assert none["f1_a"] == 0 and none["f1_b"] == 0


def test_t6_paired_bootstrap_deterministic():
    fr = {f"f{i}": f"u{i}" for i in range(5)}
    a = {f: (1, 0, 0) if i % 2 else (0, 1, 1) for i, f in enumerate(fr)}
    b = {f: (1, 0, 0) for f in fr}
    x, y = paired_bootstrap(a, b, fr, 500, 4), paired_bootstrap(a, b, fr, 500, 4)
    assert x == y and x["delta"] > 0


def test_t6_confusion_by_unit_no_double_count():
    fr = {"f1": "u1", "f2": "u1", "f3": "u3"}
    gB = rect(0, 0, 20, 10)
    golds = [MaskGold("f1", "B", gB, "u1"), MaskGold("f2", "B", gB, "u1"), MaskGold("f3", "B", gB, "u3")]
    preds = [MaskPred("f1", "A", gB), MaskPred("f1", "A", gB), MaskPred("f2", "A", gB), MaskPred("f3", "C", gB)]
    t = confusion_table(fr, preds, golds)
    assert t["A|B"] == {"units": 1, "pairs": 2}                           # 2 khung cung don vi u1; gold dem 1 lan / anh
    assert t["C|B"] == {"units": 1, "pairs": 1}


# ---------------------------------------------------------------- T3 hash
def test_t3_eval_hashes_and_compare(tmp_path):
    w = world(tmp_path)
    v, _ = frozen(w)
    st = w["store"]
    golds, meta = load_gold(st, "crack", v, "cham", "andy")
    d = st.write_json("preds", "crack_draft.json", {"preds": []}, class_id="crack", definition_version=1)
    res = score_masks(meta["frame_units"], [P(g.frame_id, g.mask, "crack") for g in golds], golds, n_boot=50)
    cl = w["cfg"]["classes"][0]
    e1 = write_evaluation(st, cl, meta, results=res, model={"id": "m1"}, prompt="crack", selection_set="dev",
                          draft_path=d, unit_fallback=False)
    e2 = write_evaluation(st, cl, meta, results=res, model={"id": "m2"}, prompt="crack", selection_set="dev",
                          draft_path=d, unit_fallback=False)
    assert compare_evaluations(st, "crack", e1["evaluation_id"], e2["evaluation_id"])
    with pytest.raises(ScoreError):
        write_evaluation(st, cl, meta, results=res, model={"id": "m"}, prompt="p", selection_set="gold", draft_path=d,
                         unit_fallback=False)
    meta2 = dict(meta, annotation_hash="x" * 64)                          # gold khac noi dung
    e3 = write_evaluation(st, cl, meta2, results=res, model={"id": "m3"}, prompt="crack", selection_set="dev",
                          draft_path=d, unit_fallback=False)
    with pytest.raises(ScoreError):
        compare_evaluations(st, "crack", e1["evaluation_id"], e3["evaluation_id"])
    from lvl.score_mask import _h
    assert _h(evaluation_config(0.3)) != _h(evaluation_config(0.5))       # doi nguong -> evaluation_config_hash doi
    box_only = write_evaluation(st, cl, meta, results={}, model={"id": "vlm"}, prompt="crack", selection_set="dev",
                                draft_path=d, unit_fallback=False, box_results={"f1": 0.5})
    rec = st.read_json("scores", f"crack/{box_only['evaluation_id']}.json")
    assert rec["mask"].startswith("chua co") and rec["box"] == {"f1": 0.5}


# ----------------------------------------------------------------------------- Dice + clDice (FID-012 v1.3 §4, EXP-025)
def test_dice_and_cldice_known_values():
    g = np.zeros((40, 40), np.uint8)
    g[10:12, 5:35] = 1                                   # vet dai manh ngang
    assert masks.dice(g, g) == 1.0 and masks.cldice(g, g) == 1.0
    half = np.zeros_like(g)
    half[10:12, 5:20] = 1                                # phu nua chieu dai
    assert abs(masks.dice(half, g) - 2 * 30 / 90) < 1e-9
    c = masks.cldice(half, g)
    assert 0.5 < c < 0.8                                 # Tprec = 1, Tsens ~ 0,5
    blob = np.zeros_like(g)
    blob[0:40, 0:40] = 1                                 # mask phinh ca khung: Tsens 1, Tprec thap
    assert masks.cldice(blob, g) < 0.3
    assert masks.cldice(np.zeros_like(g), g) == 0.0 and masks.dice(np.zeros_like(g), np.zeros_like(g)) == 0.0


def test_skeleton_thin_and_inside():
    m = np.zeros((30, 30), np.uint8)
    m[5:25, 10:16] = 1
    sk = masks.skeleton(m)
    assert sk.any() and not (sk & ~m.astype(bool)).any() and sk.sum() < m.sum() / 2   # rong 6 px -> duong giua 2 px + nhanh goc
    full = np.ones((10, 10), np.uint8)                   # mask cham bien anh: van dung (vien = 0), khong lap vo han
    assert masks.skeleton(full).any()


def test_crop_union_scores_identical():
    """Cham nhanh (Andy #876): cat ve hop bao chung khong doi IoU / Dice / clDice / so manh."""
    from lvl import geometry
    rng = np.random.default_rng(1)
    for _ in range(20):
        g = np.zeros((60, 90), bool)
        y, x = rng.integers(0, 50), rng.integers(0, 80)
        g[y:y + rng.integers(2, 10), x:x + rng.integers(2, 10)] = True
        p = np.roll(g, int(rng.integers(-5, 6)), axis=1) | (rng.random((60, 90)) > 0.995)
        pc, gc = masks.crop_union(p, g)
        assert pc.shape == gc.shape and pc.size <= p.size
        assert masks.mask_iou(p, g) == masks.mask_iou(pc, gc) and masks.dice(p, g) == masks.dice(pc, gc)
        assert masks.cldice(p, g) == masks.cldice(pc, gc) and geometry.n_parts(p) == geometry.n_parts(pc)
    z = np.zeros((5, 5), bool)
    assert masks.crop_union(z, z)[0].shape == (5, 5)
