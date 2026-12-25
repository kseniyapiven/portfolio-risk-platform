import numpy as np
import pandas as pd
from scipy.stats import norm


def portfolio_returns(returns: pd.DataFrame, weights: np.ndarray) -> pd.Series:
    """Daily portfolio returns from asset returns (T x N) and weights (N,)."""
    weights = np.asarray(weights, dtype=float)
    if len(weights) != returns.shape[1]:
        raise ValueError("weights must have one entry per asset")
    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("weights must sum to 1")
    return returns @ weights

# NOTE: different convention the "alpha" is the confidence lvl  intead of the tail probability in stats.
def historical_var(port_ret: pd.Series, alpha: float = 0.99) -> float:
    """One-day historical VaR at confidence alpha, as a positive loss fraction."""
    return float(-np.quantile(port_ret, 1 - alpha))

def parametric_var(port_ret: pd.Series, alpha: float = 0.99) -> float:
    """One-day VaR assuming normally distributed returns."""
    mu = port_ret.mean()
    sigma = port_ret.std(ddof=1)
    return float(-(mu + sigma * norm.ppf(1 - alpha)))

def expected_shortfall(port_ret: pd.Series, alpha: float = 0.99) -> float:
    """Average loss on days worse than the historical VaR, as a positive fraction."""
    var = historical_var(port_ret, alpha)
    tail = port_ret[port_ret <= -var] # days where returns less that -var
    return float(-tail.mean())

def drawdown_series(port_ret: pd.Series) -> pd.Series:
    """Fractional drawdown from the running peak for each day (<= 0)."""
    wealth = (1 + port_ret).cumprod()
    peak = wealth.cummax().clip(lower=1.0)
    return wealth / peak - 1

def max_drawdown(port_ret: pd.Series) -> float:
    """Largest peak-to-trough fall, as a positive fraction."""
    return float(-drawdown_series(port_ret).min())

def risk_contributions(returns: pd.DataFrame, weights: np.ndarray) -> pd.Series:
    """Each asset's share of portfolio volatility (fractions that sum to 1)."""
    weights = np.asarray(weights, dtype=float)
    cov = returns.cov().values
    marginal = cov @ weights          # (Σw)_i
    port_var = weights @ marginal     # wᵀΣw
    return pd.Series(weights * marginal / port_var, index=returns.columns)