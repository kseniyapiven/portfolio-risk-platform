import numpy as np
import pandas as pd
from riskplatform.engine.returns import compute_returns
from riskplatform.engine.metrics import (
    portfolio_returns, historical_var, parametric_var, expected_shortfall,
)

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
returns = compute_returns(prices)
weights = np.ones(returns.shape[1]) / returns.shape[1]
port = portfolio_returns(returns, weights)

print(f"{'alpha':>6} {'hist VaR':>10} {'param VaR':>10} {'ES':>10}")
for alpha in (0.95, 0.99):
    print(
        f"{alpha:>6.0%} "
        f"{historical_var(port, alpha):>10.4f} "
        f"{parametric_var(port, alpha):>10.4f} "
        f"{expected_shortfall(port, alpha):>10.4f}"
    )