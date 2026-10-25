"""Test scripts/progress.py (QĐ 57): bản đồ pipeline sinh tự động phải khớp nguồn — đỏ khi lệch."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("progress", ROOT / "scripts" / "progress.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def test_repo_progress_clean():
    """EXP DONE không còn 'chưa chạy' · mọi EXP / FID có trong pipeline_map · RPT-018 + pipeline.html không cũ."""
    assert P.run(check=True) == []


def test_summary_prefers_s0_and_flags_stale(tmp_path):
    d = tmp_path / "LVL-EXP-099_20261018_X"
    d.mkdir()
    (d / "README.md").write_text("# LVL-EXP-099 — Thử\nID: LVL-EXP-099 | Version: v1.0 | Status: DONE | Date: 2026-10-18\n"
                                 "## 0. Tóm tắt\n| Độ chính xác | — (chưa chạy) |\n## 1. A\n## 5. Kết luận\n**ĐẠT** — số 0,5\n## 6. B\n",
                                 encoding="utf-8")
    r = P.read_doc(d / "README.md", "EXP")
    assert r["code"] == "EXP-099" and r["status"] == "DONE" and r["stale_s0"] is True
    assert r["summary"].startswith("ĐẠT")                                   # §0 cũ -> lấy §5
    (d / "README.md").write_text("# LVL-EXP-099 — Thử\nID: LVL-EXP-099 | Version: v1.0 | Status: DONE | Date: 2026-10-18\n"
                                 "## 0. Tóm tắt\n| Độ chính xác | **AUROC 0,8** [x](y) |\n## 1. A\n", encoding="utf-8")
    r = P.read_doc(d / "README.md", "EXP")
    assert r["summary"] == "AUROC 0,8 x" and r["stale_s0"] is False


def test_problems_missing_and_unknown():
    docs = {"EXP-001": {"code": "EXP-001", "kind": "EXP", "stale_s0": False}, "FID-001": {"code": "FID-001", "kind": "FID", "stale_s0": False}}
    pmap = {"tang": [{"buoc": [{"id": "a", "fid": ["FID-001"], "exp": ["EXP-777"], "trang_thai": "ok"}]}]}
    errs = P.problems(docs, pmap)
    assert any("EXP-001: chưa có" in e for e in errs) and any("EXP-777 không có tệp" in e for e in errs)


def test_problems_plan():
    docs = {"FID-001": {"code": "FID-001", "kind": "FID", "stale_s0": False}}
    pmap = {"tang": [{"buoc": [{"id": "a", "fid": ["FID-001"], "exp": [], "trang_thai": "ok"}]}],
            "ke_hoach": [{"id": "K1", "viec": "x", "trang_thai": "tiep", "buoc": ["zz"], "lien_quan": ["EXP-777"]},
                         {"id": "K2", "viec": "y", "trang_thai": "lam_roi"},
                         {"id": "K3", "viec": "z", "trang_thai": "xong"}]}
    errs = P.problems(docs, pmap)
    assert any("K1: bước zz" in e for e in errs) and any("K1: EXP-777" in e for e in errs)
    assert any("K1: việc chưa xong" in e for e in errs) and any("K2: trang_thai" in e for e in errs)
    assert not any("K3" in e for e in errs) and [k["id"] for k in P.open_plan(pmap)] == ["K1", "K2"]