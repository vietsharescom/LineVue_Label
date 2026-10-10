# NAMING_CONVENTION.md | ISO 9001:2015 Clause 7.5 + ISO/IEC 42001:2023 | v2.0
# NGUON THAM CHIEU DUY NHAT cho tat ca dinh danh trong he thong
# ============================================================================

##############################################################################
## 1. FOLDER TREE -- CAU TRUC CHUAN (khong thay doi)
##############################################################################

[PROJECT_CODE]/                             # Root = ten project, CamelCase, khong space
│
├── CLAUDE.md                               # [CODE]-CONTEXT -- AI doc moi session
├── AGENTS.md                               # [CODE]-AGENTS  -- AI work instructions
├── README.md                               # Tong quan du an
├── CHANGELOG.md                            # Lich su thay doi (bat buoc moi FID)
├── PROJECT_INFO_FORM.md                    # Owner dien -- nguon goc cua 5 setup docs
├── CLAUDE_INIT_PROMPT.md                   # Dan vao chat lan dau khoi tao
├── CLAUDE_SYNC_PROMPT.md                   # Dan vao chat khi cap nhat form
├── requirements.txt
├── conftest.py
├── .gitignore
│
├── src/
│   ├── core/                               # Engine -- KHONG CHINH SUA
│   │   ├── state_machine.py
│   │   ├── stage_result.py
│   │   └── exceptions.py
│   ├── audit/                              # Audit -- KHONG CHINH SUA
│   │   ├── runtime_hook.py
│   │   ├── execution_proof.py
│   │   └── ledger_auditor.py
│   ├── adapters/
│   │   └── llm_adapter.py
│   └── pipeline/
│       ├── p0_ingestion/                   # L0
│       │   └── l0_input.py
│       ├── p1_processing/                  # L1-L3
│       │   ├── l1_semantic.py
│       │   ├── l2_enforcer.py
│       │   └── l3_routing.py
│       ├── p2_decision/                    # L4-L7
│       │   ├── l4_authority.py
│       │   ├── l5_policy.py
│       │   ├── l6_agent.py
│       │   └── l7_memory.py
│       └── p3_output/                      # L8-L10
│           ├── l8_recovery.py
│           ├── l9_response.py
│           └── l10_observability.py
│
├── config/
│   ├── pipeline/
│   │   ├── stage_order.json
│   │   └── graph_registry.json
│   ├── contracts/
│   │   └── module_contracts.json
│   └── schemas/
│       ├── unified_item.schema.json
│       ├── agent_input.schema.json
│       ├── agent_result.schema.json
│       ├── routing_decision.schema.json
│       ├── tool_call.schema.json
│       └── response.schema.json
│
├── tests/
│   ├── unit/pipeline/                      # test_{stage_name}.py
│   ├── integration/                        # test_smoke.py  test_full_system.py
│   └── compliance/                         # test_audit.py
│
├── prompts/                                # LLM system prompts per stage
│   ├── p1_l1_semantic.md
│   ├── p1_l2_enforcer.md
│   ├── p1_l3_router.md
│   ├── p2_l5_policy.md
│   └── p2_l6_agent.md
│
├── docs/
│   ├── cl01_scope/                         # ISO 42001 Clause 1
│   │   ├── APPLICABILITY.md
│   │   ├── SYSTEM_BOUNDARY.md
│   │   └── EXCLUSIONS.md
│   ├── cl02_normative_references/          # Clause 2
│   │   └── REFERENCED_STANDARDS.md
│   ├── cl03_terms_definitions/             # Clause 3
│   │   ├── GLOSSARY.md
│   │   └── ABBREVIATIONS.md
│   ├── cl04_context/                       # Clause 4 -- MANDATORY
│   │   ├── AIMS_SCOPE.md                   # [CODE]-CL04-001
│   │   ├── CONTEXT_ANALYSIS.md
│   │   └── INTERESTED_PARTIES.md
│   ├── cl05_leadership/                    # Clause 5 -- MANDATORY
│   │   ├── AI_POLICY.md                    # [CODE]-CL05-001
│   │   ├── ROLES_RESPONSIBILITIES.md
│   │   └── CONSTITUTION.md
│   ├── cl06_planning/                      # Clause 6 -- MANDATORY
│   │   ├── RISK_REGISTER.md                # [CODE]-CL06-001
│   │   ├── RISK_ASSESSMENT.md
│   │   ├── RISK_TREATMENT_PLAN.md
│   │   ├── STATEMENT_OF_APPLICABILITY.md
│   │   └── AI_OBJECTIVES.md
│   ├── cl07_support/                       # Clause 7 -- MANDATORY
│   │   ├── DOCUMENT_CONTROL.md
│   │   ├── NAMING_CONVENTION.md            # FILE NAY
│   │   ├── COMPETENCE_MATRIX.md
│   │   └── COMMUNICATION_PLAN.md
│   ├── cl08_operation/                     # Clause 8 -- MANDATORY
│   │   ├── BRS.md                          # [CODE]-CL08-BRS
│   │   ├── SRS.md                          # [CODE]-CL08-SRS
│   │   ├── RTM.md                          # [CODE]-CL08-RTM
│   │   ├── SOFTWARE_DESIGN.md
│   │   ├── AI_SYSTEM_TECHNICAL.md
│   │   ├── IMPACT_ASSESSMENT.md
│   │   ├── LIFECYCLE_PLAN.md
│   │   └── OPERATIONS_MANUAL.md
│   ├── cl09_evaluation/                    # Clause 9 -- MANDATORY
│   │   ├── KPI_METRICS.md                  # [CODE]-CL09-KPI
│   │   ├── AUDIT_PROGRAMME.md
│   │   ├── MANAGEMENT_REVIEW.md
│   │   ├── TEST_PLAN.md
│   │   ├── QA_PLAN.md
│   │   └── CONFIG_MANAGEMENT_PLAN.md
│   ├── cl10_improvement/                   # Clause 10 -- MANDATORY
│   │   ├── CORRECTIVE_ACTION.md
│   │   └── IMPROVEMENT_LOG.md
│   ├── features/                           # FID documents
│   │   ├── FID_TEMPLATE.md
│   │   └── [CODE]-FID-[NNN]_[YYYYMMDD].md
│   └── records/                            # Logs, reports, minutes
│       ├── [CODE]-SES-[YYYYMMDD]-[NNN].md
│       ├── [CODE]-MOM-[YYYYMMDD]-[NNN].md
│       ├── [CODE]-AUD-[YYYYMMDD]-[NNN].md
│       └── [CODE]-TST-[NNN]_[YYYYMMDD].md
│
└── scripts/
    ├── New-Project-NoGit.ps1
    ├── New-Project-WithGit.ps1
    └── Sync-ProjectInfo.ps1


##############################################################################
## 2. DOCUMENT ID SYSTEM -- QUY TAC DAT MA SO CHUAN ISO
##############################################################################
# Format chung: [PROJECT_CODE]-[TYPE]-[NNN]_[YYYYMMDD]
# PROJECT_CODE : 2-4 chu HOA (VD: DS, TS, HL)
# NNN          : 3 so, bat dau tu 001
# YYYYMMDD     : Ngay tao hoac ngay sua cuoi

## 2.1 TAI LIEU THIET KE / QUAN TRI (governance docs)
# -- Co dinh, khong co so thu tu trong ten file vi chi co 1 ban

| Ma tai lieu      | File name              | Vi du           | Mo ta                        |
|------------------|------------------------|-----------------|------------------------------|
| [CODE]-CL04-001  | AIMS_SCOPE.md          | DS-CL04-001     | Pham vi va muc tieu (Clause 4) |
| [CODE]-CL05-001  | AI_POLICY.md           | DS-CL05-001     | Chinh sach AI (Clause 5)      |
| [CODE]-CL05-002  | CONSTITUTION.md        | DS-CL05-002     | Nguyen tac quan tri           |
| [CODE]-CL06-001  | RISK_REGISTER.md       | DS-CL06-001     | Danh sach rui ro              |
| [CODE]-CL06-002  | STATEMENT_OF_APP.md    | DS-CL06-002     | Tuyen bo ap dung              |
| [CODE]-CL08-BRS  | BRS.md                 | DS-CL08-BRS     | Yeu cau nghiep vu             |
| [CODE]-CL08-SRS  | SRS.md                 | DS-CL08-SRS     | Yeu cau he thong              |
| [CODE]-CL08-RTM  | RTM.md                 | DS-CL08-RTM     | Ma tran truy vet              |
| [CODE]-CL09-KPI  | KPI_METRICS.md         | DS-CL09-KPI     | Chi so do luong               |

## 2.2 FID -- FEATURE INTENT DOCUMENT (1 FID / 1 tinh nang)
Format:   [CODE]-FID-[NNN]_[YYYYMMDD].md
Vi du:    DS-FID-001_20260523.md   (Feature dau tien, tao ngay 23/05/2026)
          DS-FID-002_20260530.md   (Feature thu hai)
Trong file: Status: DRAFT -> APPROVED -> DONE

## 2.3 SESSION LOG (ghi chep phien lam viec)
Format:   [CODE]-SES-[YYYYMMDD]-[NNN].md
Vi du:    DS-SES-20260523-001.md   (Session dau tien ngay 23/05/2026)
          DS-SES-20260523-002.md   (Session thu hai cung ngay)
Noi dung: Date, Duration, FID referenced, Stages tested, Result, Issues

## 2.4 MEETING MINUTES / BIEN BAN HOP
Format:   [CODE]-MOM-[YYYYMMDD]-[NNN].md
Vi du:    DS-MOM-20260601-001.md
Noi dung: Date, Attendees, Agenda, Decisions, Action items (AI-NNN), Next meeting

## 2.5 ACTION ITEMS (viec can lam tu bien ban hop)
Format (trong MOM): AI-[NNN] | [Owner] | [Due] | [Description]
Vi du:              AI-001 | Viet | 2026-06-05 | Cap nhat RISK_REGISTER voi risk moi

## 2.6 AUDIT REPORT
Format:   [CODE]-AUD-[YYYYMMDD]-[NNN].md
Vi du:    DS-AUD-20260701-001.md
Noi dung: Audit scope, Findings, Nonconformities (NC-NNN), Recommendations

## 2.7 NON-CONFORMITY (phat hien khi audit)
Format (trong AUD): NC-[NNN] | [Severity] | [Clause] | [Description] | [Due]
Severity: Major | Minor | Observation
Vi du:    NC-001 | Major | ISO42001-Cl8 | FID chua APPROVED nhung da code | 2026-07-08

## 2.8 CORRECTIVE ACTION
Format (trong CORRECTIVE_ACTION.md): CA-[NNN]_[YYYYMMDD]
Lien ket: CA-001 <- NC-001 <- DS-AUD-20260701-001
Vi du:    CA-001_20260708 | Root cause: ... | Action: ... | Verify by: 2026-07-15

## 2.9 TEST REPORT
Format:   [CODE]-TST-[NNN]_[YYYYMMDD].md
Vi du:    DS-TST-001_20260523.md
Noi dung: Test date, Suite, Pass/Fail count, Failed tests, Linked FID

## 2.10 RISK ENTRIES (trong RISK_REGISTER.md)
Format:   R-[PREFIX][NN]
Prefix:   A=Architecture, S=Semantic/AI, D=Data, G=Governance, P=Project-specific
Vi du:    R-A01, R-S02, R-P01 (project-specific bat dau tu P01)


##############################################################################
## 3. TRACEABILITY CHAIN -- LIEN KET GIUA CAC TAI LIEU
##############################################################################
# Moi thay doi phai co the trace tu yeu cau den code den test

PROJECT_INFO_FORM.md
    |
    +--> [5 Setup Docs] AIMS_SCOPE + BRS + AI_POLICY + RISK_REGISTER + CLAUDE.md
              |
              +--> SRS.md (SRS-L{N}-NNN)
                    |
                    +--> [CODE]-FID-[NNN]_[YYYYMMDD].md
                          |
                          +--> src/pipeline/{stage}.py    # @req SRS-L{N}-NNN
                          |
                          +--> tests/unit/test_{stage}.py # @verifies SRS-L{N}-NNN
                          |
                          +--> CHANGELOG.md
                          |
                          +--> git commit: feat(L{N}): description [FID-NNN]

# TRUY VET NGUOC (backward trace): tu bug ve goc
git log -> CHANGELOG -> FID -> SRS -> BRS -> PROJECT_INFO_FORM


##############################################################################
## 4. REQUIREMENTS TRACEABILITY -- MA SO YEU CAU
##############################################################################

| Loai          | Format          | Vi du          | Mo ta                        |
|---------------|-----------------|----------------|------------------------------|
| Business Obj  | BO-[NNN]        | BO-001         | Trong BRS.md                 |
| System Req    | SRS-L[N]-[NNN]  | SRS-L1-003     | Trong SRS.md, tang L1        |
| FID           | FID-[NNN]       | FID-001        | Ten tat trong CHANGELOG      |
| KPI           | KPI-[NNN]       | KPI-001        | Trong KPI_METRICS.md         |
| Risk          | R-[X][NN]       | R-P01          | Trong RISK_REGISTER.md       |
| Nonconformity | NC-[NNN]        | NC-001         | Trong Audit Report           |
| Corrective    | CA-[NNN]        | CA-001         | Trong CORRECTIVE_ACTION.md   |
| Action Item   | AI-[NNN]        | AI-001         | Trong Meeting Minutes        |


##############################################################################
## 5. SOURCE CODE NAMING
##############################################################################

Python files:   snake_case.py
                l{N}_{name}.py        VD: l1_semantic.py  l6_agent.py
Test files:     test_{stage_name}.py  VD: test_l1_semantic.py
Schema files:   {name}.schema.json    VD: unified_item.schema.json
Config files:   {name}.json           VD: graph_registry.json

Code annotations (bat buoc):
  # @req SRS-L{N}-NNN -- {requirement description}    (trong src/)
  # @verifies SRS-L{N}-NNN -- {what is verified}      (trong tests/)

##############################################################################
## 6. GIT COMMIT FORMAT
##############################################################################

{type}({scope}): {description} [{FID-reference}]

Types:  feat    -- tinh nang moi (can FID APPROVED)
        fix     -- sua loi
        docs    -- tai lieu
        test    -- them/sua test
        refactor-- tai cau truc (khong doi chuc nang)
        chore   -- build, config, ci

Scope:  L{N}    -- tang pipeline (VD: L1, L6)
        core    -- src/core/ (hiem khi)
        audit   -- src/audit/
        config  -- config/
        docs    -- docs/

Vi du:
  feat(L1): add Vietnamese dental term extraction [FID-001]
  fix(L2): reject payload when confidence < 0.75 [FID-002]
  docs(cl06): update RISK_REGISTER with R-P03

*NAMING_CONVENTION v2.0 | ISO 9001:2015 Cl7.5 + ISO/IEC 42001:2023*
