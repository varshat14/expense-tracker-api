# Smart Expense Tracker API

A small REST API for tracking personal expenses, built with **FastAPI**. Data is
stored in memory and persisted to a local JSON file (`src/expenses.json`) —
no database required.

## Features

- `POST /expenses` — add an expense (`title`, `amount`, `category`, `date`)
- `GET /expenses` — list all expenses (optionally filter with `?category=`)
- `GET /expenses/{id}` — get a single expense
- `DELETE /expenses/{id}` — delete an expense
- `GET /expenses/totals/summary` — overall total and totals broken down by category
- Interactive API docs auto-generated at `/docs` (Swagger UI) and `/redoc`

## Requirements

- Python 3.10+

## Install

```bash
pip install -r requirements.txt
```

(Optional but recommended: create a virtual environment first —
`python3 -m venv .venv && source .venv/bin/activate`.)

## Run the server

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Interactive docs at
`http://127.0.0.1:8000/docs`.

## Run the tests

```bash
python -m pytest tests/ -v
```

Tests use a temporary, isolated JSON file for storage (via `pytest`'s
`tmp_path` fixture and monkeypatching), so running the test suite never
touches or clears `src/expenses.json`.

## Example usage

```bash
# Add an expense
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-01-15"}'

# List all expenses
curl http://127.0.0.1:8000/expenses

# Filter by category
curl "http://127.0.0.1:8000/expenses?category=Food"

# Totals (overall + by category)
curl http://127.0.0.1:8000/expenses/totals/summary

# Delete an expense
curl -X DELETE http://127.0.0.1:8000/expenses/1
```

## Design notes

- **Validation**: `amount` must be positive; `title`/`category` can't be
  blank; `date` must be a valid `YYYY-MM-DD` date. Invalid input returns
  `422` with details from Pydantic.
- **IDs**: auto-incrementing integers, assigned server-side and never
  reused, even after deletes.
- **Persistence**: every add/delete writes the full expense list to
  `src/expenses.json`. On startup, existing data is loaded back in and the
  id counter resumes from the highest existing id.
- **Route ordering**: `/expenses/totals/summary` is registered before
  `/expenses/{expense_id}` so FastAPI doesn't try to parse `"totals"` as an
  integer id.

## Project structure

```
expense-tracker-api/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── src/
│   ├── main.py        # FastAPI app entrypoint
│   ├── models.py       # Pydantic request/response models
│   ├── storage.py      # In-memory store + JSON persistence
│   ├── routes.py       # API route handlers
│   ├── utils.py         # Small shared helpers
│   └── expenses.json     # Persisted data (starts empty)
├── tests/
│   ├── test_routes.py    # API-level tests (via FastAPI TestClient)
│   └── test_storage.py   # Storage-layer unit tests
└── .gitignore
```
