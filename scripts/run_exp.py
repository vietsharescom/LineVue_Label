#!/usr/bin/env python3
"""Chay mot thi nghiem va TU GHI RUN_INFO.json (docs/iso/AIMS_MANUAL.md §13.1 E3).
  python scripts/run_exp.py LVL-EXP-001 -- python src/bench.py --config experiments/LVL-EXP-001_.../config.yaml
- Tu choi neu README.md cua thu muc chua Status APPROVED (ke hoach + tieu chi chua duyet).
- Ghi experiments/<thu muc>/RUN_INFO.json: commit code, co sua chua commit khong, lenh, ma thoat, gio bat dau / ket thuc, Python, may, GPU.
- Ghi stdout + stderr vao runs/<ma>/stdout.log (ngoai git)."""
import json
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_dir(code: str, root: Path = ROOT) -> Path:
    hits = sorted((root / "experiments").glob(f"{code}_*"))
    if len(hits) != 1 or not hits[0].is_dir():
        raise SystemExit(f"[run_exp] can dung 1 thu muc experiments/{code}_*, tim thay {len(hits)}")
    return hits[0]


def status_of(exp_dir: Path) -> str:
    lines = (exp_dir / "README.md").read_text(encoding="utf-8").splitlines() if (exp_dir / "README.md").exists() else []
    m = re.search(r"Status: (\w+)", lines[1]) if len(lines) > 1 else None
    return m.group(1) if m else ""


def _git(args, root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _gpu() -> str:
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True,
                              text=True, encoding="utf-8", timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def run(code: str, cmd: list, root: Path = ROOT) -> int:
    exp = find_dir(code, root)
    st = status_of(exp)
    if st not in ("APPROVED",):
        print(f"[run_exp] TU CHOI: {exp.name}/README.md Status = {st or '?'} — can APPROVED (Andy duyet ke hoach + tieu chi) truoc khi chay "
              "(AIMS_MANUAL §13.1 E2). Chay lai sau DONE -> mo ma moi (E4).", file=sys.stderr)
        return 3
    if not cmd:
        print("[run_exp] thieu lenh sau '--'", file=sys.stderr)
        return 2
    run_dir = root / "runs" / code
    run_dir.mkdir(parents=True, exist_ok=True)
    start = datetime.now(timezone.utc)
    # moi luot mot log RIENG theo gio — khong bao gio ghi de log luot truoc (CA-010: log luot 2B EXP-001 bi ghi de 2026-10-11)
    log_name = f"stdout_{start.strftime('%Y%m%dT%H%M%SZ')}.log"
    info = {"exp": code, "command": cmd, "git_commit": _git(["rev-parse", "HEAD"], root),
            "git_dirty": bool(_git(["status", "--porcelain"], root)), "python": sys.version.split()[0],
            "platform": platform.platform(), "gpu": _gpu(), "started_utc": start.isoformat(timespec="seconds"),
            "log": f"runs/{code}/{log_name}"}
    with open(run_dir / log_name, "x", encoding="utf-8") as log:
        r = subprocess.run(cmd, cwd=root, stdout=log, stderr=subprocess.STDOUT)
    info.update({"exit_code": r.returncode, "ended_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    hist = exp / "RUN_HISTORY.jsonl"                 # moi luot them 1 dong; RUN_INFO.json = luot moi nhat
    with open(hist, "a", encoding="utf-8") as h:
        h.write(json.dumps(info, ensure_ascii=False) + "\n")
    (exp / "RUN_INFO.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[run_exp] {code}: exit {r.returncode} — RUN_INFO.json ghi tai {exp.relative_to(root)}; log {info['log']}")
    return r.returncode


def main(argv) -> int:
    if not argv or "--" not in argv:
        print(__doc__)
        return 2
    k = argv.index("--")
    return run(argv[0], argv[k + 1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
