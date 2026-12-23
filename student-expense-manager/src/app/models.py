"""Business logic for expenses (kept separate from the web routes)."""
import math
from datetime import date, datetime

from .db import get_db

MAX_TITLE_LENGTH = 100
MAX_NOTE_LENGTH = 200

CATEGORIES = [
    "Food",
    "Transport",
    "Books & Supplies",
    "Rent & Utilities",
    "Entertainment",
    "Health",
    "Other",
]


def validate_expense(form):
    """Return (clean_data, errors) for a submitted expense form."""
    errors = []
    title = (form.get("title") or "").strip()
    category = (form.get("category") or "").strip()
    note = (form.get("note") or "").strip()
    spent_on = (form.get("spent_on") or "").strip() or date.today().isoformat()

    if not title:
        errors.append("Title is required.")
    elif len(title) > MAX_TITLE_LENGTH:
        errors.append(f"Title must be at most {MAX_TITLE_LENGTH} characters.")
    if len(note) > MAX_NOTE_LENGTH:
        errors.append(f"Note must be at most {MAX_NOTE_LENGTH} characters.")
    if category not in CATEGORIES:
        errors.append("Please choose a valid category.")

    amount = None
    try:
        parsed = float(form.get("amount", ""))
        if not math.isfinite(parsed):
            errors.append("Amount must be a finite number.")
        else:
            amount = round(parsed, 2)
            if amount <= 0:
                errors.append("Amount must be greater than zero.")
    except (TypeError, ValueError):
        errors.append("Amount must be a number.")

    try:
        datetime.strptime(spent_on, "%Y-%m-%d")
    except ValueError:
        errors.append("Date must be in YYYY-MM-DD format.")

    data = {
        "title": title,
        "amount": amount,
        "category": category,
        "spent_on": spent_on,
        "note": note,
    }
    return data, errors


def add_expense(data):
    get_db().execute(
        "INSERT INTO expenses (title, amount, category, spent_on, note) "
        "VALUES (?, ?, ?, ?, ?)",
        (data["title"], data["amount"], data["category"], data["spent_on"], data["note"]),
    )


def list_expenses(category=None, search=None, date_from=None, date_to=None):
    """List expenses, optionally filtered by category, keyword search, and date range."""
    clauses = []
    params = []
    if category:
        clauses.append("category = ?")
        params.append(category)
    term = search.strip().lower() if search else ""
    if term:
        pattern = f"%{term}%"
        clauses.append("(LOWER(title) LIKE ? OR LOWER(note) LIKE ?)")
        params.extend([pattern, pattern])
    if date_from:
        clauses.append("spent_on >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("spent_on <= ?")
        params.append(date_to)
    sql = "SELECT * FROM expenses"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY spent_on DESC, id DESC"
    return get_db().query(sql, tuple(params))


def get_expense(expense_id):
    """Return a single expense dict by ID, or None if not found."""
    rows = get_db().query("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    return rows[0] if rows else None


def update_expense(expense_id, data):
    """Update an existing expense by ID and return True if a row was modified."""
    return (
        get_db().execute(
            "UPDATE expenses SET title = ?, amount = ?, category = ?, spent_on = ?, note = ? "
            "WHERE id = ?",
            (
                data["title"],
                data["amount"],
                data["category"],
                data["spent_on"],
                data["note"],
                expense_id,
            ),
        )
        > 0
    )


def delete_expense(expense_id):
    """Delete an expense by ID and return True if a row was removed."""
    return get_db().execute("DELETE FROM expenses WHERE id = ?", (expense_id,)) > 0


def get_summary():
    """Totals shown on the dashboard cards and category chart."""
    db = get_db()
    month_prefix = date.today().strftime("%Y-%m") + "%"
    total = db.query("SELECT COALESCE(SUM(amount), 0) AS t, COUNT(*) AS c FROM expenses")[0]
    month = db.query(
        "SELECT COALESCE(SUM(amount), 0) AS t FROM expenses WHERE spent_on LIKE ?",
        (month_prefix,),
    )[0]
    by_category = db.query(
        "SELECT category, SUM(amount) AS total FROM expenses "
        "GROUP BY category ORDER BY total DESC"
    )
    grand = float(total["t"])
    for row in by_category:
        row["total"] = float(row["total"])
        row["percent"] = round(row["total"] / grand * 100) if grand else 0
    return {
        "total": round(grand, 2),
        "count": int(total["c"]),
        "this_month": round(float(month["t"]), 2),
        "top_category": by_category[0]["category"] if by_category else "-",
        "by_category": by_category,
    }
