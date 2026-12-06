"""Command line: review-card demo | show CARD.toml [--fetch]."""

from __future__ import annotations

import argparse
from dataclasses import replace
from importlib import resources
from pathlib import Path

from review_card import __version__
from review_card.card import fetch_spending, load, load_query, render, save_query


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="review-card")
    parser.add_argument("--version", action="version", version=f"review-card {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="show the bundled card without spending")
    s = sub.add_parser("show", help="show a card; --fetch adds spending from USAspending")
    s.add_argument("path", type=Path)
    s.add_argument("--fetch", action="store_true")
    s.add_argument("--start", default="2021-10-01")
    s.add_argument("--end", default="2026-09-30")
    s.add_argument("--data", type=Path, help="spending from a file written by `query`")
    q = sub.add_parser("query", help="save a USAspending query with its date to a JSON file")
    q.add_argument("--listing", required=True)
    q.add_argument("--start", required=True)
    q.add_argument("--end", required=True)
    q.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "query":
        print(f"Wrote {save_query(args.listing, args.start, args.end, args.out)}")
        return 0
    if args.command == "show":
        card = load(args.path)
        if args.data:
            spending, queried = load_query(args.data)
            card = replace(card, spending=spending, queried=queried)
        elif args.fetch:
            card = replace(
                card, spending=fetch_spending(card.assistance_listing, args.start, args.end)
            )
        print(render(card))
        return 0
    with resources.as_file(resources.files("review_card").joinpath("examples/mep.toml")) as p:
        card = load(p)
    print("Draft card. Spending is not bundled; run `review-card show <card> --fetch`.")
    print(render(card))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
