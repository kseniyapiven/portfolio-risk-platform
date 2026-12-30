# Portfolio Risk Platform

A portfolio risk analytics platform.

**Status: work in progress.** The risk engine, database, ingestion and validation work and are tested. Everything under "Roadmap" that is unchecked is not built yet. 
Also, in the process or building an LLM assistant that answers portfolio risk questions through tool calls to a tested Python/SQL risk engine and retrieves data from other sources (e.g. news headlines etc.). The LLM does not independently calculate or estimate financial risk metrics. All numerical results are obtained through predefined Python functions, ensuring that answers are grounded in the portfolio data and existing risk engine.

## Architecture

### Risk reporting

```
Yahoo Finance --> ingestion + validation --> PostgreSQL --> data access --> risk engine --> report
  (yfinance)      src/.../pipeline          (Docker)       src/.../db      src/.../engine
```

### AI assistant
```
User question --> Gemini API --> function calling --> data access --> risk engine --> tool results --> Gemini response
                (Google GenAI)   (tool selection)    src/.../copilot  src/.../engine                   (natural language)
```

## What works today

- **Risk engine** (`src/riskplatform/engine/`): daily simple returns, portfolio returns from weights (with input validation), historical and parametric (normal) VaR, Expected Shortfall, maximum drawdown, and per-asset risk contributions.
- **Database**: PostgreSQL 16 in Docker Compose. Schema with `assets`, `prices`, `portfolios` and `positions`, using primary keys, foreign keys and CHECK constraints (one price per asset per day, no positions for unknown assets, positive prices).
- **Ingestion**: downloads adjusted closing prices for 10 US large caps since 2018 and loads them with upserts in a single transaction, so the script is safe to re-run.
- **Validation** (runs before any data is loaded): missing values and stale data block the load; repeated identical prices and abnormal one-day jumps (above 25%) are logged as warnings for human review. For example, it flagged a +31.5% NVDA move on 2026-11-23, which I checked and which was indeed a market move.
- **SQL analysis**: a `daily_returns` view and window-function queries for rolling volatility, correlations and the largest daily moves.
- **Tests** (pytest): hand-computed cases, comparisons with analytical normal-distribution results, and checks for the validation rules.
- **Charts** (Plotly): growth of 100 invested, rolling volatility, portfolio drawdown and a correlation heatmap, generated from the database.
- **AI assistant** (Gemini-powered): a simple conversational assistant that answers natural-language questions about portfolio risk. More progress on this below.

### AI Portfolio Risk Assistant
- Implemented function calling to connect the LLM with predefined Python functions for VaR, Expected Shortfall, maximum drawdown and asset-level risk contributions.
- Retrieves portfolio weights and historical prices from PostgreSQL to provide data-backed answers.
- Includes an evaluation mode (--eval) with test questions to check tool selection and prevent unsupported answers.

## Example output

Equal-weight portfolio of 10 US large caps (AAPL, MSFT, NVDA, JPM, XOM, JNJ, PG, KO, WMT, CAT), daily data since 2018, read from PostgreSQL:

| Confidence | Historical VaR | Parametric VaR | Expected Shortfall |
|-----------|----------------|----------------|--------------------|
| 95%       | 1.61%          | 1.81%          | 2.73%              |
| 99%       | 3.12%          | 2.59%          | 4.70%              |

- At 99%, the normal model understates VaR compared with the historical estimate.
- Maximum drawdown over the period: 30.4% (trough on 2020-03-23).

![Portfolio drawdown](docs/img/drawdown.png)
![Growth](docs/img/growth.png)
![Correlation heatmap](docs/img/returns_corr_heatmap.png)
![Volatility](docs/img/volatility.png)

### AI Assistant – Example Interaction

The assistant can answer natural-language questions about portfolio risk
directly from the command line.

**Example:**

```bash
python src/riskplatform/copilot/assistant.py "What is the 99% VaR?"
```

**Output:**

```text
The 99% one-day historical VaR is 3.12% (0.03118) 
and the parametric VaR is 2.59% (0.02587)
for the period from 2018-01-03 to 2026-12-30.

These figures are obtained via a one-day horizon model
using historical and parametric methods.

Tools used: [('get_var', {'confidence': 0.99})]
```

## Conventions and limitations

- `alpha` is the **confidence level** (0.99 means 99% VaR); VaR and ES are positive loss fractions.
- Simple (not log) returns, because portfolio returns are exact weighted sums of simple returns.
- Positions are stored as weights, assumed constant (daily rebalancing).
- One-day horizon; no scaling to longer horizons yet.
- Prices come from Yahoo Finance via `yfinance`.
- Ingestion is run manually for now; scheduling is on the roadmap.

## Run it

```bash
git clone https://github.com/YOUR-USERNAME/portfolio-risk-platform.git
cd portfolio-risk-platform
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

cp .env.example .env            # then edit .env and set a password
docker compose up -d            # start PostgreSQL
docker compose exec -T db psql -U riskuser -d riskdb < sql/schema.sql
docker compose exec -T db psql -U riskuser -d riskdb < sql/views.sql

python scripts/ingest.py        # download, validate and load prices
python scripts/risk_report.py   # risk metrics for the stored portfolio
python scripts/make_charts.py   # interactive plotly charts written to output/
pytest

python src/riskplatform/copilot/assistant.py "What is the 99% VaR?"   # use Gemini-powered AI assistant to answer portfolio questions
```

## Roadmap

- [x] Risk engine with unit tests
- [x] PostgreSQL schema via Docker Compose
- [x] Idempotent ingestion with data validation
- [x] SQL analysis (views, window functions)
- [x] Plotly charts (growth, rolling volatility, drawdown, correlations)
- [x] Copilot using LLM API (Gemini)
- [ ] `RiskModel` interface so new models can be plugged in
- [ ] Rolling-window VaR and historical stress testing
- [ ] Scheduled daily ingestion
- [ ] FastAPI service exposing risk endpoints
- [ ] News headlines with citations retrieval 
- [ ] Web frontend
- [ ] Docker Compose for the whole stack


## Project layout

```
src/riskplatform/engine/     # returns and risk metrics
src/riskplatform/db/         # connection and data-access queries
src/riskplatform/pipeline/   # ingestion and validation
src/riskplatform/copilot     # AI assistant
sql/                         # schema, views, analysis queries
scripts/                     # ingestion, risk report, exploratory scripts
tests/                       # pytest unit tests
docker-compose.yml           # PostgreSQL
```
