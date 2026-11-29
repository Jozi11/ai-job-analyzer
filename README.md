# AI Job Analyzer

An application that analyzes job ads and, in later stages, compares them with a CV to produce a transparent matching score and a skill gap analysis.

**Status:** work in progress. The backend foundation and a rule-based job parser are in place; LLM extraction and matching are planned.

## Current features

- REST API built with FastAPI and Pydantic
- Rule-based job ad parser (title, required skills, years of experience), handles English and simple German phrases
- Jobs are stored in SQLite via SQLAlchemy
- Automated tests with pytest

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
- Tests currently share the same SQLite file as the running app