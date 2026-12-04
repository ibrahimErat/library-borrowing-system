"""US-04 Delete a book (#18)."""
import pytest

from app.catalog import delete_book
from app.errors import LibraryError


def insert_book(db, title="Dune", author="Frank Herbert", copies=2):
    cursor = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies)"
        " VALUES (?, ?, ?, ?)",
        (title, author, copies, copies),
    )
    db.commit()
    return cursor.lastrowid


def insert_member(db):
    cursor = db.execute(
        "INSERT INTO member (name, email) VALUES ('Jane Doe', 'jane@example.com')"
    )
    db.commit()
    return cursor.lastrowid


def insert_loan(db, book_id, member_id, return_date=None):
    db.execute(
        "INSERT INTO loan (member_id, book_id, borrow_date, due_date, return_date)"
        " VALUES (?, ?, '2026-11-01', '2026-11-15', ?)",
        (member_id, book_id, return_date),
    )
    db.commit()


def book_exists(db, book_id):
    row = db.execute("SELECT 1 FROM book WHERE id = ?", (book_id,)).fetchone()
    return row is not None


def flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


# --- catalog.delete_book ---------------------------------------------------

def test_book_without_loans_is_deleted(db):
    book_id = insert_book(db)

    delete_book(db, book_id)

    assert not book_exists(db, book_id)


def test_other_books_are_kept(db):
    dune = insert_book(db, "Dune")
    hobbit = insert_book(db, "The Hobbit", "J.R.R. Tolkien")

    delete_book(db, dune)

    assert book_exists(db, hobbit)


def test_book_with_active_loan_cannot_be_deleted(db):
    book_id = insert_book(db)
    insert_loan(db, book_id, insert_member(db))

    with pytest.raises(LibraryError, match="active loan"):
        delete_book(db, book_id)

    assert book_exists(db, book_id)


def test_book_with_only_returned_loans_can_be_deleted(db):
    book_id = insert_book(db)
    insert_loan(db, book_id, insert_member(db), return_date="2026-11-10")

    delete_book(db, book_id)

    assert not book_exists(db, book_id)


def test_deleting_a_missing_book_raises_an_error(db):
    with pytest.raises(LibraryError, match="not found"):
        delete_book(db, 999)


# --- POST /books/<id>/delete -----------------------------------------------

def test_delete_button_removes_book_and_goes_back_to_list(app, client):
    with app.app_context():
        from app.db import get_db
        book_id = insert_book(get_db())

    response = client.post(f"/books/{book_id}/delete")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/books")
    assert ("success", "Deleted 'Dune'.") in flashes(client)
    with app.app_context():
        assert not book_exists(get_db(), book_id)


def test_delete_with_active_loan_shows_error(app, client):
    with app.app_context():
        from app.db import get_db
        db = get_db()
        book_id = insert_book(db)
        insert_loan(db, book_id, insert_member(db))

    response = client.post(f"/books/{book_id}/delete")

    assert response.status_code == 302
    categories = [category for category, _ in flashes(client)]
    assert categories == ["error"]
    with app.app_context():
        assert book_exists(get_db(), book_id)


def test_delete_needs_post(client):
    response = client.get("/books/1/delete")

    assert response.status_code == 405


def test_delete_button_posts_to_the_delete_route(app):
    with app.test_request_context():
        from flask import render_template_string
        html = render_template_string(
            '{% include "books/_delete_button.html" %}',
            book={"id": 7, "title": "Alice's <Adventures>"},
        )

    assert 'method="post"' in html
    assert 'action="/books/7/delete"' in html
    assert "<Adventures>" not in html
    assert "onsubmit" not in html and "<script" not in html


def test_book_list_shows_a_delete_button_for_each_book(app, client):
    with app.app_context():
        from app.db import get_db
        book_id = insert_book(get_db())

    response = client.get("/books")

    assert f'action="/books/{book_id}/delete"'.encode() in response.data


def test_deleted_book_disappears_from_the_list(app, client):
    with app.app_context():
        from app.db import get_db
        book_id = insert_book(get_db(), "Dune")

    client.post(f"/books/{book_id}/delete")
    response = client.get("/books")

    assert b"<td>Dune</td>" not in response.data
