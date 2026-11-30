# datasheet-extractor

Reads the PDF datasheet of a solar panel and pulls out its key specs (power, efficiency, voltage, size, weight, warranty...) as clean JSON, using an LLM. Then it checks the values and measures how accurate the extraction is, field by field, against specs labelled by hand.

**Status: work in progress.** 

## Roadmap

| Step | What it does | Status |
|---|---|---|
| P1 · `validate.py` | Cleans raw values ("20,5 %" → 20.5), flags missing or out-of-range fields, measures accuracy per field | Done, 21 tests |
| P2 · `io_utils.py` | Reads and writes extraction results as JSON files | Next |
| P3 · `schema.py` | Defines the expected output format for one panel | Next +1 |
| P4 · `llm.py` | Sends the datasheet text to the LLM and gets the specs back | Next +2 |
| P5 · `api.py` | Exposes the extraction through a small web API | Next +3 |
| Assembly | Full chain PDF → specs on 10 real public datasheets, accuracy table, comparison with a no-LLM baseline | Next +4 |
| Later | Questions about the datasheets (RAG), vector database, an agent that recommends panels | Next +5 |

## Files

```
src/extractor/validate.py   cleaning, checks and accuracy measurement
tests/test_validate.py      tests for validate.py (example data from fictional brands)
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
