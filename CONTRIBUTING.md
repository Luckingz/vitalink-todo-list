# Team Contributing & Git Workflow Guide

## Rules
1. **Never push directly to `main`.**
2. **Do not push your branch until you have presented/tested it locally** (per team agreement).
3. All feature branches **branch from `develop`** and **open Pull Requests into `develop`**.
4. **LuckyME!** reviews and merges feature PRs into `develop`, and promotes `develop` -> `main` after QA sign-off.
5. Never commit `.env`, virtual environments (`.venv/`), or local SQLite `.db` files.

---

## Step-by-Step Workflow for Each Team Member

1. **Sync `develop` first:**
   ```bash
   git checkout develop
   git pull origin develop
   ```

2. **Create your feature branch from `develop`:**
   - Bernard: `git checkout -b feature/auth`
   - LuckyME!: `git checkout -b feature/lists`
   - Clem & RiskMarshal: `git checkout -b feature/items`
   - Data Lead: `git checkout -b feature/data`
   - Kephar Moses: `git checkout -b feature/qa-tests`

3. **Build & test locally inside your virtual environment:**
   ```bash
   pytest -v
   ```

4. **Commit your changes cleanly:**
   ```bash
   git status
   git add <your-changed-files>
   git commit -m "Implement <feature summary>"
   ```

5. **Push your branch when ready to present & open a PR targeting `develop`:**
   ```bash
   git push -u origin <your-branch-name>
   ```
   On GitHub, set **base: `develop`** <- **compare: `<your-branch-name>`**.

---

## For the Merge Lead (LuckyME!)

1. Push the initial `develop` branch once:
   ```bash
   git push -u origin develop
   ```
2. On GitHub (**Settings -> Branches**):
   - Add a branch protection rule for `main` (require pull request before merging).
   - Review incoming PRs targeting `develop`, verify `pytest` passes in CI, and merge.
3. Once all features and QA pass on `develop`, open a PR from `develop` -> `main` for release & deployment.
