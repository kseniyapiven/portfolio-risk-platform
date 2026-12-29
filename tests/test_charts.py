import numpy as np
import pandas as pd
import plotly.graph_objects as go

from riskplatform.viz.charts import (
    correlation_heatmap, cumulative_returns_chart, drawdown_chart, rolling_volatility_chart,
)


def make_returns() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2024-01-01", periods=100)
    return pd.DataFrame(rng.normal(0, 0.01, (100, 3)), index=idx, columns=["A", "B", "C"])


def test_charts_have_expected_traces():
    r = make_returns()
    port = r.mean(axis=1)
    assert len(cumulative_returns_chart(r, port).data) == 4   # 3 stocks + portfolio
    assert len(rolling_volatility_chart(r, window=20).data) == 3
    assert len(drawdown_chart(port).data) == 1
    assert isinstance(correlation_heatmap(r), go.Figure)