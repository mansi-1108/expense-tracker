from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryOut
from app.controllers import category_controller as controller

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("/", response_model=CategoryOut, status_code=201)
def create(data: CategoryCreate, db: Session = Depends(get_db)):
    return controller.create_category(db, data)

@router.get("/", response_model=list[CategoryOut])
def list_all(db: Session = Depends(get_db)):
    return controller.list_categories(db)