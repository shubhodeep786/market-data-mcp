"""Scores on both question sets: `python scripts/eval_filings.py`."""

import os
import statistics
import time
from pathlib import Path

import yaml
from qdrant_client import QdrantClient

from market_data_mcp.rag.guardrails import MIN_SCORE
from market_data_mcp.tools.filings import FilingSearch

ROOT = Path(__file__).parents[1]
search = FilingSearch(QdrantClient(path=os.environ.get("QDRANT_PATH", ".qdrant")))

for name in ("calibration", "heldout"):
    answered, cited, declined, times, scores = 0, 0, 0, [], {True: [], False: []}
    questions = yaml.safe_load((ROOT / "config" / "eval" / f"{name}.yml").read_text())
    for question, topic in questions:
        best = search.search(question, "X007", min_score=0)["sources"][0]["score"]
        scores[topic is not None].append(best)
        start = time.perf_counter()
        result = search.search(question, "X007")
        times.append((time.perf_counter() - start) * 1000)
        if topic is None:
            declined += not result["found"]
        elif result["found"]:
            answered += 1
            number = int(result["sources"][0]["citation"].rsplit("-", 1)[1])
            cited += number == ["revenue", "supply chain risk", "cybersecurity",
                                "debt and liquidity", "litigation"].index(topic) + 1
    good, bad = len(scores[True]), len(scores[False])
    print(f"{name} (threshold {MIN_SCORE}): answered {answered}/{good}, right topic first {cited}/{good}, "
          f"declined {declined}/{bad}; median {statistics.median(times):.0f} ms")
    print("  answerable scores", sorted(scores[True]))
    print("  unanswerable scores", sorted(scores[False]))
