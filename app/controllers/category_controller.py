from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import Category
from app.schemas.category import CategoryCreate

def create_category(db: Session, data: CategoryCreate) -> Category:
    if db.query(Category).filter(Category.name == data.name).first():
        raise HTTPException(status_code=400, detail="Category already exists")
    category = Category(name=data.name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

def list_categories(db: Session):
    return db.query(Category).order_by(Category.name).all()