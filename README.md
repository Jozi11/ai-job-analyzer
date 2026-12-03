# AI Job Analyzer

An application that analyzes job ads and, in later stages, compares them with a CV to produce a transparent matching score and a skill gap analysis.

**Status:** work in progress. The backend foundation and a rule-based job parser are in place; LLM extraction and matching are planned.

## Current features

- REST API built with FastAPI and Pydantic
- Rule-based job ad parser (title, required skills, years of experience), handles English and simple German phrases
- Jobs are stored in SQLite via SQLAlchemy
- Automated tests with pytest

## Evaluation

The rule-based parser is evaluated on hand-written job ads (see `data/eval/LABELING.md`). The parser is frozen at the git tag `parser-baseline-v2`. (The earlier tag `parser-baseline` predates the title rule for gender suffixes; the dev title accuracy there is 8/10.), which serves as the baseline for the later LLM comparison.

| Split | Ads | Skill precision | Skill recall | Title | Experience years |
|-------|-----|-----------------|--------------|-------|------------------|
| dev   | 10  | 23/23 (1.00)    | 23/38 (0.61) | 10/10 | 10/10            |
| test  | 20  | 38/39 (0.97)    | 38/90 (0.42) | 20/20 | 16/20 (0.80)     |

Run it with `python -m scripts.evaluate_parser`.

How to read this:
- The parser only knows a fixed list of 20 skills. All 52 missed skills in the test set are outside that list, so recall measures vocabulary coverage, not the quality of the rules. Skills the parser knows are found reliably.
- The dev set was used to build the rules; the test set was not. The gap in recall (0.61 vs 0.42) shows how optimistic the dev numbers are.
- The test set has 10 distinct ads (each written in English and German), so the numbers are rough. English and German recall are identical (19/45 each).

Known limitations:
- Skills outside the alias list are never found.
- Matching is context-free: "data science team" is read as the skill `Data Science`.
- "No experience required" and "no statement" cannot be told apart; the parser returns `null` for both (4 of the 4 test errors on experience).

## Planned

- CV parser
- LLM-based extraction into a structured schema
- Weighted matching score and skill gap analysis
- Evaluation of the extraction (precision, recall, F1) on a labeled test set, comparing the rule-based parser with the LLM
- Streamlit frontend, Docker, PostgreSQL

## Getting started

Requires Python 3.12.

```powershell
git clone https://github.com/Jozi11/ai-job-analyzer.git
cd ai-job-analyzer
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run the API:

```powershell
python -m uvicorn app.main:app --reload
```

Interactive documentation: http://127.0.0.1:8000/docs

Run the tests:

```powershell
python -m pytest -v
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/jobs` | Store a job |
| GET | `/jobs` | List stored jobs |
| POST | `/jobs/parse` | Parse raw job ad text into structured data (does not store it) |

## Project structure

```text
app/
  api/        (reserved for routers)
  models/     Pydantic models and database table models
  services/   job parser and job storage logic
  database.py SQLAlchemy engine and session setup
  main.py     FastAPI application
tests/        pytest tests
```

## Known limitations

- The parser recognizes only a fixed set of skills and assumes the title is the first line of the text
