from types import SimpleNamespace

from market_data_mcp.data.synthetic import companies, filings
from market_data_mcp.rag.guardrails import supported


def test_weak_and_unscored_passages_are_not_sources():
    hits = [SimpleNamespace(score=s) for s in (0.9, 0.2, None)]
    assert supported(hits, 0.5) == hits[:1]


def test_invented_data_is_repeatable_and_unique():
    first = list(filings(2))
    assert first == list(filings(2))
    assert len({f.accession for f in first}) == len(first) == 200
    assert len({t for t, _, _ in companies()}) == 100
