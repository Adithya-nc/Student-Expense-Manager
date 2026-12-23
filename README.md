# CampusCoin · Student Expense Manager

Build a monthly budget, preview the effect of a purchase and earn XP for reviewing spending. [Learn how the coach calculates your daily allowance](student-expense-manager/README.md#campuscoin-budget-coach).

Track expenses in rupees, compare monthly spending, and export a filtered ledger. The [active Flask application](student-expense-manager/) uses SQLite locally and PostgreSQL with Docker Compose.

## Quick start

From the repository root with Python 3.12 and a POSIX shell, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r student-expense-manager/requirements-dev.txt
python -m pytest -q
python student-expense-manager/src/run.py
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. Visit http://127.0.0.1:5000 and select **Add expense**. SQLite creates `expenses.db` in the working directory. Keep using the same directory or configure an absolute database path.

For the containerized demo, run `docker compose up --build` from the repository root. Stop with `docker compose down`. PostgreSQL keeps its data in a named volume separate from SQLite.

## Project guide

- [Usage, configuration and API](student-expense-manager/README.md)
- [Code review, fixes and outstanding risks](student-expense-manager/docs/REVIEW.md)
- [Application source](student-expense-manager/src/app/) and [tests](student-expense-manager/tests/)

The older flat app files are archived in `legacy/`. Use the nested app for development. The root `ci.yml` is an example pipeline, outside GitHub Actions' workflow directory. Older project reports describe the original demo.

**Use a trusted local environment.** Anyone who can reach this single shared ledger can read or delete expenses. Compose includes demo credentials and publishes port 5000.
