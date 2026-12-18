
"""SQLite persistence for personalized financial goal progress."""

import math
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


# Database configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "goal_progress.db"

DB_TIMEOUT = 10


@contextmanager
def get_connection():
    """
    Create and manage a SQLite database connection.

    Successful operations are committed.
    Failed operations are rolled back.
    Connections are always closed.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DB_PATH,
        timeout=DB_TIMEOUT
    )

    connection.row_factory = sqlite3.Row

    try:
        connection.execute(
            f"PRAGMA busy_timeout = {DB_TIMEOUT * 1000}"
        )

        yield connection

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def validate_text(value, field_name):
    """Validate required text fields."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"{field_name} must be a non-empty string."
        )

    return value.strip()


def validate_number(value, field_name):
    """Validate and convert a numeric value."""

    if isinstance(value, bool):
        raise ValueError(
            f"{field_name} must be a valid number."
        )

    try:
        number = float(value)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            f"{field_name} must be a valid number."
        )

    if not math.isfinite(number):
        raise ValueError(
            f"{field_name} must be a finite number."
        )

    if number < 0:
        raise ValueError(
            f"{field_name} cannot be negative."
        )

    return number


def init_goal_tracker():
    """Initialize the goal progress history table and indexes."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS goal_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal_id TEXT NOT NULL,
                goal_title TEXT NOT NULL,
                target REAL NOT NULL CHECK(target >= 0),
                achieved REAL NOT NULL CHECK(achieved >= 0),
                unit TEXT NOT NULL,
                recorded_at TEXT NOT NULL
            )
        """)

        # Supports efficient goal-specific history retrieval.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_goal_progress_goal_timestamp
            ON goal_progress (
                goal_id,
                recorded_at,
                id
            )
        """)


def save_goal_progress(
    goal_id,
    goal_title,
    target,
    achieved,
    unit
):
    """
    Save a new progress snapshot without overwriting
    previous records.
    """

    # Validate text fields.
    goal_id = validate_text(goal_id, "Goal ID")
    goal_title = validate_text(goal_title, "Goal title")
    unit = validate_text(unit, "Unit")

    # Validate numeric fields.
    target = validate_number(target, "Target")
    achieved = validate_number(
        achieved,
        "Achieved progress"
    )

    if achieved > target:
        raise ValueError(
            "Achieved progress cannot exceed the target."
        )

    recorded_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO goal_progress (
                goal_id,
                goal_title,
                target,
                achieved,
                unit,
                recorded_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            goal_id,
            goal_title,
            target,
            achieved,
            unit,
            recorded_at
        ))


def get_goal_history(goal_id):
    """Retrieve all saved progress records for a goal."""

    goal_id = validate_text(goal_id, "Goal ID")

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT
                id,
                goal_id,
                goal_title,
                target,
                achieved,
                unit,
                recorded_at
            FROM goal_progress
            WHERE goal_id = ?
            ORDER BY recorded_at ASC, id ASC
        """, (goal_id,)).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def get_latest_goal_progress(goal_id):
    """Retrieve the most recently saved progress for a goal."""

    goal_id = validate_text(goal_id, "Goal ID")

    with get_connection() as connection:

        row = connection.execute("""
            SELECT
                id,
                goal_id,
                goal_title,
                target,
                achieved,
                unit,
                recorded_at
            FROM goal_progress
            WHERE goal_id = ?
            ORDER BY recorded_at DESC, id DESC
            LIMIT 1
        """, (goal_id,)).fetchone()

    return dict(row) if row else None
