"""Simple JSON-file-backed storage for expenses.

Keeps all expenses in memory (a dict keyed by id) and persists to a JSON
file on every mutation. No database required, per assignment spec.
"""
import json
import threading
from pathlib import Path
from typing import Optional

from .models import Expense, ExpenseCreate

DEFAULT_DATA_FILE = Path(__file__).parent / "expenses.json"


class ExpenseStorage:
    """Thread-safe in-memory store with JSON file persistence."""

    def __init__(self, data_file: Path = DEFAULT_DATA_FILE):
        self.data_file = Path(data_file)
        self._lock = threading.Lock()
        self._expenses: dict[int, Expense] = {}
        self._next_id = 1
        self._load()

    # -- persistence -------------------------------------------------
    def _load(self) -> None:
        if not self.data_file.exists():
            self._save()  # create an empty file so it always exists
            return
        try:
            raw = json.loads(self.data_file.read_text() or "[]")
        except json.JSONDecodeError:
            raw = []
        for item in raw:
            expense = Expense(**item)
            self._expenses[expense.id] = expense
        self._next_id = (max(self._expenses.keys(), default=0)) + 1

    def _save(self) -> None:
        data = [e.model_dump(mode="json") for e in self._expenses.values()]
        self.data_file.write_text(json.dumps(data, indent=2, default=str))

    # -- CRUD ----------------------------------------------------------
    def add(self, payload: ExpenseCreate) -> Expense:
        with self._lock:
            expense = Expense(id=self._next_id, **payload.model_dump())
            self._expenses[expense.id] = expense
            self._next_id += 1
            self._save()
            return expense

    def list_all(self, category: Optional[str] = None) -> list[Expense]:
        expenses = list(self._expenses.values())
        if category is not None:
            expenses = [
                e for e in expenses if e.category.lower() == category.lower()
            ]
        return sorted(expenses, key=lambda e: e.id)

    def get(self, expense_id: int) -> Optional[Expense]:
        return self._expenses.get(expense_id)

    def delete(self, expense_id: int) -> bool:
        with self._lock:
            if expense_id not in self._expenses:
                return False
            del self._expenses[expense_id]
            self._save()
            return True

    def totals(self) -> tuple[float, dict[str, float]]:
        overall = 0.0
        by_category: dict[str, float] = {}
        for e in self._expenses.values():
            overall += e.amount
            by_category[e.category] = by_category.get(e.category, 0.0) + e.amount
        return round(overall, 2), {k: round(v, 2) for k, v in by_category.items()}

    def clear(self) -> None:
        """Used by tests to reset state."""
        with self._lock:
            self._expenses.clear()
            self._next_id = 1
            self._save()
