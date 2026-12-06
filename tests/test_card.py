from datetime import date
from pathlib import Path

from review_card.card import Card, gaps, parse_spending, render, request_body
from review_card.cli import main


def test_request_body_uses_the_contract_fields() -> None:
    body = request_body("11.611", "2024-10-01", "2025-09-30")
    assert body["group"] == "fiscal_year"
    assert body["filters"]["program_numbers"] == ["11.611"]


def test_parse_spending_response_shape() -> None:
    response = {"results": [{"time_period": {"fiscal_year": "2025"}, "aggregated_amount": 1234.5}]}
    assert parse_spending(response) == {2025: 1234.5}


def test_gaps_name_every_missing_field() -> None:
    card = Card("P", "00.000", None, {"objective": "x"})
    found = gaps(card)
    assert (
        "rationale is empty" in found
        and "no review date" in found
        and "no spending loaded" in found
    )
    full = Card(
        "P",
        "0",
        date(2027, 6, 30),
        {
            k: "x"
            for k in (
                "objective",
                "beneficiaries",
                "rationale",
                "responsible",
                "result_to_judge",
                "comparison",
                "decision_criteria",
            )
        },
        {2025: 1.0},
    )
    assert gaps(full) == []
    assert "Open: none" in render(full)


def test_toml_card_loads(tmp_path: Path) -> None:
    p = tmp_path / "c.toml"
    p.write_text(
        'program = "P"\nassistance_listing = "1.1"\nreview_date = 2027-01-01\n'
        "[spending]\n2025 = 10.0\n"
    )
    from review_card.card import load

    card = load(p)
    assert card.review_date == date(2027, 1, 1) and card.spending == {2025: 10.0}


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "11.611" in capsys.readouterr().out
