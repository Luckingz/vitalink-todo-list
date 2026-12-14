# Vitalink To-Do List Web App

A multi-user to-do list web application built with **Flask**, **PostgreSQL**, and **SQLAlchemy**, structured for collaborative team development and public HTTPS deployment.

---

## Live Deployment & Submission Deliverables

- **Live URL:** _TBD (deploy `main` to Render / Railway / Fly.io over HTTPS)_
- **Repository:** https://github.com/Luckingz/vitalink-todo-list
- **Test Account (for judges):** _TBD — create after deployment with >= 1 list and a mix of open & done items_
- **Known Issues:** _None recorded yet (scaffold phase on `develop`)_

---

## Tech Stack & Hosting

- **Backend:** Python, Flask 3.1, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-Login, Flask-Bcrypt, Flask-WTF (CSRF), Flask-Limiter
- **Database:** PostgreSQL (`psycopg` v3) in development/production; SQLite in-memory for fast `pytest` runs
- **Frontend:** Jinja2 server-rendered templates + responsive CSS (mobile & desktop)
- **WSGI Server:** Gunicorn (`Procfile` included)

---

## Project Structure

```text
vitalink-todo-list/
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md   # PR checklist targeting develop/main
│   └── workflows/ci.yml           # Automated pytest run on push/PR
├── app/
│   ├── __init__.py                # Flask app factory, extensions, security headers
│   ├── extensions.py              # db, migrate, login_manager, bcrypt, csrf, limiter
│   ├── auth/                      # Bernard: signup, login, logout, session persistence
│   ├── lists/                     # LuckyME!: create, rename, delete, view own lists
│   ├── items/                     # Clem & RiskMarshal: add, edit, toggle done, delete, counts
│   ├── models/                    # Data Lead: User, TodoList, Item, ownership helpers
│   ├── static/                    # Responsive CSS & progressive JS
│   └── templates/                 # base, auth, dashboard, and error templates
├── tests/                         # Kephar Moses (QA) & feature tests
├── config.py                      # Environment configs (development, testing, production)
├── run.py                         # WSGI entrypoint
├── Procfile                       # Gunicorn startup command for cloud hosting
├── requirements.txt               # UTF-8 pinned dependencies
└── .env.example                   # Template environment variables (NEVER commit .env)
```

---

## Team Ownership & Branching Workflow

All feature branches **must** branch off `develop` and target `develop` via Pull Request.
**Do NOT commit or push directly to `main`.** `LuckyME!` reviews and merges feature PRs into `develop`, and merges `develop` into `main` once QA passes.

| Role / Owner | Suggested Branch | Owned Modules | Responsibilities |
|---|---|---|---|
| **LuckyME!** (PR Lead & Lists) | `feature/lists` | `app/lists/`, `dashboard.html` | Create/rename/delete lists (with confirmation), view own lists, review & merge PRs (`feature/*` -> `develop` -> `main`) |
| **Bernard** (Authentication) | `feature/auth` | `app/auth/`, `login.html`, `register.html` | Sign up, log in/out, session persistence across refreshes, login redirect for signed-out users, clear error messages |
| **Clem & RiskMarshal** (Items) | `feature/items` | `app/items/`, item section in `dashboard.html` | Add item, edit text, toggle done/open, visual done styling, delete item, open-item count per list |
| **Data Lead** (`~_`) | `feature/data` | `app/models/`, `migrations/` | PostgreSQL setup, Alembic migrations, server persistence, strict cross-user isolation (403/404 on IDOR attempts) |
| **Kephar Moses** (QA) | `feature/qa-tests` | `tests/` | Automated pytest coverage for Auth, Lists, Items, and Data isolation + end-to-end verification |

See [CONTRIBUTING.md](CONTRIBUTING.md) for step-by-step Git commands.

---

## Running Locally

### 1. Prerequisites
- Python 3.11+
- PostgreSQL installed and running locally
- Git

### 2. Clone & Checkout `develop`
```bash
git clone https://github.com/Luckingz/vitalink-todo-list.git
cd vitalink-todo-list
git checkout develop
```

### 3. Create Virtual Environment & Install Dependencies
```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
```
Edit `.env` and set a random `SECRET_KEY` and your PostgreSQL `DATABASE_URL`:
```env
FLASK_APP=run.py
FLASK_CONFIG=development
SECRET_KEY=<generate-with-secrets-token_hex(32)>
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/vitalink_todo
```

### 5. Initialize the Database
Create the PostgreSQL database (`vitalink_todo`), then initialize/run migrations:
```bash
flask db init      # only once by Data Lead and committed to develop
flask db migrate -m "Initial schema"
flask db upgrade
```

### 6. Run the App
```bash
flask run
```
Visit `http://127.0.0.1:5000`.

### 7. Run Tests
```bash
pytest -v
```

---

## Security & Deployment Guidelines

1. **Passwords:** Always use `User.set_password()` (`bcrypt`); never store plaintext passwords.
2. **Secrets:** Never commit `.env` or API keys. Set `SECRET_KEY`, `DATABASE_URL`, and `FLASK_CONFIG=production` in your hosting provider's environment settings.
3. **HTTPS:** Production enforces `SESSION_COOKIE_SECURE=True` and `ProxyFix` for HTTPS reverse proxies.
4. **Authorization:** Always fetch lists and items via `get_owned_list_or_404` / `get_owned_item_or_404` so users can never read or modify another user's data.
