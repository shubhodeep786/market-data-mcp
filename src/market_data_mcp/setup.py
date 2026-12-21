"""Load the database and build the filing index: `python -m market_data_mcp.setup`."""

import os

from qdrant_client import QdrantClient

from .data.load import load
from .data.synthetic import filings
from .migrate import migrate
from .settings import api_key as secret
from .tools.filings import FilingSearch

if __name__ == "__main__":
    admin = secret("ADMIN_DATABASE_URL").reveal()
    migrate(admin)
    counts = load(admin)
    print(counts, "records:", counts["quotes"] + counts["holdings"], flush=True)
    passages = list(filings())
    FilingSearch(QdrantClient(path=os.environ.get("QDRANT_PATH", ".qdrant"))).build(passages)
    print("filing passages:", len(passages))
