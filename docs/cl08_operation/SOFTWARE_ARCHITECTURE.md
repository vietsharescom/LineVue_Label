# SOFTWARE_ARCHITECTURE.md
# ISO/IEC 12207:2017 Architecture Definition
# ISO/IEC 42001:2023 Clause 8.4 -- AI System Lifecycle
# Version: v1.2 | Updated: 2026-05-23

---

## 1. SYSTEM OVERVIEW

[PROJECT_NAME] implements a 4-layer governed AI pipeline architecture.
Every AI execution is pipeline-bound, validated, auditable, and human-controlled.

Key principle: AI codes fast -- humans cannot review everything.
Solution: ValidationLayer pre-screens everything. Humans only at Critical Control Points.

---

## 2. 4-LAYER CONTROL MODEL

```
┌─────────────────────────────────────────────────────────────┐
│ LAYER 1 -- AI GENERATION (Clause 8)                         │
│ Pipeline: L0 -> L1 -> L2 -> L3 -> L4 -> L5 -> L6 -> ...   │
│ AI executes ONLY at L6_AGENT (bounded)                       │
└─────────────────────────────────────────────────────────────┘
         ↓ output → feeds into ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 2 -- AI VALIDATION (Clause 6.1 + 8.5 + 9.1)          │
│ ValidationLayer (runs PARALLEL to pipeline):                 │
│  ① Rule Engine     -- deterministic, cannot be convinced    │
│  ② Simulator       -- dry-run before committing             │
│  ③ Multi-model Critic -- 3 independent critics              │
│  ④ Anomaly Detector -- statistical drift detection          │
└─────────────────────────────────────────────────────────────┘
         ↓ escalates critical issues ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 3 -- GOVERNANCE / RISK (Clause 6.1 + 8.2)             │
│  RiskEngine        -- dynamic scoring + propagation         │
│  CCPRegistry       -- Critical Control Points               │
│  ImmutableLedger   -- hash-chain audit log                  │
│  AccountabilityTracker -- who decided what (AI vs Human)    │
└─────────────────────────────────────────────────────────────┘
         ↓ CCPs escalated to ↓
┌─────────────────────────────────────────────────────────────┐
│ LAYER 4 -- HUMAN + EXTERNAL AUDIT (Clause 5.3 + 9.2 + 9.3) │
│  HumanGate    -- formal approval at CCPs                    │
│  RuntimeAuditHook  -- per-stage audit events               │
│  RTMEngine    -- requirement traceability                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. PIPELINE FLOW (FROZEN)

```
INPUT
  → L0_INPUT          [p0_ingestion]   Accept raw. Immutable.
  → L1_SEMANTIC       [p1_processing]  Normalize + extract intent.
  → L2_ENFORCER       [p1_processing]  Validate schema. Reject if invalid.
  → L3_ROUTING        [p1_processing]  Classify request. No execution.
  → L4_DECISION_AUTH  [p2_decision]    ★ CCP: Allow/Reject. Human approval.
  → L5_POLICY_ENGINE  [p2_decision]    Apply policies. No tools.
  → L6_AGENT          [p2_decision]    ★ CCP: ONLY AI execution stage.
  → L7_MEMORY_TOOL    [p2_decision]    Memory R/W. Agent-only.
  → L8_RECOVERY       [p3_output]      ★ CCP(escalate): Handle failures.
  → L9_RESPONSE       [p3_output]      Format output. No inference.
  → L10_OBSERVABILITY [p3_output]      Log all. Always active.
  → OUTPUT
```

★ = Critical Control Point (CCP) -- may require human approval

---

## 4. COMPONENT STRUCTURE

```
src/
├── core/              Framework engine (Orchestrator, Guard, Resolver, StateMachine)
├── audit/             Audit system (RuntimeHook, ImmutableLedger, ExecutionProof)
├── validation/        Validation Layer
│   ├── rule_engine.py       Deterministic rule enforcement
│   ├── anomaly_detector.py  Statistical drift detection
│   ├── multi_critic.py      Multi-model cross-check
│   ├── simulator.py         Pre-execution simulation
│   └── validation_layer.py  Composite ValidationLayer
├── risk/              Risk Engine (ISO 31000)
│   └── risk_engine.py       Dynamic scoring + propagation
├── governance/        Governance Layer (ISO 42001 Cl.5.3 + 8.2)
│   ├── critical_control_point.py  CCP registry
│   ├── human_gate.py              Human approval gate
│   └── accountability.py          Decision accountability tracker
├── traceability/      RTM Engine (ISO 29148)
│   └── rtm_engine.py        Req → Module → Test → Evidence
├── pipeline/          Stage implementations (p0-p3)
└── adapters/          LLM adapter

config/
├── pipeline/          graph_registry.json, stage_order.json
├── schemas/           Data schemas (snake_case)
├── contracts/         module_contracts.json, RTM.json
└── risk/              risk_weights.json
```

---

## 5. CRITICAL CONTROL POINTS (CCP)

| Stage | CCP Type | Risk Threshold | Action | Human Required |
|---|---|---|---|---|
| L4_DECISION_AUTHORITY | Authorization gate | 5 | halt | YES |
| L6_AGENT | AI execution | 4 | halt | YES |
| L8_RECOVERY | Failure handler | 7 | escalate | NO (auto) |

---

## 6. KEY ARCHITECTURAL DECISIONS

| Decision | Rationale | Standard |
|---|---|---|
| Single entry via Orchestrator | Prevents Guard bypass | ISO 42001 Cl.8.5 |
| Pipeline order frozen in JSON | Human-controlled | ISO 42001 Cl.8.4 |
| Only L6 calls LLM | Limits AI scope | ISO 42001 Annex A.9.3 |
| ValidationLayer independent | Not same bias as pipeline | ISO 42001 Cl.6.1 |
| Multi-model critics different types | Same critic = same blind spot | ISO 42001 Cl.9.1 |
| ImmutableLedger hash chain | Tamper evidence | ISO 42001 Cl.9.2 |
| Human gate at CCP | Accountability layer | ISO 42001 Cl.5.3 |
| AccountabilityTracker | AI vs Human separation | ISO 42001 Cl.5.3 |
| RiskEngine propagation | Downstream risk awareness | ISO 31000 |

---

## 7. AI VALIDATION LAYER DESIGN

```
ValidationLayer is NOT one module. It is a COMPOSITE SYSTEM:

PRE-execution (before stage runs):
  ① RuleEngine.validate_pre()    -- structural + contract rules
  ② SimulationEngine.simulate()  -- dry-run or mock

POST-execution (after stage runs):
  ③ RuleEngine.validate_post()   -- output structural check
  ④ MultiModelCritic.critique()  -- 3 independent critics:
     - SchemaConsistencyCritic   (schema check)
     - ContractComplianceCritic  (contract check)
     - InjectionDetectorCritic   (security check)
  ⑤ AnomalyDetector.detect()    -- z-score statistical drift

ESCALATION:
  ⑥ → HumanGate (if CCP + critical issue)
     → AccountabilityTracker.record_*() (always)
```

---

*SOFTWARE_ARCHITECTURE v1.2 -- [PROJECT_NAME]*
*ISO/IEC 12207:2017 + ISO/IEC 42001:2023*
*Updated: 2026-05-23*
