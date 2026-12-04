"""US-02 List books with availability (#16)."""
import pytest

from app.catalog import add_book, get_book, list_books
from app.errors import LibraryError


def test_empty_catalogue_shows_no_books_yet(client):
    response = client.get("/books")

    assert response.status_code == 200
    assert b"No books yet" in response.data


def test_books_are_ordered_by_title(db):
    add_book(db, "The Hobbit", "J.R.R. Tolkien", 1)
    add_book(db, "Dune", "Frank Herbert", 1)
    add_book(db, "Clean Code", "Robert C. Martin", 1)

    titles = [book["title"] for book in list_books(db)]

    assert titles == ["Clean Code", "Dune", "The Hobbit"]


def test_list_shows_title_author_and_copies(client, db):
    add_book(db, "Dune", "Frank Herbert", 3)

    response = client.get("/books")

    assert b"<td>Dune</td>" in response.data
    assert b"<td>Frank Herbert</td>" in response.data
    assert b"<td>3</td>" in response.data


def test_book_with_no_available_copies_is_marked_not_available(client, db):
    book_id = add_book(db, "Dune", "Frank Herbert", 1)
    db.execute("UPDATE book SET available_copies = 0 WHERE id = ?", (book_id,))
    db.commit()

    response = client.get("/books")

    assert b"Not available" in response.data


def test_get_book_returns_the_book(db):
    book_id = add_book(db, "Dune", "Frank Herbert", 2)

    assert get_book(db, book_id)["title"] == "Dune"


def test_get_book_raises_for_an_unknown_id(db):
    with pytest.raises(LibraryError, match="not found"):
        get_book(db, 999)


def test_edit_page_of_unknown_book_is_not_found(client):
    response = client.get("/books/999/edit")

    assert response.status_code == 404
