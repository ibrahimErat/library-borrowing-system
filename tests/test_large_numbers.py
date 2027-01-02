"""Very large numbers in forms and URLs must not crash the app (#55).

SQLite stores integers only up to 2**63 - 1. Bigger values used to raise
OverflowError and give a 500 error. Now they are refused cleanly.
"""

HUGE = "99999999999999999999"  # bigger than 2**63 - 1


def add_book_and_member(db):
    db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES ('Dune', 'Frank Herbert', 2, 2)"
    )
    db.execute("INSERT INTO member (name, email) VALUES ('Jane Doe', 'jane@example.com')")
    db.commit()


def test_a_huge_book_id_in_the_url_is_not_found(client):
    assert client.get(f"/books/{HUGE}/edit").status_code == 404
    assert client.get(f"/books/{HUGE}/delete").status_code == 404
    # Werkzeug answers 405 here: no route accepts this id for POST. Not a crash.
    assert client.post(f"/books/{HUGE}/delete").status_code in (404, 405)
    assert client.post(f"/books/{HUGE}/borrow", data={"member_id": "1"}).status_code in (404, 405)


def test_a_huge_member_id_in_the_url_is_not_found(client):
    assert client.get(f"/members/{HUGE}/history").status_code == 404


def test_a_huge_loan_id_in_the_url_is_not_found(client):
    assert client.post(f"/loans/{HUGE}/return").status_code == 404


def test_huge_copies_are_refused_with_a_message(client):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": HUGE},
    )

    assert response.status_code == 400
    assert b"at most 1000" in response.data


def test_copies_above_the_limit_are_refused(client):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": "1001"},
    )

    assert response.status_code == 400


def test_copies_at_the_limit_are_accepted(client):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": "1000"},
    )

    assert response.status_code == 302


def test_editing_to_huge_copies_is_refused(client, db):
    add_book_and_member(db)

    response = client.post(
        "/books/1/edit",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": HUGE},
    )

    assert response.status_code == 400
    assert b"at most 1000" in response.data


def test_a_huge_member_id_in_the_borrow_form_is_refused(client, db):
    add_book_and_member(db)

    response = client.post("/books/1/borrow", data={"member_id": HUGE})

    assert response.status_code == 302
    assert db.execute("SELECT COUNT(*) FROM loan").fetchone()[0] == 0
    assert db.execute("SELECT available_copies FROM book WHERE id = 1").fetchone()[0] == 2


def test_a_huge_member_id_in_the_return_form_does_not_crash(client, db):
    add_book_and_member(db)

    response = client.post("/loans/1/return", data={"member_id": HUGE})

    assert response.status_code == 302
    assert response.headers["Location"] == "/books"
