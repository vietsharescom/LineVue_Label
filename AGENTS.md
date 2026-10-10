# AGENTS.md -- [PROJECT_NAME] AI Work Instructions
# ISO/IEC 42001:2023 Clause 8 | v1.0

## PIPELINE (FROZEN)
L0 -> L1 -> L2 -> L3 -> L4 -> L5 -> L6 -> L7 -> L8 -> L9 -> L10

## FEATURE WORKFLOW
1. FID docs/features/ -- Status = APPROVED
2. Implement ONLY what FID specifies
3. Module: # @req SRS-L{N}-NNN -- requirement
4. Test:   # @verifies SRS-L{N}-NNN -- what verified
5. python -m pytest tests\ -v -- 100% PASS required
6. CHANGELOG.md updated
7. Commit: feat(L{N}): description [FID-NNN]

## MUST NOT
- Modify src/core/ or src/audit/
- Change graph_registry.json without approval
- Build before FID APPROVED
- Commit with failing tests
- Have L{N} != L6 call LLM or tools
