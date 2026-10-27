"""Test scripts/linevue_split_v2.py (FID-019 v1.0 §3.2b E1, QD 149): chia theo khoi tren manifest gia — khong GPU, khong anh."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("linevue_split_v2", ROOT / "scripts" / "linevue_split_v2.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def _rows(n_an_blocks=8, n_good_blocks=27, imgs_an=8, imgs_good=3):
    """Khoi cach nhau 1000 khung; trong khoi moi cluster 1 anh cach 6 khung (cluster lien ke cach < 120 -> cung khoi)."""
    rows, f = [], 0
    for b in range(n_an_blocks + n_good_blocks):
        folder = "anomaly" if b < n_an_blocks else "good"
        k = imgs_an if folder == "anomaly" else imgs_good
        for j in range(k):
            rows.append({"image_id": f"img_{b:02d}_{j}", "sha256": f"s{b}{j}", "folder": folder, "role": "test",
                         "physical_unit_id": f"pu{b:02d}_{j // 2}", "group_id": f"g{b}", "run": "inspection_14",
                         "frame": str(f + 6 * j), "path": f"{folder}/img_{b}_{j}.jpg"})
        f += 1000
    rows.append({"image_id": "train_x", "sha256": "x", "folder": "good", "role": "train_fit", "physical_unit_id": "x",
                 "group_id": "x", "run": "v", "frame": "5", "path": "x.jpg"})
    return rows


def test_blocks_merge_adjacent_clusters():
    bl = S.blocks_of([r for r in _rows() if r["role"] == "test"])
    assert len(bl) == 35
    assert all(len({S.unit(r) for r in b}) >= 1 for b in bl)


def test_split_ok_disjoint_and_counts():
    bl, bi, gold, ho, blind, recheck, res = S.run(_rows())
    assert res["status"] == "OK"
    assert res["block_overlap"] == 0 and res["img_overlap"] == 0
    assert res["gold_anomaly_blocks"] == 4 and res["ho_anomaly_blocks"] == 4
    assert res["gold_blocks"] >= 15 and res["gold_imgs"] >= 30
    assert res["ho_imgs"] == 50 and res["ho_imgs_anomaly"] == 25
    assert res["blind"] == 10 and res["blind_anomaly"] == 5 and res["recheck"] == 5 and res["recheck_in_blind"] == 0
    assert all(r["role"] == "test" for r in gold + ho)


def test_deterministic_seed():
    a = S.run(_rows(), seed=7)
    b = S.run(_rows(), seed=7)
    assert [r["image_id"] for r in a[2]] == [r["image_id"] for r in b[2]]
    assert [r["image_id"] for r in a[3]] == [r["image_id"] for r in b[3]]


def test_infeasible_not_relaxed():
    with pytest.raises(S.SplitInfeasible):
        S.run(_rows(n_an_blocks=6))
    res = S.run(_rows(n_good_blocks=12))[-1]          # khong du khoi good cho I-gold + ban giao
    assert res["status"] == "SPLIT_INFEASIBLE"
    res = S.run(_rows(imgs_an=6))[-1]                 # 4 khoi x 6 = 24 anh anomaly < 25 cho ban giao
    assert res["status"] == "SPLIT_INFEASIBLE"
