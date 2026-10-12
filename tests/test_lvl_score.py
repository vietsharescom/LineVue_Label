"""@verifies SRS-P1-004 — LVL-FID-001 T4 (bo cham) + T6 (tong quat: N lop bat ky, ten tuy y)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lvl.data import Gt, rotated_aabb  # noqa: E402
from lvl.score import Pred, auroc, evaluate, evaluate_per_class, iou, match, nms  # noqa: E402

FR = {"f1": "a", "f2": "a", "f3": "b"}


def test_iou_basic():
    assert iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert iou((0, 0, 10, 10), (20, 20, 5, 5)) == 0.0
    assert math.isclose(iou((0, 0, 10, 10), (5, 0, 10, 10)), 50 / 150)


def test_match_threshold_edges():
    g = [Gt("f1", (0, 0, 100, 100), "a", "u1")]
    # IoU 0,29 -> khong khop; 0,31 -> khop (nguong 0,3)
    w29 = 100 * 0.29 / (1 - 0.29)            # hop phu ngang: dich de IoU = 0,29
    lo = Pred("f1", (0, 0, 100, 100 * 0.29), "a")
    hi = Pred("f1", (0, 0, 100, 100 * 0.31), "a")
    assert match([lo], g, 0.3) == (0, 1, 1)
    assert match([hi], g, 0.3) == (1, 0, 0)
    assert w29 > 0


def test_match_one_to_one():
    g = [Gt("f1", (0, 0, 10, 10), "a")]
    p = [Pred("f1", (0, 0, 10, 10), "a", 0.9), Pred("f1", (1, 1, 10, 10), "a", 0.8)]
    assert match(p, g, 0.3) == (1, 1, 0)      # 2 nhap cho 1 gold: 1 TP + 1 FP


def test_match_maximizes_valid_pairs():
    """LVL-CONS-002: cap duoi nguong khong duoc chan 2 cap hop le (IoU [[.30,.29],[.35,.30]] -> 2 TP, khong phai 1)."""
    import numpy as np
    from unittest import mock

    import lvl.score as S
    g = [Gt("f1", (0, 0, 1, 1), "a"), Gt("f1", (0, 0, 1, 1), "a")]
    p = [Pred("f1", (0, 0, 1, 1), "a"), Pred("f1", (0, 0, 1, 1), "a")]
    M = np.array([[0.30, 0.29], [0.35, 0.30]])
    with mock.patch.object(S, "iou", side_effect=lambda a, b, it=iter(M.ravel()): next(it)):
        assert S.match(p, g, 0.3) == (2, 0, 0)


def test_nms_removes_overlap():
    p = [Pred("f1", (0, 0, 10, 10), "a", 0.9), Pred("f1", (0, 0, 10, 9), "a", 0.8), Pred("f1", (50, 50, 5, 5), "a", 0.7)]
    assert len(nms(p)) == 2


def test_rotation_aabb_and_clip():
    assert rotated_aabb(10, 10, 20, 4, 0) == (10, 10, 20, 4)
    x, y, w, h = rotated_aabb(10, 10, 20, 4, 90)      # 90 do: hop dung, cung tam (20, 12)
    assert math.isclose(w, 4, abs_tol=1e-9) and math.isclose(h, 20, abs_tol=1e-9)
    assert math.isclose(x + w / 2, 20) and math.isclose(y + h / 2, 12)
    x, y, w, h = rotated_aabb(0, 0, 20, 20, 45)
    assert math.isclose(w, 20 * math.sqrt(2), rel_tol=1e-9)
    x, y, w, h = rotated_aabb(-5, -5, 20, 20, 0, 100, 100)  # cat theo anh
    assert (x, y, w, h) == (0.0, 0.0, 15.0, 15.0)


def test_auroc():
    assert auroc([1, 1, 0, 0], [0.9, 0.8, 0.1, 0.2]) == 1.0
    assert auroc([1, 0], [0.5, 0.5]) == 0.5


def test_evaluate_deterministic_and_clean_frame():
    g = [Gt("f1", (0, 0, 10, 10), "a", "u1"), Gt("f2", (0, 0, 10, 10), "a", "u2")]
    p = [Pred("f1", (0, 0, 10, 10), "a", 0.9), Pred("f3", (0, 0, 10, 10), "a", 0.6)]
    r1, r2 = evaluate(FR, p, g, n_boot=100), evaluate(FR, p, g, n_boot=100)
    assert r1["f1_ci95"] == r2["f1_ci95"] and r1["f1"] == r2["f1"]
    assert r1["tp"] == 1 and r1["fn"] == 1
    assert r1["image"]["fpr_clean"] in (0.0, 1.0)
    assert r1["units_found"] == [1, 2]


def test_unit_fallback_is_group_not_frame():
    """D-04 / LVL-CONS-001: khong khai don vi -> gom theo nhom (video), khong tach tung khung."""
    from lvl.score import units_of
    fr = {"f1": "vidA", "f2": "vidA", "f3": "vidB"}
    g = [Gt("f1", (0, 0, 1, 1), "a"), Gt("f2", (0, 0, 1, 1), "a"), Gt("f3", (0, 0, 1, 1), "a")]
    u = units_of(fr, g)
    assert u["f1"] == u["f2"] != u["f3"]


def test_point_type_inside_box():
    """LVL-CONS-003 2.5a: type = point -> diem trong box gold la TP, ngoai la FP + FN."""
    g = [Gt("f1", (10, 10, 20, 20), "a", "u1")]
    assert match([Pred("f1", (15, 15, 0, 0), "a")], g, 0.3) == (1, 0, 0)
    assert match([Pred("f1", (50, 50, 0, 0), "a")], g, 0.3) == (0, 1, 1)


def test_crossfit_reported_and_units_counted():
    g = [Gt("f1", (0, 0, 10, 10), "a", "u1"), Gt("f2", (0, 0, 10, 10), "a", "u2"), Gt("f3", (0, 0, 10, 10), "a", "u3")]
    p = [Pred("f1", (0, 0, 10, 10), "a", 0.9), Pred("f2", (0, 0, 10, 10), "a", 0.4), Pred("f3", (50, 50, 5, 5), "a", 0.7)]
    r = evaluate(FR, p, g, n_boot=50)
    assert r["n_units"] == 3 and r["f1_crossfit"] is not None and r["f1_crossfit"] <= 1.0


def test_parser_scales_and_bad_output():
    """LVL-CONS-002 P1-5: doi thang toa do, cat bien, bo box rong, phan biet 'khong doc duoc' (None) voi '[]'."""
    from lvl.vlm_run import parse
    rec = {"img_wh": [1920, 1080], "resized_wh": [1344, 736]}
    ok = dict(rec, raw='```json\n[{"bbox_2d": [100, 200, 300, 400], "label": "x"}]\n```')
    assert parse(ok, "rel1000") == [(192.0, 216.0, 384.0, 216.0)]
    x1, y1, w, h = parse(ok, "pixel_resized")[0]
    assert math.isclose(x1, 100 * 1920 / 1344) and math.isclose(h, 200 * 1080 / 736)
    assert parse(ok, "pixel_orig") == [(100.0, 200.0, 200.0, 200.0)]
    out = dict(rec, raw='[{"bbox_2d": [-50, -10, 2000, 30]}, {"bbox_2d": [5, 5, 5, 9]}, {"bbox_2d": [1, 2]}]')
    assert parse(out, "pixel_orig") == [(0, 0, 1920, 30)]          # cat bien; box rong / thieu so bi bo
    assert parse(dict(rec, raw="[]"), "rel1000") == []
    assert parse(dict(rec, raw="I see some damage"), "rel1000") is None


def test_parse_gpt_style():
    """Andy #75 (A): schema GPT box_2d [ymin, xmin, ymax, xmax] 0-1000 + confidence."""
    from lvl.vlm_run import parse_gpt_style
    rec = {"img_wh": [1000, 500], "raw": '{"detections": [{"box_2d": [100, 200, 300, 400], "confidence": 0.8}]}'}
    assert parse_gpt_style(rec) == [((200.0, 50.0, 200.0, 100.0), 0.8)]
    assert parse_gpt_style(rec, "xmin_ymin") == [((100.0, 100.0, 200.0, 100.0), 0.8)]
    assert parse_gpt_style(dict(rec, raw='{"detections": []}')) == []
    assert parse_gpt_style(dict(rec, raw="no json")) is None


def test_t3_rule():
    """FID-001 v2.0 T3 (CA-005): nhieu box trung nhat va >= 3 lan cach thu hai."""
    from lvl.vlm_run import t3_choose

    def s(*h):
        return {k: {"hit_iou03": v, "median_best_iou": 0.0} for k, v in zip(("rel1000", "pixel_resized", "pixel_orig"), h)}
    assert t3_choose(s(7, 0, 1)) == ("rel1000", True)          # so lieu that cua Qwen3-VL-2B
    assert t3_choose(s(2, 1, 0)) == ("rel1000", False)         # 2 < 3 x 1 -> khong ro thang
    assert t3_choose(s(0, 0, 0))[1] is False
    assert t3_choose(s(0, 4, 0)) == ("pixel_resized", True)


def test_project_validation():
    """LVL-CONS-003 2.5b + LVL-CONS-002 §4: trung ten lop, prompt rong, dev giao gold -> loi."""
    import tempfile

    from lvl.project import ProjectError, validate
    with tempfile.TemporaryDirectory() as d:
        D = Path(d)
        (D / "frames_val579.txt").write_text("a\nb\n")
        (D / "frames_gold_bal.txt").write_text("b\nc\n")
        (D / "frames_train20.txt").write_text("x\n")
        assert validate({"class_prompts": {"Crack": "crack"}}, D)["n_gold"] == 3
        for bad in ({}, {"class_prompts": {"Crack": "c", " crack ": "d"}}, {"class_prompts": {"Crack": " "}}):
            try:
                validate(bad, D)
                raise AssertionError("phai loi")
            except ProjectError:
                pass
        (D / "frames_train20.txt").write_text("c\n")
        try:
            validate({"class_prompts": {"Crack": "crack"}}, D)
            raise AssertionError("dev giao gold phai loi")
        except ProjectError:
            pass


def test_generic_any_number_of_classes():
    """T6: 1 lop va 3 lop ten tuy y, cung code, khong gia dinh Hydro."""
    for classes in (["only"], ["xe dap", "bulong-gi", "Crack #3"]):
        g = [Gt("f1", (0, 0, 10, 10), c, f"u{i}") for i, c in enumerate(classes)]
        p = [Pred("f1", (0, 0, 10, 10), c, 0.5) for c in classes]
        r = evaluate_per_class({"f1": "x", "f2": "x"}, p, g, classes, n_boot=50)
        assert set(r) == set(classes)
        assert all(v["f1"] == 1.0 for v in r.values())


def test_rotated_aabb_m2_clips_polygon_first():
    """M2 (CAL axis_box): box xoay vuot mep -> cat da giac roi bao; khung bao nho hon cach 'bao roi cat' (CAL-RES-036)."""
    from lvl.data import rotated_aabb
    x, y, w, h, ang = -10.0, 4.0, 20.0, 2.0, 30.0          # thanh mong xoay 30 do, nua ben trai ngoai anh
    m2 = rotated_aabb(x, y, w, h, ang, 100, 100)
    naive = rotated_aabb(x, y, w, h, ang)                    # khong kich thuoc anh -> khung bao da giac khong cat
    naive_clip_h = min(100.0, naive[1] + naive[3]) - max(0.0, naive[1])
    assert m2[0] == 0.0 and m2[3] < naive_clip_h - 1.0       # phan trong anh chi la nua phai -> thap hon
    assert rotated_aabb(-50, -50, 10, 10, 30, 100, 100) == (0.0, 0.0, 0.0, 0.0)   # hoan toan ngoai anh

def test_run_calls_releases_model_each_step(tmp_path, monkeypatch):
    """CA-012 (EXP-002 4B nap 2 lan): moi lan _run_calls nap model thi phai giai phong truoc khi tra ve — ke ca khi loi —
    de buoc sau (kiem thang B4 -> chay chinh B5) khong giu 2 ban model tren GPU."""
    import gc
    import weakref
    from types import SimpleNamespace

    from lvl import vlm_run

    class Model:
        pass

    alive, released = [], []
    def fake_load(c, key):
        m = Model()
        alive.append(weakref.ref(m))
        return m, object(), 0.1
    def fake_release():
        gc.collect()
        released.append([r() is None for r in alive])          # ban vua dung da duoc thu hoi chua
    monkeypatch.setattr(vlm_run, "load", fake_load)
    monkeypatch.setattr(vlm_run, "ask", lambda *a, **k: {"raw": "[]", "sec": 0.0, "vram_peak_mb": 0})
    monkeypatch.setattr(vlm_run, "release", fake_release)
    c = {"prompt_template": "{prompt}", "class_prompts": {"crack": "crack"}}
    ds = SimpleNamespace(frames={"f1": SimpleNamespace(path="x.jpg"), "f2": SimpleNamespace(path="y.jpg")})
    vlm_run._run_calls(c, "m", [("f1", "crack")], tmp_path / "dev.jsonl", ds)       # buoc 1 (vd B4)
    vlm_run._run_calls(c, "m", [("f2", "crack")], tmp_path / "pred.jsonl", ds)      # buoc 2 (vd B5)
    assert released == [[True], [True, True]]                  # moi buoc giai phong; khong luc nao con 2 ban
    monkeypatch.setattr(vlm_run, "ask", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("loi giua chung")))
    try:
        vlm_run._run_calls(c, "m", [("f1", "crack")], tmp_path / "x.jsonl", ds)
    except RuntimeError:
        pass
    assert len(released) == 3                                  # loi van goi release (finally)
    gc.collect()
    assert all(r() is None for r in alive)                     # het loi (traceback tha) -> model duoc thu hoi

def test_parser_points():
    """Andy #268: VLM tra DIEM (point_2d) -> box w = h = 0; doi thang nhu box; diem ngoai anh bi bo; tron box + diem van doc;
    diem trong box gold = trung (FID-001 §3.4)."""
    from lvl.score import _hit
    from lvl.vlm_run import parse
    rec = {"img_wh": [1920, 1080], "resized_wh": [1344, 736]}
    r = dict(rec, raw='```json\n[{"point_2d": [500, 500], "label": "x"}, {"point_2d": [1200, 10]}, {"point_2d": [1]}]\n```')
    assert parse(r, "rel1000") == [(960.0, 540.0, 0.0, 0.0)]                 # (1200,10) ra ngoai anh o thang 0–1000 -> bo
    assert parse(r, "pixel_orig") == [(500.0, 500.0, 0.0, 0.0), (1200.0, 10.0, 0.0, 0.0)]
    mix = dict(rec, raw='[{"bbox_2d": [100, 200, 300, 400]}, {"point_2d": [100, 100]}]')
    assert parse(mix, "rel1000") == [(192.0, 216.0, 384.0, 216.0), (192.0, 108.0, 0.0, 0.0)]
    assert _hit((960.0, 540.0, 0.0, 0.0), (900, 500, 100, 100)) == 1.0
    assert _hit((960.0, 540.0, 0.0, 0.0), (0, 0, 100, 100)) == 0.0


def test_t3_accept_andy_exception():
    """Andy #269 'chay a': 2B diem khong dat T3 theo luat (11 < 3 x 4) -> ngoai le dung thang 0–1000, giu ket qua luat goc;
    thang khong co / 0 trung -> tu choi; --t3-accept thieu --andy-ok -> loi."""
    import pytest
    from lvl.bench import main, t3_accept
    cc = {"model": "qwen3vl_2b", "chosen": "rel1000", "t3_ok": False,
          "scales": {"rel1000": {"hit_iou03": 11}, "pixel_resized": {"hit_iou03": 0}, "pixel_orig": {"hit_iou03": 4}}}
    out = t3_accept(cc, "rel1000", "chay a")
    assert out["t3_ok"] and out["chosen"] == "rel1000" and out["t3_rule"] == {"chosen": "rel1000", "t3_ok": False}
    assert out["t3_override"]["andy_ok"] == "chay a"
    with pytest.raises(SystemExit):
        t3_accept(cc, "pixel_resized", "x")
    with pytest.raises(SystemExit):
        main(["all", "--config", "x.yaml", "--t3-accept", "qwen3vl_2b=rel1000"])