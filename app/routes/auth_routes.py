from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import hash_password, verify_password
from app.routes.view_routes import templates

router = APIRouter(include_in_schema=False)

def _page(request: Request, mode: str, error: str | None = None, status: int = 200):
    return templates.TemplateResponse(
        request, "auth.html", {"mode": mode, "error": error}, status_code=status
    )

def _login_user(request: Request, user: User):
    request.session["user_id"] = user.id
    request.session["username"] = user.username

@router.get("/login")
def login_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/", status_code=303)
    return _page(request, "login")

@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...),
          db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username.strip().lower()).first()
    if not user or not verify_password(password, user.hashed_password):
        return _page(request, "login", "Incorrect username or password", 401)
    _login_user(request, user)
    return RedirectResponse("/", status_code=303)

@router.get("/register")
def register_page(request: Request):
    return _page(request, "register")

@router.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...),
             db: Session = Depends(get_db)):
    username = username.strip().lower()
    if len(username) < 3:
        return _page(request, "register", "Username must be at least 3 characters", 400)
    if len(password) < 6:
        return _page(request, "register", "Password must be at least 6 characters", 400)
    if db.query(User).filter(User.username == username).first():
        return _page(request, "register", "Username already taken", 400)
    user = User(username=username, hashed_password=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    _login_user(request, user)
    return RedirectResponse("/", status_code=303)

@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)