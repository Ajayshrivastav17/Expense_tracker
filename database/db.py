import os
import sqlite3

from werkzeug.security import generate_password_hash

# Resolve the DB file path relative to this file (database/ -> project root)
_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "spendly.db")


# ------------------------------------------------------------------ #
# Connection                                                          #
# ------------------------------------------------------------------ #

def get_db():
    """Return a SQLite connection with Row factory and FK enforcement."""
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ------------------------------------------------------------------ #
# Schema                                                              #
# ------------------------------------------------------------------ #

def init_db():
    """Create all tables. Safe to call multiple times (IF NOT EXISTS)."""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL REFERENCES users(id),
            amount      REAL    NOT NULL,
            category    TEXT    NOT NULL,
            date        TEXT    NOT NULL,
            description TEXT,
            created_at  TEXT    DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


# ------------------------------------------------------------------ #
# Seed data                                                           #
# ------------------------------------------------------------------ #

def seed_db():
    """Insert demo user + 8 sample expenses. Skips if data already exists."""
    conn = get_db()

    # Guard — do not duplicate seed data
    row = conn.execute("SELECT COUNT(*) FROM users").fetchone()
    if row[0] > 0:
        conn.close()
        return

    # Demo user
    conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (
            "Demo User",
            "demo@spendly.com",
            generate_password_hash("demo123"),
        ),
    )
    conn.commit()

    user_id = conn.execute(
        "SELECT id FROM users WHERE email = ?", ("demo@spendly.com",)
    ).fetchone()["id"]

    # 8 sample expenses — all 7 categories covered, dates in YYYY-MM-DD
    sample_expenses = [
        (user_id, 450.00,  "Food",          "2026-08-01", "Swiggy dinner"),
        (user_id, 800.00,  "Transport",     "2026-08-05", "Metro card recharge"),
        (user_id, 1240.00, "Bills",         "2026-08-08", "Electricity bill"),
        (user_id, 350.00,  "Health",        "2026-08-12", "Pharmacy"),
        (user_id, 649.00,  "Entertainment", "2026-08-15", "Netflix subscription"),
        (user_id, 2199.00, "Shopping",      "2026-08-18", "Amazon - headphones"),
        (user_id, 300.00,  "Other",         "2026-08-22", "Miscellaneous"),
        (user_id, 320.00,  "Food",          "2026-08-25", "Zomato lunch"),
    ]

    conn.executemany(
        "INSERT INTO expenses (user_id, amount, category, date, description) "
        "VALUES (?, ?, ?, ?, ?)",
        sample_expenses,
    )
    conn.commit()
    conn.close()


# ------------------------------------------------------------------ #
# User helpers                                                        #
# ------------------------------------------------------------------ #

def create_user(name, email, password):
    """
    Hash the password and insert a new user row.
    Returns the new user id.
    Raises sqlite3.IntegrityError if the email is already registered.
    """
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_user_by_email(email):
    """Return the user row for the given email, or None if not found."""
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    conn.close()
    return user
