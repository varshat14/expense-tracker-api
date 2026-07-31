# AI Development Notes

## Overview
This Smart Expense Tracker API was developed with AI assistance (Claude, by Anthropic) to build a REST API for tracking personal expenses using FastAPI and Python 3.10+.

## AI Usage

### What AI Generated
1. **Project Structure**: Modular architecture with separation of concerns (`models.py`, `storage.py`, `routes.py`, `utils.py`, `main.py`)
2. **Pydantic Models**: Request/response validation models with custom validators for blank-string checks
3. **Storage Layer**: JSON file handling with load/save, an in-memory dict keyed by id, and a `threading.Lock` around writes
4. **API Routes**: RESTful endpoints (add, list, filter, get one, delete, totals) with proper HTTP status codes
5. **Test Suite**: pytest tests covering the storage layer and the API layer, including error/edge cases
6. **Documentation**: README with install/run/test instructions and usage examples

### AI-Generated Code Highlights
- **Auto-incrementing integer IDs**: assigned server-side (`self._next_id`), never reused even after a delete
- **Float amounts**: `amount: float` with a `gt=0` constraint in the Pydantic model, so zero/negative amounts are rejected at the validation layer
- **Custom Validators**: Pydantic `@field_validator` on `title`/`category` to strip whitespace and reject blank values
- **Type Hints**: type annotations throughout the codebase
- **Error Handling**: `HTTPException(404)` for missing expenses, and FastAPI's built-in `422` validation errors for bad input — no catch-all exception handler was added
- **Route-ordering fix**: `/expenses/totals/summary` had to be registered *before* `/expenses/{expense_id}`, otherwise FastAPI tried to parse the literal string `"totals"` as an integer id and returned a 422. This was only caught by running the server and hitting the endpoint, not by reading the code.

## Manual Verification & Testing

### What Was Manually Verified
1. ✅ **API Functionality**: All endpoints tested using Swagger UI (`/docs`) — add, list, filter, get one, delete, totals
2. ✅ **Validation Logic**: Confirmed negative amounts and blank titles/categories are rejected with 422
3. ✅ **Error Cases**: Tested invalid/malformed dates and requests for non-existent ids (404)
4. ✅ **File Persistence**: Verified `expenses.json` is created, updated on add/delete, and correctly reloaded (including id counter) after restarting the server
5. ✅ **Test Coverage**: Ran the full pytest suite — 23/23 tests passing
6. ✅ **Category Filtering**: Confirmed filtering by category is case-insensitive
7. ✅ **Summary Calculations**: Verified overall total and per-category totals are accurate against manually-entered test data

### Known Limitations (not addressed in this version)
- **Amounts use `float`, not `Decimal`**: fine for this scope, but `float` can introduce small rounding errors in money math over many operations. A `Decimal`-based version would be a reasonable next step for a production system.
- **IDs are integers, not UUIDs**: simpler to reason about and test, but means ids are guessable/sequential, which wouldn't be ideal for a multi-user or public-facing system.
- No authentication, no concurrency testing beyond the basic lock, no pagination on `GET /expenses`.

## AI Suggestions Considered but Not Used
- **SQLite instead of a JSON file** — the assignment explicitly allows in-memory/JSON storage, so the simpler option was kept.
- **A global catch-all exception handler** — skipped in favor of relying on FastAPI's validation errors and explicit `HTTPException`s, since a catch-all can hide bugs during development.
- **`Decimal` for amounts and `uuid4()` for ids** — genuinely good suggestions for a more production-grade version, but not implemented here; see Known Limitations above.
