.PHONY: setup lint test migrate

setup:
	python3 -m venv .venv
	.venv/bin/pip install -e ".[dev]"

lint:
	.venv/bin/ruff check .

test:
	.venv/bin/pytest -q

# Needs Docker. Reads ADMIN_DATABASE_URL from the environment or .env.
migrate:
	.venv/bin/python -m market_data_mcp.migrate
