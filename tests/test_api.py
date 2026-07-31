import json
from datetime import date
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.storage import ExpenseStorage
from src.models import Expense


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Provide a TestClient with isolated temporary storage."""
    storage_file = tmp_path / "expenses.json"
    test_storage = ExpenseStorage(file_path=storage_file)

    # Replace the global storage used by the app
    import src.main as main_module
    monkeypatch.setattr(main_module, "storage", test_storage)

    with TestClient(app) as c:
        yield c


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_add_expense(client):
    payload = {
        "title": "Groceries",
        "amount": 45.50,
        "category": "Food",
        "date": "2026-07-15",
    }
    response = client.post("/expenses", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Groceries"
    assert data["amount"] == 45.50
    assert data["category"] == "food"  # normalized
    assert data["date"] == "2026-07-15"
    assert "id" in data


def test_add_expense_validation(client):
    # Missing title
    response = client.post(
        "/expenses",
        json={"amount": 10, "category": "misc", "date": "2026-01-01"},
    )
    assert response.status_code == 422

    # Negative amount
    response = client.post(
        "/expenses",
        json={"title": "Bad", "amount": -5, "category": "misc", "date": "2026-01-01"},
    )
    assert response.status_code == 422


def test_list_all_expenses(client):
    # Empty initially
    response = client.get("/expenses")
    assert response.status_code == 200
    assert response.json() == []

    # Add two
    client.post(
        "/expenses",
        json={"title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"},
    )
    client.post(
        "/expenses",
        json={"title": "Bus ticket", "amount": 2.0, "category": "Transport", "date": "2026-07-02"},
    )

    response = client.get("/expenses")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    titles = {e["title"] for e in data}
    assert titles == {"Coffee", "Bus ticket"}


def test_filter_by_category(client):
    client.post(
        "/expenses",
        json={"title": "Lunch", "amount": 12.0, "category": "Food", "date": "2026-07-10"},
    )
    client.post(
        "/expenses",
        json={"title": "Uber", "amount": 18.5, "category": "Transport", "date": "2026-07-11"},
    )
    client.post(
        "/expenses",
        json={"title": "Dinner", "amount": 30.0, "category": "Food", "date": "2026-07-12"},
    )

    response = client.get("/expenses", params={"category": "food"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(e["category"] == "food" for e in data)

    # Case-insensitive
    response = client.get("/expenses", params={"category": "FOOD"})
    assert len(response.json()) == 2


def test_total_overall(client):
    client.post(
        "/expenses",
        json={"title": "A", "amount": 10.0, "category": "x", "date": "2026-01-01"},
    )
    client.post(
        "/expenses",
        json={"title": "B", "amount": 25.5, "category": "y", "date": "2026-01-02"},
    )

    response = client.get("/expenses/total")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 35.5
    assert data["count"] == 2
    assert data["category"] is None


def test_total_by_category(client):
    client.post(
        "/expenses",
        json={"title": "A", "amount": 10.0, "category": "food", "date": "2026-01-01"},
    )
    client.post(
        "/expenses",
        json={"title": "B", "amount": 20.0, "category": "food", "date": "2026-01-02"},
    )
    client.post(
        "/expenses",
        json={"title": "C", "amount": 5.0, "category": "transport", "date": "2026-01-03"},
    )

    response = client.get("/expenses/total", params={"category": "food"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 30.0
    assert data["count"] == 2
    assert data["category"] == "food"

    response = client.get("/expenses/total", params={"category": "missing"})
    assert response.json()["total"] == 0.0
    assert response.json()["count"] == 0


def test_delete_expense(client):
    resp = client.post(
        "/expenses",
        json={"title": "To delete", "amount": 9.99, "category": "misc", "date": "2026-07-20"},
    )
    expense_id = resp.json()["id"]

    # Delete
    response = client.delete(f"/expenses/{expense_id}")
    assert response.status_code == 204

    # Verify gone
    response = client.get("/expenses")
    assert response.json() == []

    # Delete again -> 404
    response = client.delete(f"/expenses/{expense_id}")
    assert response.status_code == 404


def test_delete_nonexistent(client):
    fake_id = str(uuid4())
    response = client.delete(f"/expenses/{fake_id}")
    assert response.status_code == 404
