import pandas as pd
import pytest

from rebalancing import rebalance


@pytest.fixture
def assessment_portfolio() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "security": ["IBM", "MSFT", "ORCL", "AAPL", "HD"],
            "target_pct": [20, 20, 20, 20, 20],
            "current_pct": [10, 20, 30, 20, 20],
            "unit_price": [150, 90, 220, 450, 70],
        }
    )


# ==============================================================================
# Core Rebalancing & Financial Invariants (A-01 to A-07)
# ==============================================================================

@pytest.mark.parametrize(
    ("security", "expected_action", "expected_buy", "expected_sell"),
    [
        ("IBM", "buy", 10000 / 150, 0),
        ("MSFT", "hold", 0, 0),
        ("ORCL", "sell", 0, 10000 / 220),
        ("AAPL", "hold", 0, 0),
        ("HD", "hold", 0, 0),
    ],
    ids=["IBM_buy", "MSFT_hold", "ORCL_sell", "AAPL_hold", "HD_hold"],
)
def test_assessment_example_trade_shares(
    assessment_portfolio,
    security,
    expected_action,
    expected_buy,
    expected_sell,
):
    results_by_security = rebalance(
        assessment_portfolio,
        total_asset_value=100_000,
    ).set_index("security")
    security_result = results_by_security.loc[security]

    assert security_result["action"] == expected_action
    assert security_result["shares_to_buy"] == pytest.approx(expected_buy)
    assert security_result["shares_to_sell"] == pytest.approx(expected_sell)


def test_at_target_requires_no_trades():
    balanced_portfolio = pd.DataFrame(
        {
            "security": ["AAA", "BBB"],
            "target_pct": [60, 40],
            "current_pct": [60, 40],
            "unit_price": [10, 20],
        }
    )

    results = rebalance(balanced_portfolio, total_asset_value=1_000)

    assert results["shares_to_trade"].tolist() == [0, 0]
    assert results["action"].tolist() == ["hold", "hold"]


def test_trade_values_balance_to_zero_when_weights_sum_to_100(assessment_portfolio):
    # Cash-neutrality invariant: total buy dollars must offset total sell dollars
    results = rebalance(assessment_portfolio, total_asset_value=100_000)

    assert results["trade_value"].sum() == pytest.approx(0)


# ==============================================================================
# Input & Schema Guardrails (A-08 to A-20)
# ==============================================================================

@pytest.mark.parametrize(
    ("column_name", "values", "expected_error"),
    [
        (
            "target_pct",
            [25, 20, 20, 20, 20],
            "target_pct values must sum to 100",
        ),
        (
            "current_pct",
            [10, 20, 30, 20, 10],
            "current_pct values must sum to 100",
        ),
        (
            "unit_price",
            [150, 90, 0, 450, 70],
            "unit_price values must be greater than zero",
        ),
        (
            "target_pct",
            [-1, 21, 20, 20, 20],
            "target_pct values must be between 0 and 100",
        ),
    ],
    ids=[
        "target_weights_over_100",
        "current_weights_not_100",
        "zero_unit_price",
        "negative_target_weight",
    ],
)
def test_invalid_portfolio_values_are_rejected(
    assessment_portfolio,
    column_name,
    values,
    expected_error,
):
    assessment_portfolio[column_name] = values

    with pytest.raises(ValueError, match=expected_error):
        rebalance(assessment_portfolio, total_asset_value=100_000)


@pytest.mark.parametrize(
    "account_value",
    [0, -1, float("inf"), float("nan")],
    ids=["zero", "negative", "infinity", "nan"],
)
def test_invalid_total_asset_value_is_rejected(assessment_portfolio, account_value):
    with pytest.raises(ValueError, match="total_asset_value"):
        rebalance(assessment_portfolio, total_asset_value=account_value)


def test_duplicate_securities_are_rejected(assessment_portfolio):
    assessment_portfolio.loc[1, "security"] = "IBM"

    with pytest.raises(ValueError, match="unique"):
        rebalance(assessment_portfolio, total_asset_value=100_000)


def test_missing_required_column_is_rejected(assessment_portfolio):
    portfolio_without_price = assessment_portfolio.drop(columns="unit_price")

    with pytest.raises(ValueError, match="missing required columns"):
        rebalance(portfolio_without_price, total_asset_value=100_000)


def test_empty_portfolio_is_rejected(assessment_portfolio):
    empty_portfolio = assessment_portfolio.iloc[0:0]

    with pytest.raises(ValueError, match="at least one security"):
        rebalance(empty_portfolio, total_asset_value=100_000)


def test_blank_security_name_is_rejected(assessment_portfolio):
    assessment_portfolio.loc[0, "security"] = " "

    with pytest.raises(ValueError, match="must not be empty"):
        rebalance(assessment_portfolio, total_asset_value=100_000)


def test_non_numeric_weight_is_rejected(assessment_portfolio):
    # Replace full column to create object dtype cleanly without pandas assignment warnings
    portfolio_with_non_numeric_weight = assessment_portfolio.copy()
    portfolio_with_non_numeric_weight["current_pct"] = [
        "unknown",
        20,
        30,
        20,
        20,
    ]

    with pytest.raises(ValueError, match="current_pct values must be numeric"):
        rebalance(portfolio_with_non_numeric_weight, total_asset_value=100_000)


# ==============================================================================
# Data Integrity & Immutability (A-21)
# ==============================================================================

def test_input_portfolio_is_not_modified(assessment_portfolio):
    original_portfolio = assessment_portfolio.copy(deep=True)

    rebalance(assessment_portfolio, total_asset_value=100_000)

    pd.testing.assert_frame_equal(assessment_portfolio, original_portfolio)
