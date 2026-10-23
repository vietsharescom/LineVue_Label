"""FID-017 §6b: moi y tu van / tranh luan da danh ma (CONS-039, CONS-040, RPT-023 §7) phai co dong truy vet trong FID-017
(Andy #1440 "khong duoc de sot trong fid 17"). Ma moi them vao bang CONS ma chua ghi o §6b -> test do."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FID = ROOT / "docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md"
C39 = ROOT / "docs/records/consultations/LVL-CONS-039_20261022_LINEVUE_CAI_THIEN_MODEL_LOCAL_REQUEST.md"
C40 = ROOT / "docs/records/consultations/LVL-CONS-040_20261022_QWEN_LOCAL_NANG_F1_035_REQUEST.md"
R23 = next((ROOT / "docs/records/reports").glob("LVL-RPT-023_*/README.md"))

ROW = re.compile(r"^\| (Q-[A-Z0-9-]+|[A-Z]\d+) \|", re.M)
STANCE = re.compile(r"^- (?:\*\*)?([AC]\d)\b", re.M)


def _section(text, start, end):
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[i:j]


def expected_ids(c39, c40, r23):
    ids = set()
    for start, end in (("## 2. ", "### 2b."), ("### 2b.", "### 2c."), ("### 2c.", "### 2d."),
                       ("### 2d.", "## 3. "), ("## 3. ", "## 4. ")):
        ids |= {f"C39.{m}" for m in ROW.findall(_section(c39, start, end))}
    ids |= {f"C39.{m}" for m in STANCE.findall(_section(c39, "### 1.7", "### 1.8"))}
    for start, end in (("### 2a.", "### 2b."), ("### 2b.", "### 2c."), ("### 2c.", "**Tóm tắt GPT"),
                       ("### 2d.", "## 3. "), ("## 3. ", "## 4. ")):
        ids |= {f"C40.{m}" for m in ROW.findall(_section(c40, start, end))}
    ids |= {f"R23.{m}" for m in ROW.findall(_section(r23, "## 7. ", "## 8. "))}
    return ids


def missing(ids, fid):
    trace = _section(fid, "## 6b.", "## 7. ")
    return sorted(i for i in ids if not re.search(re.escape(i) + r"(?![\w-])", trace))


def _read(p):
    return p.read_text(encoding="utf-8")


def test_every_consult_id_traced_in_fid017():
    ids = expected_ids(_read(C39), _read(C40), _read(R23))
    assert len(ids) >= 150, f"bo tach ma hong? chi tim duoc {len(ids)} ma"
    assert missing(ids, _read(FID)) == []


def test_parser_finds_each_family():
    ids = expected_ids(_read(C39), _read(C40), _read(R23))
    for probe in ("C39.P18", "C39.G17", "C39.T18", "C39.R10", "C39.Q-P0-05", "C39.Q-AC", "C39.K16", "C39.V7",
                  "C39.A3", "C39.C7", "C40.L12", "C40.K14", "C40.T16", "C40.X8", "C40.Y18", "C40.Q4", "R23.P6"):
        assert probe in ids, probe


def test_canary_missing_id_is_caught():
    fid = "# x\n## 6b. Truy vết\n| C39.P1 · C39.P10 | §3.1 |\n## 7. Lịch sử\n"
    assert missing({"C39.P1", "C39.P10", "C39.P2"}, fid) == ["C39.P2"]
    # C39.P1 khong duoc tinh la co mat chi vi "C39.P10" chua no
    assert missing({"C39.P1"}, "## 6b.\n| C39.P10 |\n## 7. ") == ["C39.P1"]
