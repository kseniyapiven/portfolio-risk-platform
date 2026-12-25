from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Issue:
    severity: str  # "error" = block, "warning" = log
    check: str
    ticker: str | None
    message: str

    def __str__(self) -> str:
        who = f" {self.ticker}" if self.ticker else ""
        return f"[{self.severity}] {self.check}{who}: {self.message}"


class DataValidationError(Exception):
    """Raised when downloaded data fails an error-level check."""


def check_missing(prices: pd.DataFrame) -> list[Issue]:
    issues = []
    for ticker in prices.columns:
        s = prices[ticker]
        first = s.first_valid_index()
        if first is None:
            issues.append(Issue("error", "missing", ticker, "no data at all"))
            continue
        gaps = int(s.loc[first:].isna().sum())
        if gaps > 0:
            issues.append(Issue("error", "missing", ticker, f"{gaps} missing day(s) after first price"))
    return issues


def check_staleness(prices: pd.DataFrame, today: pd.Timestamp | None = None,
                    max_calendar_days: int = 5) -> list[Issue]:
    today = (today or pd.Timestamp.today()).normalize()
    last = prices.index.max()
    age = (today - last).days
    if age > max_calendar_days:
        return [Issue("error", "stale", None,
                      f"latest price is {last.date()}, {age} days old (limit {max_calendar_days})")]
    return []


def check_flat_runs(prices: pd.DataFrame, max_run: int = 5) -> list[Issue]:
    issues = []
    for ticker in prices.columns:
        s = prices[ticker].dropna()
        run_id = s.diff().ne(0).cumsum()      # new id whenever the price changes
        for _, run in s.groupby(run_id):
            if len(run) >= max_run:
                issues.append(Issue("warning", "flat_run", ticker,
                                    f"{len(run)} identical prices, {run.index[0].date()} to {run.index[-1].date()}"))
    return issues


def check_jumps(prices: pd.DataFrame, threshold: float = 0.25) -> list[Issue]:
    issues = []
    returns = prices.pct_change(fill_method=None)
    for ticker in returns.columns:
        big = returns[ticker][returns[ticker].abs() > threshold]
        for date, r in big.items():
            issues.append(Issue("warning", "jump", ticker, f"{r:+.1%} on {date.date()}"))
    return issues


def validate_prices(prices: pd.DataFrame, today: pd.Timestamp | None = None) -> list[Issue]:
    """Run all checks on a wide price DataFrame (rows = dates, columns = tickers)."""
    return (
        check_missing(prices)
        + check_staleness(prices, today)
        + check_flat_runs(prices)
        + check_jumps(prices)
    )