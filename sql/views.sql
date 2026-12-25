CREATE OR REPLACE VIEW daily_returns AS
SELECT
    a.ticker,
    p.price_date,
    (p.adj_close / LAG(p.adj_close) OVER (PARTITION BY p.asset_id ORDER BY p.price_date) - 1)::double precision AS ret
FROM prices p
JOIN assets a USING (asset_id);