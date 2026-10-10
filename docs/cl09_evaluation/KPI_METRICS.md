# KPI_METRICS.md | ISO/IEC 42001:2023 Clause 9.1 -- MANDATORY | v1.0

## CATEGORY A -- Pipeline Quality (per run)
| KPI-A01 | Pipeline success rate | runs OK / total | >= 99% | < 95% ALERT |
| KPI-A02 | Stage failure rate | failures / total | <= 1% | > 5% ALERT |
| KPI-A03 | Proof VALID rate | VALID / total runs | 100% | < 100% ALERT |

## CATEGORY B -- Audit Coverage (per release)
| KPI-B01 | Hook coverage | stages audited / stages run | 100% | < 100% CRITICAL |
| KPI-B02 | Ledger completeness | trace entries / stages | 100% | < 100% CRITICAL |

## CATEGORY C -- Code Quality (per commit)
| KPI-C01 | Test pass rate | passed / total | 100% | < 100% BLOCKED |
| KPI-C02 | Layer test coverage | layers with tests / 11 | >= 80% | < 60% ALERT |
| KPI-C03 | FID compliance rate | features with FID / total | 100% | < 100% WARN |
| KPI-C04 | CHANGELOG currency | hours since last entry | <= 24h | > 72h WARN |

## MEASUREMENT TOOL
python -m pytest tests\ -v   (covers A, B, C01)

## BASELINE (v1.0 initial)
| KPI | Value |
|---|---|
| KPI-C01 | 4/4 = 100% |
| KPI-B01 | compliance tests = 100% |
| KPI-C02 | 0/11 layers (stubs only -- Phase 1 will increase) |

*KPI_METRICS v1.0 | ISO/IEC 42001:2023 Clause 9.1*
