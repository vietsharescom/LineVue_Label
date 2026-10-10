# SOFTWARE_DESIGN.md -- Module Contracts
# ISO/IEC 12207:2017 Design Definition + ISO/IEC 42001:2023 Annex A.6.2.3 | v1.0

## L0_INPUT
RECEIVES: Any raw input | RETURNS: StageResult (data = original, unchanged)
MUST: Accept as-is. Preserve immutability. Record timestamp.
MUST NOT: Modify/parse/interpret input. Access memory. Make decisions.

## L1_SEMANTIC
RECEIVES: Raw input from L0 | RETURNS: StageResult (data = UnifiedItem)
MUST: Extract intent. Normalize to UnifiedItem. Handle ambiguity.
MUST NOT: Access memory. Make routing/authorization decisions.

## L2_ENFORCER
RECEIVES: UnifiedItem from L1 | RETURNS: ok=True (valid) or ok=False (reason)
MUST: Validate against schema. Reject invalid. Provide clear reason.
MUST NOT: Modify payload. Make routing decisions. Access external systems.

## L3_ROUTING
RECEIVES: UnifiedItem from L2 | RETURNS: StageResult (data = RoutingDecision)
MUST: Classify request type. Output RoutingDecision. Be deterministic.
MUST NOT: Execute the routing. Access memory. Make authorization decisions.

## L4_DECISION_AUTHORITY
RECEIVES: RoutingDecision from L3 | RETURNS: {decision: "allow"|"reject", reason: string}
MUST: Apply human-defined rules. Return explicit allow or reject. Log reason.
MUST NOT: Execute actions. Access LLM. Override human-defined rules.

## L5_POLICY_ENGINE
RECEIVES: L4 decision | RETURNS: {policy_result: "pass"|"block", policies_applied: []}
MUST: Apply all configured policies. Return result with references.
MUST NOT: Call external tools or LLM. Override L4. Access memory.

## L6_AGENT
RECEIVES: Approved payload (L4=allow, L5=pass) | RETURNS: AgentResult
MUST: Verify L4=allow AND L5=pass. Execute within tool scope. Return structured result.
MUST NOT: Execute if L4=reject or L5=block. Access memory directly. Exceed tool authority.

## L7_MEMORY_TOOL
RECEIVES: Memory request from L6_AGENT ONLY | RETURNS: memory content or confirmation
MUST: Serve L6_AGENT only. Provide read/write to approved store.
MUST NOT: Accept from other stages. Trigger actions. Access external systems.

## L8_RECOVERY
RECEIVES: Failed stage result | RETURNS: recovery action taken
MUST: Handle L2/L6 failures. Apply configured retry or fallback.
MUST NOT: Make new decisions. Call LLM. Skip to non-standard stage.

## L9_RESPONSE
RECEIVES: AgentResult | RETURNS: formatted Response
MUST: Format per Response schema. Present information accurately.
MUST NOT: Fabricate or add information. Make inferences. Access external systems.

## L10_OBSERVABILITY
RECEIVES: Execution event after every stage | RETURNS: ok=True (always)
MUST: Log every stage. Record timing, result, errors. Always be active.
MUST NOT: Interfere with execution. Modify payload. Be disabled.

*SOFTWARE_DESIGN v1.0 | ISO/IEC 12207:2017 + ISO/IEC 42001:2023 Annex A.6.2.3*
