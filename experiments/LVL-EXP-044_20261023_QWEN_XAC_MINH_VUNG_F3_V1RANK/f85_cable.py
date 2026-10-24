"""LVL-EXP-044 §2.5 (RPT-025 v0.11 uu tien 1, Andy #1569) — [GPU] tach cap S0 cho 24 anh F8.5 (task 38) TRUOC khi Andy ve:
dung lai NGUYEN `scripts/linevue_cable_mask.main` (C1 Qwen 2B box cap · C2 SAM 3 mask noi 12 px · C3 crop / thay nen xam 128)
nhung ghi vao runs/LVL-EXP-044/cable/ (ngoai git, KHONG cham data/clean/LineVue_v1_cable cua EXP-022) va chi 24 anh co trong
so vai tro F8.5 (results/f85_select.json — role_ledger `gold_dev/f85_v1`; EXP-044 §3: anh F8.5 da ra khoi `hold`).
Blind-first giu nguyen: Andy khong thay mask / ban do / de xuat (task 38 khong co nhap).
  python scripts/run_exp.py LVL-EXP-044 -- python experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/f85_cable.py"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "runs" / "LVL-EXP-044" / "cable"


def f85_ids():
    sel = json.loads((HERE / "results" / "f85_select.json").read_text(encoding="utf-8"))
    task = json.loads((ROOT / "runs" / "LVL-EXP-044" / "f85_cvat_task.json").read_text(encoding="utf-8"))
    ids = sorted(sel["images"])
    if ids != sorted(task["frame_images"]) or len(ids) != sel["role_ledger"]["n_images"]:
        raise SystemExit("DUNG: danh sach F8.5 lech giua f85_select / task 38 / so vai tro")
    return ids


def main():
    sp = importlib.util.spec_from_file_location("lc", ROOT / "scripts" / "linevue_cable_mask.py")
    lc = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(lc)
    ids = set(f85_ids())
    rows = [r for r in json.loads(lc.MANIFEST.read_text(encoding="utf-8")) if r["image_id"] in ids]
    if len(rows) != len(ids):
        raise SystemExit("DUNG: thieu anh F8.5 trong manifest")
    lc.OUT = OUT                                                  # khong ghi data/clean
    lc.rows_for = lambda a: rows                                  # chi 24 anh F8.5
    lc.main([])


if __name__ == "__main__":
    main()
