# Smart Expense Tracker API

A lightweight REST API for tracking personal expenses. Built with **Python + FastAPI**.

## Features

- **Add** an expense (`id`, `title`, `amount`, `category`, `date`)
- **View** all expenses
- **Filter** expenses by category (case-insensitive)
- **Calculate** total expenses (overall or by category)
- **Delete** an expense by ID
- OpenAPI / Swagger UI available at `/docs` (bonus)

Data is persisted to a local JSON file (`data/expenses.json`).

## Tech Stack

- Python 3.10+
- FastAPI
- Pydantic v2
- Uvicorn
- Pytest + HTTPX (for tests)

## Project Structure

```
smart-expense-tracker/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── pytest.ini
├── src/
│   ├── __init__.py
│   ├── main.py          # FastAPI application & routes
│   ├── models.py        # Pydantic models
│   └── storage.py       # JSON-backed storage
└── tests/
    └── test_api.py
```

## Installation

```bash
# From the repository root
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Server

```bash
# From the repository root (with virtualenv activated)
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at http://localhost:8000  
Interactive docs (Swagger): http://localhost:8000/docs  
ReDoc: http://localhost:8000/redoc

## Running the Tests

```bash
# From the repository root (with virtualenv activated)
pytest -v
```

## API Endpoints

| Method | Path                  | Description                                      |
|--------|-----------------------|--------------------------------------------------|
| POST   | `/expenses`           | Create a new expense                             |
| GET    | `/expenses`           | List all expenses                                |
| GET    | `/expenses?category=` | Filter by category                               |
| GET    | `/expenses/total`     | Overall total                                    |
| GET    | `/expenses/total?category=` | Total for a specific category              |
| DELETE | `/expenses/{id}`      | Delete an expense by UUID                        |
| GET    | `/health`             | Health check                                     |

### Example: Add an expense

```bash
curl -X POST http://localhost:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Groceries",
    "amount": 45.50,
    "category": "Food",
    "date": "2026-07-15"
  }'
```

### Example: Get total by category

```bash
curl "http://localhost:8000/expenses/total?category=food"
```

## Notes

- Categories are normalized to lowercase on creation.
- Amounts must be > 0.
- IDs are UUIDs generated automatically.
- Storage file is created automatically under `data/`.
