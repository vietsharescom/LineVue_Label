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
    code, msg = guard.check_path({"tool_input": {"file_path": "D:\\OTHER_PROJECT\\docs\\records\\X.md"}})
    assert code == 2 and "CHẶN" in msg


def test_guard_payload_with_bom_still_blocks_and_garbage_blocks():
    raw = '\ufeff{"tool_input": {"file_path": "D:\\\\OTHER_PROJECT\\\\x.md"}}'.encode("utf-8")
    assert guard.check_path(guard.parse_payload(raw))[0] == 2                    # BOM khong lam lot
    assert guard.check_path(guard.parse_payload(b"{khong phai json"))[0] == 2    # doc loi -> chan, khong cho qua


def test_guard_allows_claude_tmp_only(tmp_path):                     # CA-001: thu muc tam cua Claude duoc ghi
    tmp = tmp_path / "claude"
    assert guard.check_path({"tool_input": {"file_path": str(tmp / "sess" / "scratchpad" / "msg.txt")}}, tmp=tmp)[0] == 0
    assert guard.check_path({"tool_input": {"file_path": str(tmp_path / "khac.txt")}}, tmp=tmp)[0] == 2       # canh claude\ -> chan
    assert guard.check_path({"tool_input": {"file_path": str(tmp / ".." / "khac.txt")}}, tmp=tmp)[0] == 2      # ..\ thoat ra -> chan
    assert guard.check_path({"tool_input": {"file_path": "D:\\OTHER_PROJECT\\x.md"}}, tmp=tmp)[0] == 2            # du an khac van chan
    assert guard.CLAUDE_TMP.name == "claude"


def test_guard_detects_git_commit_variants():                       # CA-002: `git -C .. commit` tung lot hook
    for cmd in ("git commit -m x", "git -C D:\\LineVue_Label commit --dry-run", "git -C \"D:\\a b\" commit",
                "$x = 1; git commit -F m.txt", "cd /d/LineVue_Label && git push", "git --no-pager -c a=b commit",
                "\"C:\\Program Files\\Git\\bin\\git.exe\" commit", "GIT COMMIT"):
        assert guard.is_git_commit(cmd), cmd
    for cmd in ("git status --short", "git -C D:\\OTHER_PROJECT log --oneline -1", "git log --grep commit",
                "python -m pytest tests -q", "", "git diff --stat"):
        assert not guard.is_git_commit(cmd), cmd


def test_guard_team_repo_exception_is_narrow(tmp_path):            # QD 95: chi research/andy/ + .gitignore cua repo nhom
    team = tmp_path / "team_repo"
    dirs, files = (team / "research" / "andy",), (team / ".gitignore",)
    ok = lambda p: guard.check_path({"tool_input": {"file_path": str(p)}}, team_dirs=dirs, team_files=files)[0]  # noqa: E731
    assert ok(team / "research" / "andy" / "README.md") == 0
    assert ok(team / "research" / "andy" / "gpt_zero_shot_test" / "x.py") == 0
    assert ok(team / ".gitignore") == 0
    assert ok(team / "README.md") == 2                                  # README goc cua James -> chan
    assert ok(team / "tomi_box_to_mask" / "README.md") == 2             # thu muc nguoi khac -> chan
    assert ok(team / "research" / "andy_x" / "a.md") == 2               # ten gan giong -> chan
    assert ok(team / "research" / "andy" / ".." / "tomi" / "a.md") == 2  # ..\ thoat ra -> chan
    assert ok(team / "sub" / ".gitignore") == 2                         # chi .gitignore o goc repo
    assert guard.check_path({"tool_input": {"file_path": "research/andy/README.md"}},
                            team_dirs=dirs, team_files=files)[0] == 0   # tuong doi = trong LVL, khong phai repo nhom
    assert guard.TEAM_ALLOWED_DIRS == (guard.TEAM_REPO / "research" / "andy",)


def test_guard_allows_inside_and_relative():
    assert guard.check_path({"tool_input": {"file_path": str(ROOT / "docs" / "iso" / "SRS.md")}})[0] == 0
    assert guard.check_path({"tool_input": {"file_path": "docs/iso/SRS.md"}})[0] == 0
    assert guard.check_path({})[0] == 0
