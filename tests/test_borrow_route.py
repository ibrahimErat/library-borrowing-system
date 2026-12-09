"""US-06 Borrow a book (#20): the Borrow button on the book list."""
from app.catalog import add_book, get_book
from app.members import register_member


def flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_book_list_has_a_borrow_form_with_members(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    register_member(db, "Jane Doe", "jane@example.com")

    response = client.get("/books")

    assert f'action="/books/{book_id}/borrow"'.encode() in response.data
    assert b'name="member_id"' in response.data
    assert b"Jane Doe" in response.data


def test_borrow_form_is_hidden_when_no_copies_are_available(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    client.post(f"/books/{book_id}/borrow", data={"member_id": str(member_id)})

    response = client.get("/books")

    assert f'action="/books/{book_id}/borrow"'.encode() not in response.data


def test_borrowing_shows_the_due_date_and_goes_back_to_the_list(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 2)
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    response = client.post(
        f"/books/{book_id}/borrow", data={"member_id": str(member_id)}
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/books")
    category, message = flashes(client)[0]
    assert category == "success"
    assert "Jane Doe borrowed 'Dune'" in message
    assert "Due date:" in message
    assert get_book(db, book_id)["available_copies"] == 1


def test_broken_rule_is_shown_as_an_error(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    first = register_member(db, "Jane Doe", "jane@example.com")
    second = register_member(db, "John Smith", "john@example.com")
    client.post(f"/books/{book_id}/borrow", data={"member_id": str(first)})

    response = client.post(f"/books/{book_id}/borrow", data={"member_id": str(second)})

    assert response.status_code == 302
    assert flashes(client) == [("error", "No copies available.")]


def test_missing_member_choice_is_an_error(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)

    client.post(f"/books/{book_id}/borrow", data={"member_id": ""})

    assert flashes(client)[0][0] == "error"
    assert get_book(db, book_id)["available_copies"] == 1


def test_borrow_needs_post(client):
    assert client.get("/books/1/borrow").status_code == 405
