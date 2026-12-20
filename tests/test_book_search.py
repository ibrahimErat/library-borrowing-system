from time import perf_counter

import pytest

from app import catalog


@pytest.mark.parametrize(
    ("query", "title"),
    [("mess", "Dune Messiah"), ("Herb", "Dune Messiah"), ("MÉl", "Mélusine"), ("100%", "100% Python")],
)
def test_search_matches_literal_title_or_author_fragments(db, query, title):
    catalog.add_book(db, "Dune Messiah", "Frank Herbert", 1)
    catalog.add_book(db, "Mélusine", "Sarah Monette", 1)
    catalog.add_book(db, "100% Python", "A. Writer", 1)
    catalog.add_book(db, "1000 Python Tips", "B. Writer", 1)

    assert [row["title"] for row in catalog.search_books(db, query)] == [title]


def test_search_with_no_match_returns_empty_list(db):
    catalog.add_book(db, "Dune", "Frank Herbert", 1)

    assert catalog.search_books(db, "missing") == []


def test_books_page_filters_and_preserves_query(client, db):
    catalog.add_book(db, "Dune", "Frank Herbert", 1)
    catalog.add_book(db, "Foundation", "Isaac Asimov", 1)

    response = client.get("/books", query_string={"q": "hErB"})

    assert response.status_code == 200
    assert b"Dune" in response.data
    assert b"Foundation" not in response.data
    assert b'value="hErB"' in response.data

    empty = client.get("/books", query_string={"q": "missing"})
    assert b"No books found" in empty.data

    unfiltered = client.get("/books", query_string={"q": "   "})
    assert b"Dune" in unfiltered.data
    assert b"Foundation" in unfiltered.data


def test_search_1000_books_finishes_in_under_one_second(db):
    with db:
        db.executemany(
            "INSERT INTO book (title, author, total_copies, available_copies) VALUES (?, ?, 1, 1)",
            [(f"Book {number:04d}", "Sample Author") for number in range(1000)],
        )

    start = perf_counter()
    results = catalog.search_books(db, "book 0999")
    elapsed = perf_counter() - start

    assert [row["title"] for row in results] == ["Book 0999"]
    assert elapsed < 1.0, f"Search took {elapsed:.3f}s for 1,000 books"
