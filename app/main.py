from pathlib import Path
from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from app.config import settings
from app.database import Base, engine
from app import models  # registers tables
from app.dependencies import require_login
from app.routes import auth_routes, category_routes, expense_routes, view_routes

BASE_DIR = Path(__file__).resolve().parent

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Expense Tracker")
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY, max_age=60 * 60 * 24)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.include_router(view_routes.router)
app.include_router(auth_routes.router)
# the API now requires a logged-in session
app.include_router(category_routes.router, dependencies=[Depends(require_login)])
app.include_router(expense_routes.router, dependencies=[Depends(require_login)])