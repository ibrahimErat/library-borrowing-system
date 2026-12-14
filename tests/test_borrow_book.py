"""US-06 Borrow a book (#20): business rules BR01, BR02, BR03 and BR05."""
import sqlite3
from datetime import date

import pytest

from app.catalog import add_book, get_book
from app.errors import LibraryError
from app.lending import (
    LOAN_PERIOD_DAYS,
    MAX_ACTIVE_LOANS,
    active_loan_count,
    borrow_book,
)
from app.members import register_member

TODAY = date(2026, 12, 10)


@pytest.fixture
def member_id(db):
    return register_member(db, "Jane Doe", "jane@example.com")


def loan(db, loan_id):
    return db.execute("SELECT * FROM loan WHERE id = ?", (loan_id,)).fetchone()


def loan_count(db):
    return db.execute("SELECT COUNT(*) FROM loan").fetchone()[0]


def test_borrow_creates_a_loan_with_borrow_date(db, member_id):
    book_id = add_book(db, "Dune", "Frank Herbert", 2)

    loan_id = borrow_book(db, member_id, book_id, TODAY)

    created = loan(db, loan_id)
    assert created["member_id"] == member_id
    assert created["book_id"] == book_id
    assert created["borrow_date"] == "2026-12-10"
    assert created["return_date"] is None


def test_due_date_is_14_days_after_borrowing(db, member_id):
    # BR03
    book_id = add_book(db, "Dune", "Frank Herbert", 1)

    loan_id = borrow_book(db, member_id, book_id, TODAY)

    assert LOAN_PERIOD_DAYS == 14
    assert loan(db, loan_id)["due_date"] == "2026-12-24"


def test_borrowing_takes_one_available_copy(db, member_id):
    # BR05
    book_id = add_book(db, "Dune", "Frank Herbert", 3)

    borrow_book(db, member_id, book_id, TODAY)

    assert get_book(db, book_id)["available_copies"] == 2


def test_book_without_available_copies_cannot_be_borrowed(db, member_id):
    # BR01
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    borrow_book(db, member_id, book_id, TODAY)
    other = register_member(db, "John Smith", "john@example.com")

    with pytest.raises(LibraryError, match="No copies available"):
        borrow_book(db, other, book_id, TODAY)

    assert loan_count(db) == 1


def test_member_cannot_have_more_than_three_active_loans(db, member_id):
    # BR02
    assert MAX_ACTIVE_LOANS == 3
    for number in range(3):
        book_id = add_book(db, f"Book {number}", "Author", 1)
        borrow_book(db, member_id, book_id, TODAY)
    fourth = add_book(db, "Book 4", "Author", 1)

    with pytest.raises(LibraryError, match="three"):
        borrow_book(db, member_id, fourth, TODAY)

    assert loan_count(db) == 3
    assert get_book(db, fourth)["available_copies"] == 1


def test_returned_loans_do_not_count_towards_the_limit(db, member_id):
    for number in range(3):
        book_id = add_book(db, f"Book {number}", "Author", 1)
        borrow_book(db, member_id, book_id, TODAY)
    db.execute("UPDATE loan SET return_date = '2026-12-11' WHERE id = 1")
    db.commit()

    assert active_loan_count(db, member_id) == 2
    fourth = add_book(db, "Book 4", "Author", 1)
    borrow_book(db, member_id, fourth, TODAY)


def test_unknown_member_cannot_borrow(db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)

    with pytest.raises(LibraryError):
        borrow_book(db, 999, book_id, TODAY)

    assert get_book(db, book_id)["available_copies"] == 1


def test_unknown_book_cannot_be_borrowed(db, member_id):
    with pytest.raises(LibraryError, match="not found"):
        borrow_book(db, member_id, 999, TODAY)

    assert loan_count(db) == 0


class FailingLoanInsert:
    """Wraps the connection and makes the loan INSERT fail."""

    def __init__(self, db):
        self.db = db

    def __enter__(self):
        return self.db.__enter__()

    def __exit__(self, *args):
        return self.db.__exit__(*args)

    def execute(self, sql, *params):
        if sql.startswith("INSERT INTO loan"):
            raise sqlite3.OperationalError("simulated failure")
        return self.db.execute(sql, *params)


def test_a_failed_loan_write_also_rolls_back_the_copy(db, member_id):
    # ADR-002: the copy and the loan are saved together or not at all.
    book_id = add_book(db, "Dune", "Frank Herbert", 1)

    with pytest.raises(sqlite3.OperationalError):
        borrow_book(FailingLoanInsert(db), member_id, book_id, TODAY)

    assert get_book(db, book_id)["available_copies"] == 1
    assert loan_count(db) == 0
