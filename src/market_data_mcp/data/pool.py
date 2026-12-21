"""Pooled, read-only PostgreSQL access. Every query takes bound parameters."""

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool


class Database:
    def __init__(self, url: str, size: int = 5):
        self.pool = ConnectionPool(url, min_size=1, max_size=size, kwargs={"row_factory": dict_row}, open=True)
        self.pool.wait(timeout=10)

    def all(self, sql: str, params: tuple = ()) -> list[dict]:
        with self.pool.connection() as conn:
            return conn.execute(sql, params).fetchall()

    def close(self) -> None:
        self.pool.close()
