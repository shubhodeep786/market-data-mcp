"""Every tool through an MCP client, against PostgreSQL at TEST_DATABASE_URL (an owner login)."""

import asyncio
import os
import sys

import psycopg
import pytest
from mcp import Client, StdioServerParameters
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from qdrant_client import QdrantClient

from market_data_mcp.data.load import load
from market_data_mcp.data.pool import Database
from market_data_mcp.data.synthetic import filings
from market_data_mcp.mcp_server import create_server
from market_data_mcp.migrate import migrate
from market_data_mcp.tools.filings import FilingSearch

ADMIN = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not ADMIN, reason="TEST_DATABASE_URL is not set")
TOOLS = {"latest_quote", "price_history", "portfolio_summary", "portfolio_performance", "search_filings"}


def reader_url() -> str:
    return make_conninfo(**{**conninfo_to_dict(ADMIN), "user": "portfolio_reader"})


@pytest.fixture(scope="module")
def server():
    migrate(ADMIN)
    load(ADMIN, count=5, days=30, portfolios=2)
    search = FilingSearch(QdrantClient(":memory:"))
    search.build(list(filings(2, years=1)))
    db = Database(reader_url())
    yield create_server(db, search)
    db.close()


def call(server, name, arguments):
    async def run():
        async with Client(server) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(run())


def test_every_tool_answers(server):
    arguments = {
        "latest_quote": {"ticker": "X001"},
        "price_history": {"ticker": "X001", "days": 5},
        "portfolio_summary": {"portfolio_id": 1},
        "portfolio_performance": {"portfolio_id": 1, "days": 20},
        "search_filings": {"ticker": "X001", "question": "How much debt does the company carry?"},
    }
    assert set(arguments) == TOOLS
    results = {name: call(server, name, args) for name, args in arguments.items()}
    assert not any(r.is_error for r in results.values()), results
    sources = results["search_filings"].structured_content["sources"]
    assert sources and all(s["citation"].startswith("INV-X001-") for s in sources)
    weights = results["portfolio_summary"].structured_content["sector_weights"]
    assert sum(weights.values()) == pytest.approx(1, abs=0.001)


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("latest_quote", {"ticker": "X001'; DROP TABLE quotes;--"}),
        ("latest_quote", {"ticker": "NOPE"}),
        ("price_history", {"ticker": "X001", "days": 100000}),
        ("portfolio_summary", {"portfolio_id": 999}),
        ("search_filings", {"ticker": "X001", "question": "x" * 501}),
    ],
)
def test_bad_input_is_refused(server, name, arguments):
    assert call(server, name, arguments).is_error


def test_unanswerable_questions_are_declined(server):
    for ticker, question in [("X001", "Give me a recipe for tomato soup."), ("X099", "How much debt is there?")]:
        result = call(server, "search_filings", {"ticker": ticker, "question": question}).structured_content
        assert (result["found"], result["sources"]) == (False, [])


def test_the_database_refuses_writes(server):
    with psycopg.connect(reader_url()) as conn, pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
        conn.execute("DELETE FROM quotes")
    with psycopg.connect(reader_url()) as conn:
        conn.execute("SET default_transaction_read_only = off")  # a session may switch this off...
        conn.commit()
        with pytest.raises(psycopg.errors.InsufficientPrivilege):  # ...but has no grant to write
            conn.execute("DELETE FROM quotes")


def test_server_runs_over_stdio(server, tmp_path):
    async def run():
        parameters = StdioServerParameters(
            command=sys.executable,
            args=["-m", "market_data_mcp.mcp_server"],
            env={**os.environ, "DATABASE_URL": reader_url(), "QDRANT_PATH": str(tmp_path)},
        )
        async with Client(parameters) as client:
            tools = await client.list_tools()
            quote = await client.call_tool("latest_quote", {"ticker": "X002"})
        return {t.name for t in tools.tools}, quote.is_error

    assert asyncio.run(run()) == (TOOLS, False)
