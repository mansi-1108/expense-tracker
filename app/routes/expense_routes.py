from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseOut, CategorySummary
from app.controllers import expense_controller as controller

router = APIRouter(prefix="/expenses", tags=["Expenses"])

@router.post("/", response_model=ExpenseOut, status_code=201)
def create(data: ExpenseCreate, db: Session = Depends(get_db)):
    return controller.create_expense(db, data)

@router.get("/", response_model=list[ExpenseOut])
def list_all(category_id: int | None = None, start_date: date | None = None,
             end_date: date | None = None, skip: int = 0,
             limit: int = Query(50, le=200), db: Session = Depends(get_db)):
    return controller.list_expenses(db, category_id, start_date, end_date, skip, limit)

# must be declared BEFORE /{expense_id}
@router.get("/summary", response_model=list[CategorySummary])
def summary(start_date: date | None = None, end_date: date | None = None,
            db: Session = Depends(get_db)):
    return controller.summary_by_category(db, start_date, end_date)

@router.get("/{expense_id}", response_model=ExpenseOut)
def get_one(expense_id: int, db: Session = Depends(get_db)):
    return controller.get_expense(db, expense_id)

@router.put("/{expense_id}", response_model=ExpenseOut)
def update(expense_id: int, data: ExpenseUpdate, db: Session = Depends(get_db)):
    return controller.update_expense(db, expense_id, data)

@router.delete("/{expense_id}", status_code=204)
def delete(expense_id: int, db: Session = Depends(get_db)):
    controller.delete_expense(db, expense_id)