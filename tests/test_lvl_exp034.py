"""Test EXP-034 exp034.py (README v0.2 §2.1–§2.5, §3.1) — CPU, du lieu gia nho, encoder gia; khong GPU, khong doc Hydro."""
import copy
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("exp034", ROOT / "experiments/LVL-EXP-034_20261018_GOI_Y_NHAN_ANCHORS_A1/exp034.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)
A = X.A
CLASSES = ("bent", "deposit", "spaced")


def _regions(n_units=10, frames_per_unit=2, classes=CLASSES):
    out = []
    for c in classes:
        for u in range(n_units):
            for k in range(frames_per_unit):
                f = f"F_{c}_{u}_{k}"
                out.append({"region_id": f"{f}#0", "frame": f, "k": 0, "cls": c, "unit": f"U{c}{u}", "defect": f"U{c}{u}|{c}",
                            "mode": "mask" if k == 0 else "box", "box": [10.0, 10.0, 20.0, 12.0], "wh": [64, 48],
                            "video": f"V{u % 3}", "sha256": f"sha-{f}"})
    return out


def _guard(regions, gold_frames=(), gold_units=()):
    return {"train": {r["frame"] for r in regions}, "gold_frames": set(gold_frames), "gold_units": set(gold_units), "gold_shas": set()}


def _emb(regions, sep=3.0, d=8, seed=0):
    rng = np.random.default_rng(seed)
    mu = {c: rng.normal(size=d) * sep for c in CLASSES}
    return np.stack([np.stack([mu[r["cls"]] + rng.normal(size=d) for _ in A.EMBEDDINGS]) for r in regions]).astype(np.float16)


# ----------------------------------------------------------------------------- §2.1 chia 5 fold
def test_folds_each_defect_dev_once_and_balanced():
    R = _regions()
    F = X.make_folds(R, [], [], 5, 1)
    c0 = X.check_folds(F, [], [], R)
    assert c0 == {"dev_once": 30, "dev_never": 0}
    for fd in F["folds"]:
        dev = [u for u, r in fd["roles"].items() if r == "A-dev"]
        for c in CLASSES:
            assert sum(u.startswith(f"U{c}") for u in dev) == 2          # 10 loi / lop -> 2 moi fold
    assert X.make_folds(R, [], [], 5, 1)["unit_fold"] == F["unit_fold"]   # cung seed -> cung chia


def test_same_class_dhash_pairs_land_in_same_fold():
    R = _regions()
    same = [("Ubent0", "Ubent7"), ("Ubent7", "Ubent9"), ("Udeposit1", "Udeposit2")]
    for seed in range(5):
        F = X.make_folds(R, same, [], 5, seed)
        uf = F["unit_fold"]
        assert uf["Ubent0"] == uf["Ubent7"] == uf["Ubent9"] and uf["Udeposit1"] == uf["Udeposit2"]
        assert X.check_folds(F, same, [], R)["dev_once"] == 30 and not any(fd["moved"] for fd in F["folds"])


def test_cross_class_pair_moved_and_logged():
    R = _regions()
    F = X.make_folds(R, [], [("Ubent0", "Uspaced0")], 5, 3, fix_scope="all")
    moved = [u for fd in F["folds"] for u in fd["moved"]]
    if F["unit_fold"]["Ubent0"] == F["unit_fold"]["Uspaced0"]:
        assert moved == []
    else:
        assert len(moved) == 2                                          # moi fold chuyen phia A-dev cua cap
        c0 = X.check_folds(F, [], [("Ubent0", "Uspaced0")], R)
        assert c0["dev_never"] == 2 and c0["dev_once"] == 28


def test_multi_class_unit_single_fold_and_anchors_disjoint():
    R = _regions()
    R.append({**R[0], "region_id": "F_bent_0_0#1", "k": 1, "cls": "spaced", "defect": "Ubent0|spaced"})
    F = X.make_folds(R, [], [], 5, 0)
    X.check_folds(F, [], [], R)
    for fd in F["folds"]:
        dev = {u for u, r in fd["roles"].items() if r == "A-dev"}
        anchors = [r for r in R if fd["roles"][r["unit"]] == "A-anchor"]
        assert not {a["unit"] for a in anchors} & dev


# ----------------------------------------------------------------------------- rao chan gold
def test_gold_items_refused_everywhere(tmp_path):
    R = _regions(4, 1)
    with pytest.raises(X.GoldLeak):
        X.assert_no_gold(R, _guard(R, gold_frames=[R[0]["frame"]]))
    with pytest.raises(X.GoldLeak):
        X.assert_no_gold(R, _guard(R, gold_units=[R[1]["unit"]]))
    g = _guard(R)
    g["train"].discard(R[2]["frame"])                                     # khung ngoai TRAIN
    with pytest.raises(X.GoldLeak):
        X.assert_no_gold(R, g)
    F = X.make_folds(R, [], [], 2, 0)
    with pytest.raises(X.GoldLeak):
        X.run_grid(R, _emb(R), X.fold_roles(_fd(F)), F["unit_fold"], _guard(R, gold_units=["Ubent0"]), ["all"], 1)
    enc = X.FakeEncoder(56)
    with pytest.raises(X.GoldLeak):
        X.run_embed(R, enc, _img, _mask, tmp_path, {"h": 1}, _guard(R, gold_frames=[R[-1]["frame"]]))
    assert enc.calls == 0                                                  # tu choi TRUOC khi vao encoder


def _fd(F):
    """make_folds -> dang folds.json (dev_units)."""
    return {"unit_fold": F["unit_fold"], "folds": [{"fold": fd["fold"], "dev_units": sorted(u for u, r in fd["roles"].items() if r == "A-dev")}
                                                   for fd in F["folds"]]}


# ----------------------------------------------------------------------------- chi so cap loi vat ly
def test_defect_level_macro_math():
    # lop 0: loi A (2 vung mask: dung, sai) = 0,5 ; loi B (1 vung mask dung) = 1 -> lop 0 = 0,75 ; lop 1: loi C (1 vung sai) = 0 -> macro 0,375
    rdef, rmode = np.array([0, 0, 1, 2]), np.array([0, 0, 0, 0])
    correct = np.array([1, 0, 1, 0])
    v = X.per_defect(correct, rdef, rmode, 3)
    assert v[0].tolist() == [0.5, 1.0, 0.0] and np.isnan(v[1]).all()     # che do box: khong vung -> nan
    dcls = np.array([0, 0, 1])
    assert X.macro_w(v[0], np.ones((1, 3)), dcls, 2)[0] == pytest.approx(0.375)
    assert X.macro_w(v[0], np.ones((1, 3)), dcls, 2, keep={0})[0] == pytest.approx(0.75)
    assert X.region_macro(correct, rmode, 0, np.array([0, 0, 0, 1]), 2) == pytest.approx((2 / 3 + 0) / 2)   # cap khung khac cap loi
    W = np.array([[2, 0, 1]])                                              # bootstrap: loi A lay 2 lan
    assert X.macro_w(v[0], W, dcls, 2)[0] == pytest.approx((0.5 + 0) / 2)


def test_paired_bootstrap_deterministic_and_stratified():
    dcls = np.array([0, 0, 0, 1, 1, 2])
    W1, W2 = X.boot_weights(dcls, 200, 11), X.boot_weights(dcls, 200, 11)
    assert (W1 == W2).all() and not (W1 == X.boot_weights(dcls, 200, 12)).all()
    assert (W1[:, :3].sum(1) == 3).all() and (W1[:, 3:5].sum(1) == 2).all() and (W1[:, 5] == 1).all()   # lay lai TRONG lop


def test_selection_rule_tie_breaking():
    g = list(A.GRID)
    point = {c: 0.5 for c in g}
    point[("E-mask", "S-knn")] = 0.80
    point[("E-crop25", "S-proto")] = 0.79
    rng = np.random.default_rng(0)
    noise = rng.normal(0, 0.05, 500)
    boot = {c: point[c] + noise + (rng.normal(0, 0.02, 500) if c in (("E-mask", "S-knn"), ("E-crop25", "S-proto")) else 0) for c in g}
    chosen, best, ci, eq = X.select_config(point, boot, g)
    assert best == ("E-mask", "S-knn") and ("E-crop25", "S-proto") in eq and chosen == ("E-crop25", "S-proto")
    boot2 = {c: np.full(500, point[c]) for c in g}                        # KTC chenh khong chua 0 -> giu best
    assert X.select_config(point, boot2, g)[0] == ("E-mask", "S-knn")
    tie = {c: 0.7 for c in g}                                              # bang tuyet doi -> don gian nhat
    assert X.select_config(tie, {c: np.full(10, 0.7) for c in g}, g)[:2] == (("E-crop0", "S-proto"), ("E-crop0", "S-proto"))
    assert sorted(g, key=X.cfg_key)[:3] == [("E-crop0", "S-proto"), ("E-crop25", "S-proto"), ("E-crop50", "S-proto")]
    assert sorted(g, key=X.cfg_key)[-1] == ("E-early", "S-multi")


def test_score_matrix_and_rank_match_anchors():
    rng = np.random.default_rng(1)
    an = {c: [{"anchor_id": f"{c}{i}", "unit": f"{c}u{i}", "emb": rng.normal(size=6)} for i in range(18)] for c in CLASSES}
    bank = A.build_bank(an, seed=0)
    Q = rng.normal(size=(7, 6))
    for m in A.METHODS:
        S = X.score_matrix(Q, bank, m, list(CLASSES))
        top, s1, gap = X.rank_top(S)
        for q, row, t in zip(Q, S, top):
            ref = A.class_scores(q, bank, m)
            assert np.allclose(row, [ref[c] for c in CLASSES])
            s = A.suggest(ref, -1, 0)
            assert [CLASSES[j] for j in t] == [x["class_id"] for x in s["suggestions"]]
    S = np.array([[0.5, 0.5, 0.1]])                                        # bang nhau -> ten lop nho truoc (nhu suggest)
    assert X.rank_top(S)[0][0].tolist() == [0, 1, 2] and X.rank_top(S)[2][0] == 0


# ----------------------------------------------------------------------------- §2.2 nguong dung patch
def test_patches_stop_threshold():
    rows = [{"cls": "bent", "mode": "box", "n": 1 if i < 4 else 20, "w": 5, "h": 5, "area": 25} for i in range(10)]
    rows += [{"cls": "bent", "mode": "mask", "n": 1 if i < 39 else 20, "w": 5, "h": 5, "area": 25} for i in range(100)]
    t = X.patch_table(rows, [[0, 0], [1, 1], [2, 2], [3, 3], [4, 9], [10, 49], [50, 100000]], 0.40)
    assert t["stop"] and t["stop_cells"] == ["bent|box"]                  # 4 / 10 = 40 % -> dung; 39 % -> khong
    assert t["cells"]["bent|mask"]["fallback"] == 39 and t["cells"]["bent|box"]["hist"]["1"] == 4
    assert not X.patch_table(rows[10:], [[0, 100000]], 0.40)["stop"]


def test_membership_counts_patches():
    m = np.zeros((448, 448), bool)
    m[:28, :42] = True                                                     # 2 x 3 patch 14 px
    assert X.membership(m, 448, 32)[1] == 6
    sel, n = X.membership(np.ones((20, 20), bool), 448, 32)               # mask nho phong to -> du luoi
    assert n == 32 * 32 and sel.shape == (32, 32)


# ----------------------------------------------------------------------------- embed ghi dan + chay tiep (encoder gia)
def _img(r):
    rng = np.random.default_rng(abs(hash(r["frame"])) % 2 ** 32)
    return rng.integers(0, 255, (48, 64, 3), dtype=np.uint8)


def _mask(r):
    m = np.zeros((48, 64), bool)
    m[12:20, 12:28] = True
    return m


def test_embed_resume_no_loss_no_dup(tmp_path):
    R = _regions(3, 2)
    g = _guard(R)
    hdr = {"exp": "t", "regions_sha256": X._sha_obj([r["region_id"] for r in R])}
    ref = tmp_path / "ref"
    X.run_embed(R, X.FakeEncoder(56), _img, _mask, ref, hdr, g, flush=4)
    E_ref, _ = X.finalize_embed(R, ref)
    d = tmp_path / "cut"
    with pytest.raises(KeyboardInterrupt):
        X.run_embed(R, X.FakeEncoder(56), _img, _mask, d, hdr, g, flush=4, stop_after=2)
    with (d / "index.jsonl").open("a", encoding="utf-8") as fh:
        fh.write('{"part": "part_0000')                                  # dong cuoi hong (ngat giua luc ghi)
    env = X.run_embed(R, X.FakeEncoder(56), _img, _mask, d, hdr, g, flush=4)
    assert env["regions_resumed"] == 8 and env["regions_new"] == len(R) - 8
    E, info = X.finalize_embed(R, d)
    assert E.shape == (len(R), 5, 8) and E.dtype == np.float16 and np.array_equal(E, E_ref)
    assert info["region_ids"] == [r["region_id"] for r in R] and len(info["meta"]) == len(R)
    env2 = X.run_embed(R, X.FakeEncoder(56), _img, _mask, d, hdr, g, flush=4)
    assert env2["regions_new"] == 0
    with pytest.raises(SystemExit):
        X.run_embed(R, X.FakeEncoder(56), _img, _mask, d, {**hdr, "exp": "khac"}, g)


def test_select_dry_covers_modes_and_classes():
    sub = X.select_dry(_regions(), 6)
    assert {r["mode"] for r in sub} == {"mask", "box"} and {r["cls"] for r in sub} == set(CLASSES)


# ----------------------------------------------------------------------------- score toan bo (nho)
def test_score_all_smoke():
    R = _regions(10, 2)
    E = _emb(R)
    F = _fd(X.make_folds(R, [], [], 5, 0))
    sc = copy.deepcopy(X.C["score"])
    sc["bootstrap"]["n"] = 50
    sc["macro5_exclude"] = ["bent"]
    res, table, cov, heavy = X.score_all(R, E, F, _guard(R), sc)
    assert res["c0"]["oof_unique"] and res["c0"]["configs_x_K_x_draw"] == res["c0"]["expected"] == 15 * 16
    assert res["n_oof_regions"] == len(R) and res["n_oof_defects"] == 30
    ch = res["selection"]["chosen"]
    assert ch in res["selection"]["equivalent"]
    real = res["per_config"][ch]["all|mask"]["top1_defect_macro7"]
    assert real > 0.9 and np.mean(list(res["shuffled_anchor_labels_k_all"][ch].values())) < real
    assert len(table) == 15 * 4 * 2 and 3 <= len(cov["working_points"]) + 2 <= 7
    assert all(0 <= g["coverage"] <= 1 for g in cov["table"]) and len(cov["table"]) == 11 * 5
    assert {a["fold"] for a in res["anchors_sets"]} == set(range(5))
    s = heavy["suggestions"][0]
    assert {"anchors_version", "nearest_anchors", "embedding_variant", "score_method", "region_source"} <= set(s)
