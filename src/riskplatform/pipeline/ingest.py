import pandas as pd
import yfinance as yf
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

DEFAULT_TICKERS = ["AAPL", "MSFT", "NVDA", "JPM", "XOM", "JNJ", "PG", "KO", "WMT", "CAT"]


def download_prices(tickers: list[str], start: str = "2018-01-01") -> pd.DataFrame:
    """Wide DataFrame of adjusted closes: rows = dates, columns = tickers."""
    prices = yf.download(tickers, start=start, progress=False, threads=False)["Close"]
    return prices.dropna(how="all")


def to_long(prices: pd.DataFrame) -> pd.DataFrame:
    """Convert wide prices to one row per (price_date, ticker)."""
    return (
        prices.rename_axis("price_date")
        .reset_index()
        .melt(id_vars="price_date", var_name="ticker", value_name="adj_close")
        .dropna(subset=["adj_close"])
    )


def upsert_assets(conn: Connection, tickers: list[str]) -> dict[str, int]:
    """Make sure every ticker exists in assets; return {ticker: asset_id}."""
    conn.execute(
        text("INSERT INTO assets (ticker) VALUES (:ticker) ON CONFLICT (ticker) DO NOTHING"),
        [{"ticker": t} for t in tickers],
    )
    rows = conn.execute(text("SELECT ticker, asset_id FROM assets"))
    return {ticker: asset_id for ticker, asset_id in rows}


def upsert_prices(conn: Connection, long: pd.DataFrame, ticker_to_id: dict[str, int]) -> int:
    """Insert prices, overwriting any (asset, date) that already exists."""
    records = [
        {
            "asset_id": ticker_to_id[row.ticker],
            "price_date": row.price_date.date(),
            "adj_close": round(float(row.adj_close), 6),
        }
        for row in long.itertuples(index=False)
    ]
    conn.execute(
        text(
            """
            INSERT INTO prices (asset_id, price_date, adj_close)
            VALUES (:asset_id, :price_date, :adj_close)
            ON CONFLICT (asset_id, price_date)
            DO UPDATE SET adj_close = EXCLUDED.adj_close
            """
        ),
        records,
    )
    return len(records)


def ingest(engine: Engine, tickers: list[str] = DEFAULT_TICKERS, start: str = "2018-01-01") -> int:
    """Download prices and load them into Postgres. Safe to run repeatedly."""
    prices = download_prices(tickers, start)
    long = to_long(prices)
    with engine.begin() as conn:  # one transaction: all or nothing
        ids = upsert_assets(conn, list(prices.columns))
        return upsert_prices(conn, long, ids)