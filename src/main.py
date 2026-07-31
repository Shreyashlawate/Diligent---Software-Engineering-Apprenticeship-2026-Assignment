from typing import List, Optional
from uuid import UUID

from fastapi import FastAPI, HTTPException, Query, status

from .models import Expense, ExpenseCreate, ExpenseResponse, TotalResponse
from .storage import ExpenseStorage

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A simple REST API to manage personal expenses.",
    version="1.0.0",
)

storage = ExpenseStorage()


@app.post(
    "/expenses",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new expense",
)
def add_expense(payload: ExpenseCreate) -> Expense:
    expense = Expense(**payload.model_dump())
    return storage.add(expense)


@app.get(
    "/expenses",
    response_model=List[ExpenseResponse],
    summary="List all expenses (optionally filtered by category)",
)
def list_expenses(
    category: Optional[str] = Query(None, description="Filter by category (case-insensitive)"),
) -> List[Expense]:
    if category:
        return storage.get_by_category(category)
    return storage.get_all()


@app.get(
    "/expenses/total",
    response_model=TotalResponse,
    summary="Calculate total expenses (overall or by category)",
)
def get_total(
    category: Optional[str] = Query(None, description="Category to sum (case-insensitive)"),
) -> TotalResponse:
    total_amount, count = storage.total(category)
    return TotalResponse(total=round(total_amount, 2), category=category, count=count)


@app.delete(
    "/expenses/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an expense by ID",
)
def delete_expense(expense_id: UUID) -> None:
    if not storage.delete(expense_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found",
        )


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "ok"}
