"""US-09 See overdue loans (#23): the /loans/overdue page."""
from datetime import date, timedelta


def add_loan(db, days_from_today, title="Dune", returned=False):
    """Create a member, a book and a loan due `days_from_today` days from today."""
    db.execute(
        "INSERT INTO member (name, email) VALUES ('Jane Doe', 'jane@example.com')"
        " ON CONFLICT (email) DO NOTHING"
    )
    cursor = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES (?, 'Some Author', 1, ?)",
        (title, 1 if returned else 0),
    )
    due = date.today() + timedelta(days=days_from_today)
    db.execute(
        "INSERT INTO loan (member_id, book_id, borrow_date, due_date, return_date)"
        " VALUES (1, ?, ?, ?, ?)",
        (cursor.lastrowid, (due - timedelta(days=14)).isoformat(), due.isoformat(),
         date.today().isoformat() if returned else None),
    )
    db.commit()
    return due


def test_overdue_page_is_shown(client):
    response = client.get("/loans/overdue")

    assert response.status_code == 200
    assert b"Overdue loans" in response.data


def test_overdue_page_says_when_nothing_is_overdue(client):
    response = client.get("/loans/overdue")

    assert b"No overdue loans" in response.data


def test_overdue_page_lists_member_book_due_date_and_days_overdue(client, db):
    due = add_loan(db, days_from_today=-5)

    page = client.get("/loans/overdue").get_data(as_text=True)

    assert "Jane Doe" in page
    assert "jane@example.com" in page
    assert "Dune" in page
    assert due.isoformat() in page
    assert "<td>5</td>" in page
    assert "No overdue loans" not in page


def test_overdue_page_hides_loans_that_are_not_overdue(client, db):
    add_loan(db, days_from_today=3, title="Future Book")
    add_loan(db, days_from_today=0, title="Due Today Book")
    add_loan(db, days_from_today=-5, title="Returned Book", returned=True)

    page = client.get("/loans/overdue").get_data(as_text=True)

    assert "Future Book" not in page
    assert "Due Today Book" not in page
    assert "Returned Book" not in page
    assert "No overdue loans" in page


def test_navigation_links_to_the_overdue_page(client):
    page = client.get("/books").get_data(as_text=True)

    assert 'href="/loans/overdue"' in page
