"""@verifies SRS-P1-005 — FID-017 v1.2 T2: nguon nhap GPT S2 (src/lvl/gpt_region.py). KHONG test nao goi API that."""
import json
from pathlib import Path

import _lvl_world  # noqa: F401  (them src/ vao sys.path)
import pytest
import yaml
from PIL import Image

from lvl import gpt_region as gr

ROOT = Path(__file__).resolve().parents[1]
CROP = [700, 0, 1050, 1080]                    # dai cap doc 350 x 1080


def _cfg(**kw):
    c = {"version": "S2.v1", "model": "gpt-test", "temperature": None, "image_detail": "high", "max_output_tokens": 1024,
         "prompt": "find defects", "prompt_sha256": "p1",
         "prep": {"crop": "cable_map_full.crop_xyxy", "zoom": 2, "resample": "LANCZOS", "format": "JPEG", "jpeg_quality": 95,
                  "rotate": False}}
    for k, v in kw.items():
        if k in c["prep"]:
            c["prep"][k] = v
        else:
            c[k] = v
    c["config_hash"] = gr.config_hash(c)
    return c


class FakeAPI:
    def __init__(self, answers, model="gpt-test", tin=1000, tout=200):
        self.answers, self.model, self.tin, self.tout, self.n = list(answers), model, tin, tout, 0

    def __call__(self, jpeg):
        assert jpeg[:2] == b"\xff\xd8"                                  # JPEG that
        self.n += 1
        return {"raw": self.answers[(self.n - 1) % len(self.answers)], "model": self.model, "tokens_in": self.tin,
                "tokens_out": self.tout}


PRICE = {"in_per_mtok": 2.0, "out_per_mtok": 8.0}                       # gia gia cho test


# ------------------------------------------------------------------ parse + quy toa do
@pytest.mark.parametrize("raw,n", [("[]", 0), ('[{"bbox_2d":[100,200,300,400],"label":"dent"}]', 1),
                                   ('```json\n[{"bbox_2d":[1,2,3,4],"label":"a"},{"bbox_2d":[5,6,7,8],"label":"b"},'
                                    '{"bbox_2d":[9,9,20,20],"label":"c"}]\n```', 3)])
def test_parse_counts_and_rank_order(raw, n):
    out = gr.parse_answer(raw)
    assert len(out) == n and [o["rank"] for o in out] == list(range(1, n + 1))


@pytest.mark.parametrize("raw", ['[{"bbox_2d": [1, 2, 3', "no json here", None, '{"bbox_2d":[1,2,3,4]}'])
def test_parse_broken_is_none(raw):
    assert gr.parse_answer(raw) is None


def test_parse_skips_bad_items_keeps_rank_dense():
    out = gr.parse_answer('[{"bbox_2d":[1,2]},{"bbox_2d":[100,100,200,200],"label":"x"},"s",{"bbox_2d":[true,1,2,3]}]')
    assert [o["rank"] for o in out] == [1] and out[0]["label"] == "x"


def test_to_image_maps_each_box_exactly():
    items = gr.parse_answer('[{"bbox_2d":[100,200,300,400],"label":"a"},{"bbox_2d":[900,950,1200,1100],"label":"b"}]')
    b = gr.to_image(items, CROP)
    assert b[0]["box"] == pytest.approx([700 + 35, 216, 70, 216])
    assert b[1]["box"] == pytest.approx([700 + 315, 1026, 35, 54])      # kep trong vung cat


def test_postprocess_filters_whole_strip_and_merges_keeping_best_rank():
    items = gr.parse_answer('[{"bbox_2d":[100,50,500,980],"label":"whole"},{"bbox_2d":[400,400,520,520],"label":"big"},'
                            '{"bbox_2d":[405,405,515,515],"label":"dup"},{"bbox_2d":[100,100,150,150],"label":"small"}]')
    pp = gr.postprocess(gr.to_image(items, CROP), CROP)
    assert [f["label"] for f in pp["filtered"]] == ["whole"]
    assert [b["proposal_rank"] for b in pp["boxes"]] == [2, 4]
    assert pp["boxes"][0]["merged_ranks"] == [3, 2] and pp["boxes"][0]["label"] == "big"


# ------------------------------------------------------------------ cau hinh
@pytest.mark.parametrize("field,val", [("model", "gpt-other"), ("prompt_sha256", "p2"), ("image_detail", "low"),
                                       ("zoom", 3), ("jpeg_quality", 90), ("rotate", True), ("temperature", 0.0)])
def test_config_hash_changes_on_any_field(field, val):
    assert _cfg(**{field: val})["config_hash"] != _cfg()["config_hash"]


def test_config_from_run_rejects_mixed_records():
    e37 = {"api": {"image_detail": "high", "max_output_tokens": 1024}, "prompts": {"A_box": "{context} x"}, "context": "c"}
    rows = [{"model": "m1", "temperature": None, "zoom": 2}, {"model": "m2", "temperature": None, "zoom": 2}]
    with pytest.raises(gr.GptRegionError):
        gr.config_from_run(rows, e37, {"s2": {"zoom": 2}})
    with pytest.raises(gr.GptRegionError):
        gr.config_from_run(rows[:1], e37, {"s2": {"zoom": 3}})
    c = gr.config_from_run(rows[:1], e37, {"s2": {"zoom": 2}})
    assert c["model"] == "m1" and c["prompt"] == "c x" and c["config_hash"] == gr.config_hash(c)


# ------------------------------------------------------------------ runner: cache, tran tien, model, quyen
def _items(n):
    return [{"image_id": f"im{k}", "image_sha256": f"sha{k}", "path": "x", "crop_xyxy": CROP} for k in range(n)]


def _load(_):
    return Image.new("RGB", (1920, 1080), (90, 90, 90))


def test_run_writes_drafts_with_rank_and_null_score(tmp_path):
    api = FakeAPI(['[{"bbox_2d":[100,100,200,200],"label":"dent"},{"bbox_2d":[500,500,600,600],"label":"scratch"}]'])
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", api, price=PRICE, est_call_usd=0.01, cost_cap_usd=1.0)
    out = gr.run_batch(r, _items(2), mode="TRAIN_DRAFT", roles={"im0": "train_fit", "im1": "train_fit"}, load_image=_load)
    d = out["drafts"]
    assert len(d) == 4 and all(x["score"] is None and x["score_kind"] == "gpt_rank" and x["class_id"] == "_region" for x in d)
    assert [x["proposal_rank"] for x in d if x["image_id"] == "im0"] == [1, 2]
    assert out["counts"]["api_calls"] == 2 and api.n == 2
    assert out["counts"]["spent_usd"] == pytest.approx(2 * (1000 / 1e6 * 2 + 200 / 1e6 * 8))


def test_rerun_same_key_reads_cache_zero_calls(tmp_path):
    ans = ['[{"bbox_2d":[100,100,200,200],"label":"dent"}]']
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", FakeAPI(ans), price=PRICE, est_call_usd=0.01, cost_cap_usd=1.0)
    first = gr.run_batch(r, _items(3), mode="TRAIN_DRAFT", roles={f"im{k}": "train_fit" for k in range(3)}, load_image=_load)
    api2 = FakeAPI(ans)
    r2 = gr.Runner(_cfg(), tmp_path / "c.jsonl", api2, price=PRICE, est_call_usd=0.01, cost_cap_usd=1.0)
    again = gr.run_batch(r2, _items(3), mode="TRAIN_DRAFT", roles={f"im{k}": "train_fit" for k in range(3)}, load_image=_load)
    assert api2.n == 0 and again["counts"]["cached"] == 3 and again["drafts"] == first["drafts"]
    api3 = FakeAPI(ans)                                                     # doi cau hinh -> khoa moi -> goi lai
    r3 = gr.Runner(_cfg(model="gpt-test"), tmp_path / "c.jsonl", api3, price=PRICE, est_call_usd=0.01, cost_cap_usd=1.0)
    r3.cfg = _cfg(zoom=3)
    r3.ask("sha0", lambda: b"\xff\xd8x")
    assert api3.n == 1


def test_cost_cap_stops_before_call(tmp_path):
    api = FakeAPI(["[]"], tin=100000, tout=10000)                           # 0,28 USD / luot
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", api, price=PRICE, est_call_usd=0.25, cost_cap_usd=0.6)
    with pytest.raises(gr.CostCapReached):
        gr.run_batch(r, _items(5), mode="TRAIN_DRAFT", roles={f"im{k}": "train_fit" for k in range(5)}, load_image=_load)
    assert api.n == 2 and r.spent <= 0.6


def test_first_call_blocked_when_estimate_exceeds_cap(tmp_path):
    api = FakeAPI(["[]"])
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", api, price=PRICE, est_call_usd=0.5, cost_cap_usd=0.4)
    with pytest.raises(gr.CostCapReached):
        r.ask("sha0", lambda: b"\xff\xd8")
    assert api.n == 0


def test_model_mismatch_blocks(tmp_path):
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", FakeAPI(["[]"], model="gpt-fallback"), price=PRICE, est_call_usd=0.01,
                  cost_cap_usd=1.0)
    with pytest.raises(gr.ModelMismatch):
        r.ask("sha0", lambda: b"\xff\xd8")
    assert not (tmp_path / "c.jsonl").exists()


@pytest.mark.parametrize("role", ["gold_final", "gold_dev", "hold", None])
def test_train_draft_blocks_non_train_fit_without_calling(tmp_path, role):
    api = FakeAPI(["[]"])
    r = gr.Runner(_cfg(), tmp_path / "c.jsonl", api, price=PRICE, est_call_usd=0.01, cost_cap_usd=1.0)
    out = gr.run_batch(r, _items(1), mode="TRAIN_DRAFT", roles={"im0": role}, load_image=_load)
    assert api.n == 0 and len(out["blocked"]) == 1 and not out["drafts"]


def test_runner_requires_price_and_cap(tmp_path):
    for kw in ({"price": None, "cost_cap_usd": 1.0}, {"price": PRICE, "cost_cap_usd": 0}, {"price": {"in_per_mtok": 1},
                                                                                            "cost_cap_usd": 1.0}):
        with pytest.raises(gr.GptRegionError):
            gr.Runner(_cfg(), tmp_path / "c.jsonl", FakeAPI(["[]"]), est_call_usd=0.01, **kw)


def test_prepare_image_zoom_jpeg_no_rotate():
    jpg, (cw, ch) = gr.prepare_image(_load(None), CROP, _cfg()["prep"])
    from io import BytesIO
    im = Image.open(BytesIO(jpg))
    assert (cw, ch) == (350, 1080) and im.size == (700, 2160) and im.format == "JPEG"
    with pytest.raises(gr.GptRegionError):
        gr.prepare_image(_load(None), CROP, {**_cfg()["prep"], "rotate": True})


# ------------------------------------------------------------------ doi chieu ban ghi that EXP-038 (bo qua neu thieu runs/)
S2_RUN = ROOT / "runs" / "LVL-EXP-038" / "gpt_crop.jsonl"


@pytest.mark.skipif(not S2_RUN.exists(), reason="runs/LVL-EXP-038 khong co tren may nay")
def test_reproduces_stored_s2_boxes_and_config():
    rows = [json.loads(x) for x in S2_RUN.read_text(encoding="utf-8").splitlines() if x.strip()]
    e37 = yaml.safe_load((ROOT / "experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/config.yaml").read_text(encoding="utf-8"))
    e38 = yaml.safe_load((ROOT / "experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/config.yaml").read_text(encoding="utf-8"))
    cfg = gr.config_from_run(rows, e37, e38)
    assert cfg["model"] == "gpt-6.1-sol" and cfg["temperature"] is None and cfg["prep"]["zoom"] == 2
    for r in rows:
        got = [b["box"] for b in gr.to_image(gr.parse_answer(r["raw"]) or [], r["crop_xyxy"])]
        assert len(got) == len(r["boxes_xywh"])
        for a, b in zip(got, r["boxes_xywh"]):
            assert a == pytest.approx(b, abs=1e-6)
