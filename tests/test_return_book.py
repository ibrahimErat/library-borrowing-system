from datetime import date

import pytest

from app.errors import LibraryError
from app.lending import return_book

TODAY = date(2026, 12, 10)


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

    return_book(db, loan_id, TODAY)

    assert get_loan(db, loan_id)["return_date"] == "2026-12-10"


def test_return_gives_one_copy_back(db):
    loan_id = make_loan(db, total=2, available=1)

    return_book(db, loan_id, TODAY)

    assert get_book(db)["available_copies"] == 2


def test_today_must_be_given(db):
    loan_id = make_loan(db)

    with pytest.raises(TypeError):
        return_book(db, loan_id)


def test_a_loan_cannot_be_returned_twice(db):
    loan_id = make_loan(db, total=2, available=1)
    return_book(db, loan_id, TODAY)

    with pytest.raises(LibraryError):
        return_book(db, loan_id, TODAY)

    assert get_book(db)["available_copies"] == 2


def test_returning_an_unknown_loan_fails_and_changes_nothing(db):
    make_loan(db, total=2, available=1)

    with pytest.raises(LibraryError):
        return_book(db, 99, TODAY)

    assert get_book(db)["available_copies"] == 1



def test_loan_stays_active_if_the_copy_cannot_be_put_back(db):
    # inconsistent data: the book says all copies are already on the shelf
    loan_id = make_loan(db, total=2, available=2)

    with pytest.raises(LibraryError):
        return_book(db, loan_id, TODAY)

    assert get_loan(db, loan_id)["return_date"] is None
    assert get_book(db)["available_copies"] == 2