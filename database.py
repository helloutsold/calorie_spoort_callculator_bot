"""Работа с SQLite для хранения истории расчётов."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).with_name("calorie_bot.sqlite3")


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                goal TEXT NOT NULL,
                exercise_key TEXT NOT NULL,
                exercise_title TEXT NOT NULL,
                weight_kg REAL NOT NULL,
                duration_min REAL NOT NULL,
                met REAL NOT NULL,
                calories REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def save_calculation(
    *,
    user_id: int,
    username: str | None,
    goal: str,
    exercise_key: str,
    exercise_title: str,
    weight_kg: float,
    duration_min: float,
    met: float,
    calories: float,
) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO calculations (
                user_id, username, goal, exercise_key, exercise_title,
                weight_kg, duration_min, met, calories
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                username,
                goal,
                exercise_key,
                exercise_title,
                weight_kg,
                duration_min,
                met,
                calories,
            ),
        )
        connection.commit()


def get_user_history(user_id: int, limit: int = 5) -> list[sqlite3.Row]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM calculations
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return list(rows)


def get_user_total(user_id: int) -> dict[str, Any]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS count_items, COALESCE(SUM(calories), 0) AS total_calories
            FROM calculations
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
    return dict(row)


def clear_user_history(user_id: int) -> None:
    with get_connection() as connection:
        connection.execute("DELETE FROM calculations WHERE user_id = ?", (user_id,))
        connection.commit()
