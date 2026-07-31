"""Integration tests for the FastAPI routes, using an isolated data file."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.main import app
from src import routes


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    """Point the shared route storage at a scratch file and reset it per test."""
    monkeypatch.setattr(routes.storage, "data_file", tmp_path / "expenses_test.json")
    routes.storage.clear()
    yield
    routes.storage.clear()


@pytest.fixture
def client():
    return TestClient(app)


def sample_payload(**overrides):
    payload = {
        "title": "Coffee",
        "amount": 4.5,
        "category": "Food",
        "date": "2026-01-15",
    }
    payload.update(overrides)
    return payload


def test_add_expense_returns_201_with_id(client):
    resp = client.post("/expenses", json=sample_payload())
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 1
    assert body["title"] == "Coffee"
    assert body["amount"] == 4.5


def test_add_expense_rejects_negative_amount(client):
    resp = client.post("/expenses", json=sample_payload(amount=-5))
    assert resp.status_code == 422


def test_add_expense_rejects_blank_title(client):
    resp = client.post("/expenses", json=sample_payload(title="   "))
    assert resp.status_code == 422


def test_add_expense_rejects_invalid_date(client):
    resp = client.post("/expenses", json=sample_payload(date="not-a-date"))
    assert resp.status_code == 422


def test_list_expenses_empty_initially(client):
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_expenses_returns_all(client):
    client.post("/expenses", json=sample_payload(title="Coffee", category="Food"))
    client.post("/expenses", json=sample_payload(title="Bus", category="Transport"))
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_expenses_by_category(client):
    client.post("/expenses", json=sample_payload(title="Coffee", category="Food"))
    client.post("/expenses", json=sample_payload(title="Bus", category="Transport"))
    resp = client.get("/expenses", params={"category": "food"})
    assert resp.status_code == 200
    titles = [e["title"] for e in resp.json()]
    assert titles == ["Coffee"]


def test_get_single_expense(client):
    created = client.post("/expenses", json=sample_payload()).json()
    resp = client.get(f"/expenses/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_single_expense_404_when_missing(client):
    resp = client.get("/expenses/999")
    assert resp.status_code == 404


def test_delete_expense(client):
    created = client.post("/expenses", json=sample_payload()).json()
    resp = client.delete(f"/expenses/{created['id']}")
    assert resp.status_code == 204
    assert client.get(f"/expenses/{created['id']}").status_code == 404


def test_delete_expense_404_when_missing(client):
    resp = client.delete("/expenses/999")
    assert resp.status_code == 404


def test_totals_overall_and_by_category(client):
    client.post("/expenses", json=sample_payload(title="Coffee", amount=4.5, category="Food"))
    client.post("/expenses", json=sample_payload(title="Lunch", amount=10.5, category="Food"))
    client.post("/expenses", json=sample_payload(title="Bus", amount=2.0, category="Transport"))
    resp = client.get("/expenses/totals/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_total"] == 17.0
    by_cat = {c["category"]: c["total"] for c in body["by_category"]}
    assert by_cat == {"Food": 15.0, "Transport": 2.0}


def test_totals_with_no_expenses(client):
    resp = client.get("/expenses/totals/summary")
    assert resp.status_code == 200
    assert resp.json() == {"overall_total": 0.0, "by_category": []}
