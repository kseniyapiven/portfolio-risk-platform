import pandas as pd


def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily simple returns from a DataFrame of prices (rows = dates, columns = tickers)."""
    returns = prices.pct_change() # normal returns for every column in the dataset
    return returns.iloc[1:] # drop the first row of NaNs