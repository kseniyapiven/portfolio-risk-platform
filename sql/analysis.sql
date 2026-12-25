-- 1. NVDA around the November 2026 jump (should match the validator warning)
SELECT ticker, price_date, round(ret::numeric, 4) AS ret
FROM daily_returns
WHERE ticker = 'NVDA' AND price_date BETWEEN '2026-11-19' AND '2026-11-25'
ORDER BY price_date;

-- 2. The ten biggest one-day moves across all stocks
SELECT ticker, price_date, round(ret::numeric, 4) AS ret
FROM daily_returns
WHERE ret IS NOT NULL
ORDER BY abs(ret) DESC
LIMIT 10;

-- 3. Rolling 30-day annualised volatility for NVDA: calm vs crash vs now
WITH vol AS (
    SELECT ticker, price_date,
           stddev_samp(ret) OVER (
               PARTITION BY ticker ORDER BY price_date
               ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
           ) * sqrt(252) AS vol_30d
    FROM daily_returns
    WHERE ret IS NOT NULL
)
SELECT ticker, price_date, round(vol_30d::numeric, 3) AS vol_30d
FROM vol
WHERE ticker = 'NVDA' AND price_date IN ('2019-12-31', '2020-03-23', '2026-12-24')
ORDER BY price_date;

-- 4. Correlation of daily returns: a defensive pair vs an unrelated pair
SELECT 'KO / PG' AS pair, round(corr(a.ret, b.ret)::numeric, 3) AS correlation
FROM daily_returns a JOIN daily_returns b USING (price_date)
WHERE a.ticker = 'KO' AND b.ticker = 'PG'
UNION ALL
SELECT 'NVDA / XOM', round(corr(a.ret, b.ret)::numeric, 3)
FROM daily_returns a JOIN daily_returns b USING (price_date)
WHERE a.ticker = 'NVDA' AND b.ticker = 'XOM';