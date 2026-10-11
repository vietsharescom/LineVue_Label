#!/usr/bin/env python3
"""Chan bang code (docs/iso/AIMS_MANUAL.md §8.4). Doc JSON cua hook PreToolUse tu stdin.
  python scripts/hook_guard.py path    -> chan Edit / Write / NotebookEdit ngoai D:\\LineVue_Label (L3);
                                          cho qua thu muc tam cua Claude (%TEMP%\\claude\\, CA-001)
  python scripts/hook_guard.py commit  -> moi lenh Bash / PowerShell: neu la git [-C ..] commit|push thi chay pytest
                                          (gom check_docs); chan neu do (L2, L4; CA-002)
Ma thoat 2 = chan (Claude Code dua stderr cho Claude); 0 = cho qua."""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Thu muc tam cua Claude Code (scratchpad, vd C:\Users\..\AppData\Local\Temp\claude\..) — ngoai du an nhung duoc ghi (CA-001)
CLAUDE_TMP = Path(tempfile.gettempdir()) / "claude"


def parse_payload(raw: bytes) -> dict:
    """JSON cua hook; bo BOM (PowerShell 5.1 them BOM khi pipe). Loi doc -> {'_unreadable': True} de che do path CHAN thay vi cho qua."""
    text = raw.decode("utf-8-sig", errors="replace").strip().lstrip("﻿")
    if not text:
        return {}
    try:
        return json.loads(text)
    except ValueError:
        return {"_unreadable": True}


def _payload() -> dict:
    try:
        return parse_payload(sys.stdin.buffer.read())
    except OSError:
        return {"_unreadable": True}


def inside(path_str: str, root: Path = ROOT) -> bool:
    if not path_str:
        return True
    p = Path(path_str)
    if not p.is_absolute():
        p = root / p
    try:
        p.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def check_path(payload: dict, root: Path = ROOT, tmp: Path = CLAUDE_TMP) -> tuple:
    if payload.get("_unreadable"):
        return 2, "[LVL L3 CHẶN] Không đọc được dữ liệu hook (JSON lỗi) — chặn để an toàn; báo Andy kiểm .claude/settings.json."
    ti = payload.get("tool_input") or {}
    target = ti.get("file_path") or ti.get("notebook_path") or ""
    if inside(target, root) or (target and Path(target).is_absolute() and inside(target, tmp)):
        return 0, ""
    return 2, (f"[LVL L3 CHẶN] Không ghi ngoài {root}: {target}. Dự án khác chỉ được ĐỌC từ phiên LVL "
               "(AIMS_MANUAL §8, L3). Cần sửa ở dự án khác → ghi việc trong PROJECT_STATUS, làm trong phiên của dự án đó.")


# git [tuy chon toan cuc: -C <dir>, -c k=v, --x[=y], -p ...] commit|push — CA-002: "if": "Bash(git commit*)" chi khop tien to,
# `git -C D:\LineVue_Label commit` lot hook -> tu doc lenh tu payload, khong dua vao "if" cua settings.json
_ARG = r"""(?:"[^"]*"|'[^']*'|\S+)"""
GIT_COMMIT_RE = re.compile(r"\bgit(?:\.exe)?[\"']?(?:\s+(?:-[Cc]\s+" + _ARG + r"|--?[\w-]+(?:=" + _ARG + r")?))*\s+(?:commit|push)\b",
                           re.IGNORECASE)


def is_git_commit(command: str) -> bool:
    return bool(GIT_COMMIT_RE.search(command or ""))


def check_commit(root: Path = ROOT) -> tuple:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env)
    if r.returncode == 0:
        return 0, ""
    tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
    return 2, ("[LVL L2/L4 CHẶN commit/push] pytest (gồm check_docs) đang đỏ — sửa trước, rồi hỏi Andy. "
               "AIMS_MANUAL §8.4, §9.\n" + tail)


def main(argv) -> int:
    mode = argv[0] if argv else ""
    if mode == "path":
        code, msg = check_path(_payload())
    elif mode == "commit":
        payload = _payload()
        command = (payload.get("tool_input") or {}).get("command", "")
        if payload.get("_unreadable") or is_git_commit(command):      # doc loi -> van chay pytest (an toan)
            code, msg = check_commit()
        else:
            code, msg = 0, ""
    else:
        print("usage: hook_guard.py path|commit", file=sys.stderr)
        return 0
    if msg:
        print(msg, file=sys.stderr)
    return code


if __name__ == "__main__":
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
