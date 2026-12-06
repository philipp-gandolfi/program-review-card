# program-review-card

[![tests](https://github.com/philipp-gandolfi/program-review-card/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/program-review-card/actions/workflows/tests.yml)

**Before a support program starts or grows, someone should be able to say what it is for, who benefits, what it costs, what result would justify it and when to decide again. program-review-card puts those fields on one card, pulls the program's spending by fiscal year from USAspending, and lists what is still missing.**

Independent open-source project. Not affiliated with or endorsed by NIST, the Treasury or USAspending.gov. The bundled card is a draft for illustration, not an evaluation of the program.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/program-review-card?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `review-card demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/program-review-card
cd program-review-card
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
review-card demo
```

## What you will see

```text
Draft card. Spending is not bundled; run `review-card show <card> --fetch`.
REVIEW CARD: Hollings Manufacturing Extension Partnership (MEP) (Assistance Listing 11.611)
  Objective           Help smaller U.S. manufacturers become more competitive and productive through extension centers in every state.
  Beneficiaries       Small and medium-sized U.S. manufacturers served by the MEP centers.
  Rationale           (empty)
  Responsible         NIST, with the MEP centers under cooperative agreements.
  Result to judge     (empty)
  Comparison          (empty)
  Decision criteria   (empty)
  Review date         2027-09-30 (proposed by the card's author, not set by NIST)
  Open: rationale is empty; result to judge is empty; comparison is empty; decision criteria is empty; no spending loaded
```

## The problem

Public support often starts with an announcement and continues by default. A review needs the objective, the beneficiaries, the case for public action, the costs, a responsible office, the result to judge, a credible comparison, a review date and the rule for continuing, redesigning or stopping. Most programs have some of these written down, rarely all in one place.

## What it does

- A card is a short TOML file with those fields and the program's Assistance Listing number.
- `review-card show card.toml --fetch` asks USAspending's `spending_over_time` endpoint for prime-award obligations by fiscal year under that Assistance Listing number and prints them on the card.
- Every empty field and a missing review date are listed as open items, so the gaps are visible instead of implied.

The bundled draft card is for the Hollings Manufacturing Extension Partnership (Assistance Listing 11.611): its objective and beneficiaries paraphrase the program's own description, and the evaluative fields are left open for a reviewer.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The demo prints no spending because the network call is not bundled; run `--fetch`. Obligations are not outlays, and prime awards do not show how centers spend their funds. A card collects the questions; answering them needs evidence the card does not contain.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/program-review-card`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
