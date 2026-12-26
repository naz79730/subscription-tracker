# Subscription Tracker

Semester project, IT Elective IV: Team Project. A web application that keeps track of your
subscriptions and shows how much they cost per month and per year.

**Team:** Sudenaz Cetinkaya (79730), Salih Efe Ozturk (79732)

**Technology:** Python 3.11, FastAPI, PostgreSQL, HTML, CSS and JavaScript.

## Run locally

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/run_local.py    # http://localhost:8000, API docs at /docs
.venv/bin/python -m pytest
```

`run_local.py` starts its own local PostgreSQL. To use another database, set `DATABASE_URL`
and run `uvicorn app.main:app`.

## REST API

| Method | Path | Description |
|---|---|---|
| GET, POST | `/api/subscriptions` | list (`?category_id=`) and create |
| GET, PUT, DELETE | `/api/subscriptions/{id}` | read, update, delete |
| GET, POST | `/api/categories` | list and create |
| DELETE | `/api/categories/{id}` | delete |
| GET | `/api/summary` | monthly and yearly cost of active subscriptions |

Example:

```bash
curl -X POST http://localhost:8000/api/subscriptions -H "Content-Type: application/json" \
  -d '{"name":"Spotify","price":23.99,"billing_cycle":"monthly","next_payment":"2027-01-10"}'
```

## Team contributions

- Sudenaz (79730): project setup, database schema, categories and subscriptions API, cost summary, web interface, tests.
