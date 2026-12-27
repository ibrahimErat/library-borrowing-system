def make_loan(db, total=2, available=1):
    """One member (id 1), one book and one active loan (id 1)."""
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


def return_date(db, loan_id):
    return db.execute(
        "SELECT return_date FROM loan WHERE id = ?", (loan_id,)
    ).fetchone()[0]


def flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_return_from_the_history_page_goes_back_to_that_history(client, db):
    loan_id = make_loan(db)

    response = client.post(f"/loans/{loan_id}/return", data={"member_id": "1"})

    assert response.status_code == 302
    assert response.headers["Location"] == "/members/1/history"
    assert return_date(db, loan_id) is not None
    assert ("success", "Book returned.") in flashes(client)


def test_a_failed_return_also_goes_back_to_the_history(client, db):
    loan_id = make_loan(db)
    client.post(f"/loans/{loan_id}/return", data={"member_id": "1"})

    response = client.post(f"/loans/{loan_id}/return", data={"member_id": "1"})

    assert response.headers["Location"] == "/members/1/history"
    assert ("error", "This book has already been returned.") in flashes(client)


def test_a_member_id_that_is_not_a_number_is_ignored(client, db):
    loan_id = make_loan(db)

    response = client.post(f"/loans/{loan_id}/return", data={"member_id": "abc"})

    assert response.headers["Location"] == "/books"


def test_the_history_page_sends_the_member_id_with_the_return_button(client, db):
    make_loan(db)

    response = client.get("/members/1/history")

    assert b'name="member_id"' in response.data
    assert b'value="1"' in response.data