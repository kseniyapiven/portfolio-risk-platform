import yfinance as yf

TICKERS = ["AAPL", "MSFT", "NVDA", "JPM", "XOM", "JNJ", "PG", "KO", "WMT", "CAT"]

# prices = yf.download(TICKERS, start="2018-01-01", progress=False)["Close"] # database is locked errror for PG
prices = yf.download(TICKERS, start="2018-01-01", progress=False, threads=False)["Close"]
prices = prices.dropna(how="all") # checked that NaN is only for the most recent data 2026-12-15

print(prices.shape)
print(prices.head())
print(prices.tail())
print("Missing values per column:")
print(prices.isna().sum())

prices.to_csv("data/prices.csv")