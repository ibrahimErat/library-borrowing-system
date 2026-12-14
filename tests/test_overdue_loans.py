"""US-09 See overdue loans (#23): domain function lending.overdue_loans (BR04)."""
from datetime import date, timedelta

from app.catalog import add_book
from app.lending import borrow_book, overdue_loans, return_book
from app.members import register_member

TODAY = date(2026, 12, 14)


def add_loan(db, member_id, book_id, due_date):
    """Insert an active loan with a chosen due date and return its id."""
    cursor = db.execute(
        "INSERT INTO loan (member_id, book_id, borrow_date, due_date)"
        " VALUES (?, ?, ?, ?)",
        (member_id, book_id, (due_date - timedelta(days=14)).isoformat(),
         due_date.isoformat()),
    )
    db.commit()
    return cursor.lastrowid


def test_no_loans_means_no_overdue_loans(db):
    assert overdue_loans(db, TODAY) == []


def test_loan_due_yesterday_is_overdue(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    loan_id = add_loan(db, member_id, book_id, TODAY - timedelta(days=1))

    assert overdue_loans(db, TODAY) == [{
        "loan_id": loan_id,
        "member_name": "Jane Doe",
        "member_email": "jane@example.com",
        "book_title": "Dune",
        "due_date": "2026-12-13",
        "days_overdue": 1,
    }]


def test_loan_due_today_is_not_overdue_yet(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    add_loan(db, member_id, book_id, TODAY)

    assert overdue_loans(db, TODAY) == []


def test_loan_due_in_the_future_is_not_overdue(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    borrow_book(db, member_id, book_id, TODAY)  # due in 14 days

    assert overdue_loans(db, TODAY) == []


def test_returned_loan_is_not_overdue_even_after_the_due_date(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    loan_id = borrow_book(db, member_id, book_id, TODAY - timedelta(days=30))
    return_book(db, loan_id, TODAY - timedelta(days=1))

    assert overdue_loans(db, TODAY) == []


def test_days_overdue_counts_days_after_the_due_date(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    borrow_book(db, member_id, book_id, TODAY - timedelta(days=24))  # due 10 days ago

    assert overdue_loans(db, TODAY)[0]["days_overdue"] == 10


def test_most_overdue_loans_come_first(db):
    jane = register_member(db, "Jane Doe", "jane@example.com")
    adam = register_member(db, "Adam Smith", "adam@example.com")
    dune = add_book(db, "Dune", "Frank Herbert", 2)
    emma = add_book(db, "Emma", "Jane Austen", 1)
    add_loan(db, jane, dune, TODAY - timedelta(days=2))
    add_loan(db, adam, emma, TODAY - timedelta(days=7))
    add_loan(db, adam, dune, TODAY + timedelta(days=3))  # not overdue

    rows = overdue_loans(db, TODAY)

    assert [(row["member_name"], row["book_title"], row["days_overdue"])
            for row in rows] == [("Adam Smith", "Emma", 7), ("Jane Doe", "Dune", 2)]
