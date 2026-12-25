CREATE TABLE IF NOT EXISTS assets (
    asset_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticker    TEXT NOT NULL UNIQUE,
    name      TEXT,
    currency  CHAR(3) NOT NULL DEFAULT 'USD'
);

CREATE TABLE IF NOT EXISTS prices (
    asset_id    INTEGER NOT NULL REFERENCES assets(asset_id),
    price_date  DATE NOT NULL,
    adj_close   NUMERIC(18, 6) NOT NULL CHECK (adj_close > 0),
    PRIMARY KEY (asset_id, price_date)
);

CREATE TABLE IF NOT EXISTS portfolios (
    portfolio_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS positions (
    portfolio_id  INTEGER NOT NULL REFERENCES portfolios(portfolio_id) ON DELETE CASCADE,
    asset_id      INTEGER NOT NULL REFERENCES assets(asset_id),
    weight        NUMERIC(10, 8) NOT NULL,
    PRIMARY KEY (portfolio_id, asset_id)
);