import numpy as np
import pandas as pd

from riskplatform.pipeline.ingest import to_long


def test_to_long_shape_and_drops_nan():
    idx = pd.to_datetime(["2024-01-02", "2024-01-03"])
    wide = pd.DataFrame({"A": [1.0, 2.0], "B": [3.0, np.nan]}, index=idx)
    long = to_long(wide)
    assert len(long) == 3
    assert set(long.columns) == {"price_date", "ticker", "adj_close"}
    assert not ((long["ticker"] == "B") & (long["price_date"] == idx[1])).any()