# Vitalink To-Do

A multi-user to-do list web app with accounts. Users sign up, create lists, add items and tick them off; everything is stored on the server so it follows them across browsers and devices.

- **Live URL:** https://vitalink-todo-list-ojju.vercel.app/
- **Repository:** https://github.com/Luckingz/vitalink-todo-list
- **Test account (for judges):**
  - Email: `<TEST_ACCOUNT_EMAIL>`
  - Username: `<TEST_ACCOUNT_USERNAME>`
  - Password: `<TEST_ACCOUNT_PASSWORD>`
  - The account has several lists with a mix of done and open items.

---

## What was built

**Authentication**
- Sign up with email, username and password (all required). Log in with either email or username.
- Log out, and a session that persists across refreshes until logout or expiry.
- Signed-out visitors are redirected to the login page and cannot reach any list data.
- Clear errors for empty fields, invalid email, short passwords, wrong credentials and duplicate email or username.

**Lists**
- Create, rename and delete lists. Deleting asks for confirmation first.
- Each user sees only their own lists.

**Items**
- Add, edit and delete items.
- Mark items done and un-done. Done items are visibly different and sorted below open ones.
- Each list shows how many items are still open.

**Data and security**
- Lists and items live in a PostgreSQL database on the server, so any browser or device shows the same data.
- Every list and item lookup is scoped to the logged-in owner. Trying another user's URL or request returns 403/404.
- Passwords are stored as bcrypt hashes, never in plain text.
- CSRF protection on every form, rate limiting on login and sign-up, security headers, and secure cookies over HTTPS.
- Secrets are read from environment variables and are not stored in the repository.

**Responsive:** server-rendered pages with CSS that works on phones and desktop browsers.

**Stretch goal:** automated tests run on every push through GitHub Actions (`.github/workflows/ci.yml`).

---

## Stack and hosting

| Part | Choice |
|---|---|
| Backend | Python 3, Flask 3.1 |
| Database | PostgreSQL, hosted on [Neon](https://neon.com) |
| ORM and migrations | Flask-SQLAlchemy, Flask-Migrate (Alembic) |
| Auth and security | Flask-Login, Flask-Bcrypt, Flask-WTF (CSRF), Flask-Limiter |
| Frontend | Jinja2 templates, plain CSS |
| Hosting | [Vercel](https://vercel.com) (entrypoint `index.py`) |
| Tests | pytest |

---

## Run it locally

You need Python 3.11+ and Git. PostgreSQL is optional: without a `DATABASE_URL`, the app uses a local SQLite file.

```bash
git clone https://github.com/Luckingz/vitalink-todo-list.git
cd vitalink-todo-list

python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env             # then edit .env (see below)
flask --app run.py db upgrade    # creates the tables
flask --app run.py run --debug
```

Open http://127.0.0.1:5000 (use `--port 5001` if port 5000 is busy).

In `.env`, set a random secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

To use PostgreSQL locally, also set, for example:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/vitalink_todo
```

### Run the tests

```bash
pytest -v
```

Tests use in-memory SQLite by default and cover authentication, lists, items, persistence and cross-user isolation.

---

## Deployment (Vercel + Neon)

1. Create a Postgres database on Neon and copy its connection string.
2. In the Vercel project, set these environment variables:
   - `DATABASE_URL`: the Neon connection string
   - `SECRET_KEY`: a random value of at least 32 characters
   - `FLASK_CONFIG=production`
   - `SESSION_COOKIE_SECURE=1`
3. Create the tables once from your own machine:
   ```bash
   DATABASE_URL="<neon-connection-string>" flask --app run.py db upgrade
   ```
4. Push to the production branch. Dependencies come from `pyproject.toml`, and `index.py` exposes the Flask `app`.

---

## Project layout

```text
app/
  auth/        sign up, log in, log out
  lists/       create, rename, delete, dashboard
  items/       add, edit, toggle, delete
  models/      User, TodoList, Item and ownership helpers
  templates/   Jinja2 pages
  static/      CSS and JS
migrations/    Alembic migrations
tests/         pytest suite
config.py      development, testing and production configs
run.py         WSGI app
index.py       Vercel entrypoint
```

---

## Known issues

- **Rate limiting is per instance.** Limits are stored in memory by default. On Vercel's serverless platform each instance counts separately, so limits are looser than configured. Setting `RATELIMIT_STORAGE_URI` to a Redis instance fixes this.
- **First request can be slow.** The free database and serverless functions can be asleep when idle, so the first page load after a quiet period may take a few seconds.
- **No password reset.** There is no email-based reset or social login.
- **Username is required in the app, not the database.** The `users.username` column is still nullable, so accounts created before this rule may not have one.

---

## Team

Built by the Vitalink team: Bernard (Team Lead, authentication), LuckyME! (lists, PR lead), Clem and RiskMarshal (items), the Data Lead (database and migrations) and Kephar Moses (QA).