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


@pytest.mark.parametrize("returning", [False, True])
def test_failed_loan_transaction_rolls_back_stock_and_loan(db, returning):
    from app import catalog

    book = catalog.add_book(db, "Dune", "Frank Herbert", 1)
    with db:
        db.execute("INSERT INTO member (name, email) VALUES ('Ada', 'ada@example.org')")
        if returning:
            db.execute("UPDATE book SET available_copies = 0")
            db.execute("INSERT INTO loan (member_id, book_id, borrow_date, due_date) "
                       "VALUES (1, ?, '2026-12-01', '2026-12-15')", (book,))

    with pytest.raises(sqlite3.IntegrityError):
        with db:
            if returning:
                db.execute("UPDATE loan SET return_date = '2026-12-02'")
                catalog.put_back_copy(db, book)
            else:
                catalog.take_copy(db, book)
            # Simulate a later write failing inside the same transaction.
            db.execute("INSERT INTO loan DEFAULT VALUES")

    assert catalog.get_book(db, book)["available_copies"] == (0 if returning else 1)
    assert db.execute("SELECT COUNT(*) FROM loan WHERE return_date IS NULL").fetchone()[0] == int(returning)
