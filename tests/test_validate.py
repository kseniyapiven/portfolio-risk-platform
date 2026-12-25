import numpy as np
import pandas as pd

from riskplatform.pipeline.validate import (
    check_flat_runs, check_jumps, check_missing, check_staleness, validate_prices,
)


def make_prices() -> pd.DataFrame:
    idx = pd.bdate_range("2024-01-01", periods=10)
    return pd.DataFrame({"A": np.linspace(100, 110, 10)}, index=idx)


def test_clean_data_has_no_issues():
    p = make_prices()
    assert validate_prices(p, today=p.index.max() + pd.Timedelta(days=1)) == []


def test_missing_value_is_an_error():
    p = make_prices()
    p.iloc[4, 0] = np.nan
    issues = check_missing(p)
    assert len(issues) == 1 and issues[0].severity == "error"


def test_stale_data_is_an_error():
    p = make_prices()
    assert check_staleness(p, today=p.index.max() + pd.Timedelta(days=3)) == []
    assert len(check_staleness(p, today=p.index.max() + pd.Timedelta(days=10))) == 1


def test_flat_run_is_a_warning():
    p = make_prices()
    p.iloc[2:8, 0] = 100.0   # six identical prices
    issues = check_flat_runs(p, max_run=5)
    assert len(issues) == 1 and issues[0].severity == "warning"


def test_jump_is_a_warning():
    p = make_prices()
    p.loc[p.index[5:], "A"] *= 1.5   # one +50% step on day 5, flat growth after
    issues = check_jumps(p, threshold=0.25)
    assert len(issues) == 1 and issues[0].check == "jump"