"""Market quote queries."""

from ..data.pool import Database


class NotFound(ValueError):
    pass


def price_history(db: Database, ticker: str, days: int = 30) -> list[dict]:
    rows = db.all(
        "SELECT day, close, volume FROM quotes WHERE ticker = %s ORDER BY day DESC LIMIT %s", (ticker, days)
    )
    if not rows:
        raise NotFound(f"unknown ticker: {ticker}")
    return [{"date": str(r["day"]), "close": float(r["close"]), "volume": r["volume"]} for r in reversed(rows)]


def latest_quote(db: Database, ticker: str) -> dict:
    return {"ticker": ticker, **price_history(db, ticker, 1)[0]}
