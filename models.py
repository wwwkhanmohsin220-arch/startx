import json
import sqlite3
import uuid
from datetime import datetime

from config import DATABASE_PATH


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL CHECK (kind IN ('member', 'employee')),
                category TEXT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                location TEXT NOT NULL,
                notes TEXT,
                deleted_at TEXT,
                undo_token TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_people_kind_deleted
            ON people (kind, deleted_at)
            """
        )


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def list_people(kind, include_deleted=False):
    query = "SELECT * FROM people WHERE kind = ?"
    params = [kind]
    if not include_deleted:
        query += " AND deleted_at IS NULL"
    query += " ORDER BY COALESCE(category, ''), name"
    with get_connection() as db:
        return db.execute(query, params).fetchall()


def get_person(person_id):
    with get_connection() as db:
        return db.execute("SELECT * FROM people WHERE id = ?", (person_id,)).fetchone()


def save_person(kind, form, person_id=None):
    timestamp = now_iso()
    data = {
        "kind": kind,
        "category": form.get("category", "").strip(),
        "name": form.get("name", "").strip(),
        "phone": form.get("phone", "").strip(),
        "location": form.get("location", "").strip(),
        "notes": form.get("notes", "").strip(),
    }

    if not data["name"] or not data["phone"] or not data["location"]:
        raise ValueError("Name, call number, and location are required.")

    with get_connection() as db:
        if person_id:
            db.execute(
                """
                UPDATE people
                SET category = ?, name = ?, phone = ?, location = ?, notes = ?, updated_at = ?
                WHERE id = ? AND kind = ?
                """,
                (
                    data["category"],
                    data["name"],
                    data["phone"],
                    data["location"],
                    data["notes"],
                    timestamp,
                    person_id,
                    kind,
                ),
            )
        else:
            db.execute(
                """
                INSERT INTO people
                    (kind, category, name, phone, location, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["kind"],
                    data["category"],
                    data["name"],
                    data["phone"],
                    data["location"],
                    data["notes"],
                    timestamp,
                    timestamp,
                ),
            )


def soft_delete(person_id, kind):
    token = uuid.uuid4().hex
    timestamp = now_iso()
    with get_connection() as db:
        person = db.execute(
            "SELECT * FROM people WHERE id = ? AND kind = ? AND deleted_at IS NULL",
            (person_id, kind),
        ).fetchone()
        if not person:
            return None
        db.execute(
            """
            UPDATE people
            SET deleted_at = ?, undo_token = ?, updated_at = ?
            WHERE id = ?
            """,
            (timestamp, token, timestamp, person_id),
        )
        return token


def undo_delete(token):
    timestamp = now_iso()
    with get_connection() as db:
        person = db.execute(
            "SELECT * FROM people WHERE undo_token = ? AND deleted_at IS NOT NULL",
            (token,),
        ).fetchone()
        if not person:
            return None
        db.execute(
            """
            UPDATE people
            SET deleted_at = NULL, undo_token = NULL, updated_at = ?
            WHERE id = ?
            """,
            (timestamp, person["id"]),
        )
        return person


def deleted_people(limit=8):
    with get_connection() as db:
        return db.execute(
            """
            SELECT * FROM people
            WHERE deleted_at IS NOT NULL
            ORDER BY deleted_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()


def categories_for(kind):
    with get_connection() as db:
        rows = db.execute(
            """
            SELECT DISTINCT category FROM people
            WHERE kind = ? AND category IS NOT NULL AND category != ''
            ORDER BY category
            """,
            (kind,),
        ).fetchall()
        return [row["category"] for row in rows]


def dashboard_counts():
    with get_connection() as db:
        rows = db.execute(
            """
            SELECT kind, COUNT(*) AS total
            FROM people
            WHERE deleted_at IS NULL
            GROUP BY kind
            """
        ).fetchall()
        counts = {"member": 0, "employee": 0}
        counts.update({row["kind"]: row["total"] for row in rows})
        return counts


def export_snapshot():
    with get_connection() as db:
        rows = db.execute("SELECT * FROM people ORDER BY kind, name").fetchall()
        return json.dumps([dict(row) for row in rows], indent=2)
