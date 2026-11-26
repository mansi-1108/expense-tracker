from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.category import CategoryOut

class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    expense_date: date = Field(default_factory=date.today)
    notes: str | None = None
    category_id: int

class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=150)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    expense_date: date | None = None
    notes: str | None = None
    category_id: int | None = None

class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    amount: Decimal
    expense_date: date
    notes: str | None
    category: CategoryOut

class CategorySummary(BaseModel):
    category: str
    total: Decimal