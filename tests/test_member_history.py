from app.lending import member_history


def add_member(db, name="Jane Doe", email="jane@example.com"):
    cursor = db.execute("INSERT INTO member (name, email) VALUES (?, ?)", (name, email))
    db.commit()
    return cursor.lastrowid


def add_book(db, title):
    cursor = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES (?, 'Some Author', 2, 2)",
        (title,),
    )
    db.commit()
    return cursor.lastrowid


def add_loan(db, member_id, book_id, borrowed, due, returned=None):
    cursor = db.execute(
        "INSERT INTO loan (member_id, book_id, borrow_date, due_date, return_date)"
        " VALUES (?, ?, ?, ?, ?)",
        (member_id, book_id, borrowed, due, returned),
    )
    db.commit()
    return cursor.lastrowid


def test_history_contains_only_the_loans_of_this_member(db):
    jane = add_member(db)
    john = add_member(db, "John Smith", "john@example.com")
    add_loan(db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15")
    add_loan(db, john, add_book(db, "The Hobbit"), "2026-12-02", "2026-12-16")

    history = member_history(db, jane)

    assert [row["title"] for row in history] == ["Dune"]


def test_history_shows_book_and_dates_of_a_returned_loan(db):
    jane = add_member(db)
    loan_id = add_loan(
        db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15", returned="2026-12-10"
    )

    row = member_history(db, jane)[0]

    assert row["id"] == loan_id
    assert row["title"] == "Dune"
    assert row["borrow_date"] == "2026-12-01"
    assert row["due_date"] == "2026-12-15"
    assert row["return_date"] == "2026-12-10"


def test_an_active_loan_has_no_return_date(db):
    jane = add_member(db)
    add_loan(db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15")

    assert member_history(db, jane)[0]["return_date"] is None


def test_active_loans_come_first_then_returned_ones_newest_first(db):
    jane = add_member(db)
    add_loan(db, jane, add_book(db, "Old returned"), "2026-11-01", "2026-11-15", returned="2026-11-10")
    add_loan(db, jane, add_book(db, "New returned"), "2026-12-01", "2026-12-15", returned="2026-12-05")
    add_loan(db, jane, add_book(db, "Active but older"), "2026-11-20", "2026-12-04")

    titles = [row["title"] for row in member_history(db, jane)]

    assert titles == ["Active but older", "New returned", "Old returned"]


def test_a_member_without_loans_has_an_empty_history(db):
    jane = add_member(db)

    assert member_history(db, jane) == []