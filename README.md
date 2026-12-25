# Portfolio Risk Platform

A portfolio risk analytics platform.

**Status: work in progress.** The risk engine and its tests are done. Everything under "Roadmap" is not built yet.

## What works today

A pure-Python risk engine (`src/riskplatform/engine/`) with no web or database code, so it can be reused behind an API later.

- Daily simple returns from price data
- Portfolio returns from weights (with input validation)
- Historical VaR and parametric (normal) VaR
- Expected Shortfall
- Maximum drawdown and drawdown series
- Risk contributions per asset (Euler decomposition, sums to 100%)
- Unit tests (pytest): exact hand-computed cases, plus checks against analytical normal-distribution results

## Example output

Equal-weight portfolio of 10 US large caps (AAPL, MSFT, NVDA, JPM, XOM, JNJ, PG, KO, WMT, CAT), daily data since 2018:

| Confidence | Historical VaR | Parametric VaR | Expected Shortfall |
|-----------|----------------|----------------|--------------------|
| 95%       | 1.61%          | 1.81%          | 2.73%              |
| 99%       | 3.12%          | 2.59%          | 4.70%              |

- At 99%, the normal model understates VaR by about 17% compared with the historical estimate.
- Max drawdown over the period: 30.4% (trough on 2020-03-23).

## Conventions

- `alpha` is the **confidence level** (0.99 means 99% VaR); VaR and ES are reported as positive loss fractions.
- Simple (not log) returns, because portfolio returns are exact weighted sums of simple returns.
- Weights are assumed constant (daily rebalancing).
- One-day horizon, no scaling to longer horizons yet.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/download_prices.py
python scripts/try_es.py
pytest
```

Prices come from Yahoo Finance via `yfinance`.

## Roadmap

- [ ] `RiskModel` interface so new models can be plugged in
- [ ] PostgreSQL schema (assets, prices, portfolios, positions) via Docker
- [ ] Automated daily market-data ingestion with validation checks
- [ ] FastAPI service exposing risk endpoints
- [ ] Historical stress testing
- [ ] Web frontend with Plotly charts
- [ ] Docker Compose to run everything with one command

## Project layout

```
src/riskplatform/engine/   # returns and risk metrics (pure math)
scripts/                   # data download and demo scripts
tests/                     # pytest unit tests
```