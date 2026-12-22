import numpy as np
import pandas as pd
from riskplatform.engine.returns import compute_returns
from riskplatform.engine.metrics import portfolio_returns, drawdown_series, max_drawdown

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
returns = compute_returns(prices)
weights = np.ones(returns.shape[1]) / returns.shape[1]
port = portfolio_returns(returns, weights)

dd = drawdown_series(port)
print("Max drawdown:", round(max_drawdown(port), 4))
print("Trough date:", dd.idxmin().date())
print("Days spent in drawdown of more than 10%:", int((dd < -0.10).sum()))

# manual check on a tiny example: +10%, then -20%, then +5%
tiny = pd.Series([0.10, -0.20, 0.05])
print(drawdown_series(tiny).round(4).tolist())