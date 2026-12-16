def add_member(db, name="Jane Doe", email="jane@example.com"):
    cursor = db.execute("INSERT INTO member (name, email) VALUES (?, ?)", (name, email))
    db.commit()
    return cursor.lastrowid


def add_book(db, title):
    cursor = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES (?, 'Some Author', 2, 1)",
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


def test_history_page_shows_the_member_and_the_dates_of_a_loan(client, db):
    jane = add_member(db)
    add_loan(db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15", returned="2026-12-10")

    response = client.get(f"/members/{jane}/history")

    assert response.status_code == 200
    assert b"Jane Doe" in response.data
    assert b"Dune" in response.data
    assert b"2026-12-01" in response.data
    assert b"2026-12-15" in response.data
    assert b"2026-12-10" in response.data


def test_active_loan_shows_not_returned_and_a_return_button(client, db):
    jane = add_member(db)
    loan_id = add_loan(db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15")

    response = client.get(f"/members/{jane}/history")

    assert b"Not returned" in response.data
    assert f"/loans/{loan_id}/return".encode() in response.data


def test_returned_loan_has_no_return_button(client, db):
    jane = add_member(db)
    loan_id = add_loan(
        db, jane, add_book(db, "Dune"), "2026-12-01", "2026-12-15", returned="2026-12-10"
    )

    response = client.get(f"/members/{jane}/history")

    assert response.status_code == 200
    assert f"/loans/{loan_id}/return".encode() not in response.data


def test_loans_of_other_members_are_not_shown(client, db):
    jane = add_member(db)
    john = add_member(db, "John Smith", "john@example.com")
    add_loan(db, john, add_book(db, "The Hobbit"), "2026-12-02", "2026-12-16")

    response = client.get(f"/members/{jane}/history")

    assert response.status_code == 200
    assert b"The Hobbit" not in response.data


def test_member_without_loans_sees_a_message(client, db):
    jane = add_member(db)

    response = client.get(f"/members/{jane}/history")

    assert response.status_code == 200
    assert b"No loans yet" in response.data


def test_history_of_an_unknown_member_is_not_found(client):
    assert client.get("/members/99/history").status_code == 404


def test_members_list_links_to_the_history_page(client, db):
    jane = add_member(db)

    response = client.get("/members")

    assert f"/members/{jane}/history".encode() in response.data