"""Test EXP-033 exp033.py — quet anh da lo (README v0.3 §2.2): mention -> image_id phan train."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "exp033", ROOT / "experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py")
exp033 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(exp033)

ROWS = [
    {"image_id": "val_anomaly_new_inspection_04_unspecified_f00004393_000744", "physical_unit_id": "pu:inspection_04:a000",
     "run": "inspection_04", "frame": 4393},
    {"image_id": "val_anomaly_new_inspection_04_unspecified_f00004396_000100", "physical_unit_id": "pu:inspection_04:a000",
     "run": "inspection_04", "frame": 4396},
    {"image_id": "val_normal_new_inspection_09_unspecified_f00071978_000001", "physical_unit_id": "pu:inspection_09:a002",
     "run": "inspection_09", "frame": 71978},
    {"image_id": "val_normal_new_inspection_15_unspecified_f00007589_000002", "physical_unit_id": "pu:inspection_15:g010",
     "run": "inspection_15", "frame": 7589},
]


def test_full_image_id_matched():
    ids, _, _ = exp033.scan_text("xem anh val_normal_new_inspection_15_unspecified_f00007589_000002.jpg trong hinh")
    assert ids == {"val_normal_new_inspection_15_unspecified_f00007589_000002"}


def test_group_token_in_figure_name_expands_whole_group():
    out = exp033.resolve(ROWS, *exp033.scan_text("ds002_mixed_pu_inspection_04_a000.jpg"))
    assert out == {ROWS[0]["image_id"], ROWS[1]["image_id"]}


def test_run_frame_short_mention():
    out = exp033.resolve(ROWS, *exp033.scan_text("| `inspection_09` f71978 (nhãn **good**) — Andy #834"))
    assert out == {ROWS[2]["image_id"]}


def test_frame_without_run_not_matched():
    """'f670' khong kem luot -> khong doan (tranh loai bua); bo sung tay qua nguon 5."""
    assert exp033.resolve(ROWS, *exp033.scan_text("anh f4393 sang")) == set()


def test_mention_outside_train_ignored():
    assert exp033.resolve(ROWS, *exp033.scan_text("val_anomaly_new_inspection_99_unspecified_f00000001_000001")) == set()


def test_batch0_sampling_one_per_group_label_proportional():
    pool = []
    for lab, ng in (("anomaly", 30), ("good", 20)):
        for g in range(ng):
            for i in range(1 + g % 3):
                pool.append({"image_id": f"{lab}{g}_{i}", "physical_unit_id": f"{lab}{g}", "label": lab, "run": f"r{g % 4}"})
    out = exp033.sample_batch0(pool, 10, 1)
    assert len(out) == 10 and len({p["row"]["physical_unit_id"] for p in out}) == 10
    k_a = sum(p["row"]["label"] == "anomaly" for p in out)
    assert k_a == 6                                    # 60 anh anomaly / 40 good -> 6 / 4 (theo so ANH)
    for p in out:
        n_g = 1 + int(p["row"]["physical_unit_id"][len(p["row"]["label"]):]) % 3
        k, G = (6, 30) if p["row"]["label"] == "anomaly" else (4, 20)
        assert abs(p["pi"] - k / G / n_g) < 1e-12
