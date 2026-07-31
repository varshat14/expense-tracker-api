"""API routes for the Expense Tracker."""
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from .models import CategoryTotal, Expense, ExpenseCreate, TotalsResponse
from .storage import ExpenseStorage

router = APIRouter()
storage = ExpenseStorage()


@router.post("/expenses", response_model=Expense, status_code=201)
def add_expense(payload: ExpenseCreate) -> Expense:
    """Add a new expense."""
    return storage.add(payload)


@router.get("/expenses", response_model=list[Expense])
def list_expenses(
    category: Optional[str] = Query(
        None, description="Filter expenses by category (case-insensitive)"
    )
) -> list[Expense]:
    """List all expenses, optionally filtered by category."""
    return storage.list_all(category=category)


# NOTE: this must be registered before /expenses/{expense_id} — otherwise
# FastAPI would try to parse the literal path segment "totals" as an int id.
@router.get("/expenses/totals/summary", response_model=TotalsResponse)
def get_totals() -> TotalsResponse:
    """Calculate total expenses overall and broken down by category."""
    overall, by_category = storage.totals()
    return TotalsResponse(
        overall_total=overall,
        by_category=[
            CategoryTotal(category=cat, total=total)
            for cat, total in sorted(by_category.items())
        ],
    )


@router.get("/expenses/{expense_id}", response_model=Expense)
def get_expense(expense_id: int) -> Expense:
    """Get a single expense by id."""
    expense = storage.get(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int) -> None:
    """Delete an expense by id."""
    deleted = storage.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")
