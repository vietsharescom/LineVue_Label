# TEST_PLAN.md | ISO/IEC/IEEE 29119-3:2021 | v1.0 TEMPLATE

## SCOPE: All pipeline stages L0-L10, core engine, audit system.

## TEST TYPES
| Type | Location | Tool | Trigger |
|---|---|---|---|
| Unit | tests/unit/ | pytest | Pre-commit |
| Integration | tests/integration/ | pytest | Pre-commit |
| Compliance | tests/compliance/ | pytest | Pre-commit |

## NAMING
test_{layer}_{what}.py
# @verifies SRS-L{N}-{NNN} -- description
def test_function():

## ENTRY/EXIT CRITERIA
Entry: FID status = APPROVED | Exit: 100% tests PASS + CHANGELOG updated

*TEST_PLAN v1.0 | ISO/IEC/IEEE 29119-3:2021*
