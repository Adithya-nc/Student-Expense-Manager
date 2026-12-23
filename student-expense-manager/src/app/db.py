"""Database helper.

Uses SQLite when you run the app locally in VS Code (zero setup) and
PostgreSQL when running with Docker Compose. The switch is controlled by the
DATABASE_URL environment variable, so no code changes are needed.
"""
import sqlite3
import time
from decimal import Decimal

from flask import current_app, g

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    title          TEXT NOT NULL,
    amount         REAL NOT NULL,
    category       TEXT NOT NULL,
    spent_on       TEXT NOT NULL,
    note           TEXT DEFAULT '',
    payment_method TEXT DEFAULT 'UPI',
    is_pinned      INTEGER DEFAULT 0
)
"""

POSTGRES_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id             SERIAL PRIMARY KEY,
    title          TEXT NOT NULL,
    amount         NUMERIC(10, 2) NOT NULL,
    category       TEXT NOT NULL,
    spent_on       TEXT NOT NULL,
    note           TEXT DEFAULT '',
    payment_method TEXT DEFAULT 'UPI',
    is_pinned      INTEGER DEFAULT 0
)
"""


class Database:
    """Thin wrapper so the rest of the code does not care which DB is used."""

    def __init__(self, url):
        self.is_postgres = url.startswith(("postgres://", "postgresql://"))
        if self.is_postgres:
            self.conn = self._connect_postgres(url)
        else:
            path = url.replace("sqlite:///", "", 1)
            self.conn = sqlite3.connect(path)
            self.conn.row_factory = sqlite3.Row

    @staticmethod
    def _connect_postgres(url, attempts=10, delay=2):
        import psycopg2  # imported lazily so local SQLite use needs no driver

        last_error = None
        for _ in range(attempts):  # the DB container may still be starting
            try:
                return psycopg2.connect(url)
            except psycopg2.OperationalError as exc:
                last_error = exc
                time.sleep(delay)
        raise last_error

    def _sql(self, sql):
        return sql.replace("?", "%s") if self.is_postgres else sql

    def query(self, sql, params=()):
        """Run a SELECT and return a list of plain dicts."""
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), params)
        columns = [c[0] for c in cur.description]
        rows = []
        for row in cur.fetchall():
            item = dict(zip(columns, tuple(row)))
            for key, value in item.items():
                if isinstance(value, Decimal):
                    item[key] = float(value)
            rows.append(item)
        cur.close()
        return rows

    def insert_id(self, sql, params):
        """Return the ID from this insert, independent of ledger sorting."""
        with self.conn:
            cur = self.conn.cursor()
            if self.is_postgres:
                cur.execute(self._sql(sql) + " RETURNING id", params)
                return cur.fetchone()[0]
            cur.execute(sql, params)
            return cur.lastrowid

    def execute(self, sql, params=()):
        """Run an INSERT/UPDATE/DELETE, commit, and return affected row count."""
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), params)
        self.conn.commit()
        rowcount = cur.rowcount
        cur.close()
        return rowcount

    def init_schema(self):
        self.execute(POSTGRES_SCHEMA if self.is_postgres else SQLITE_SCHEMA)
        if self.is_postgres:
            self.execute("ALTER TABLE expenses ADD COLUMN IF NOT EXISTS payment_method TEXT DEFAULT 'UPI'")
            self.execute("ALTER TABLE expenses ADD COLUMN IF NOT EXISTS is_pinned INTEGER DEFAULT 0")
        else:
            cols = {row["name"] for row in self.query("PRAGMA table_info(expenses)")}
            if "payment_method" not in cols:
                self.execute("ALTER TABLE expenses ADD COLUMN payment_method TEXT DEFAULT 'UPI'")
            if "is_pinned" not in cols:
                self.execute("ALTER TABLE expenses ADD COLUMN is_pinned INTEGER DEFAULT 0")

    def close(self):
        self.conn.close()


def get_db():
    if "db" not in g:
        g.db = Database(current_app.config["DATABASE_URL"])
    return g.db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        get_db().init_schema()
