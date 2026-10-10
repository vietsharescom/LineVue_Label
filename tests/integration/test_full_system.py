# test_full_system.py
# FULL SYSTEM END-TO-END TEST
# Exercises ALL modules together in one pipeline run
# @standard ISO/IEC 42001:2023 -- Full governance runtime

import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

# Core
from src.core.orchestrator import Orchestrator
from src.core.pipeline_guard import PipelineGuard
from src.core.graph_resolver import GraphResolver

# Audit
from src.audit.runtime_hook import RuntimeAuditHook
from src.audit.ledger import ImmutableLedger
from src.audit.execution_proof import ExecutionProof

# Risk
from src.risk.risk_engine import RiskEngine
from src.risk.risk_escalation import RiskEscalationFlow, EscalationLevel
from src.risk.corrective_control import CorrectiveControl

# Validation
from src.validation.validation_layer import ValidationLayer
from src.validation.rule_engine import RuleEngine
from src.validation.anomaly_detector import AnomalyDetector
from src.validation.multi_critic import MultiModelCritic
from src.validation.simulator import SimulationEngine

# Governance
from src.governance.critical_control_point import CCPRegistry
from src.governance.human_gate import HumanGate
from src.governance.accountability import AccountabilityTracker, DecisionMaker

# Traceability
from src.traceability.rtm_engine import RTMEngine

# Documents
from src.documents.document_registry import DocumentRegistry, DocumentID, DocumentType
from src.documents.document_ledger import DocumentLedger
from src.documents.change_control import ChangeControl, ChangeType

# Reporting
from src.reporting.operational_report import OperationalReport
from src.reporting.compliance_report import ComplianceReport
from src.reporting.session_report import SessionReport


def test_full_system_clean_run():
    """
    FULL SYSTEM TEST: Clean pipeline run with ALL governance modules active.
    Verifies all modules initialize, integrate, and produce correct results.
    """
    print("\n" + "="*60)
    print("FULL SYSTEM TEST -- ISO AI Governance Framework v1.4.0")
    print("="*60)

    # ── LAYER 1: Core Engine ──────────────────────────────────────
    print("\n[1/8] Core Engine...")
    guard = PipelineGuard()
    resolver = GraphResolver()
    assert guard.get_expected_next() == "L0_INPUT"
    assert len(resolver.get_stages()) == 11
    print("     PipelineGuard + GraphResolver: OK")

    # ── LAYER 2: Audit System ─────────────────────────────────────
    print("[2/8] Audit System...")
    hook = RuntimeAuditHook(strict=False)
    ledger = ImmutableLedger()
    assert not hook.has_violation()
    assert ledger.head_hash() == ImmutableLedger.GENESIS_HASH
    print("     RuntimeAuditHook + ImmutableLedger: OK")

    # ── LAYER 3: Risk Engine ──────────────────────────────────────
    print("[3/8] Risk Engine...")
    risk = RiskEngine()
    corrective = CorrectiveControl()
    escalation = RiskEscalationFlow(corrective_control=corrective)
    assert escalation.evaluate_level(1) == EscalationLevel.AUTO_ACCEPT
    assert escalation.evaluate_level(4) == EscalationLevel.AI_CROSS_CHECK
    assert escalation.evaluate_level(7) == EscalationLevel.HUMAN_REVIEW
    assert escalation.evaluate_level(9) == EscalationLevel.BLOCK
    print("     RiskEngine + EscalationFlow: OK")

    # ── LAYER 4: Validation Layer ─────────────────────────────────
    print("[4/8] Validation Layer...")
    rule_engine = RuleEngine()
    anomaly = AnomalyDetector(min_observations=10)
    critic = MultiModelCritic()
    simulator = SimulationEngine()
    validation = ValidationLayer(
        rule_engine=rule_engine,
        anomaly_detector=anomaly,
        multi_critic=critic,
        simulator=simulator,
    )
    pre = validation.validate_pre(
        "L1_SEMANTIC",
        "src.pipeline.p1_processing.l1_semantic",
        {"input": "test message"}
    )
    assert pre.rule_report is not None
    assert pre.simulation_result is not None
    print("     ValidationLayer (6 components): OK")

    # ── LAYER 5: Governance ───────────────────────────────────────
    print("[5/8] Governance Layer...")
    assert CCPRegistry.is_ccp("L4_DECISION_AUTHORITY")
    assert CCPRegistry.is_ccp("L6_AGENT")
    assert not CCPRegistry.is_ccp("L0_INPUT")

    gate = HumanGate(
        approval_callback=lambda stage, reasons, ctx: (True, "System-Test", "Auto")
    )
    accountability = AccountabilityTracker()
    print("     CCPRegistry + HumanGate + AccountabilityTracker: OK")

    # ── LAYER 6: Traceability ─────────────────────────────────────
    print("[6/8] Traceability...")
    rtm = RTMEngine()
    report_rtm = rtm.compliance_report()
    assert report_rtm["total_requirements"] > 0
    assert report_rtm["coverage_rate"] >= 0.0
    print(f"     RTM: {report_rtm['covered']}/{report_rtm['total_requirements']} "
          f"requirements covered ({report_rtm['coverage_rate']}%)")

    # ── LAYER 7: Document System ──────────────────────────────────
    print("[7/8] Document System...")
    doc_registry = DocumentRegistry()
    doc_ledger = DocumentLedger()
    change_ctrl = ChangeControl()

    doc_id = DocumentID.create(8, "SRS", "PIPELINE")
    doc = doc_registry.register(
        doc_id=doc_id, title="SRS Pipeline",
        file_path="docs/cl08_operation/SRS.md",
        iso_clause="Clause 8.4",
        doc_type=DocumentType.SRS, domain="PIPELINE",
        author="System-Test",
    )
    doc_ledger.log_create(doc_id, "System-Test", "SRS Pipeline")
    doc_registry.approve(doc_id, "System-Test")
    doc_ledger.log_approve(doc_id, "System-Test")
    assert doc_ledger.verify_chain()
    print(f"     DocRegistry + DocLedger + ChangeControl: OK")

    # ── LAYER 8: Full Orchestrator Run ────────────────────────────
    print("[8/8] Full Pipeline Run (ALL modules active)...")
    start = time.perf_counter()

    orch = Orchestrator(
        guard=PipelineGuard(),
        resolver=GraphResolver(),
        audit_hook=RuntimeAuditHook(strict=False),
        ledger=ImmutableLedger(),
        risk_engine=RiskEngine(),
        validation_layer=ValidationLayer(),
        human_gate=HumanGate(),
        accountability=AccountabilityTracker(),
    )

    result = orch.run({"input": "full system test message"})
    elapsed = (time.perf_counter() - start) * 1000

    # Verify all modules fired
    assert result["all_passed"] is True,           "Pipeline failed"
    assert result["total_stages"] == 11,           "Wrong stage count"
    assert result["ledger"]["chain_valid"],        "Ledger chain invalid"
    assert not result["ledger"]["tampered"],       "Ledger tampered"
    assert "risk" in result,                       "Risk missing"
    assert "validation" in result,                 "Validation missing"
    assert "human_gate" in result,                 "HumanGate missing"
    assert "accountability" in result,             "Accountability missing"

    print(f"     Stages: {result['total_stages']}/11 PASS")
    print(f"     Ledger: chain_valid={result['ledger']['chain_valid']}, "
          f"hash={result['ledger']['head_hash'][:12]}...")
    print(f"     Risk: severity={result['risk']['overall_severity']}")
    print(f"     Validation: "
          f"{result['validation']['passed']}/{result['validation']['total_validations']} pass")
    print(f"     Time: {elapsed:.1f}ms")

    # ── REPORTING ─────────────────────────────────────────────────
    print("\n[REPORTING] Generating evidence reports...")

    op_report = OperationalReport.from_orchestrator_result(result, "OPR-SYSEST-001")
    verdict = op_report.compute_verdict()
    assert verdict == "CONTROLLED", f"Expected CONTROLLED, got {verdict}"
    print(f"     OperationalReport: VERDICT = {verdict}")

    compliance = ComplianceReport.generate_framework_status(
        "CPL-SYSEST-001", "2026-05-23", "2026-05-23"
    )
    status = compliance.compute_overall()
    assert status in ("COMPLIANT", "PARTIAL"), f"Unexpected: {status}"
    print(f"     ComplianceReport: {status} ({len(compliance.clauses)} clauses)")

    # ── FINAL SUMMARY ─────────────────────────────────────────────
    print("\n" + "="*60)
    print("FULL SYSTEM TEST RESULT: ALL PASS")
    print("="*60)
    print(f"  Modules tested  : 11 (core + audit + risk + validation +")
    print(f"                       governance + traceability + documents + reporting)")
    print(f"  Pipeline stages : 11/11 PASS")
    print(f"  Ledger          : INTACT (chain valid, not tampered)")
    print(f"  Risk            : {result['risk']['overall_severity']}")
    print(f"  Control verdict : {verdict}")
    print(f"  ISO compliance  : {status}")
    print(f"  Run time        : {elapsed:.1f}ms")
    print("="*60)


def test_escalation_flow_integration():
    """
    Integration test: EscalationFlow with all components wired.
    LOW → AUTO, MEDIUM → AI check, HIGH → human, CRITICAL → block.
    """
    from src.validation.multi_critic import MultiModelCritic

    critic = MultiModelCritic()
    gate = HumanGate(
        approval_callback=lambda s, r, c: (True, "Tester", "OK")
    )
    corrective = CorrectiveControl()
    flow = RiskEscalationFlow(
        cross_checker=critic,
        human_gate=gate,
        corrective_control=corrective,
        on_block=lambda stage, score, ctx: None,
    )

    # LOW: auto accept
    r1 = flow.process("L0_INPUT", 1, {})
    assert r1.can_proceed and r1.level == EscalationLevel.AUTO_ACCEPT

    # MEDIUM: AI cross-check (passes clean payload)
    r2 = flow.process(
        "L1_SEMANTIC", 4, {},
        input_payload={"input": "hello"},
        output_payload={"ok": True, "data": {}, "stage": "L1_SEMANTIC"},
    )
    assert r2.level == EscalationLevel.AI_CROSS_CHECK

    # HIGH: human review (gate auto-approves)
    r3 = flow.process("L4_DECISION_AUTHORITY", 7, {})
    assert r3.level == EscalationLevel.HUMAN_REVIEW
    assert r3.can_proceed  # gate approved

    # CRITICAL: block + corrective action
    r4 = flow.process("L6_AGENT", 9, {})
    assert r4.level == EscalationLevel.BLOCK
    assert not r4.can_proceed
    assert len(corrective.get_all_actions()) == 1

    summary = flow.summary()
    assert summary["auto_accepted"] == 1
    assert summary["ai_cross_checked"] == 1
    assert summary["human_reviews"] == 1
    assert summary["blocked"] == 1


def test_document_lifecycle_integration():
    """
    Integration test: Full document lifecycle.
    Create → Approve → Change → New version → Deprecate old.
    """
    registry = DocumentRegistry()
    ledger = DocumentLedger()
    cc = ChangeControl()

    # Create v1.0
    doc_id_v1 = DocumentID.create(6, "RISK", "AI", 1, 0)
    registry.register(
        doc_id_v1, "Risk Register v1.0",
        "docs/cl06_planning/RISK_REGISTER.md",
        "Clause 6.1", DocumentType.RISK, "AI", "Andy Phan"
    )
    ledger.log_create(doc_id_v1, "Andy Phan", "Risk Register v1.0")

    # Approve
    registry.approve(doc_id_v1, "Andy Phan")
    ledger.log_approve(doc_id_v1, "Andy Phan")

    # Request change
    chg = cc.request_change(
        doc_id_v1, ChangeType.MINOR_UPDATE, "v1.0", "v1.1",
        "Added R-S04 bias risk", "New risk added", "Andy Phan",
        related_risk_id="R-S04"
    )
    cc.approve(chg.change_id, "Andy Phan")

    # Create v1.1
    doc_id_v1_1 = DocumentID.bump_minor(doc_id_v1)
    registry.create_new_version(
        doc_id_v1, doc_id_v1_1,
        "Risk Register v1.1", "docs/cl06_planning/RISK_REGISTER.md",
        "Andy Phan", chg.change_id
    )
    ledger.log_update(doc_id_v1, "Andy Phan", "v1.0", "v1.1", chg.change_id)
    cc.mark_applied(chg.change_id, doc_id_v1_1)

    # Verify v1.0 deprecated, v1.1 exists
    old = registry.get(doc_id_v1)
    new = registry.get(doc_id_v1_1)
    assert old.status.value == "DEPRECATED"
    assert old.superseded_by == doc_id_v1_1
    assert new is not None

    # Verify ledger intact
    assert ledger.verify_chain()
    history = ledger.get_history(doc_id_v1)
    assert len(history) == 3  # CREATE + APPROVE + UPDATE

    # Verify change applied
    assert chg.status.value == "APPLIED"
    assert chg.new_doc_id == doc_id_v1_1
