"""Test lvl.anchors — LVL-FID-015 v1.0 §7 (khong GPU)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lvl import anchors as A  # noqa: E402


def _a(aid, unit, cls, emb, sha=None):
    return {"anchor_id": aid, "unit": unit, "cls": cls, "emb": np.asarray(emb, float), "sha256": sha or f"sha-{aid}"}


def test_grid_is_exactly_15():
    assert len(A.GRID) == 15 and len(A.EMBEDDINGS) == 5 and len(set(A.GRID)) == 15
    assert 10 not in A.K_VALUES and A.K_VALUES == (1, 3, 5, "all")


def test_crop_keeps_aspect_and_pads():
    img = np.arange(100 * 200).reshape(100, 200).astype(np.int32)
    out, (ox, oy) = A.crop_square(img, (50, 40, 80, 10), margin=0)
    assert out.shape == (80, 80)                            # vuong, canh = canh dai
    assert (out[:35] == A.GRAY).all() and (out[45:] == A.GRAY).all()   # dem tren / duoi (vet dai manh khong meo)
    assert (out[35:45] == img[40:50, 50:130]).all() and (ox, oy) == (50, 5)
    big, _ = A.crop_square(img, (50, 40, 80, 10), margin=0.5)
    assert big.shape[0] == 160                              # le 0,5 x canh box MOI PHIA: 80 + 2 x 40


def test_early_mask_grays_outside():
    crop = np.full((4, 4, 3), 7, np.uint8)
    m = np.zeros((4, 4), bool)
    m[1:3, 1:3] = True
    out = A.early_mask(crop, m)
    assert (out[m] == 7).all() and (out[~m] == A.GRAY).all() and (crop == 7).all()


def test_patch_membership_half_cover_and_fallback():
    m = np.zeros((28, 28), bool)
    m[0:14, 0:7] = True                                     # phu dung 50 % patch (0,0) cua luoi 2 x 2
    sel, n = A.patch_membership(m, (2, 2))
    assert n == 1 and sel[0, 0]
    tokens = np.arange(2 * 2 * 3, dtype=float).reshape(2, 2, 3)
    v, meta = A.region_embedding("E-mask", cls_token=np.ones(3) * 9, tokens=tokens, sel=sel)
    assert meta["low_patch_count"] and meta["embedding_fallback"] == "E-crop25" and (v == 9).all()
    full = np.ones((2, 2), bool)
    sel4 = np.ones((2, 2), bool)
    v2, meta2 = A.region_embedding("E-early", cls_token=None, tokens=tokens, sel=sel4)
    assert not meta2["low_patch_count"] and np.allclose(v2, tokens[full].mean(0)) and meta2["patches_in_mask"] == 4
    with pytest.raises(A.AnchorError):
        A.region_embedding("E-mask", tokens=tokens, sel=sel)   # it patch ma khong co CLS de fallback


def _items():
    its = []
    for c, nu in (("bent", 11), ("spaced", 20)):
        for u in range(nu):
            its += [{"unit": f"{c}{u}", "cls": c}] * 3
    return its


def test_split_by_unit_80_20_no_overlap():
    roles = A.split_units(_items(), 0.8, seed=1)
    for c, nu in (("bent", 11), ("spaced", 20)):
        a = [u for u, r in roles.items() if u.startswith(c) and r == "A-anchor"]
        assert len(a) == round(0.8 * nu)
    assert roles == A.split_units(_items(), 0.8, seed=1) != A.split_units(_items(), 0.8, seed=2)
    with pytest.raises(A.AnchorError):
        A.split_units([{"unit": "x", "cls": "a"}, {"unit": "x", "cls": "b"}])


def test_near_dup_moves_dev_unit_to_anchor():
    roles = {"u1": "A-anchor", "u2": "A-dev", "u3": "A-dev", "u4": "A-dev"}
    new, moved = A.fix_near_dups(roles, [("u1", "u2"), ("u2", "u3"), ("u3", "u3")])
    assert moved == ["u2", "u3"] and new["u2"] == new["u3"] == "A-anchor" and new["u4"] == "A-dev"


def test_check_disjoint_rejects_gold_and_dev():
    an = [_a("a1", "u1", "x", [1, 0]), _a("a2", "u2", "x", [0, 1], sha="S")]
    assert A.check_disjoint(an, gold_shas={"Z"}, gold_units={"g"}, dev_units={"d"})
    for kw in ({"gold_shas": {"S"}}, {"gold_units": {"u1"}}, {"dev_units": {"u2"}}):
        with pytest.raises(A.AnchorError):
            A.check_disjoint(an, **kw)


def test_sample_k_distinct_units_seeded_and_not_applicable():
    an = [_a(f"a{u}_{f}", f"u{u}", "x", [1, 0]) for u in range(6) for f in range(3)]
    s = A.sample_k(an, 5, draw=0, seed=3)
    assert len(s) == 5 and len({a["unit"] for a in s}) == 5
    assert [a["anchor_id"] for a in s] == [a["anchor_id"] for a in A.sample_k(an, 5, draw=0, seed=3)]
    assert [a["anchor_id"] for a in s] != [a["anchor_id"] for a in A.sample_k(an, 5, draw=1, seed=3)]
    assert A.sample_k(an[:6], 5, 0) is None                 # 2 loi vat ly < K -> khong ap dung
    assert len(A.sample_k(an, "all", 0)) == 18
    with pytest.raises(A.AnchorError):
        A.sample_k(an, 10, 0)


def _bank_anchors(n_units_x=10, per=2):
    rng = np.random.default_rng(0)
    an = {"x": [], "y": []}
    for u in range(n_units_x):
        for f in range(per):
            an["x"].append(_a(f"x{u}_{f}", f"xu{u}", "x", [1, 0.1 * (u % 2), rng.normal() * 0.01]))
    for u in range(3):
        an["y"].append(_a(f"y{u}", f"yu{u}", "y", [0, 1, 0]))
    return an


def test_bank_proto_knn_multi_and_multi_rule():
    bank = A.build_bank(_bank_anchors(), seed=0)
    assert np.allclose(np.linalg.norm(bank["x"]["proto"]), 1)
    assert bank["x"]["centers"] is not None and bank["x"]["centers"].shape[0] == 4     # 20 anchors, 10 loi -> 4 cum
    assert bank["y"]["centers"] is None and "khong ap dung" in bank["y"]["multi_note"]  # 3 loi < 8
    q = np.array([0.9, 0.1, 0])
    for m in A.METHODS:
        s = A.class_scores(q, bank, m)
        assert s["x"] > s["y"]
    sp, sk = A.class_scores([0, 1, 0], bank, "S-proto"), A.class_scores([0, 1, 0], bank, "S-knn")
    assert sk["y"] == pytest.approx(1.0) and sp["y"] == pytest.approx(1.0)
    b2 = A.build_bank(_bank_anchors(), seed=0)
    assert np.allclose(b2["x"]["centers"], bank["x"]["centers"])                     # cung seed -> cung tam


def test_prototype_is_normalized_mean():
    bank = A.build_bank({"x": [_a("a", "u1", "x", [3, 0]), _a("b", "u2", "x", [0, 4])]})
    assert np.allclose(bank["x"]["proto"], np.array([1, 1]) / np.sqrt(2))


def test_suggest_statuses_boundaries():
    s = A.suggest({"a": 0.8, "b": 0.7, "c": 0.1}, tau=0.5, delta=0.1)
    assert s["status"] == "suggest" and [x["class_id"] for x in s["suggestions"]] == ["a", "b", "c"]
    assert s["gap"] == pytest.approx(0.1)
    assert A.suggest({"a": 0.8, "b": 0.75}, 0.5, 0.1)["status"] == "uncertain_known"
    assert A.suggest({"a": 0.4, "b": 0.1}, 0.5, 0.1)["status"] == "possible_new_class"
    assert set(A.STATUSES) == {"suggest", "uncertain_known", "possible_new_class"}            # khong co "not_defect"


def test_nearest_anchors_carry_version():
    bank = A.build_bank(_bank_anchors())
    na = A.nearest_anchors(np.array([0, 1, 0]), bank, n=3, version="v123")
    assert len(na) == 3 and na[0]["class_id"] == "y" and all(x["anchors_version"] == "v123" for x in na)


def test_coverage_accuracy_hand_example():
    rows = [{"s1": 0.9, "gap": 0.3, "correct": True}, {"s1": 0.8, "gap": 0.05, "correct": False},
            {"s1": 0.3, "gap": 0.2, "correct": False}, {"s1": 0.7, "gap": 0.2, "correct": True}]
    pts = {(p["tau"], p["delta"]): p for p in A.coverage_accuracy(rows, [0.5], [0.0, 0.1, 0.5])}
    assert pts[(0.5, 0.0)]["coverage"] == 0.75 and pts[(0.5, 0.0)]["accuracy"] == pytest.approx(2 / 3)
    assert pts[(0.5, 0.1)]["coverage"] == 0.5 and pts[(0.5, 0.1)]["accuracy"] == 1.0
    assert pts[(0.5, 0.5)]["accuracy"] is None


def test_anchors_version_changes_with_set():
    an = [_a("a1", "u1", "x", [1]), _a("a2", "u2", "x", [1])]
    v = A.anchors_version(an)
    assert v == A.anchors_version(list(reversed(an))) and v != A.anchors_version(an[:1]) and len(v) == 64
