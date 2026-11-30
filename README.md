# Portfolio Rebalancing QA Assessment

A compact Python implementation of the rebalancing exercise, with a pytest
suite and QA matrix. The calculator takes security weights, total account
value, and prices, then reports the dollar and share trades needed to reach
target weights.

## Quick-Start Cheatsheet

### Prerequisites

- Python 3.10 or later (tested on Python 3.13).
- Access to an approved Python package index for `pandas` and `pytest`.
- The VS Code **Python** extension is optional; it provides pytest discovery
  and the Testing panel.

### Install and run (Windows PowerShell)

Clone the repository and run the suite from the `portfolio-rebalancing-qa-sb` project directory:

```powershell
git clone https://github.com/simonbermingham48-web/portfolio-rebalancing-qa-sb.git
cd portfolio-rebalancing-qa-sb

py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
```

Handy pytest commands:

```powershell
# Run just the assessment example
.\.venv\Scripts\python.exe -m pytest -k assessment_example -vv

# List tests pytest discovers
.\.venv\Scripts\python.exe -m pytest --collect-only
```

To run tests from VS Code, select `.venv` with **Python: Select Interpreter**,
configure **pytest** for the `tests` folder if prompted, then use the Testing
panel.


## Calculation

The implementation defines variance as `current_pct - target_pct`. Therefore,
a positive variance means the security is overweight. The dollar trade is
`-variance_pct / 100 * total_asset_value`; positive trade dollars mean buy,
negative mean sell. Share quantity is trade dollars divided by unit price.

For the supplied $100,000 example, IBM is underweight by 10 percentage points:
buy `$10,000 / $150 = 66.6667` shares. ORCL is overweight by 10 percentage
points: sell `$10,000 / $220 = 45.4545` shares. MSFT, AAPL, and HD stay at
target. The calculator retains full floating-point precision; these figures
are rounded only for display.

## Assumptions

- Target and current weights are percentages between 0 and 100, and each set
  sums to 100%.
- All account value is represented by the listed securities.
- Fractional shares are supported. Share quantities are not rounded to whole
  shares.
- Trades execute at the supplied unit prices.
- Fees, taxes, price movement, minimum lots, and order execution are out of
  scope.
- This is a calculation, not investment advice.

## Test Coverage

The automated suite verifies the assessment's expected buy, sell, and hold
quantities; a balanced portfolio; the net-zero trade-value invariant; invalid
weights and account values; invalid portfolio data; and input immutability.
See the [test matrix](test-matrix.md) for the case-by-case mapping and proposed
future enhancements.

## Project Layout

```text
.github/
    workflows/
        tests.yml           Run pytest on push, pull request, or manually
rebalancing/
    __init__.py         Public package entry point
    calculator.py       Input validation and rebalancing calculation
tests/
    test_rebalance.py   Automated tests for outputs and invalid inputs
pytest.ini              Pytest discovery and output options
requirements.txt        pandas and pytest dependencies
.gitignore              Local environments and generated files
README.md               Setup, assumptions, and test coverage
test-matrix.md          Automated test mapping and future enhancements
```