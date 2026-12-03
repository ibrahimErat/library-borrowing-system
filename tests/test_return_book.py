from datetime import date

import pytest

from app.errors import LibraryError
from app.loans import return_book


def make_loan(db, total=2, available=1):
    """Create one book (with `available` copies left) and one active loan."""
    db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES ('Dune', 'Frank Herbert', ?, ?)",
        (total, available),
    )
    db.execute("INSERT INTO member (name, email) VALUES ('Jane Doe', 'jane@example.com')")
    db.execute(
        "INSERT INTO loan (member_id, book_id, borrow_date, due_date)"
        " VALUES (1, 1, '2026-12-01', '2026-12-15')"
    )
    db.commit()
    return 1


def get_loan(db, loan_id):
    return db.execute("SELECT * FROM loan WHERE id = ?", (loan_id,)).fetchone()


def get_book(db, book_id=1):
    return db.execute("SELECT * FROM book WHERE id = ?", (book_id,)).fetchone()


def test_return_sets_the_return_date(db):
    loan_id = make_loan(db)

    return_book(db, loan_id, today=date(2026, 12, 10))

    assert get_loan(db, loan_id)["return_date"] == "2026-12-10"


def test_return_gives_one_copy_back(db):
    loan_id = make_loan(db, total=2, available=1)

    return_book(db, loan_id)

    assert get_book(db)["available_copies"] == 2


def test_return_uses_todays_date_by_default(db):
    loan_id = make_loan(db)

    return_book(db, loan_id)

    assert get_loan(db, loan_id)["return_date"] == date.today().isoformat()


def test_a_loan_cannot_be_returned_twice(db):
    loan_id = make_loan(db, total=2, available=1)
    return_book(db, loan_id)

    with pytest.raises(LibraryError):
        return_book(db, loan_id)

    assert get_book(db)["available_copies"] == 2


def test_returning_an_unknown_loan_fails_and_changes_nothing(db):
    make_loan(db, total=2, available=1)

    with pytest.raises(LibraryError):
        return_book(db, 99)

    assert get_book(db)["available_copies"] == 1