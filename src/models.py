from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from uuid import UUID, uuid4


class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    amount: float = Field(..., gt=0)
    category: str = Field(..., min_length=1, max_length=50)
    date: date

    @field_validator("category")
    @classmethod
    def normalize_category(cls, v: str) -> str:
        return v.strip().lower()


class Expense(ExpenseCreate):
    id: UUID = Field(default_factory=uuid4)


class ExpenseResponse(BaseModel):
    id: UUID
    title: str
    amount: float
    category: str
    date: date


class TotalResponse(BaseModel):
    total: float
    category: Optional[str] = None
    count: int
