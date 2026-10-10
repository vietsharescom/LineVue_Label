#!/usr/bin/env python3
"""Nhac AI chong quen (docs/iso/AIMS_MANUAL.md §8.4, §11). Chi TRICH tu tep that, khong tu viet noi dung.
  python scripts/session_digest.py          -> in van ban (dung tay / trong start)
  python scripts/session_digest.py --json   -> JSON cho hook SessionStart (mo phien, sau compact, clear, resume)
  python scripts/session_digest.py --line   -> 1 dong nhac cho hook UserPromptSubmit
Nguon: PROJECT_STATUS.md (WORKING_ON, VIEC CAN LAM TIEP, VIEC MO, SAI SOT) + AIMS_MANUAL.md §8.1 (the nhac giua 2 marker)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUS = ROOT / "PROJECT_STATUS.md"
MANUAL = ROOT / "docs" / "iso" / "AIMS_MANUAL.md"


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _section(text: str, title_regex: str, max_lines: int = 12) -> list:
    out, on = [], False
    for ln in text.splitlines():
        if ln.startswith("## "):
            if on:
                break
            on = bool(re.search(title_regex, ln))
            continue
        if on and ln.strip():
            out.append(ln.rstrip())
    return out[:max_lines]


def _block(text: str, tag: str) -> str:
    m = re.search(rf"<!-- {tag}-START -->\n(.*?)\n<!-- {tag}-END -->", text, flags=re.S)
    return m.group(1).strip() if m else f"[THIEU {tag} trong AIMS_MANUAL §8.1 — doc docs/iso/AIMS_MANUAL.md]"


def queue(st: str) -> str:
    """Hang doi phien (AIMS_MANUAL §11b): 'dang lam #K …; cho #… '. Rong -> chuoi bao rong."""
    rows = [x for x in _section(st, r"HÀNG ĐỢI PHIÊN", 60) if re.match(r"^\| \d+ \|", x)]
    doing = [r for r in rows if "ĐANG LÀM" in r]
    waiting = [r for r in rows if "CHỜ" in r]

    def short(r):
        c = [x.strip() for x in r.strip("|").split("|")]
        return f"#{c[0]} {c[1][:70]}"
    if not rows:
        return "[Hàng đợi phiên] trống — việc Andy giao phải ghi vào PROJECT_STATUS \"HÀNG ĐỢI PHIÊN\" trước khi làm."
    return ("[Hàng đợi phiên] ĐANG LÀM: " + ("; ".join(short(r) for r in doing) or "—") +
            " | CHỜ: " + ("; ".join(short(r) for r in waiting) or "—") +
            f" | tổng {len(rows)} việc (§11b: việc mới → ghi CHỜ, 1 việc đang làm)")


def build() -> str:
    st, man = _read(STATUS), _read(MANUAL)
    out = ["[LVL memory digest] Nguon: PROJECT_STATUS.md + docs/iso/AIMS_MANUAL.md §8.1. Ban trich chi la goi y — doc tep that truoc khi lam."]
    wo = _section(st, r"WORKING_ON", 8)
    out.append("WORKING_ON: " + (" ".join(wo) if wo else "[khong tim thay muc WORKING_ON trong PROJECT_STATUS]"))
    out.append(queue(st))
    nxt = _section(st, r"VIỆC CẦN LÀM TIẾP", 5)
    if nxt:
        out.append("VIEC TIEP THEO:")
        out += ["  " + x for x in nxt]
    opened = [x for x in _section(st, r"^## VIỆC MỞ", 40) if re.match(r"^\| (PA|CT|TP)-\d+", x) and "OPEN" in x]
    out.append(f"VIEC MO: {len(opened)} — " + "; ".join(x.split("|")[1].strip() for x in opened[:8]))
    ca = [x for x in _section(st, r"SAI SÓT", 30) if re.match(r"^\| CA-\d+", x) and "OPEN" in x]
    out.append(f"SAI SOT (CA) DANG MO: {len(ca)}" + (" — " + "; ".join(x.split("|")[1].strip() for x in ca) if ca else ""))
    out.append(_block(man, "REMIND-CARD"))
    return "\n".join(out)


def main(argv) -> int:
    if "--line" in argv:
        print(_block(_read(MANUAL), "REMIND-LINE"))
        print(queue(_read(STATUS)))
    elif "--json" in argv:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": build()}}, ensure_ascii=False))
    else:
        print(build())
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
