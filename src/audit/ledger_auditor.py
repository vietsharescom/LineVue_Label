# ledger_auditor.py -- ISO/IEC 42001:2023 Clause 9.2
from typing import Dict, Any, List

class LedgerAuditor:
    def audit(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        total = len(history)
        passed = sum(1 for h in history if h.get("ok"))
        failed = total - passed
        return {"total_stages": total, "passed": passed, "failed": failed,
                "compliant": failed == 0,
                "summary": "COMPLIANT" if failed == 0 else f"NON_COMPLIANT ({failed} failures)"}
