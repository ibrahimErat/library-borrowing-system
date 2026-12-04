import pytest

from app.catalog import add_book
from app.errors import LibraryError


def books(db):
    return db.execute("SELECT * FROM book").fetchall()


def test_add_book_saves_the_book(db):
    add_book(db, "Dune", "Frank Herbert", 2)

    saved = books(db)
    assert len(saved) == 1
    assert saved[0]["title"] == "Dune"
    assert saved[0]["author"] == "Frank Herbert"
    assert saved[0]["total_copies"] == 2


def test_new_book_has_all_copies_available(db):
    add_book(db, "Dune", "Frank Herbert", 3)

    assert books(db)[0]["available_copies"] == 3


def test_add_book_removes_spaces_around_title_and_author(db):
    add_book(db, "  Dune  ", "  Frank Herbert ", 1)

    assert books(db)[0]["title"] == "Dune"
    assert books(db)[0]["author"] == "Frank Herbert"


@pytest.mark.parametrize("title, author", [
    ("", "Frank Herbert"),
    ("Dune", ""),
    ("   ", "Frank Herbert"),
    ("Dune", "   "),
])
def test_title_and_author_are_required(db, title, author):
    with pytest.raises(LibraryError):
        add_book(db, title, author, 1)

    assert books(db) == []


@pytest.mark.parametrize("copies", [0, -1, 2.5, "2", None])
def test_copies_must_be_a_whole_number_of_at_least_one(db, copies):
    with pytest.raises(LibraryError):
        add_book(db, "Dune", "Frank Herbert", copies)

    assert books(db) == []