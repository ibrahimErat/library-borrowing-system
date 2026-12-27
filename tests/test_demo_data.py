"""Demo data for the final presentation (TS-07, #48)."""
from datetime import date

from app.db import seed_db, seed_demo_loan
from app.lending import overdue_loans

TODAY = date(2027, 1, 11)


def test_demo_loan_is_five_days_overdue(db):
    seed_db(db)

    seed_demo_loan(db, TODAY)

    rows = overdue_loans(db, TODAY)
    assert [(r["member_name"], r["book_title"], r["days_overdue"]) for r in rows] == [
        ("John Smith", "Crime and Punishment", 5)
    ]


def test_demo_loan_takes_the_only_copy_of_the_book(db):
    seed_db(db)

    seed_demo_loan(db, TODAY)

    copies = db.execute(
        "SELECT available_copies FROM book WHERE title = 'Crime and Punishment'"
    ).fetchone()[0]
    assert copies == 0


def test_seed_command_adds_the_overdue_loan_only_with_the_demo_option(app, client):
    runner = app.test_cli_runner()

    runner.invoke(args=["init-db"])
    runner.invoke(args=["seed"])
    assert b"No overdue loans" in client.get("/loans/overdue").data

    runner.invoke(args=["init-db"])
    result = runner.invoke(args=["seed", "--demo"])
    assert "overdue" in result.output
    assert b"Crime and Punishment" in client.get("/loans/overdue").data
