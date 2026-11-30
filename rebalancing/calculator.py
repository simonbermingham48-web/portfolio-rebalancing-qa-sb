"""Calculate share trades required to rebalance a portfolio to target weights."""

import math

import pandas as pd


REQUIRED_COLUMNS = {"security", "target_pct", "current_pct", "unit_price"}
WEIGHT_COLUMNS = ("target_pct", "current_pct")
NUMERIC_COLUMNS = (*WEIGHT_COLUMNS, "unit_price")

# Allow tiny floating-point rounding drift (e.g., 33.3333...% thirds) when checking 100% totals
PERCENT_TOTAL_TOLERANCE = 1e-9


def rebalance(portfolio: pd.DataFrame, total_asset_value: float) -> pd.DataFrame:
    """Validate portfolio inputs and calculate buy, sell, and hold share quantities.

    Takes a portfolio DataFrame (security, target_pct, current_pct, unit_price) and
    total_asset_value, returning a new DataFrame with variance, dollar trade value,
    signed shares_to_trade, non-negative shares_to_buy/shares_to_sell, and action.
    """
    account_value = _validate_total_asset_value(total_asset_value)
    validated_portfolio = _prepare_portfolio(portfolio)
    return _calculate_rebalancing_trades(validated_portfolio, account_value)


def _validate_total_asset_value(total_asset_value: float) -> float:
    try:
        account_value = float(total_asset_value)
    except (TypeError, ValueError) as exc:
        raise ValueError("total_asset_value must be a finite positive number") from exc

    if not math.isfinite(account_value) or account_value <= 0:
        raise ValueError("total_asset_value must be a finite positive number")

    return account_value


def _prepare_portfolio(portfolio: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(portfolio, pd.DataFrame):
        raise ValueError("portfolio must be a pandas DataFrame")

    missing_columns = REQUIRED_COLUMNS - set(portfolio.columns)
    if missing_columns:
        raise ValueError(
            f"portfolio is missing required columns: {sorted(missing_columns)}"
        )
    if portfolio.empty:
        raise ValueError("portfolio must contain at least one security")

    # Copy only required columns so the caller's original DataFrame is never mutated
    validated_portfolio = portfolio.loc[
        :, ["security", "target_pct", "current_pct", "unit_price"]
    ].copy()

    _validate_security_names(validated_portfolio)
    _convert_numeric_columns(validated_portfolio)
    _validate_weight_columns(validated_portfolio)
    _validate_unit_prices(validated_portfolio)

    return validated_portfolio


def _validate_security_names(portfolio: pd.DataFrame) -> None:
    security_names = portfolio["security"]
    has_missing_name = security_names.isna().any()
    has_blank_name = security_names.astype(str).str.strip().eq("").any()

    if has_missing_name or has_blank_name:
        raise ValueError("security names must not be empty")

    portfolio["security"] = security_names.astype(str)
    if portfolio["security"].duplicated().any():
        raise ValueError("security names must be unique")


def _convert_numeric_columns(portfolio: pd.DataFrame) -> None:
    for column_name in NUMERIC_COLUMNS:
        try:
            numeric_values = pd.to_numeric(portfolio[column_name], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{column_name} values must be numeric") from exc

        if numeric_values.isna().any() or not numeric_values.map(math.isfinite).all():
            raise ValueError(f"{column_name} values must be finite")

        portfolio[column_name] = numeric_values


def _validate_weight_columns(portfolio: pd.DataFrame) -> None:
    for weight_column in WEIGHT_COLUMNS:
        weights = portfolio[weight_column]
        if not weights.between(0, 100).all():
            raise ValueError(f"{weight_column} values must be between 0 and 100")

        weight_total = float(weights.sum())
        weights_sum_to_100 = math.isclose(
            weight_total,
            100.0,
            rel_tol=0.0,
            abs_tol=PERCENT_TOTAL_TOLERANCE,
        )
        if not weights_sum_to_100:
            raise ValueError(f"{weight_column} values must sum to 100")


def _validate_unit_prices(portfolio: pd.DataFrame) -> None:
    if (portfolio["unit_price"] <= 0).any():
        raise ValueError("unit_price values must be greater than zero")


def _calculate_rebalancing_trades(
    portfolio: pd.DataFrame,
    account_value: float,
) -> pd.DataFrame:
    # Positive variance = overweight (sell); negative variance = underweight (buy)
    portfolio["variance_pct"] = portfolio["current_pct"] - portfolio["target_pct"]
    portfolio["trade_value"] = -portfolio["variance_pct"] / 100.0 * account_value
    portfolio["shares_to_trade"] = portfolio["trade_value"] / portfolio["unit_price"]

    # Split signed share quantity into non-negative buy and sell columns
    portfolio["shares_to_buy"] = portfolio["shares_to_trade"].clip(lower=0)
    portfolio["shares_to_sell"] = -portfolio["shares_to_trade"].clip(upper=0)
    portfolio["action"] = portfolio["shares_to_trade"].map(_trade_action)

    return portfolio


def _trade_action(signed_share_quantity: float) -> str:
    if signed_share_quantity > 0:
        return "buy"
    if signed_share_quantity < 0:
        return "sell"
    return "hold"
