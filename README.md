# Expense Tracker

Expense tracker web app built with FastAPI, SQLAlchemy (SQL database) and the MVC pattern, with login and a simple dashboard UI.

## Features
- Register / login / logout (session cookie, bcrypt password hashing)
- Add, edit, delete expenses
- Categories, filters by category and date
- Spending summary chart

## Project structure
- `app/models` - database tables (Model)
- `app/schemas` - request/response shapes
- `app/controllers` - business logic
- `app/routes` - API and page routes
- `app/templates`, `app/static` - UI (View)

## Setup
```bash
git clone <your-repo-url>
cd expense_tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env     # then edit SECRET_KEY
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and register an account.

Generate a secret key with:
`python -c "import secrets; print(secrets.token_hex(32))"`