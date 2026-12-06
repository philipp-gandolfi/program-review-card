"""The review card: what a program is for, what it costs, and when to decide again.

Spending comes from USAspending's spending_over_time endpoint (prime awards, grouped by fiscal
year, filtered by Assistance Listing number). The other fields are written by whoever reviews
the program; the card shows which ones are still empty.
"""

from __future__ import annotations

import json
import tomllib
import urllib.request
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

API = "https://api.usaspending.gov/api/v2/search/spending_over_time/"
FIELDS = [
    "objective",
    "beneficiaries",
    "rationale",
    "responsible",
    "result_to_judge",
    "comparison",
    "decision_criteria",
]


@dataclass(frozen=True)
class Card:
    program: str
    assistance_listing: str
    review_date: date | None
    text: dict[str, str] = field(default_factory=dict)
    spending: dict[int, float] = field(default_factory=dict)  # fiscal year -> obligations
    review_note: str = ""  # who set the review date, e.g. proposed by the card's author
    queried: str = ""  # UTC date of the USAspending query behind `spending`


def request_body(listing: str, start: str, end: str) -> dict[str, Any]:
    return {
        "group": "fiscal_year",
        "filters": {
            "program_numbers": [listing],
            "time_period": [{"start_date": start, "end_date": end}],
        },
    }


def parse_spending(response: dict[str, Any]) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in response.get("results", []):
        year = int(row["time_period"]["fiscal_year"])
        out[year] = float(row.get("aggregated_amount") or 0.0)
    return out


def fetch_spending(listing: str, start: str, end: str) -> dict[int, float]:  # pragma: no cover
    body = json.dumps(request_body(listing, start, end)).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return parse_spending(json.load(response))


def save_query(listing: str, start: str, end: str, path: Path) -> Path:  # pragma: no cover
    """Run the query and keep request, response and UTC date together in one JSON file."""
    from datetime import UTC, datetime

    body = request_body(listing, start, end)
    req = urllib.request.Request(
        API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as response:
        answer = json.load(response)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "queried_utc": datetime.now(UTC).strftime("%Y-%m-%d"),
        "endpoint": API,
        "request": body,
        "response": answer,
    }
    path.write_text(json.dumps(record, indent=1) + "\n")
    return path


def load_query(path: Path) -> tuple[dict[int, float], str]:
    """Spending by fiscal year and the query date from a file written by save_query."""
    record: dict[str, Any] = json.loads(path.read_text())
    return parse_spending(record["response"]), str(record["queried_utc"])


def load(path: Path) -> Card:
    data: dict[str, Any] = tomllib.loads(path.read_text())
    review = data.get("review_date")
    return Card(
        program=data["program"],
        assistance_listing=data["assistance_listing"],
        review_date=review if isinstance(review, date) else None,
        text={k: str(data.get(k, "")).strip() for k in FIELDS},
        spending={int(k): float(v) for k, v in data.get("spending", {}).items()},
        review_note=str(data.get("review_note", "")).strip(),
    )


def gaps(card: Card) -> list[str]:
    missing = [f"{k.replace('_', ' ')} is empty" for k in FIELDS if not card.text.get(k)]
    if card.review_date is None:
        missing.append("no review date")
    if not card.spending:
        missing.append("no spending loaded")
    return missing


def render(card: Card) -> str:
    lines = [f"REVIEW CARD: {card.program} (Assistance Listing {card.assistance_listing})"]
    for k in FIELDS:
        lines.append(f"  {k.replace('_', ' ').capitalize():<20}{card.text.get(k) or '(empty)'}")
    note = f" ({card.review_note})" if card.review_note and card.review_date else ""
    lines.append(f"  {'Review date':<20}{card.review_date or '(none)'}{note}")
    if card.spending:
        when = f", queried {card.queried}" if card.queried else ""
        lines.append(f"  Obligations by fiscal year (USAspending, prime awards{when}):")
        lines += [f"    FY{y}  ${v:,.0f}" for y, v in sorted(card.spending.items())]
    open_items = gaps(card)
    lines.append(f"  Open: {'; '.join(open_items) if open_items else 'none'}")
    return "\n".join(lines)
