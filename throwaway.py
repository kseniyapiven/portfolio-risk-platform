import pandas as pd

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
print(prices[prices.isna().any(axis=1)])