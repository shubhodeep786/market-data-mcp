"""Invented companies, prices, portfolios and filing passages. Same seed, same data."""

import random
from dataclasses import dataclass
from datetime import date, timedelta

SECTORS = ["Technology", "Energy", "Health", "Finance", "Industrials"]
FIRST = ["Alder", "Basalt", "Cinder", "Dune", "Ember", "Fjord", "Garnet", "Harbor", "Ivory", "Juniper"]
SECOND = ["Analytics", "Dynamics", "Foods", "Freight", "Labs", "Materials", "Networks", "Power", "Systems", "Trust"]
TOPICS = {
    "revenue": "Revenue for the period was {a} million dollars, a change of {b} percent from the prior year.",
    "supply chain risk": "We depend on {a} suppliers for critical parts; a disruption could delay shipments by {b} weeks.",
    "cybersecurity": "We recorded {a} security incidents and spent {b} million dollars protecting our systems.",
    "debt and liquidity": "Total debt stood at {a} million dollars with {b} million available under the credit facility.",
    "litigation": "We are party to {a} lawsuits and have set aside {b} million dollars for possible settlements.",
}


@dataclass(frozen=True)
class Filing:
    accession: str
    ticker: str
    company: str
    year: int
    quarter: int
    topic: str
    text: str


def companies(count: int = 100) -> list[tuple[str, str, str]]:
    names = [f"{a} {b}" for a in FIRST for b in SECOND]
    return [(f"X{i:03d}", names[i - 1], SECTORS[i % len(SECTORS)]) for i in range(1, count + 1)]


def quotes(tickers: list[str], days: int = 400, seed: int = 7):
    rng = random.Random(seed)
    calendar, day = [], date(2024, 1, 1)
    while len(calendar) < days:
        if day.weekday() < 5:
            calendar.append(day)
        day += timedelta(days=1)
    for ticker in tickers:
        price = rng.uniform(20, 400)
        for when in calendar:
            price = max(1.0, price * (1 + rng.gauss(0, 0.015)))
            yield ticker, when, round(price, 2), rng.randint(1_000, 5_000_000)


def holdings(tickers: list[str], portfolios: int = 100, each: int = 50, seed: int = 11):
    rng = random.Random(seed)
    for portfolio in range(1, portfolios + 1):
        for ticker in rng.sample(tickers, min(each, len(tickers))):
            yield portfolio, ticker, rng.randint(1, 2000)


def filings(count: int = 100, years: int = 5, seed: int = 13):
    rng = random.Random(seed)
    for ticker, company, _ in companies(count):
        for year in range(2021, 2021 + years):
            for quarter in range(1, 5):
                for number, (topic, template) in enumerate(TOPICS.items(), 1):
                    body = template.format(a=rng.randint(2, 900), b=rng.randint(1, 40))
                    yield Filing(
                        f"INV-{ticker}-{year}Q{quarter}-{number}", ticker, company, year, quarter, topic,
                        f"{company} ({ticker}), {year} quarter {quarter}, {topic}. {body}",
                    )
