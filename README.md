# Subscription Tracker

Semester project, IT Elective IV: Team Project. A web application that keeps track of your
subscriptions and shows how much they cost per month and per year.

**Team:** Sudenaz Cetinkaya (79730), Salih Efe Ozturk (79732)

**Live application:** https://subscription-tracker-4fx0.onrender.com
(free hosting: the first request after a quiet period can take about a minute). API documentation:
https://subscription-tracker-4fx0.onrender.com/docs

**Repository:** https://github.com/naz79730/subscription-tracker

## Features

- Create, edit, delete and filter subscriptions (monthly or yearly), grouped in categories
- Total cost per month and per year, and monthly cost by category
- Upcoming and overdue payments, "Mark as paid" and payment history

**Technology:** Python 3.11, FastAPI, PostgreSQL, HTML, CSS and JavaScript.

## Architecture

```mermaid
flowchart LR
  U[Web page<br/>HTML, CSS, JavaScript] -->|REST, JSON| A[FastAPI application<br/>Docker on Render]
  A -->|SQL| D[(PostgreSQL<br/>Supabase)]
```

```mermaid
erDiagram
  CATEGORIES ||--o{ SUBSCRIPTIONS : groups
  SUBSCRIPTIONS ||--o{ PAYMENTS : has
  CATEGORIES { int id  text name }
  SUBSCRIPTIONS { int id  text name  numeric price  text billing_cycle  date next_payment  int category_id  bool active }
  PAYMENTS { int id  int subscription_id  numeric amount  date paid_on }
```

The browser only talks to the REST API. The tables are created from `sql/*.sql` when the application starts.

## Screenshot

![Subscription Tracker](docs/application.png)

## Run locally

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/run_local.py    # http://localhost:8000, API docs at /docs
.venv/bin/python -m pytest
```

`run_local.py` starts its own local PostgreSQL. To use another database, set `DATABASE_URL`
and run `uvicorn app.main:app`.

## Deployment

The application runs as a Docker web service (see `Dockerfile`) with two environment variables:
`DATABASE_URL` (PostgreSQL connection string, kept only in the hosting settings) and the optional
`DB_SCHEMA` (schema for the tables when the database is shared).

## REST API

| Method | Path | Description |
|---|---|---|
| GET, POST | `/api/subscriptions` | list (`?category_id=`) and create |
| GET, PUT, DELETE | `/api/subscriptions/{id}` | read, update, delete |
| GET, POST | `/api/categories` | list and create |
| DELETE | `/api/categories/{id}` | delete |
| GET | `/api/summary` | monthly and yearly cost of active subscriptions |
| POST | `/api/subscriptions/{id}/pay` | record a payment at the current price and move `next_payment` one month or one year forward (404 if missing, 409 if inactive) |
| GET | `/api/payments` | payment history, newest first (`?subscription_id=`) |
| GET | `/api/upcoming` | active subscriptions due within `?days=` (1-365, default 30), with an `overdue` flag |
| GET | `/api/spending-by-category` | monthly cost of active subscriptions per category |

Example:

```bash
curl -X POST http://localhost:8000/api/subscriptions -H "Content-Type: application/json" \
  -d '{"name":"Spotify","price":23.99,"billing_cycle":"monthly","next_payment":"2027-01-10"}'

curl -X POST http://localhost:8000/api/subscriptions/1/pay
# {"id":1,"subscription_id":1,"amount":23.99,"paid_on":"2026-12-26","subscription":"Spotify","next_payment":"2027-02-10"}
```

## Team contributions

- Sudenaz (79730): project setup, database schema, categories and subscriptions API, cost summary, web interface, tests, deployment and documentation.
- Salih (79732): payments table, paying a subscription, payment history, upcoming and overdue payments, spending by category, payments part of the web interface (upcoming list, history, CSS bar chart), payment tests.
