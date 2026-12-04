"""Members: registering library members and listing them (US-05)."""
import sqlite3

from .errors import LibraryError


def register_member(db, name, email):
    """Register a new member and return their id.

    Name and email are required. The email is stored in lower case and must
    be unique, so "Jane@Example.com" and "jane@example.com" are the same.
    """
    name = name.strip()
    email = email.strip().lower()
    if not name or not email:
        raise LibraryError("Name and email are required.")
    if "@" not in email:
        raise LibraryError("Enter a valid email address.")

    try:
        with db:
            cursor = db.execute(
                "INSERT INTO member (name, email) VALUES (?, ?)", (name, email)
            )
    except sqlite3.IntegrityError:
        raise LibraryError("A member with this email already exists.")
    return cursor.lastrowid


def get_member(db, member_id):
    """Return one member by its ID. Raises LibraryError if it does not exist."""
    row = db.execute(
        "SELECT id, name, email FROM member WHERE id = ?", (member_id,)
    ).fetchone()
    if row is None:
        raise LibraryError("Member not found.")
    return dict(row)


def list_members(db):
    """Return all members ordered by name."""
    rows = db.execute("SELECT id, name, email FROM member ORDER BY name").fetchall()
    return [dict(row) for row in rows]
