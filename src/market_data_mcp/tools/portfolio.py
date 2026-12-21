"""Portfolio analytics with pandas."""

import pandas as pd

from ..data.pool import Database
from .quotes import NotFound


def _holdings(db: Database, portfolio_id: int) -> pd.DataFrame:
    rows = db.all(
        """SELECT h.ticker, s.sector, h.quantity, q.day, q.close
           FROM holdings h JOIN securities s USING (ticker) JOIN quotes q USING (ticker)
           WHERE h.portfolio_id = %s""",
        (portfolio_id,),
    )
    if not rows:
        raise NotFound(f"unknown portfolio: {portfolio_id}")
    frame = pd.DataFrame(rows)
    frame["value"] = frame["quantity"] * frame["close"].astype(float)
    return frame


def summary(db: Database, portfolio_id: int, top: int = 10) -> dict:
    frame = _holdings(db, portfolio_id)
    now = frame[frame["day"] == frame["day"].max()]
    total = now["value"].sum()
    largest = now.nlargest(top, "value")
    return {
        "portfolio_id": portfolio_id,
        "as_of": str(now["day"].iloc[0]),
        "value": round(float(total), 2),
        "positions": len(now),
        "sector_weights": {k: round(float(v / total), 4) for k, v in now.groupby("sector")["value"].sum().items()},
        "largest": [{"ticker": r.ticker, "weight": round(float(r.value / total), 4)} for r in largest.itertuples()],
    }


def performance(db: Database, portfolio_id: int, days: int = 90) -> dict:
    """Return and risk of the current holdings over the last `days` trading days."""
    daily = _holdings(db, portfolio_id).groupby("day")["value"].sum().sort_index().tail(days)
    returns = daily.pct_change().dropna()
    return {
        "portfolio_id": portfolio_id,
        "from": str(daily.index[0]),
        "to": str(daily.index[-1]),
        "total_return": round(float(daily.iloc[-1] / daily.iloc[0] - 1), 4),
        "annualised_volatility": round(float(returns.std() * 252**0.5), 4),
        "max_drawdown": round(float((daily / daily.cummax() - 1).min()), 4),
    }
