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


def available_copies(db):
    return db.execute("SELECT available_copies FROM book WHERE id = 1").fetchone()[0]


def return_date(db, loan_id):
    return db.execute(
        "SELECT return_date FROM loan WHERE id = ?", (loan_id,)
    ).fetchone()[0]


def flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_return_route_returns_the_book_and_redirects(client, db):
    loan_id = make_loan(db, total=2, available=1)

    response = client.post(f"/loans/{loan_id}/return")

    assert response.status_code == 302
    assert response.headers["Location"] == "/books"
    assert return_date(db, loan_id) is not None
    assert available_copies(db) == 2
    assert ("success", "Book returned.") in flashes(client)


def test_returning_twice_shows_an_error_and_changes_nothing(client, db):
    loan_id = make_loan(db, total=2, available=1)
    client.post(f"/loans/{loan_id}/return")
    client.post(f"/loans/{loan_id}/return")

    assert available_copies(db) == 2
    assert ("error", "This book has already been returned.") in flashes(client)


def test_returning_an_unknown_loan_shows_an_error(client, db):
    response = client.post("/loans/99/return")

    assert response.status_code == 302
    assert ("error", "Loan not found.") in flashes(client)


def test_return_route_does_not_accept_get(client):
    response = client.get("/loans/1/return")

    assert response.status_code == 405