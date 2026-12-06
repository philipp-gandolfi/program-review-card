"""The published MEP card is what the code prints from the saved, dated USAspending query."""

from pathlib import Path

import pytest

from review_card.cli import main

ROOT = Path(__file__).parents[1]
QUERY = ROOT / "data/usaspending_11.611_fy2008_fy2026.json"


@pytest.mark.skipif(not QUERY.exists(), reason="query file not present")
def test_card_from_the_saved_query(capsys: pytest.CaptureFixture[str]) -> None:
    card = ROOT / "src/review_card/examples/mep.toml"
    assert main(["show", str(card), "--data", str(QUERY)]) == 0
    out = capsys.readouterr().out
    assert out == (ROOT / "results/mep_card.txt").read_text()
    assert "queried 2026-12-06" in out and "FY2008" in out and "FY2026" in out
