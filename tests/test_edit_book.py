import pytest

from app.errors import LibraryError


@pytest.fixture
def book_id(db):
    cursor = db.execute(
        "INSERT INTO book (title, author, total_copies, available_copies) "
        "VALUES (?, ?, ?, ?)",
        ("Original title", "Original author", 5, 3),
    )
    db.commit()
    return cursor.lastrowid


def test_edit_book_form_shows_current_values(client, book_id):
    edit_url = f"/books/{book_id}/edit"
    listing = client.get("/books")
    assert edit_url.encode() in listing.data

    response = client.get(edit_url)

    assert response.status_code == 200
    assert b"Original title" in response.data
    assert b"Original author" in response.data
    assert b'value="5"' in response.data


def test_edit_book_saves_details_and_recalculates_available_copies(client, db, book_id):
    response = client.post(
        f"/books/{book_id}/edit",
        data={"title": "Updated title", "author": "Updated author", "total_copies": "4"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert response.request.path == "/books"
    assert b"Updated title" in response.data
    book = db.execute(
        "SELECT title, author, total_copies, available_copies FROM book WHERE id = ?",
        (book_id,),
    ).fetchone()
    assert tuple(book) == ("Updated title", "Updated author", 4, 2)


@pytest.mark.parametrize(
    ("title", "total_copies"),
    [("", 5), ("Updated title", 1)],
    ids=["empty-title", "below-loaned-copies"],
)
def test_update_book_rejects_invalid_changes(db, book_id, title, total_copies):
    from app.catalog import update_book

    with pytest.raises(LibraryError):
        update_book(db, book_id, title, "Updated author", total_copies)

    book = db.execute(
        "SELECT title, author, total_copies, available_copies FROM book WHERE id = ?",
        (book_id,),
    ).fetchone()
    assert tuple(book) == ("Original title", "Original author", 5, 3)
