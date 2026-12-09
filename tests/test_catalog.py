from app.catalog import add_book, get_book, take_copy, put_back_copy

def test_take_copy(db):
    book_id = add_book(db, "Python Basics", "John Smith", 3)

    take_copy(db, book_id)

    book = get_book(db, book_id)
    assert book["available_copies"] == 2

def test_put_back_copy(db):
    book_id = add_book(db, "Python Basics", "John Smith", 3)

    take_copy(db, book_id)
    put_back_copy(db, book_id)

    book = get_book(db, book_id)
    assert book["available_copies"] == 3

import pytest
from app.errors import LibraryError

def test_take_copy_when_none_available(db):
    book_id = add_book(db, "Python Basics", "John Smith", 1)
    take_copy(db, book_id)

    with pytest.raises(LibraryError):
        take_copy(db, book_id)

    assert get_book(db, book_id)["available_copies"] == 0

def test_put_back_copy_when_all_available(db):
    book_id = add_book(db, "Python Basics", "John Smith", 1)

    with pytest.raises(LibraryError):
        put_back_copy(db, book_id)

    assert get_book(db, book_id)["available_copies"] == 1

def test_take_copy_missing_book(db):
    with pytest.raises(LibraryError):
        take_copy(db, 99999)

def test_put_back_copy_missing_book(db):
    with pytest.raises(LibraryError):
        put_back_copy(db, 99999)