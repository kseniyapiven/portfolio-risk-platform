import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from riskplatform.engine.metrics import drawdown_series


def _label(df: pd.DataFrame) -> pd.DataFrame:
    """Give the index and columns plain names so chart labels are predictable."""
    df = df.copy()
    df.index.name = "date"
    df.columns.name = "series"
    return df


def cumulative_returns_chart(returns: pd.DataFrame, port: pd.Series) -> go.Figure:
    """Growth of 100 invested in each stock and in the portfolio (log scale)."""
    growth = (1 + returns).cumprod() * 100
    growth["PORTFOLIO"] = (1 + port).cumprod() * 100
    fig = px.line(
        _label(growth),
        labels={"value": "Value of 100 invested", "date": "Date", "series": ""},
        title="Growth of 100 invested",
    )
    fig.update_traces(line={"width": 1})
    fig.update_traces(selector={"name": "PORTFOLIO"}, line={"width": 4, "color": "black"})
    fig.update_yaxes(type="log")
    return fig


def rolling_volatility_chart(returns: pd.DataFrame, window: int = 30) -> go.Figure:
    """Rolling annualised volatility of each stock."""
    vol = returns.rolling(window).std() * np.sqrt(252)
    fig = px.line(
        _label(vol),
        labels={"value": "Annualised volatility", "date": "Date", "series": ""},
        title=f"Rolling {window}-day annualised volatility",
    )
    fig.update_traces(line={"width": 1})
    fig.update_yaxes(tickformat=".0%")
    return fig


def drawdown_chart(port: pd.Series) -> go.Figure:
    """Portfolio drawdown from its running peak, with the worst point marked."""
    dd = drawdown_series(port)
    fig = go.Figure(go.Scatter(x=dd.index, y=dd.values, fill="tozeroy", line={"width": 1}, name="Drawdown"))
    trough = dd.idxmin()
    fig.add_annotation(
        x=trough, y=dd.min(), showarrow=True, arrowhead=2,
        text=f"Max drawdown {-dd.min():.1%}<br>{trough.date()}",
    )
    fig.update_layout(
        title="Portfolio drawdown",
        xaxis_title="Date",
        yaxis_title="Drawdown from peak",
        yaxis_tickformat=".0%",
    )
    return fig


def correlation_heatmap(returns: pd.DataFrame) -> go.Figure:
    """Correlation matrix of daily returns."""
    return px.imshow(
        returns.corr(),
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1, # for consistent color scale range
        zmax=1,
        title="Correlation of daily returns",
    )