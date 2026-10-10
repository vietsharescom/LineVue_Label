# session_report.py
# Session Report -- AI Session Continuity (MOST IMPORTANT)
# ISO/IEC 42001:2023 Clause 9.1 + 7.5
# Version: v1.0
#
# WHY THIS EXISTS:
# AI codes fast. Sessions end. Next session AI has NO MEMORY.
# Without this: next AI reads hundreds of files to understand context.
# With this: AI reads ONE file and knows exactly where to start.
#
# RULE: Generate at END of every session. Read at START of every session.
# LOCATION: docs/records/LATEST_SESSION.md (always overwrite)
#            docs/records/[SESSION_ID].md (archive copy)

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class SessionReport:
    """
    AI Session Continuity Report.

    Answers for next AI session:
    1. WHAT is the system? (framework version, architecture)
    2. WHAT was done this session? (completed work)
    3. WHERE are we now? (current state, tests, gaps)
    4. WHAT is pending? (next tasks, in priority order)
    5. WHAT decisions were made? (so AI doesn't re-debate)
    6. WHAT to watch out for? (known issues, warnings)
    7. WHERE to start? (first task for next session)

    ISO/IEC 42001:2023 Clause 9.1 + 7.5
    """

    # Identity
    session_id: str
    date: str
    time: str
    ai_model: str = "claude-sonnet-4-6"
    framework_version: str = "v1.3.0"
    owner: str = "[OWNER_NAME]"

    # System state
    last_commit_hash: str = ""
    last_commit_message: str = ""
    test_total: int = 0
    test_passed: int = 0
    test_failed: int = 0

    # Completed this session
    completed: List[str] = field(default_factory=list)
    files_created: List[str] = field(default_factory=list)
    files_modified: List[str] = field(default_factory=list)

    # Current state
    current_phase: str = ""
    known_gaps: List[Dict] = field(default_factory=list)
    open_items: List[str] = field(default_factory=list)

    # Next session
    next_tasks: List[str] = field(default_factory=list)
    start_here: str = ""        # SINGLE most important next action
    warnings: List[str] = field(default_factory=list)

    # Key decisions
    decisions_made: List[Dict] = field(default_factory=list)

    # Architecture snapshot
    src_modules: List[str] = field(default_factory=list)
    test_suites: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "date": self.date,
            "time": self.time,
            "ai_model": self.ai_model,
            "framework_version": self.framework_version,
            "owner": self.owner,
            "system_state": {
                "last_commit": self.last_commit_hash,
                "last_commit_message": self.last_commit_message,
                "tests": {
                    "total": self.test_total,
                    "passed": self.test_passed,
                    "failed": self.test_failed,
                },
            },
            "session_work": {
                "completed": self.completed,
                "files_created": self.files_created,
                "files_modified": self.files_modified,
            },
            "current_state": {
                "phase": self.current_phase,
                "gaps": self.known_gaps,
                "open_items": self.open_items,
            },
            "next_session": {
                "start_here": self.start_here,
                "tasks": self.next_tasks,
                "warnings": self.warnings,
            },
            "decisions": self.decisions_made,
        }

    def to_markdown(self) -> str:
        """
        Human + AI readable session report.
        AI reads this at start of next session.
        """
        test_status = "PASS" if self.test_failed == 0 else "FAIL"
        completed_list = "\n".join(f"- {item}" for item in self.completed)
        files_created_list = "\n".join(f"- `{f}`" for f in self.files_created)
        files_modified_list = "\n".join(f"- `{f}`" for f in self.files_modified)
        gaps_list = "\n".join(
            f"- **{g.get('id', '?')}**: {g.get('description', '')}"
            for g in self.known_gaps
        )
        open_list = "\n".join(f"- {item}" for item in self.open_items)
        next_list = "\n".join(f"{i+1}. {task}" for i, task in enumerate(self.next_tasks))
        warnings_list = "\n".join(f"- ⚠ {w}" for w in self.warnings)
        decisions_list = "\n".join(
            f"- **{d.get('decision', '?')}**: {d.get('rationale', '')}"
            for d in self.decisions_made
        )
        modules_list = "\n".join(f"- `{m}`" for m in self.src_modules)
        suites_list = "\n".join(f"- `{s}`" for s in self.test_suites)

        return f"""# SESSION REPORT
## {self.session_id}

> **READ THIS FIRST** at start of next session.
> This is the single source of truth for AI session continuity.

---

## 1. SYSTEM IDENTITY

| Field | Value |
|---|---|
| Session | {self.session_id} |
| Date | {self.date} |
| AI Model | {self.ai_model} |
| Framework | {self.framework_version} |
| Owner | {self.owner} |
| Last commit | `{self.last_commit_hash}` |
| Commit message | {self.last_commit_message} |

---

## 2. TEST STATUS: {test_status} ({self.test_passed}/{self.test_total})

```
python -m pytest tests\\ -v   →   {self.test_passed} passed, {self.test_failed} failed
```

---

## 3. COMPLETED THIS SESSION

{completed_list or '(none)'}

### Files Created
{files_created_list or '(none)'}

### Files Modified
{files_modified_list or '(none)'}

---

## 4. CURRENT STATE

**Phase:** {self.current_phase}

### Known Gaps
{gaps_list or '(none)'}

### Open Items
{open_list or '(none)'}

---

## 5. START HERE NEXT SESSION

> **{self.start_here}**

### Next Tasks (in priority order)
{next_list or '(no tasks defined)'}

### Warnings for Next Session
{warnings_list or '(none)'}

---

## 6. KEY DECISIONS MADE (DO NOT RE-DEBATE)

{decisions_list or '(none)'}

---

## 7. ARCHITECTURE SNAPSHOT

### Source Modules
{modules_list or '(none)'}

### Test Suites
{suites_list or '(none)'}

---

## 8. HOW TO START NEXT SESSION

```
1. Read this file (you are doing this now)
2. cd D:\\ISO_framework
3. .\\venv\\Scripts\\Activate.ps1
4. python -m pytest tests\\ -v   (verify tests still pass)
5. {self.start_here}
```

---

*Session Report -- ISO/IEC 42001:2023 Clause 9.1 + 7.5*
*Generated: {self.date} {self.time}*
*Next review: Start of next session*
"""

    def save(self, records_dir: str) -> str:
        """
        Save to:
        1. docs/records/LATEST_SESSION.md (overwrite -- always current)
        2. docs/records/{session_id}.md (archive)
        Returns path to latest file.
        """
        os.makedirs(records_dir, exist_ok=True)
        content = self.to_markdown()

        # Archive copy
        archive_path = os.path.join(records_dir, f"{self.session_id}.md")
        with open(archive_path, "w", encoding="utf-8") as f:
            f.write(content)

        # Latest (always overwrite -- AI reads this)
        latest_path = os.path.join(records_dir, "LATEST_SESSION.md")
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write(content)

        return latest_path
