"""@verifies SRS-P1-002 — FID-017 v1.0 T9: phan khong GPU cua nhanh Qwen F8 (src/lvl/qwen_verify.py)."""
import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import numpy as np
from PIL import Image

from lvl import qwen_verify as qv


# ------------------------------------------------------------------ o vuong
def test_square_crop_contains_box_center_and_size():
    x0, y0, s = qv.square_crop([900, 500, 40, 20], 1920, 1080, mult=4, lo=128, hi=640)
    assert s == 160
    assert x0 <= 900 and y0 <= 500 and x0 + s >= 940 and y0 + s >= 520
    assert abs((x0 + s / 2) - 920) <= 1 and abs((y0 + s / 2) - 510) <= 1


def test_square_crop_shifts_inside_at_edges():
    x0, y0, s = qv.square_crop([1900, 1070, 15, 8], 1920, 1080, mult=4, lo=128, hi=640)
    assert (x0 + s, y0 + s) == (1920, 1080) and s == 128
    x0, y0, s = qv.square_crop([0, 0, 10, 10], 1920, 1080)
    assert (x0, y0) == (0, 0)


def test_square_crop_capped_by_image_side():
    x0, y0, s = qv.square_crop([100, 100, 400, 900], 1920, 1080, mult=4, lo=128, hi=5000)
    assert s == 1080 and y0 == 0


def test_box_in_crop_scales():
    b = qv.box_in_crop([116, 216, 32, 16], (100, 200, 64), 448)
    assert b == [112.0, 112.0, 336.0, 224.0]


# ------------------------------------------------------------------ xoay 90 (Q-S2r)
def _bbox_of(arr):
    ys, xs = np.nonzero(arr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def test_unrotate90_matches_pil_rotation():
    W, H = 300, 1000                                    # dai cap doc
    im = np.zeros((H, W), np.uint8)
    im[700:760, 40:100] = 255                           # vet o goc duoi trai
    rot = np.asarray(Image.fromarray(im).transpose(Image.ROTATE_90))
    rh, rw = rot.shape
    a, b, c, d = _bbox_of(rot)
    rel = [a * 1000 / rw, b * 1000 / rh, c * 1000 / rw, d * 1000 / rh]
    u1, v1, u2, v2 = qv.unrotate90_rel1000(rel)
    got = [u1 * W / 1000, v1 * H / 1000, u2 * W / 1000, v2 * H / 1000]
    assert np.allclose(got, [40, 700, 100, 760], atol=1e-6)


def test_unrotate90_four_corners_and_edge():
    for box in ([0, 0, 1000, 1000], [0, 0, 10, 10], [990, 990, 1000, 1000], [0, 500, 1000, 600]):
        u = qv.unrotate90_rel1000(box)
        assert all(0 <= v <= 1000 for v in u) and u[2] > u[0] and u[3] > u[1]
    assert qv.unrotate90_rel1000([0, 0, 1000, 1000]) == [0, 0, 1000, 1000]


# ------------------------------------------------------------------ am khong cham gold
def test_touches_rules():
    g = [[100, 100, 50, 50]]
    assert qv.touches([110, 110, 10, 10], g)            # nam trong (IoA 1)
    assert qv.touches([100, 100, 50, 50], g)            # trung
    assert not qv.touches([400, 400, 50, 50], g)
    assert not qv.touches([148, 100, 50, 50], g)        # cham mep 2 px: IoU, IoA nho


# ------------------------------------------------------------------ diem YES / NO
def test_yes_no_score_symmetric_and_stable():
    s = qv.yes_no_score(-0.2, -1.9)
    assert abs(qv.yes_no_score(-1.9, -0.2) - (1 - s)) < 1e-12
    assert qv.yes_no_score(-1000.0, 0.0) < 1e-100 and qv.yes_no_score(0.0, -1000.0) == 1.0
    assert qv.yes_no_score(-3.0, -3.0) == 0.5


def test_auroc_known_values():
    assert qv.auroc([3, 4], [1, 2]) == 1.0
    assert qv.auroc([1, 2], [3, 4]) == 0.0
    assert qv.auroc([1, 1], [1, 1]) == 0.5
    assert abs(qv.auroc([0.9, 0.4], [0.5, 0.1]) - 0.75) < 1e-12
    assert qv.auprc([3, 4], [1, 2]) == 1.0


def test_auroc_ci_by_unit():
    items = [(u, 1, 0.9) for u in "abcd"] + [(u, 0, 0.1) for u in "abcd"]
    r = qv.auroc_ci(items, n_boot=200, seed=0)
    assert r["auroc"] == 1.0 and r["ci95"] == [1.0, 1.0] and (r["n_pos"], r["n_neg"]) == (4, 4)


def test_auroc_delta_ci_identical_is_zero_and_better_is_positive():
    a = {f"p{u}": (u, 1, 0.6) for u in "abcd"} | {f"n{u}": (u, 0, 0.5) for u in "abcd"} | {"pw": ("a", 1, 0.4)}
    same = qv.auroc_delta_ci(a, dict(a), n_boot=200)
    assert same["obs"] == 0.0 and same["ci95"] == [0.0, 0.0]
    b = dict(a) | {"pw": ("a", 1, 0.9)}                     # b xep dung them mot duong
    d = qv.auroc_delta_ci(a, b, n_boot=200)
    assert d["obs"] > 0 and d["ci95"][1] > 0


# ------------------------------------------------------------------ luat ba trang thai
def test_decide_q0():
    assert qv.decide_q0(0.75, [0.6, 0.85]) == qv.PASS
    assert qv.decide_q0(0.60, [0.50, 0.68]) == qv.FAIL
    assert qv.decide_q0(0.65, [0.55, 0.78]) == qv.INCONCLUSIVE


def test_decide_q1_never_fail_only_because_ci_contains_zero():
    assert qv.decide_q1(0.30, [0.02, 0.15]) == qv.PASS
    assert qv.decide_q1(0.20, [-0.03, 0.03]) == qv.FAIL                # loai tru cai thien >= 0,05
    assert qv.decide_q1(0.20, [-0.05, 0.12]) == qv.INCONCLUSIVE        # KTC chua 0 nhung rong
    assert qv.decide_q1(0.30, [-0.01, 0.10]) == qv.INCONCLUSIVE        # F1 du nhung KTC chua 0


def test_decide_cascade():
    assert qv.decide_cascade(0.15, [0.08, 0.22], [0.01, 0.09]) == qv.PASS
    assert qv.decide_cascade(0.04, [0.00, 0.08], [-0.02, 0.05]) == qv.FAIL
    assert qv.decide_cascade(0.12, [0.02, 0.20], [-0.06, -0.01]) == qv.FAIL   # cascade lam F1 kem di
    assert qv.decide_cascade(0.12, [0.02, 0.20], [-0.02, 0.06]) == qv.INCONCLUSIVE


def test_decide_fp16_wording():
    assert qv.decide_fp16([0.01, 0.06]) == "NF4_HARM"
    assert qv.decide_fp16([-0.02, 0.02]) == "NO_LARGE_EFFECT"
    assert qv.decide_fp16([-0.06, 0.07]) == qv.INCONCLUSIVE
