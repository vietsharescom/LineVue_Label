"""@verifies SRS-CS-005 — FID-017 v1.2 T3: ban do bat thuong da sua (src/lvl/anomaly_region.py). Khong goi model."""
import json
from pathlib import Path

import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np
import pytest

from lvl import anomaly_region as ar

ROOT = Path(__file__).resolve().parents[1]
GRID = (23, 42)
W, H = 1920, 1080


def _cab():
    m = np.zeros((H, W), bool)
    m[:, 800:1100] = True                                 # dai cap doc
    return m


def _flat(seed, level=0.2, noise=0.01):
    return (level + noise * np.random.default_rng(seed).standard_normal(GRID)).astype(np.float32)


def _calib(n=40):
    cg = ar.cable_grid(_cab(), GRID)
    return [(_flat(s), cg) for s in range(n)]


def test_two_tier_good_image_gets_zero_and_hotspot_gets_box():
    cal = ar.calibrate(_calib())
    good = ar.propose(_flat(999), _cab(), W, H, cal)
    hot = _flat(1000)
    hot[10:12, 19:21] = 0.9                                 # o thuoc cap (cot ~ 870–960 px)
    out = ar.propose(hot, _cab(), W, H, cal)
    assert out["pass_image"] and len(out["boxes"]) == 1
    x, y, w, h = out["boxes"][0]["box"]
    assert 800 <= x + w / 2 <= 1100 and 10 * H / 23 <= y + h / 2 <= 12 * H / 23
    assert len(good["boxes"]) <= 3                          # anh lanh co the qua nguong anh (FPR muc tieu > 0)


def test_calibrated_image_fpr_matches_target():
    calib = _calib(50)
    cal = ar.calibrate(calib, target_fpr=0.2)
    fpr = np.mean([ar.image_score(m, cg) > cal["thr_img"] for m, cg in calib])
    assert abs(fpr - 0.2) <= 0.03


def test_hotspot_outside_cable_ignored_and_topk_and_deterministic():
    cal = ar.calibrate(_calib())
    m = _flat(7)
    m[5, 2] = 5.0                                           # ngoai cap
    for r in (3, 8, 13, 18):
        m[r, 20] = 0.8 + r / 100                            # 4 vung trong cap
    a = ar.propose(m, _cab(), W, H, cal, top_k=3)
    b = ar.propose(m, _cab(), W, H, cal, top_k=3)
    assert a == b and len(a["boxes"]) == 3
    assert all(800 <= p["box"][0] + p["box"][2] / 2 <= 1100 for p in a["boxes"])
    assert [round(p["score"], 2) for p in a["boxes"]] == [0.98, 0.93, 0.88]


def test_length_filter_drops_long_box():
    cab = _cab()
    assert ar.length_ok([900, 100, 40, 200], cab)
    assert not ar.length_ok([900, 0, 40, 1000], cab)        # dai > 0,6 x nhip 1080


def test_calibrate_rejects_tiny_set_and_group_overlap():
    with pytest.raises(ar.AnomalyRegionError):
        ar.calibrate(_calib(5))
    g = {"a": 1, "b": 2, "c": 3, "d": 1}
    assert ar.group_overlap(["a", "b"], ["c", "d"], g) == ["a"]
    assert ar.group_overlap(["b"], ["c"], g) == []


# ------------------------------------------------------------------ T3 (b): tai lap S3 / S4 EXP-038 tu ban do EXP-031 da luu
RAW = ROOT / "runs" / "LVL-EXP-038" / "raw_proposals.json"
MASKS = ROOT / "data" / "clean" / "LineVue_v1_cable" / "mask"


@pytest.mark.skipif(not RAW.exists() or not MASKS.exists(), reason="runs/ hoac data/ khong co tren may nay")
@pytest.mark.parametrize("src,branch", [("S3", "dinov2_full"), ("S4", "patchcore")])
def test_legacy_reproduces_exp038_boxes(src, branch):
    from PIL import Image
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    z = np.load(ROOT / f"runs/LVL-EXP-031/maps_{branch}.npz", allow_pickle=True)
    mp = dict(zip(list(z["ids"]), z["maps"]))
    n_img = 0
    for i, P in raw.items():
        cab = np.asarray(Image.open(next(MASKS.glob(f"*/{i}.png"))).convert("L")) > 127
        got = ar.legacy_boxes(mp[i], cab, cab.shape[1], cab.shape[0])
        want = [p for p in P if p["src"] == src]
        assert len(got) == len(want), i
        for a, b in zip(got, want):
            assert np.abs(np.array(a["box"]) - np.array(b["box"])).max() <= 2.0
            assert abs(a["score"] - b["score"]) <= 1e-3
        n_img += 1
    assert n_img == 50


# ---------------------------------------------------------------- B1 / B2 (FID-017 v1.4 §3.3, QD 108)
def test_b1_verdicts_rules():
    frames = ["a", "b", "c", "d", "e", "f"]
    pulled = {"shapes": [{"frame": 1, "label": "vet"}, {"frame": 3, "label": "vet"}],
              "tags": [{"frame": 0, "label": "lanh"}, {"frame": 2, "label": "khong_chac"}, {"frame": 3, "label": "lanh"},
                       {"frame": 4, "label": "lanh"}, {"frame": 4, "label": "khong_chac"}]}
    v = ar.b1_verdicts(frames, pulled)
    assert v == {"a": "verified_good", "b": "has_defect", "c": "unsure", "d": "conflict", "e": "conflict", "f": "unreviewed"}
    assert set(v.values()) <= set(ar.B1_STATES)


def test_b1_verdicts_co_vet_tag():
    pulled = {"shapes": [], "tags": [{"frame": 0, "label": "co_vet"}, {"frame": 1, "label": "co_vet"}, {"frame": 1, "label": "lanh"},
                                      {"frame": 2, "label": "co_vet"}, {"frame": 2, "label": "khong_chac"}]}
    assert ar.b1_verdicts(["a", "b", "c"], pulled) == {"a": "has_defect", "b": "conflict", "c": "has_defect"}


def test_b2_keep_drops_outlier_patch_and_ignores_same_image():
    rng = np.random.default_rng(0)
    base = rng.normal(0, 0.01, (40, 8)).astype(np.float32)
    feats = np.vstack([base, base + 0.001, np.full((1, 8), 5.0, np.float32), np.full((1, 8), 5.0, np.float32)])
    ids = ["i1"] * 40 + ["i2"] * 40 + ["i3", "i3"]          # 2 patch ngoai lai cung anh i3: khong duoc ghep voi nhau
    keep, thr, d = ar.b2_keep(feats, ids, q=97.0)
    assert not keep[-1] and not keep[-2]                    # ngoai lai bi bo (khoang cach toi anh khac lon)
    assert keep[:80].mean() > 0.95
    assert d[-1] > thr


def test_b2_keep_needs_two_images():
    with pytest.raises(ar.AnomalyRegionError):
        ar.b2_keep(np.zeros((3, 4), np.float32), ["x", "x", "x"])
