# market-data-mcp

An MCP server that gives an AI agent read-only access to market data, portfolio analytics and filing search.
**Every company, price, portfolio and filing is invented.** No real SEC filings are included.

| Tool | Answers |
| --- | --- |
| `latest_quote`, `price_history` | What did this security trade at? |
| `portfolio_summary` | What is a portfolio worth, and where is it concentrated? |
| `portfolio_performance` | Return, volatility and largest fall of the current holdings |
| `search_filings` | Passages from one company's filings with citations, or a refusal |

## Run

```bash
docker run -d --name market-data-db -e POSTGRES_HOST_AUTH_METHOD=trust \
  -e POSTGRES_DB=market_data_mcp -p 127.0.0.1:55432:5432 postgres:16
make setup && cp .env.example .env
.venv/bin/python -m market_data_mcp.setup        # loads the data, builds the index (about 3 minutes)
.venv/bin/python -m market_data_mcp.mcp_server   # MCP over stdio
```

That container has no passwords and listens on this machine only. Do not use it for real data.

To add it to an MCP client, run `.venv/bin/python -m market_data_mcp.mcp_server` with this folder as the working
directory. Only one server process can open the embedded index at a time.

Tests: `docker exec market-data-db createdb -U postgres market_data_mcp_test`, then
`TEST_DATABASE_URL=postgresql://postgres@127.0.0.1:55432/market_data_mcp_test make lint test`.

## Safety

- The server logs in as a role that has `SELECT` only; the database refuses writes.
- Queries use bound parameters and a pool. Inputs are typed and size-limited, and queries time out after 5 s.
- Filing search quotes passages and generates no text. Weak matches are refused.

## Measured results

45,000 quote and holding records, 10,000 filing passages. Intel Core Ultra 5 225H, Python 3.14, CPU only,
100 calls per data tool.

| Call | P50 | P95 |
| --- | --- | --- |
| `latest_quote` | 1.5 ms | 3.1 ms |
| `portfolio_summary` | 81 ms | 116 ms |
| `portfolio_performance` | 82 ms | 114 ms |
| `search_filings` | about 260 ms | not measured |

Filing search on a question set not used to choose the threshold (`python scripts/eval_filings.py`):
10 of 10 answerable questions answered, 9 of 10 with the right topic first; 8 of 10 unanswerable ones declined.

The threshold (0.56) is halfway between the two score groups of a separate calibration set. A first guess of
0.70 rejected most real questions; its results on the test set had been seen before the threshold was reset.

## Limits

- Two of ten unanswerable questions were answered with unrelated passages. The threshold is not a full
  grounding check.
- Filings are short template sentences in five topics, far easier than real 10-K documents.
- No EDGAR loader. No authentication; stdio only.
- Portfolio tools read every price of every holding; a date filter in SQL would make them faster.
- CI runs lint and tests on Python 3.12; the measured results above come from Python 3.14.

## Database migrations
Flyway (run through Docker) applies `sql/migrations/`. Set `ADMIN_DATABASE_URL`, then `make migrate`. Tests apply the
migrations themselves. Add a change as a new `V2__what_changed.sql`; never edit one that has been applied.
