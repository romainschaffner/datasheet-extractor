# datasheet-extractor

An assistant that helps a solar installer answer a public tender. It reads the tender's technical specification and a catalogue of solar panel datasheets, checks every requirement, recommends the panels that fit, and flags in green, orange or red what a person still has to verify.

**Status: work in progress.** The first building block is done and tested. The minimal end-to-end version is next.

## The problem

To answer a public tender for a rooftop solar installation, someone reads the technical specification, then goes through dozens of datasheets to find panels that meet every requirement: power, efficiency, dimensions, brand, snow load for a mountain site. It is slow, and one missed requirement can disqualify the offer.

## Why not just ask an LLM?

An LLM, even with every datasheet in its context, gives a plausible recommendation without saying what it actually checked. This assistant checks each requirement with code whenever it can (for example, 20.8% efficiency against 21% required), cites the datasheet passage when it cannot, and marks in red what it could not verify, so the human review focuses on those points. Its reliability is measured on tenders with known answers, against that same LLM working alone with every datasheet in its context.

## How it works

<p align="center">
  <img src="docs/architecture.png" alt="How the assistant works: catalogue, tender, test bench" width="720">
</p>

Purple boxes marked ★ call an AI model. Grey boxes are plain code that can be tested, blue cylinders store data, and yellow boxes involve a person. The diagram source is in [`docs/architecture.mmd`](docs/architecture.mmd) (Mermaid).

**What the colours mean.** Green: the requirement matches a catalogue field, the code compares the value, and that value was extracted with a confidence above a threshold set on the test bench. Orange: the verdict relies on a cited passage, or on a value extracted with low confidence. Red: nothing allows a conclusion, so the verdict is "unknown", which is not the same as "non-compliant". The worst colour in a recommendation sets how much human review it needs.

## Design decisions

Each decision is being written up as an Architecture Decision Record (context, options considered, trade-offs), to be added to `docs/adr/`.

| # | Decision | Status |
|---|---|---|
| 0001 | Fixed catalogue rather than live web search, so results are reproducible | Accepted |
| 0002 | RAG only for requirements outside the catalogue, measured against "everything in context" | Accepted |
| 0003 | A green / orange / red status per requirement, rather than the model's own confidence | Accepted |
| 0004 | SQLite for the catalogue and requirements; the model never writes SQL | Accepted |
| 0005 | Index tool for the RAG (NumPy first, then Chroma or Qdrant on the same bench) | Proposed |
| 0006 | Filter on mandatory requirements, then rank with a score computed in code | Proposed |

## Roadmap

| Step | What it does | Status |
|---|---|---|
| `validate.py` | Cleans raw values ("20,5 %" becomes 20.5), flags missing or out-of-range fields, measures accuracy per field | Done, 21 tests |
| Minimal end-to-end version | One real public tender (municipality of Avrieux, Savoie, 2026: about 18 kWp on a flat roof), 5 datasheets, everything in context, one recommendation | Next |
| Catalogue | About 30 datasheets from 10 to 15 manufacturers, stored with source page, confidence, and model and prompt versions; LLM extraction compared with a rule-based baseline (no LLM) | Planned |
| Statuses and ranking | Green / orange / red per requirement; mandatory requirements filter, code ranks | Planned |
| Test bench | About 10 tenders with known answers; RAG against everything in context with 5, 15 and 30 datasheets | Planned |
| API and Docker | Serve the assistant through a small web API, packaged with Docker | Planned |

## Files

```
src/extractor/validate.py   cleaning, checks and accuracy measurement
tests/test_validate.py      tests for validate.py (example data from fictional brands)
docs/architecture.png       diagram of how the assistant works
docs/architecture.mmd       source of that diagram (Mermaid)
pyproject.toml              makes the code installable as the "extractor" package
requirements.txt            libraries needed
```

## Run the tests

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
pytest
```

## How this is built

AI coding assistants help with boilerplate. The design decisions, data schema, metrics and status rules are my own, and I review every line before it is committed.
