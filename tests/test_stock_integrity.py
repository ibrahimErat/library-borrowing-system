import sqlite3

import pytest


@pytest.mark.parametrize("available", [-1, 4])
def test_database_rejects_out_of_range_stock_on_insert(db, available):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO book (title, author, total_copies, available_copies) VALUES (?, ?, ?, ?)",
            ("Dune", "Frank Herbert", 3, available),
        )


@pytest.mark.parametrize("available", [-1, 4])
def test_database_rejects_out_of_range_stock_on_update(db, available):
    book_id = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies) VALUES (?, ?, ?, ?)",
        ("Dune", "Frank Herbert", 3, 3),
    ).lastrowid

    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE book SET available_copies = ? WHERE id = ?", (available, book_id))

    assert db.execute("SELECT available_copies FROM book WHERE id = ?", (book_id,)).fetchone()[0] == 3
