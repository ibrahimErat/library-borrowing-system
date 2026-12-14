"""Lending: borrowing and returning books (bounded context "Lending").

Boundary rule (DDD): this module never changes the book table itself.
It only calls catalog.take_copy / catalog.put_back_copy.
Transaction rule (ADR-002): the stock change and the loan change are saved
in the same `with db:` block, so they are committed or rolled back together.
Dates are passed in as `today` (a datetime.date), so the rules can be tested.
"""
from datetime import timedelta

from . import catalog
from .errors import LibraryError
from .members import get_member

LOAN_PERIOD_DAYS = 14   # BR03
MAX_ACTIVE_LOANS = 3    # BR02


def active_loan_count(db, member_id):
    """Number of loans of this member that are not returned yet."""
    return db.execute(
        "SELECT COUNT(*) FROM loan WHERE member_id = ? AND return_date IS NULL",
        (member_id,),
    ).fetchone()[0]


def borrow_book(db, member_id, book_id, today):
    """Lend one copy of a book to a member and return the new loan id.

    Raises LibraryError when a rule is broken; then no loan is created and
    no copy is taken.
    """
    get_member(db, member_id)
    catalog.get_book(db, book_id)
    if active_loan_count(db, member_id) >= MAX_ACTIVE_LOANS:
        raise LibraryError("A member can have at most three active loans.")

    due_date = today + timedelta(days=LOAN_PERIOD_DAYS)
    with db:
        catalog.take_copy(db, book_id)  # BR01 and BR05
        cursor = db.execute(
            "INSERT INTO loan (member_id, book_id, borrow_date, due_date)"
            " VALUES (?, ?, ?, ?)",
            (member_id, book_id, today.isoformat(), due_date.isoformat()),
        )
    return cursor.lastrowid

