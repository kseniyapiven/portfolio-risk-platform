from pathlib import Path

from riskplatform.db.connection import get_engine
from riskplatform.db.queries import load_prices, load_weights
from riskplatform.engine.metrics import portfolio_returns
from riskplatform.engine.returns import compute_returns
from riskplatform.viz.charts import (
    correlation_heatmap, cumulative_returns_chart, drawdown_chart, rolling_volatility_chart,
)

PORTFOLIO = "Equal weight US large caps"
OUT = Path("output")
OUT.mkdir(exist_ok=True)

engine = get_engine()
weights = load_weights(engine, PORTFOLIO)
prices = load_prices(engine, list(weights.index))
returns = compute_returns(prices)[weights.index]
port = portfolio_returns(returns, weights.values)

charts = {
    "cumulative_returns": cumulative_returns_chart(returns, port),
    "rolling_volatility": rolling_volatility_chart(returns),
    "drawdown": drawdown_chart(port),
    "correlation_heatmap": correlation_heatmap(returns),
}
for name, fig in charts.items():
    path = OUT / f"{name}.html"
    fig.write_html(path, include_plotlyjs="cdn")
    print("Wrote", path)

# cross-check against the SQL query 3 result for the latest date
print("NVDA 30d vol (pandas):", round(returns["NVDA"].rolling(30).std().iloc[-1] * 252**0.5, 3))