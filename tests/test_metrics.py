import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

from riskplatform.engine.metrics import (
    portfolio_returns,
    historical_var,
    parametric_var,
    expected_shortfall,
    drawdown_series,
    max_drawdown,
    risk_contributions,
)


@pytest.fixture
def normal_returns():
    """Large simulated sample: daily returns ~ N(0, 1%)."""
    rng = np.random.default_rng(0)
    return pd.Series(rng.normal(0.0, 0.01, 200_000))


# ---- portfolio_returns ----

def test_portfolio_returns_weighted_sum():
    returns = pd.DataFrame({"A": [0.01, 0.02], "B": [0.03, -0.01]})
    out = portfolio_returns(returns, np.array([0.5, 0.5]))
    assert out.tolist() == pytest.approx([0.02, 0.005])


def test_portfolio_returns_rejects_bad_weights():
    returns = pd.DataFrame({"A": [0.01], "B": [0.02]})
    with pytest.raises(ValueError):
        portfolio_returns(returns, np.array([0.5, 0.6]))   # sums to 1.1
    with pytest.raises(ValueError):
        portfolio_returns(returns, np.array([1.0]))        # wrong length


# ---- VaR and ES ----

def test_historical_var_exact_on_uniform_grid():
    # 101 evenly spaced returns from -1% to +1%: the 1% quantile is -0.98%
    r = pd.Series(np.linspace(-0.01, 0.01, 101))
    assert historical_var(r, 0.99) == pytest.approx(0.0098)


def test_historical_var_matches_normal_formula(normal_returns):
    expected = -0.01 * norm.ppf(0.01)          # about 0.02326
    assert historical_var(normal_returns, 0.99) == pytest.approx(expected, abs=5e-4)


def test_parametric_var_matches_normal_formula(normal_returns):
    expected = -0.01 * norm.ppf(0.01)
    assert parametric_var(normal_returns, 0.99) == pytest.approx(expected, abs=5e-4)


def test_expected_shortfall_matches_normal_formula(normal_returns):
    # For N(0, sigma): ES = sigma * pdf(z) / (1 - alpha)
    expected = 0.01 * norm.pdf(norm.ppf(0.01)) / 0.01   # about 0.02665
    assert expected_shortfall(normal_returns, 0.99) == pytest.approx(expected, abs=1e-3)


def test_expected_shortfall_not_below_var(normal_returns):
    for alpha in (0.95, 0.99):
        assert expected_shortfall(normal_returns, alpha) >= historical_var(normal_returns, alpha)


# ---- drawdown ----

def test_drawdown_series_hand_example():
    r = pd.Series([0.10, -0.20, 0.05])
    assert drawdown_series(r).tolist() == pytest.approx([0.0, -0.2, -0.16])


def test_max_drawdown_hand_example():
    r = pd.Series([0.10, -0.20, 0.05])
    assert max_drawdown(r) == pytest.approx(0.2)


def test_max_drawdown_zero_for_always_rising():
    assert max_drawdown(pd.Series([0.01, 0.02, 0.01])) == pytest.approx(0.0)


# ---- risk contributions ----

def test_risk_contributions_sum_to_one():
    rng = np.random.default_rng(1)
    df = pd.DataFrame(rng.normal(0, 0.01, (500, 4)), columns=list("ABCD"))
    w = np.array([0.4, 0.3, 0.2, 0.1])
    assert risk_contributions(df, w).sum() == pytest.approx(1.0)


def test_risk_contributions_single_asset_holds_all_risk():
    rng = np.random.default_rng(2)
    df = pd.DataFrame(rng.normal(0, 0.01, (500, 2)), columns=["A", "B"])
    rc = risk_contributions(df, np.array([1.0, 0.0]))
    assert rc["A"] == pytest.approx(1.0)
    assert rc["B"] == pytest.approx(0.0)