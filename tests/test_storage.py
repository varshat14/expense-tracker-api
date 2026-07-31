"""Unit tests for src.storage.ExpenseStorage, isolated from the real data file."""
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.models import ExpenseCreate
from src.storage import ExpenseStorage


@pytest.fixture
def storage(tmp_path):
    """A fresh ExpenseStorage backed by a temporary JSON file per test."""
    return ExpenseStorage(data_file=tmp_path / "expenses_test.json")


def make_expense(title="Coffee", amount=4.5, category="Food", d=date(2026, 1, 1)):
    return ExpenseCreate(title=title, amount=amount, category=category, date=d)


def test_add_assigns_incrementing_ids(storage):
    e1 = storage.add(make_expense(title="Coffee"))
    e2 = storage.add(make_expense(title="Tea"))
    assert e1.id == 1
    assert e2.id == 2


def test_add_persists_to_file(storage):
    storage.add(make_expense())
    assert storage.data_file.exists()
    reloaded = ExpenseStorage(data_file=storage.data_file)
    assert len(reloaded.list_all()) == 1


def test_list_all_returns_all_expenses(storage):
    storage.add(make_expense(title="Coffee", category="Food"))
    storage.add(make_expense(title="Bus", category="Transport"))
    assert len(storage.list_all()) == 2


def test_list_all_filters_by_category_case_insensitive(storage):
    storage.add(make_expense(title="Coffee", category="Food"))
    storage.add(make_expense(title="Bus", category="Transport"))
    result = storage.list_all(category="food")
    assert len(result) == 1
    assert result[0].title == "Coffee"


def test_get_returns_none_for_missing_id(storage):
    assert storage.get(999) is None


def test_delete_removes_expense_and_returns_true(storage):
    e = storage.add(make_expense())
    assert storage.delete(e.id) is True
    assert storage.get(e.id) is None


def test_delete_returns_false_for_missing_id(storage):
    assert storage.delete(999) is False


def test_totals_overall_and_by_category(storage):
    storage.add(make_expense(title="Coffee", amount=4.5, category="Food"))
    storage.add(make_expense(title="Lunch", amount=10.5, category="Food"))
    storage.add(make_expense(title="Bus", amount=2.0, category="Transport"))
    overall, by_category = storage.totals()
    assert overall == 17.0
    assert by_category == {"Food": 15.0, "Transport": 2.0}


def test_totals_with_no_expenses(storage):
    overall, by_category = storage.totals()
    assert overall == 0.0
    assert by_category == {}


def test_ids_are_not_reused_after_delete(storage):
    e1 = storage.add(make_expense(title="A"))
    storage.delete(e1.id)
    e2 = storage.add(make_expense(title="B"))
    assert e2.id == 2  # not reused as 1
