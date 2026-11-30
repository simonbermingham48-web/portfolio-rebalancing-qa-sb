# Rebalancing Test Matrix

This matrix maps our planned test scenarios directly against the automated suite:

- **21 automated test cases** across **11 test functions** (`@pytest.mark.parametrize`)
- **5 scenarios** identified as **future enhancements**

## Automated Regression Suite (`tests/test_rebalance.py`)

### 1. Core Rebalancing & Financial Invariants (A-01 to A-07)

| ID | Python Function & Param ID | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| **A-01** | `test_assessment_example_trade_shares[IBM_buy]` | IBM underweight (`10% -> 20%`) | `action = "buy"`, `66.6667` shares (`10000 / 150`) |
| **A-02** | `test_assessment_example_trade_shares[MSFT_hold]` | MSFT on target (`20% -> 20%`) | `action = "hold"`, `0` shares |
| **A-03** | `test_assessment_example_trade_shares[ORCL_sell]` | ORCL overweight (`30% -> 20%`) | `action = "sell"`, `45.4545` shares (`10000 / 220`) |
| **A-04** | `test_assessment_example_trade_shares[AAPL_hold]` | AAPL on target (`20% -> 20%`) | `action = "hold"`, `0` shares |
| **A-05** | `test_assessment_example_trade_shares[HD_hold]` | HD on target (`20% -> 20%`) | `action = "hold"`, `0` shares |
| **A-06** | `test_at_target_requires_no_trades` | Balanced portfolio (`$1,000`, 60/40) | All `shares_to_trade == 0`; all `action == "hold"` |
| **A-07** | `test_trade_values_balance_to_zero_when_weights_sum_to_100` | Cash-neutrality invariant | `trade_value.sum() == 0` (`pytest.approx(0)`) |

### 2. Input & Schema Guardrails (A-08 to A-20)

| ID | Python Function & Param ID | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| **A-08** | `test_invalid_portfolio_values_are_rejected[target_weights_over_100]` | Target weights sum to `105%` | `ValueError`: `target_pct values must sum to 100` |
| **A-09** | `test_invalid_portfolio_values_are_rejected[current_weights_not_100]` | Current weights sum to `90%` | `ValueError`: `current_pct values must sum to 100` |
| **A-10** | `test_invalid_portfolio_values_are_rejected[zero_unit_price]` | Zero unit price (`$0`) | `ValueError`: `unit_price values must be greater than zero` |
| **A-11** | `test_invalid_portfolio_values_are_rejected[negative_target_weight]` | Negative target weight (`-1%`) | `ValueError`: `target_pct values must be between 0 and 100` |
| **A-12** | `test_invalid_total_asset_value_is_rejected[zero]` | Total asset value = `0` | `ValueError` on `total_asset_value` |
| **A-13** | `test_invalid_total_asset_value_is_rejected[negative]` | Total asset value = `-1` | `ValueError` on `total_asset_value` |
| **A-14** | `test_invalid_total_asset_value_is_rejected[infinity]` | Total asset value = `inf` | `ValueError` on `total_asset_value` |
| **A-15** | `test_invalid_total_asset_value_is_rejected[nan]` | Total asset value = `NaN` | `ValueError` on `total_asset_value` |
| **A-16** | `test_duplicate_securities_are_rejected` | Duplicate ticker (`IBM`) | `ValueError`: `security names must be unique` |
| **A-17** | `test_missing_required_column_is_rejected` | Missing `unit_price` column | `ValueError`: `missing required columns` |
| **A-18** | `test_empty_portfolio_is_rejected` | Empty (`0-row`) DataFrame | `ValueError`: `at least one security` |
| **A-19** | `test_blank_security_name_is_rejected` | Blank whitespace ticker (`" "`) | `ValueError`: `must not be empty` |
| **A-20** | `test_non_numeric_weight_is_rejected` | Non-numeric weight (`"unknown"`) | `ValueError`: `current_pct values must be numeric` |

### 3. Data Integrity & Immutability (A-21)

| ID | Python Function & Param ID | Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| **A-21** | `test_input_portfolio_is_not_modified` | Input DataFrame immutability | Original input DataFrame remains unchanged |

## Possible Future Enhancements

- **Tiered SLA Drift Buckets:** Define business-agreed drift thresholds to govern order behavior (e.g., `<1%` hold, `2%–5%` flag for review, `>5%` auto-stage buy/sell orders).
- **Automated Daily CI Reporting:** Configure a scheduled GitHub Actions cron run to generate a test/rebalance summary report and email it directly to stakeholders.
- **Full Liquidation (`20% -> 0%`) and New Entry (`0% -> 20%`):** Liquidates 100% of exited holdings and buys the full target allocation of newly added positions.
- **Precision (`33.3333333332%` equal split totaling `99.9999999996%`):** Accepts valid repeating-decimal splits where the `4e-10` variance falls within the configured `1e-9` tolerance.
- **Whole-Share Truncation (`allow_fractional_shares=False`):** Truncates fractional share quantities toward zero to prevent cash overdrafts and tracks the residual cash balance.
