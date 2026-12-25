from riskplatform.db.connection import get_engine
from riskplatform.db.queries import load_prices, load_weights, save_portfolio
from riskplatform.engine.metrics import (
    portfolio_returns, historical_var, parametric_var,
    expected_shortfall, max_drawdown, risk_contributions,
)
from riskplatform.engine.returns import compute_returns

PORTFOLIO = "Equal weight US large caps"
TICKERS = ["AAPL", "MSFT", "NVDA", "JPM", "XOM", "JNJ", "PG", "KO", "WMT", "CAT"]

engine = get_engine()
save_portfolio(engine, PORTFOLIO, {t: 1 / len(TICKERS) for t in TICKERS})

weights = load_weights(engine, PORTFOLIO)
prices = load_prices(engine, list(weights.index))
returns = compute_returns(prices)[weights.index]      # same ticker order as weights
port = portfolio_returns(returns, weights.values)

print(f"Portfolio: {PORTFOLIO}  ({len(returns)} days, {returns.index[0].date()} to {returns.index[-1].date()})")
print(f"{'alpha':>6} {'hist VaR':>10} {'param VaR':>10} {'ES':>10}")
for alpha in (0.95, 0.99):
    print(f"{alpha:>6.0%} {historical_var(port, alpha):>10.4f} "
          f"{parametric_var(port, alpha):>10.4f} {expected_shortfall(port, alpha):>10.4f}")
print("Max drawdown:", round(max_drawdown(port), 4))
print("Risk contributions:", risk_contributions(returns, weights.values).sort_values(ascending=False).round(4))