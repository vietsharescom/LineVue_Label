# SRS.md -- System Requirements Specification | ISO/IEC/IEEE 29148:2018 -- MANDATORY | v1.0

## L0_INPUT
| SRS-L0-001 | SHALL accept raw input without modification | Must |
| SRS-L0-002 | SHALL preserve input immutability | Must |

## L1_SEMANTIC
| SRS-L1-001 | SHALL extract intent from raw input | Must |
| SRS-L1-002 | SHALL output UnifiedItem schema | Must |
| SRS-L1-003 | SHALL NOT access memory | Must |

## L2_ENFORCER
| SRS-L2-001 | SHALL validate against UnifiedItem schema | Must |
| SRS-L2-002 | SHALL reject non-compliant payload | Must |
| SRS-L2-003 | SHALL NOT modify payload | Must |

## L3_ROUTING
| SRS-L3-001 | SHALL classify request type | Must |
| SRS-L3-002 | SHALL output RoutingDecision | Must |
| SRS-L3-003 | SHALL NOT execute routing | Must |

## L4_DECISION_AUTHORITY
| SRS-L4-001 | SHALL apply human-defined authorization rules | Must |
| SRS-L4-002 | SHALL return explicit allow or reject | Must |
| SRS-L4-003 | SHALL NOT execute actions | Must |

## L5_POLICY_ENGINE
| SRS-L5-001 | SHALL apply all configured policies | Must |
| SRS-L5-002 | SHALL NOT call external tools | Must |

## L6_AGENT
| SRS-L6-001 | SHALL verify L4=allow AND L5=pass before executing | Must |
| SRS-L6-002 | SHALL execute within defined tool scope only | Must |
| SRS-L6-003 | SHALL NOT execute if L4=reject | Must |

## L7_MEMORY_TOOL
| SRS-L7-001 | SHALL serve L6_AGENT requests only | Must |
| SRS-L7-002 | SHALL NOT trigger actions | Must |

## L8_RECOVERY
| SRS-L8-001 | SHALL handle stage failures | Must |
| SRS-L8-002 | SHALL apply retry or fallback as configured | Must |

## L9_RESPONSE
| SRS-L9-001 | SHALL format output per Response schema | Must |
| SRS-L9-002 | SHALL NOT fabricate information | Must |

## L10_OBSERVABILITY
| SRS-L10-001 | SHALL log every stage execution | Must |
| SRS-L10-002 | SHALL NOT interfere with execution | Must |
| SRS-L10-003 | SHALL always be active -- cannot be disabled | Must |

*SRS v1.0 | ISO/IEC/IEEE 29148:2018*
