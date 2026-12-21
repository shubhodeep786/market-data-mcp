"""MCP server over stdio: `python -m market_data_mcp.mcp_server`."""

import os
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field
from qdrant_client import QdrantClient

from .data.pool import Database
from .settings import api_key as secret
from .tools import portfolio, quotes
from .tools.filings import FilingSearch

Ticker = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9]{0,9}$", description="Ticker, for example X001")]
PortfolioId = Annotated[int, Field(ge=1)]
Days = Annotated[int, Field(ge=2, le=250, description="Trading days")]
READ_ONLY = ToolAnnotations(read_only_hint=True)


def create_server(db: Database, filings: FilingSearch) -> MCPServer:
    server = MCPServer("market_data_mcp", instructions="Read-only tools over invented market data and filings.")

    @server.tool(annotations=READ_ONLY)
    def latest_quote(ticker: Ticker) -> dict[str, Any]:
        """Most recent closing price and volume of a security."""
        return quotes.latest_quote(db, ticker)

    @server.tool(annotations=READ_ONLY)
    def price_history(ticker: Ticker, days: Days = 30) -> list[dict[str, Any]]:
        """Daily closing prices, oldest first."""
        return quotes.price_history(db, ticker, days)

    @server.tool(annotations=READ_ONLY)
    def portfolio_summary(portfolio_id: PortfolioId) -> dict[str, Any]:
        """Current value, sector weights and largest positions."""
        return portfolio.summary(db, portfolio_id)

    @server.tool(annotations=READ_ONLY)
    def portfolio_performance(portfolio_id: PortfolioId, days: Days = 90) -> dict[str, Any]:
        """Return, volatility and largest fall of the current holdings."""
        return portfolio.performance(db, portfolio_id, days)

    @server.tool(annotations=READ_ONLY)
    def search_filings(question: Annotated[str, Field(min_length=3, max_length=500)], ticker: Ticker) -> dict[str, Any]:
        """Passages from one company's filings, with citations. Declines when nothing supports the question."""
        return filings.search(question, ticker)

    return server


def main() -> None:
    db = Database(secret("DATABASE_URL").reveal())
    filings = FilingSearch(QdrantClient(path=os.environ.get("QDRANT_PATH", ".qdrant")))
    create_server(db, filings).run("stdio")


if __name__ == "__main__":
    main()
