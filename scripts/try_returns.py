import pandas as pd
from riskplatform.engine.returns import compute_returns

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
returns = compute_returns(prices)

print(returns.shape)
print(returns.head())
print(returns.isna().sum().sum())
print(returns.describe().loc[["mean", "std", "min", "max"]])

# manual check of one value
p = prices["AAPL"]
print(p.iloc[1] / p.iloc[0] - 1, returns["AAPL"].iloc[0])