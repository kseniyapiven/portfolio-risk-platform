import numpy as np
import pandas as pd
from riskplatform.engine.returns import compute_returns
from riskplatform.engine.metrics import portfolio_returns, risk_contributions

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
returns = compute_returns(prices)
weights = np.ones(returns.shape[1]) / returns.shape[1]

rc = risk_contributions(returns, weights)
print(rc.sort_values(ascending=False).round(4))
print("Sum of contributions:", round(rc.sum(), 10))

# cross-check: contributions in volatility units should add up to portfolio volatility
port = portfolio_returns(returns, weights)
cov = returns.cov().values
marginal_vol = cov @ weights / port.std()
print("Sum of w_i * marginal_i:", (weights * marginal_vol).sum())
print("Portfolio daily vol:    ", port.std())