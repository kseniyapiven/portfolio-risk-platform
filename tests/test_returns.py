import pandas as pd
import pytest
from riskplatform.engine.returns import compute_returns


def test_compute_returns_known_values():
    prices = pd.DataFrame({"A": [100.0, 102.0, 99.96]})
    r = compute_returns(prices)
    assert len(r) == 2
    assert r["A"].iloc[0] == pytest.approx(0.02)
    assert r["A"].iloc[1] == pytest.approx(-0.02)