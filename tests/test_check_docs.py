"""Quy dinh tai lieu LVL (docs/iso/AIMS_MANUAL.md §9): repo that phai sach; ban gia vi pham phai bi bat (canary — O09)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_docs", ROOT / "scripts" / "check_docs.py")
cd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cd)

MANUAL = ("# m\n## 6. LƯU TRỮ\n| Đường dẫn | Ý nghĩa |\n|---|---|\n"
          "| `CLAUDE.md` | x |\n| `README.md` | x |\n| `PROJECT_STATUS.md` | x |\n"
          "| `docs/iso/SRS.md` · `SOFTWARE_ARCHITECTURE.md` · `AIMS_MANUAL.md` | x |\n"
          "| `docs/features/` | x |\n| `docs/records/sessions/` | x |\n| `docs/records/INDEX.md` · `COPY_MANIFEST.md` · `NAME_MAP.md` | x |\n"
          "## 7. TRUY VẾT\n")
GOOD_HEAD = "ID: LVL-FID-001 | Version: v0.1 | Status: DRAFT | Date: 2026-10-10"


def _mini(tmp_path):
    files = {"CLAUDE.md": "x", "README.md": "x", "PROJECT_STATUS.md": "x", "docs/iso/SOFTWARE_ARCHITECTURE.md": "x",
             "docs/iso/AIMS_MANUAL.md": MANUAL, "docs/records/COPY_MANIFEST.md": "x", "docs/records/NAME_MAP.md": "x",
             "docs/iso/SRS.md": "| SRS-CS-001 | yêu cầu | BO-01 | Must | — | — | chưa làm |\n"}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    (tmp_path / "docs/features").mkdir(parents=True, exist_ok=True)
    return tmp_path


def _finish(r):
    (r / "docs/records/INDEX.md").write_text(cd.build_index(r), encoding="utf-8")
    return cd.check(r)


def test_repo_clean():
    assert cd.check(ROOT) == []


def test_good_mini_repo_passes(tmp_path):
    r = _mini(tmp_path)
    (r / "docs/features/LVL-FID-001_20261010_X.md").write_text(f"# t\n{GOOD_HEAD}\nTruy vết: SRS-CS-001\n", encoding="utf-8")
    (r / "docs/records/sessions/2026-10").mkdir(parents=True)
    (r / "docs/records/sessions/2026-10/LVL-SES-20261010-01.md").write_text("# s\nID: LVL-SES-20261010-01 | Date: 2026-10-10\n", encoding="utf-8")
    assert _finish(r) == []


def test_bad_name_header_trace_caught(tmp_path):
    r = _mini(tmp_path)
    (r / "docs/features/fid1.md").write_text("x", encoding="utf-8")
    (r / "docs/features/LVL-FID-002_20261010_Y.md").write_text("# t\nID: sai\nTruy vết: SRS-CS-001\n", encoding="utf-8")
    (r / "docs/features/LVL-FID-003_20261010_Z.md").write_text(f"# t\n{GOOD_HEAD.replace('001', '003')}\nTruy vết: SRS-CS-999\n", encoding="utf-8")
    errs = " | ".join(_finish(r))
    assert "ten sai mau FID" in errs and "dong 2" in errs and "SRS-CS-999" in errs


def test_consultation_rules(tmp_path):
    r = _mini(tmp_path)
    (r / "docs/iso/AIMS_MANUAL.md").write_text(MANUAL.replace("| `docs/features/` | x |", "| `docs/features/` | x |\n| `docs/records/consultations/` | x |"), encoding="utf-8")
    c = r / "docs/records/consultations"
    c.mkdir(parents=True)
    head = "ID: LVL-CONS-001 | Version: v1.0 | Status: DONE | Date: 2026-10-12"
    (c / "LVL-CONS-001_20261012_GATE.md").write_text(f"# t\n{head}\n## 1. Câu hỏi\n## 2. Bảng đối chiếu\n", encoding="utf-8")
    errs = " | ".join(_finish(r))
    assert "## 3. Kết luận" in errs and "thieu thu muc nguyen van" in errs              # thieu muc + DONE khong nguyen van
    (c / "LVL-CONS-001_20261012_GATE.md").write_text(
        f"# t\n{head}\n## 1. Câu hỏi\n## 2. Bảng đối chiếu\n## 3. Kết luận\n## 4. Không nhận\n", encoding="utf-8")
    (c / "LVL-CONS-001").mkdir()
    (c / "LVL-CONS-001" / "gpt.md").write_text("nguyên văn", encoding="utf-8")
    assert _finish(r) == []


def test_experiment_folder_rules(tmp_path):
    r = _mini(tmp_path)
    (r / "docs/iso/AIMS_MANUAL.md").write_text(MANUAL.replace("| `docs/features/` | x |", "| `docs/features/` | x |\n| `experiments/` | x |"), encoding="utf-8")
    e = r / "experiments" / "LVL-EXP-001_20261015_BENCH"
    (e / "figs").mkdir(parents=True)
    (e / "figs" / "a.png").write_bytes(b"x")
    head = "ID: LVL-EXP-001 | Version: v1.0 | Status: DONE | Date: 2026-10-15"
    (e / "README.md").write_text(f"# t\n{head}\nTruy vết: SRS-CS-001\n## 5. Kết luận: ĐẠT / KHÔNG ĐẠT\n\n## 6. x\n", encoding="utf-8")
    (r / "experiments" / "bad_name").mkdir()
    errs = " | ".join(_finish(r))
    assert "RUN_INFO" in errs and "chua ghi ket luan" in errs and "figs/a.png" in errs and "bad_name" in errs and "V0" in errs
    (r / "experiments" / "bad_name").rmdir()
    (e / "RUN_INFO.json").write_text("{}", encoding="utf-8")
    (e / "README.md").write_text(f"# t\n{head}\nTruy vết: SRS-CS-001\n![a](figs/a.png)\nF1 0,81 (V0)\n## 5. Kết luận: ĐẠT / KHÔNG ĐẠT\nKHÔNG ĐẠT — dưới ngưỡng.\n## 6. x\n", encoding="utf-8")
    (e / "report_v0.9.docx").write_bytes(b"x")                                    # E7: Word lech version README
    (e / "Meetingreport_Oct14.docx").write_bytes(b"x")                            # E8: ten Word sai
    errs = " | ".join(_finish(r))
    assert "thieu config.yaml" in errs and "thieu results" in errs and "report_v1.0.docx" in errs and "Meetingreport_Oct14" in errs
    (e / "Meetingreport_Oct14.docx").unlink()
    (e / "config.yaml").write_text("seed: 0\n", encoding="utf-8")
    (e / "results").mkdir()
    (e / "report_v1.0_EN.docx").write_bytes(b"x")
    (e / "~$port_v1.0_EN.docx").write_bytes(b"x")                                # tep khoa Word: bo qua
    assert _finish(r) == []
    assert "| KHÔNG ĐẠT |" in (r / "docs/records/INDEX.md").read_text(encoding="utf-8")


def test_orphan_broken_link_missing_fid_stale_index(tmp_path):
    r = _mini(tmp_path)
    (r / "docs/iso/SRS.md").write_text("| SRS-CS-001 | y | BO-01 | Must | — | LVL-FID-007 | xong |\n[x](khong_co.md)\n", encoding="utf-8")
    (r / "scratch.txt").write_text("mo coi", encoding="utf-8")                     # tep khong dang ky
    (r / "docs/records/sessions/2026-10").mkdir(parents=True)
    errs = " | ".join(_finish(r))
    assert "LVL-FID-007" in errs and "lien ket hong" in errs and "mo coi" in errs and "scratch.txt" in errs
    (r / "docs/records/sessions/2026-10/LVL-SES-20261010-01.md").write_text("# s\nID: LVL-SES-20261010-01 | Date: 2026-10-10\n", encoding="utf-8")
    assert any("INDEX.md lech" in e for e in cd.check(r))                        # them ho so ma chua sinh lai INDEX


def test_session_must_be_in_matching_month_folder(tmp_path):            # canary: sai thu muc thang / dat o goc
    r = _mini(tmp_path)
    (r / "docs/records/sessions/2026-11").mkdir(parents=True)
    (r / "docs/records/sessions/2026-11/LVL-SES-20261010-01.md").write_text("# s\nID: LVL-SES-20261010-01 | Date: 2026-10-10\n", encoding="utf-8")
    (r / "docs/records/sessions/LVL-SES-20261011-01.md").write_text("# s\nID: LVL-SES-20261011-01 | Date: 2026-10-11\n", encoding="utf-8")
    errs = " | ".join(_finish(r))
    assert "khong cung thang" in errs and "thu muc thang YYYY-MM" in errs


def test_data_store_stale(tmp_path):
    """AIMS §13.2 (#1951): nhan moi hon Excel -> bao do; Excel moi hon -> sach; khong co du lieu -> bo qua."""
    import os
    import time
    assert cd.data_store_stale(tmp_path) == []
    d = tmp_path / "projects/linevue/data"
    (d / "labels").mkdir(parents=True)
    xlsx = d / "LINEVUE_DATA_TABLE.xlsx"
    xlsx.write_text("x")
    lab = d / "labels/igold_v1_labels.json"
    lab.write_text("{}")
    old = time.time() - 100
    os.utime(xlsx, (old, old))
    errs = cd.data_store_stale(tmp_path)
    assert len(errs) == 1 and "rebuild_data_store.py" in errs[0]
    os.utime(lab, (old - 100, old - 100))
    (d / "labels/human_labels_summary.json").write_text("{}")      # dau ra cua chuoi build — khong tinh
    assert cd.data_store_stale(tmp_path) == []