import numpy as np
import pandas as pd
from riskplatform.engine.returns import compute_returns
from riskplatform.engine.metrics import portfolio_returns, historical_var

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
returns = compute_returns(prices)

n = returns.shape[1]
weights = np.ones(n) / n  # equal weight

port = portfolio_returns(returns, weights)
print("Portfolio daily vol:", port.std())

for alpha in (0.95, 0.99):
    var = historical_var(port, alpha)
    share_worse = (port < -var).mean()
    print(f"VaR {alpha:.0%}: {var:.4f}   share of days worse than VaR: {share_worse:.4f}")