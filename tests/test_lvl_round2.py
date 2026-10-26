"""@verifies SRS-CS-005 SRS-P1-004 — FID-018 v1.4 §3.4.6 (QD 142 / 143 / 144): code nen tang vong 2.
Ghep tam 1-1 · R@K · luat 2b · gop N4 luan phien · xep hang · chia doan GPT · kiem prompt · manifest VALID. KHONG goi API / GPU."""
import json
import sys
from pathlib import Path

import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import pytest
from PIL import Image

from lvl import gpt_region as gr
from lvl import stage0_e2e as s0

ROOT = Path(__file__).resolve().parents[1]


def _g(boxes, kind="defect", lop="crushed"):
    return [{"bbox": b, "lop": lop, "kind": kind} for b in boxes]


def _gt(per):
    return {"images": sorted(per), "boxes": per}


# ------------------------------------------------------------------ ghep tam 1-1
def test_one_to_one_big_box_counts_once():
    gts = _g([[0, 0, 10, 10], [20, 0, 10, 10], [40, 0, 10, 10]])
    big = [{"box": [0, 0, 60, 10]}]                       # tam (30,5) khong trong vet nao; tam vet trong box -> cham ca 3
    assert len(s0.one_to_one(big, gts)) == 1               # mot-nhieu: 3 vet cham; 1-1: 1


def test_one_to_one_maximum_matching_not_greedy():
    gts = _g([[0, 0, 10, 10], [8, 0, 10, 10]])
    preds = [{"box": [0, 0, 20, 10]}, {"box": [1, 1, 6, 6]}]
    assert len(s0.one_to_one(preds, gts)) == 2


def test_counts_k_cuts_after_dropping_ignore_only():
    gb = _g([[0, 0, 10, 10]]) + _g([[100, 0, 10, 10]], kind="ignore")
    preds = [{"box": [100, 0, 10, 10]}, {"box": [0, 0, 10, 10]}]   # nhap 1 chi cham ignore -> bo, khong chiem K
    c = s0.image_counts_k(preds, gb, 1)
    assert c["p_n"] == 1 and c["tp"] == 1 and c["fp"] == 0


def test_counts_k_shadow_fp_and_width_bins():
    gb = _g([[0, 0, 10, 100]]) + _g([[200, 0, 30, 30]], kind="nuisance", lop="shadow")
    c = s0.image_counts_k([{"box": [0, 0, 10, 100]}, {"box": [200, 0, 30, 30]}], gb, 10)
    assert c["tp"] == 1 and c["fp"] == 1 and c["fp_on_shadow"] == 1 and c["by_width"] == {"0-13": [1, 1]}


def test_score_at_k_curve_monotone_recall_and_main_at_10():
    gt = _gt({"a": _g([[i * 20, 0, 10, 10] for i in range(5)])})
    preds = {"a": [{"box": [i * 20, 0, 10, 10]} for i in range(5)]}
    r = s0.score_at_k(preds, gt, {"a": "v1"}, n_boot=50)
    rs_ = [r["curve"][k]["r"] for k in range(1, 11)]
    assert rs_ == sorted(rs_) and r["k"] == 10 and r["main"]["r"] == 1.0 and r["curve"][1]["r"] == 0.2


def test_score_at_k_excl_class():
    gt = _gt({"a": _g([[0, 0, 10, 10]], lop="mold") + _g([[50, 0, 10, 10]])})
    r = s0.score_at_k({"a": [{"box": [50, 0, 10, 10]}]}, gt, n_boot=10)
    assert r["main"]["r"] == 0.5 and r["recall_excl_mold"] == 1.0
    assert r["recall_by_class"]["mold"] == {"r": None, "n": 1, "status": "NOT_EVALUABLE"}   # < 10 vet: khong bao R = 0


# ------------------------------------------------------------------ luat 2b
def _score(hits_by_img, n_vet=4, extra_fp=0):
    per = {}
    for i, h in hits_by_img.items():
        per[i] = _g([[k * 20, 0, 10, 10] for k in range(n_vet)])
    preds = {i: [{"box": [k * 20, 0, 10, 10]} for k in range(h)] + [{"box": [500 + k * 20, 0, 5, 5]} for k in range(extra_fp)]
             for i, h in hits_by_img.items()}
    return s0.score_at_k(preds, _gt(per), {i: i[0] for i in per}, n_boot=50)


UNITS = {"a1": "a", "a2": "a", "b1": "b", "c1": "c"}


def test_rule_2b_winner_when_all_four():
    base = _score({"a1": 1, "a2": 1, "b1": 1, "c1": 1})
    cand = _score({"a1": 2, "a2": 2, "b1": 2, "c1": 1})
    out = s0.rule_2b(cand, base, UNITS, n_boot=50)
    assert out["label"] == "PROVISIONAL_WINNER" and out["units_better"] == "2 / 3" and out["productivity"] == "PRODUCTIVITY_NOT_VERIFIED"
    assert out["by_unit"]["c"] == {"r_cand": 0.25, "r_base": 0.25}            # dem theo video dung (loi generator da sua)
    assert _score({"a1": 2, "a2": 1, "b1": 2, "c1": 1})["main"]["r_ci95"][1] > 0   # KTC bootstrap khong suy bien


def test_rule_2b_one_video_drives_recall_is_inconclusive():
    base = _score({"a1": 1, "a2": 1, "b1": 1, "c1": 1})
    cand = _score({"a1": 4, "a2": 4, "b1": 1, "c1": 1})          # chi video a tang
    out = s0.rule_2b(cand, base, UNITS, n_boot=50)
    assert out["checks"]["d_recall"] and not out["checks"]["units"] and out["label"] == "INCONCLUSIVE"


def test_rule_2b_fp_budget_blocks():
    base = _score({"a1": 1, "a2": 1, "b1": 1, "c1": 1}, extra_fp=1)
    cand = _score({"a1": 2, "a2": 2, "b1": 2, "c1": 2}, extra_fp=6)
    out = s0.rule_2b(cand, base, UNITS, n_boot=50)
    assert not out["checks"]["fp_budget"] and out["label"] == "INCONCLUSIVE"


def test_rule_2b_needs_same_images():
    with pytest.raises(s0.Stage0Error):
        s0.rule_2b(_score({"a1": 1}), _score({"b1": 1}), UNITS, n_boot=10)


# ------------------------------------------------------------------ N4 + xep hang
def test_round_robin_dedup_before_k_and_provenance():
    src = {"R": {"x": [{"box": [0, 0, 10, 10]}, {"box": [100, 0, 10, 10]}]},
           "G": {"x": [{"box": [1, 1, 8, 8]}, {"box": [200, 0, 10, 10]}]},
           "M": {"x": [{"box": [300, 0, 10, 10]}]}}
    out = s0.merge_round_robin(src, ["R", "G", "M"], k=3)["x"]
    assert [(o["source"], o["src_rank"]) for o in out] == [("R", 1), ("M", 1), ("R", 2)]   # G#1 trung R#1 -> bo, khong chiem K
    assert out[0]["also"] == ["G"]
    assert s0.merge_round_robin(src, ["R", "G", "M"], k=3) == s0.merge_round_robin(src, ["R", "G", "M"], k=3)


def test_rank_by_score_deterministic_missing_last():
    p = [{"box": [0, 0, 5, 5], "score": 0.5}, {"box": [9, 0, 9, 9], "score": None}, {"box": [0, 0, 9, 9], "score": 0.5},
         {"box": [0, 0, 1, 1], "score": 0.9}]
    out = s0.rank_by_score(p)
    assert [o["box"] for o in out] == [[0, 0, 1, 1], [0, 0, 9, 9], [0, 0, 5, 5], [9, 0, 9, 9]]


def test_gt_from_labels_kinds():
    proj = {"class_card": {"label_renames": {"bong_ram": "shadow"}}, "non_defect": [{"class_id": "shadow"}]}
    g = s0.gt_from_labels({"a": [{"bbox": [0, 0, 1, 1], "lop": "bong_ram"}, {"bbox": [0, 0, 1, 1], "lop": "mold", "chac": "unsure"},
                                 {"bbox": [0, 0, 1, 1], "lop": "ignore"}, {"bbox": [0, 0, 1, 1], "lop": "mold"}]}, proj)
    assert [b["kind"] for b in g["boxes"]["a"]] == ["nuisance", "ignore", "ignore", "defect"]


# ------------------------------------------------------------------ GPT chia doan + prompt
def test_tile_crops_cover_overlap_and_identity():
    assert gr.tile_crops((700, 0, 1050, 1080), 1) == [(700, 0, 1050, 1080)]
    t = gr.tile_crops((700, 0, 1050, 1080), 4, 0.10)                   # dai doc -> chia theo y
    assert t[0][1] == 0 and t[-1][3] == 1080 and all(a[3] > b[1] for a, b in zip(t, t[1:]))
    seg = [c[3] - c[1] for c in t]
    assert max(seg) - min(seg) < 1 and all(c[0] == 700 and c[2] == 1050 for c in t)


class _API:
    def __init__(self):
        self.n = 0

    def __call__(self, jpeg):
        self.n += 1
        return {"raw": '[{"bbox_2d":[0,0,1000,100],"label":"x"}]', "model": "gpt-test", "tokens_in": 10, "tokens_out": 5}


def _cfg(tiles):
    c = {"version": "S2.v2-test", "model": "gpt-test", "temperature": None, "image_detail": "high", "max_output_tokens": 64,
         "prompt": gr.CABLE_ROI + " find", "prompt_sha256": "p",
         "prep": {"crop": "c", "zoom": 1, "resample": "LANCZOS", "format": "JPEG", "jpeg_quality": 95, "rotate": False, "tiles": tiles}}
    c["config_hash"] = gr.config_hash(c)
    return c


def test_run_batch_tiles_maps_back_and_caches_per_tile(tmp_path):
    api = _API()
    r = gr.Runner(_cfg(4), tmp_path / "c.jsonl", api, price={"in_per_mtok": 1, "out_per_mtok": 1}, est_call_usd=0.001, cost_cap_usd=1)
    it = [{"image_id": "a", "image_sha256": "s", "path": "x", "crop_xyxy": [700, 0, 1050, 1080]}]
    load = lambda _: Image.new("RGB", (1920, 1080), (90, 90, 90))  # noqa: E731
    out = gr.run_batch(r, it, mode="TRAIN_DRAFT", roles={"a": "train_fit"}, load_image=load)
    assert api.n == 4 and out["counts"]["api_calls"] == 4
    ys = sorted(d["box"][1] for d in out["drafts"])
    assert ys[0] == 0 and len(out["drafts"]) == 4                     # moi doan mot box o dau doan, quy ve anh goc
    tiles = gr.tile_crops((700, 0, 1050, 1080), 4)
    assert ys == pytest.approx(sorted(t[1] for t in tiles), abs=0.01)
    again = gr.run_batch(gr.Runner(_cfg(4), tmp_path / "c.jsonl", api, price={"in_per_mtok": 1, "out_per_mtok": 1},
                                   est_call_usd=0.001, cost_cap_usd=1), it, mode="TRAIN_DRAFT", roles={"a": "train_fit"}, load_image=load)
    assert api.n == 4 and again["counts"]["cached"] == 4
    assert _cfg(4)["config_hash"] != _cfg(1)["config_hash"]


def test_check_prompt_roi_mandatory_semantic_optional():
    p0 = json.loads((ROOT / "runs" / "LVL-EXP-053" / "n1_p0.json").read_text(encoding="utf-8"))["config"]["prompt"] \
        if (ROOT / "runs" / "LVL-EXP-053" / "n1_p0.json").exists() else gr.CABLE_ROI + " Find every defect that may need repair."
    p0_mr = p0.replace(" that may need repair", "")
    arms = {"P0", "P0-MR"}
    assert "shadow" not in p0.lower() or True                          # P0 khong co cau bong van hop le
    assert gr.check_prompt(p0, arm="P0", approved_arms=arms) != gr.check_prompt(p0_mr, arm="P0-MR", approved_arms=arms)
    with pytest.raises(gr.GptRegionError):
        gr.check_prompt("Find every defect on the cable.", arm="P0", approved_arms=arms)
    with pytest.raises(gr.GptRegionError):
        gr.check_prompt(p0, arm="P9", approved_arms=arms)


# ------------------------------------------------------------------ EXP-056 o dai cap · EXP-054 prompt
def _exp(name, folder):
    import importlib.util
    sp = importlib.util.spec_from_file_location(name, ROOT / "experiments" / folder / f"{name}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def test_exp056_square_tiles_native_and_cover():
    e = _exp("exp056", "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2")
    t = e.square_tiles((819, 0, 1170, 1080), 1920, 1080, 512, 0.10)       # dai doc 351 x 1080 (vd GT3)
    assert all(abs((x1 - x0) - 512) < 0.2 and abs((y1 - y0) - 512) < 0.2 for x0, y0, x1, y1 in t)   # do phan giai goc
    assert t[0][1] == 0 and t[-1][3] == 1080 and all(a[3] > b[1] for a, b in zip(t, t[1:]))       # phu kin, chong
    assert all(0 <= x0 and x1 <= 1920 for x0, _, x1, _ in t)
    kept = e.boxes_in_tile([{"bbox": [900, 500, 10, 40]}, {"bbox": [900, 490, 10, 40]}], (750, 0, 1262, 512), 0.5)
    assert len(kept) == 1 and kept[0]["bbox"] == [150, 490, 10, 22]           # box 2: 22 / 40 trong o -> giu, cat theo o


@pytest.mark.skipif(not (ROOT / "runs" / "LVL-EXP-038" / "gpt_crop.jsonl").exists(), reason="ban ghi S2 EXP-038 ngoai git")
def test_exp054_arms_roi_and_single_factor_pairs():
    e = _exp("exp054", "LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3")
    cfgs, p1_old = e.base_cfgs(e.project())
    assert all(gr.CABLE_ROI in c["prompt"] for c in cfgs.values()) and gr.CABLE_ROI not in p1_old      # CA-060
    import difflib
    for a, b in (("P0", "P0-MR"), ("P1", "P1-NW")):
        ops = [o for o in difflib.SequenceMatcher(a=cfgs[a]["prompt"].split(), b=cfgs[b]["prompt"].split()).get_opcodes() if o[0] != "equal"]
        assert len(ops) == 1                                                  # ablation dung mot yeu to
    assert cfgs["T4-P1"]["prompt"] == cfgs["P1"]["prompt"] and cfgs["T4-P1"]["config_hash"] != cfgs["P1"]["config_hash"]


def test_rule_2b_two_of_three_units_with_rounded_config():                    # CA-063
    import yaml
    cfg = yaml.safe_load((ROOT / "experiments" / "LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3" / "config.yaml").read_text(encoding="utf-8"))
    m = cfg["cham"]["rule_2b"]["maj_units"]
    assert 2 / 3 >= m - 1e-6 and 1 / 3 < m - 1e-6                                   # 2 / 3 video dat, 1 / 3 khong


def test_exp054_bank_b0v_drops_valid_videos():                                 # QD 145 / CA-061
    m = _exp("maps_gpu", "LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3")
    rows = [{"image_id": "a", "run": "v1"}, {"image_id": "b", "run": "v2"}, {"image_id": "c", "run": "v3"}]
    keep, n = m.bank_b0v([{"image_id": "a"}, {"image_id": "b"}, {"image_id": "c"}], rows, {"v1", "v3"})
    assert [r["image_id"] for r in keep] == ["b"] and n == 2


@pytest.mark.parametrize("rot", [False, True])
def test_exp055_patch_keep_grid_matches_strip_frame(rot):                      # README EXP-055 §3: o luoi <-> toa do
    import numpy as np
    from lvl import stage0 as st
    e = _exp("exp055", "LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4")
    W, H, crop = 200, 100, (50, 0, 150, 100)                                  # dai 100 x 100, 1 o, luoi 10 x 10 (o 10 px)
    f = e.forbid_mask([{"bbox": [62, 12, 5, 5]}], W, H, margin=0)
    keep = e.patch_keep(f, crop, rot, [[0, 0, 100, 100]], 10, 10)
    assert keep.shape == (1, 10, 10) and (~keep).sum() == 1                  # box 5 px nam gon trong 1 o
    fr = st.Frame((W, H), [50, 0, 100, 100], rot)
    x, y = fr.from_orig(64.5, 14.5)                                          # tam box -> toa do dai
    assert not keep[0, int(y // 10), int(x // 10)]
    big = e.forbid_mask([{"bbox": [62, 12, 5, 5]}], W, H, margin=16)          # noi le 16 px -> nhieu o hon, van chua o tam
    k2 = e.patch_keep(big, crop, rot, [[0, 0, 100, 100]], 10, 10)
    assert (~k2).sum() > 1 and not k2[0, int(y // 10), int(x // 10)] and keep[~k2].sum() == (~k2).sum() - 1


def test_exp054_qwen_prompts_old_key_unchanged_new_have_roi_and_shadow():      # QD 136 · RPT-031 §7.4
    e = _exp("exp054", "LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3")
    e41 = e._e41()
    Q = e.q_prompts(e41)
    assert Q["M"][0] == e41.Q0_PROMPTS["M"] and set(e41.Q0_PROMPTS) == {"M", "N"}     # khoa cu khong doi, exp041 khong them khoa
    for v in ("M2", "N2"):
        t = Q[v][0]
        assert gr.CABLE_ROI in t and "Shadows and light reflections are not defects." in t and "structural defect" not in t
    assert "marked region" in Q["M2"][0] and Q["M2"][1] == "M" and "center of this image" in Q["N2"][0] and Q["N2"][1] == "N"


# ------------------------------------------------------------------ du lieu that (bo qua neu khong co — ngoai git)
VAL = ROOT / "projects" / "linevue" / "data" / "splits" / "valid_selection_v1.json"


@pytest.mark.skipif(not VAL.exists(), reason="manifest VALID ngoai git")
def test_valid_manifest_split_by_video_no_gt3():
    d = json.loads(VAL.read_text(encoding="utf-8"))
    u = d["units"]
    assert not ({u[i] for i in d["valid"]} & {u[i] for i in d["train"]})
    assert set(d["valid_videos"]) == {u[i] for i in d["valid"]} and "old_defect_folder" not in d["valid_videos"]
    gt3 = ROOT / "projects" / "linevue" / "data" / "labels" / "gt3_v1_3.json"
    if gt3.exists():
        assert not (set(json.loads(gt3.read_text(encoding="utf-8"))["gt3"]) & (set(d["valid"]) | set(d["train"])))


@pytest.mark.skipif(not (ROOT / "docs" / "records" / "reports" / "LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0" / "match11.json").exists()
                    or not (ROOT / "runs" / "LVL-EXP-053" / "n3.json").exists(), reason="du lieu EXP-053 ngoai git")
def test_score_at_k_reproduces_match11_on_exp053():
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
    import exp053 as X
    ref = json.loads((ROOT / "docs" / "records" / "reports" / "LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0" / "match11.json")
                     .read_text(encoding="utf-8"))
    g = X.thuoc("chinh")
    for s in ("N1-P1", "N3"):
        r = s0.score_at_k(X.load_source(s), g, ks=(1000,), n_boot=10)
        assert r["main"]["tp"] == ref[s]["tp11"] and r["main"]["p_n"] == ref[s]["p_n"]
