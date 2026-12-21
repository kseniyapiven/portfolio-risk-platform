import numpy as np
import pandas as pd


def portfolio_returns(returns: pd.DataFrame, weights: np.ndarray) -> pd.Series:
    """Daily portfolio returns from asset returns (T x N) and weights (N,)."""
    weights = np.asarray(weights, dtype=float)
    if len(weights) != returns.shape[1]:
        raise ValueError("weights must have one entry per asset")
    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("weights must sum to 1")
    return returns @ weights


def historical_var(port_ret: pd.Series, alpha: float = 0.99) -> float:
    """One-day historical VaR at confidence alpha, as a positive loss fraction."""
    return float(-np.quantile(port_ret, 1 - alpha))