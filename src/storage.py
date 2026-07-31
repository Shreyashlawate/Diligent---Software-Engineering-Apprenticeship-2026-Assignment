import json
from pathlib import Path
from typing import Dict, List, Optional
from uuid import UUID

from .models import Expense


class ExpenseStorage:
    """Simple JSON-file backed storage for expenses."""

    def __init__(self, file_path: Optional[Path] = None):
        self._file_path = file_path or Path("data/expenses.json")
        self._expenses: Dict[UUID, Expense] = {}
        self._load()

    def _load(self) -> None:
        if self._file_path.exists():
            try:
                data = json.loads(self._file_path.read_text(encoding="utf-8"))
                for item in data:
                    expense = Expense.model_validate(item)
                    self._expenses[expense.id] = expense
            except (json.JSONDecodeError, ValueError):
                self._expenses = {}

    def _save(self) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [e.model_dump(mode="json") for e in self._expenses.values()]
        self._file_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    def add(self, expense: Expense) -> Expense:
        self._expenses[expense.id] = expense
        self._save()
        return expense

    def get_all(self) -> List[Expense]:
        return list(self._expenses.values())

    def get_by_category(self, category: str) -> List[Expense]:
        category = category.strip().lower()
        return [e for e in self._expenses.values() if e.category == category]

    def get(self, expense_id: UUID) -> Optional[Expense]:
        return self._expenses.get(expense_id)

    def delete(self, expense_id: UUID) -> bool:
        if expense_id in self._expenses:
            del self._expenses[expense_id]
            self._save()
            return True
        return False

    def total(self, category: Optional[str] = None) -> tuple[float, int]:
        if category:
            expenses = self.get_by_category(category)
        else:
            expenses = self.get_all()
        total_amount = sum(e.amount for e in expenses)
        return total_amount, len(expenses)

    def clear(self) -> None:
        """Clear all data (useful for tests)."""
        self._expenses = {}
        if self._file_path.exists():
            self._file_path.unlink()
