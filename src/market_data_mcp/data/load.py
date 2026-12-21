"""Load the invented records, as the database owner."""

import psycopg

from .synthetic import companies, holdings, quotes


def load(admin_url: str, count: int = 100, days: int = 400, portfolios: int = 100) -> dict[str, int]:
    securities = companies(count)
    tickers = [c[0] for c in securities]
    rows = {
        "securities": securities,
        "quotes": list(quotes(tickers, days)),
        "portfolios": [(i, f"Portfolio {i}") for i in range(1, portfolios + 1)],
        "holdings": list(holdings(tickers, portfolios)),
    }
    with psycopg.connect(admin_url) as conn, conn.cursor() as cursor:
        cursor.execute("TRUNCATE holdings, portfolios, quotes, securities")
        for table, values in rows.items():
            with cursor.copy(f"COPY {table} FROM STDIN") as copy:
                for row in values:
                    copy.write_row(row)
    return {table: len(values) for table, values in rows.items()}
