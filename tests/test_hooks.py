"""Co che nhac + chan (docs/iso/AIMS_MANUAL.md §8.4): the nhac doc dung tu so tay; chan ghi ngoai du an (canary)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


digest = _load("session_digest")
guard = _load("hook_guard")


def test_digest_has_working_on_and_full_card():
    text = digest.build()
    assert "WORKING_ON:" in text and "khong tim thay" not in text
    for layer in ("L1 OUTPUT", "L2 VALIDATION", "L3 GOVERNANCE", "L4 HUMAN GATE", "L5 AUDIT"):
        assert layer in text
    assert "THIEU" not in text


def test_digest_json_is_valid_hook_output():
    out = json.loads(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": digest.build()}}))
    assert out["hookSpecificOutput"]["additionalContext"].startswith("[LVL memory digest]")


def test_remind_line_present():
    line = digest._block(digest._read(digest.MANUAL), "REMIND-LINE")
    assert line.startswith("[LVL nhắc]") and len(line) < 300


def test_queue_lists_doing_and_waiting():
    st = ("## HÀNG ĐỢI PHIÊN (x)\n| # | Việc | Giao lúc | Trạng thái |\n|---|---|---|---|\n"
          "| 1 | duyệt SRS | 09:00 | XONG |\n| 2 | viết FID-001 | 09:05 | ĐANG LÀM |\n| 3 | đo Qwen3-VL | 09:20 | CHỜ |\n## KHÁC\n")
    q = digest.queue(st)
    assert "ĐANG LÀM: #2 viết FID-001" in q and "CHỜ: #3 đo Qwen3-VL" in q and "tổng 3" in q
    assert "trống" in digest.queue("## HÀNG ĐỢI PHIÊN\n| # | Việc |\n|---|---|\n")


def test_guard_blocks_write_outside_project():                       # canary: phai bat duoc
    code, msg = guard.check_path({"tool_input": {"file_path": "D:\\Auto_Label\\docs\\records\\X.md"}})
    assert code == 2 and "CHẶN" in msg


def test_guard_payload_with_bom_still_blocks_and_garbage_blocks():
    raw = '\ufeff{"tool_input": {"file_path": "D:\\\\Auto_Label\\\\x.md"}}'.encode("utf-8")
    assert guard.check_path(guard.parse_payload(raw))[0] == 2                    # BOM khong lam lot
    assert guard.check_path(guard.parse_payload(b"{khong phai json"))[0] == 2    # doc loi -> chan, khong cho qua


def test_guard_allows_inside_and_relative():
    assert guard.check_path({"tool_input": {"file_path": str(ROOT / "docs" / "iso" / "SRS.md")}})[0] == 0
    assert guard.check_path({"tool_input": {"file_path": "docs/iso/SRS.md"}})[0] == 0
    assert guard.check_path({})[0] == 0
