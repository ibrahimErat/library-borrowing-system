"""Lending: borrowing and returning books (bounded context "Lending").

Boundary rule (DDD): this module never changes the book table itself.
It only calls catalog.take_copy / catalog.put_back_copy.
Transaction rule (ADR-002): the stock change and the loan change are saved
in the same `with db:` block, so they are committed or rolled back together.
Dates are passed in as `today` (a datetime.date), so the rules can be tested.
"""
from datetime import date, timedelta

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


def return_book(db, loan_id, today):
    """Mark a loan as returned and give the copy back to the book.

    `today` is a datetime.date given by the caller. Domain functions never
    read the current date themselves, so they can be tested.
    """
    loan = db.execute(
        "SELECT book_id, return_date FROM loan WHERE id = ?", (loan_id,)
    ).fetchone()
    if loan is None:
        raise LibraryError("Loan not found.")
    if loan["return_date"] is not None:
        raise LibraryError("This book has already been returned.")

    # If put_back_copy fails, the block rolls back and the loan stays active.
    with db:
        catalog.put_back_copy(db, loan["book_id"])  # BR06
        db.execute(
            "UPDATE loan SET return_date = ? WHERE id = ?",
            (today.isoformat(), loan_id),
        )


def overdue_loans(db, today):
    """Return the overdue loans, the most overdue first (US-09).

    A loan is overdue when it is not returned and today is after its due
    date (BR04). A loan due today is not overdue yet. Each row has
    loan_id, member_name, member_email, book_title, due_date and
    days_overdue.
    """
    rows = db.execute(
        "SELECT loan.id AS loan_id, member.name AS member_name,"
        " member.email AS member_email, book.title AS book_title,"
        " loan.due_date"
        " FROM loan"
        " JOIN member ON member.id = loan.member_id"
        " JOIN book ON book.id = loan.book_id"
        " WHERE loan.return_date IS NULL AND loan.due_date < ?"
        " ORDER BY loan.due_date, loan.id",
        (today.isoformat(),),
    ).fetchall()
    return [
        dict(row, days_overdue=(today - date.fromisoformat(row["due_date"])).days)
        for row in rows
    ]


def member_history(db, member_id):
    """All loans of one member: active loans first, then returned ones, newest first."""
    return db.execute(
        "SELECT loan.id, loan.book_id, book.title, book.author,"
        " loan.borrow_date, loan.due_date, loan.return_date"
        " FROM loan JOIN book ON book.id = loan.book_id"
        " WHERE loan.member_id = ?"
        " ORDER BY loan.return_date IS NOT NULL, loan.borrow_date DESC, loan.id DESC",
        (member_id,),
    ).fetchall()
