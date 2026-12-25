import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def load_prices(engine: Engine, tickers: list[str] | None = None,
                start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """Adjusted closes as a wide DataFrame (rows = dates, columns = tickers)."""
    conditions, params = [], {}
    if tickers:
        conditions.append("a.ticker = ANY(:tickers)")
        params["tickers"] = list(tickers)
    if start:
        conditions.append("p.price_date >= :start")
        params["start"] = pd.Timestamp(start).date()
    if end:
        conditions.append("p.price_date <= :end")
        params["end"] = pd.Timestamp(end).date()
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    query = text(f"""
        SELECT p.price_date, a.ticker, p.adj_close
        FROM prices p
        JOIN assets a USING (asset_id)
        {where}
        ORDER BY p.price_date
    """)
    long = pd.read_sql(query, engine, params=params, parse_dates=["price_date"])
    wide = long.pivot(index="price_date", columns="ticker", values="adj_close")
    return wide.astype(float).sort_index()


def save_portfolio(engine: Engine, name: str, weights: dict[str, float]) -> int:
    """Create a portfolio (or replace its positions). Returns portfolio_id."""
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO portfolios (name) VALUES (:name) ON CONFLICT (name) DO NOTHING"),
            {"name": name},
        )
        portfolio_id = conn.execute(
            text("SELECT portfolio_id FROM portfolios WHERE name = :name"), {"name": name}
        ).scalar_one()

        rows = conn.execute(
            text("SELECT ticker, asset_id FROM assets WHERE ticker = ANY(:tickers)"),
            {"tickers": list(weights)},
        )
        ids = {ticker: asset_id for ticker, asset_id in rows}
        missing = set(weights) - set(ids)
        if missing:
            raise ValueError(f"unknown tickers: {sorted(missing)}")

        conn.execute(text("DELETE FROM positions WHERE portfolio_id = :pid"), {"pid": portfolio_id})
        conn.execute(
            text("INSERT INTO positions (portfolio_id, asset_id, weight) VALUES (:pid, :aid, :w)"),
            [{"pid": portfolio_id, "aid": ids[t], "w": w} for t, w in weights.items()],
        )
    return portfolio_id


def load_weights(engine: Engine, name: str) -> pd.Series:
    """Portfolio weights as a Series indexed by ticker."""
    query = text("""
        SELECT a.ticker, pos.weight
        FROM positions pos
        JOIN portfolios pf USING (portfolio_id)
        JOIN assets a USING (asset_id)
        WHERE pf.name = :name
        ORDER BY a.ticker
    """)
    df = pd.read_sql(query, engine, params={"name": name})
    if df.empty:
        raise KeyError(f"portfolio '{name}' not found or has no positions")
    return df.set_index("ticker")["weight"].astype(float)