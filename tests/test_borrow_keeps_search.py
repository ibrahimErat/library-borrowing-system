"""Borrowing from a search result keeps the search (#52)."""
from app.catalog import add_book, get_book
from app.members import register_member


def flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_borrow_form_carries_the_search_text(client, db):
    add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    register_member(db, "Jane Doe", "jane@example.com")

    response = client.get("/books?q=tolkien")

    assert b'<input type="hidden" name="q" value="tolkien">' in response.data


def test_borrow_form_has_no_search_text_on_the_full_list(client, db):
    add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    register_member(db, "Jane Doe", "jane@example.com")

    response = client.get("/books")

    assert b'type="hidden" name="q"' not in response.data


def test_borrowing_from_a_search_shows_the_same_search_again(client, db):
    book_id = add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    add_book(db, "Dune", "Frank Herbert", 1)
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    response = client.post(
        f"/books/{book_id}/borrow",
        data={"member_id": str(member_id), "q": "tolkien"},
        follow_redirects=True,
    )

    assert response.request.full_path == "/books?q=tolkien"
    assert b"Jane Doe borrowed" in response.data
    assert b"The Hobbit" in response.data
    assert b"Dune" not in response.data
    assert get_book(db, book_id)["available_copies"] == 0


def test_a_refused_borrow_also_keeps_the_search(client, db):
    book_id = add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    member_id = register_member(db, "Jane Doe", "jane@example.com")
    data = {"member_id": str(member_id), "q": "tolkien"}
    client.post(f"/books/{book_id}/borrow", data=data)

    response = client.post(f"/books/{book_id}/borrow", data=data)

    assert response.headers["Location"] == "/books?q=tolkien"
    assert ("error", "No copies available.") in flashes(client)


def test_borrowing_without_a_member_also_keeps_the_search(client, db):
    book_id = add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)

    response = client.post(
        f"/books/{book_id}/borrow", data={"member_id": "", "q": "tolkien"}
    )

    assert response.headers["Location"] == "/books?q=tolkien"


def test_special_characters_in_the_search_are_encoded(client, db):
    book_id = add_book(db, "Crime & Punishment", "Fyodor Dostoevsky", 1)
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    response = client.post(
        f"/books/{book_id}/borrow",
        data={"member_id": str(member_id), "q": "crime & p"},
        follow_redirects=True,
    )

    assert response.request.args["q"] == "crime & p"
    assert b"Crime &amp; Punishment" in response.data


def test_borrowing_from_the_full_list_goes_back_to_the_full_list(client, db):
    book_id = add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    response = client.post(
        f"/books/{book_id}/borrow", data={"member_id": str(member_id)}
    )

    assert response.headers["Location"] == "/books"
