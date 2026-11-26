from datetime import date
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.models import Expense, Category
from app.schemas.expense import ExpenseCreate, ExpenseUpdate

def _get_or_404(db: Session, expense_id: int) -> Expense:
    expense = (db.query(Expense).options(joinedload(Expense.category))
               .filter(Expense.id == expense_id).first())
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense

def _check_category(db: Session, category_id: int):
    if not db.get(Category, category_id):
        raise HTTPException(status_code=400, detail="Invalid category_id")

def create_expense(db: Session, data: ExpenseCreate) -> Expense:
    _check_category(db, data.category_id)
    expense = Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    return _get_or_404(db, expense.id)

def list_expenses(db: Session, category_id: int | None = None,
                  start_date: date | None = None, end_date: date | None = None,
                  skip: int = 0, limit: int = 50):
    q = db.query(Expense).options(joinedload(Expense.category))
    if category_id:
        q = q.filter(Expense.category_id == category_id)
    if start_date:
        q = q.filter(Expense.expense_date >= start_date)
    if end_date:
        q = q.filter(Expense.expense_date <= end_date)
    return q.order_by(Expense.expense_date.desc()).offset(skip).limit(limit).all()

def get_expense(db: Session, expense_id: int) -> Expense:
    return _get_or_404(db, expense_id)

def update_expense(db: Session, expense_id: int, data: ExpenseUpdate) -> Expense:
    expense = _get_or_404(db, expense_id)
    changes = data.model_dump(exclude_unset=True)
    if "category_id" in changes:
        _check_category(db, changes["category_id"])
    for field, value in changes.items():
        setattr(expense, field, value)
    db.commit()
    return _get_or_404(db, expense_id)

def delete_expense(db: Session, expense_id: int):
    expense = _get_or_404(db, expense_id)
    db.delete(expense)
    db.commit()

def summary_by_category(db: Session, start_date: date | None = None, end_date: date | None = None):
    q = (db.query(Category.name.label("category"), func.sum(Expense.amount).label("total"))
         .join(Expense, Expense.category_id == Category.id))
    if start_date:
        q = q.filter(Expense.expense_date >= start_date)
    if end_date:
        q = q.filter(Expense.expense_date <= end_date)
    return q.group_by(Category.id, Category.name).all()