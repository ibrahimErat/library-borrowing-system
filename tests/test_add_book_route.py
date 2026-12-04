def count_books(db):
    return db.execute("SELECT COUNT(*) FROM book").fetchone()[0]


def test_add_book_form_is_shown(client):
    response = client.get("/books/new")

    assert response.status_code == 200
    assert b"Add a book" in response.data


def test_valid_form_saves_the_book_and_redirects(client, db):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": "2"},
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/books"
    book = db.execute("SELECT * FROM book").fetchone()
    assert book["title"] == "Dune"
    assert book["available_copies"] == 2


def test_empty_title_shows_an_error_and_saves_nothing(client, db):
    response = client.post(
        "/books/new",
        data={"title": "", "author": "Frank Herbert", "total_copies": "2"},
    )

    assert response.status_code == 400
    assert b"Title and author are required." in response.data
    assert count_books(db) == 0


def test_empty_author_shows_an_error_and_saves_nothing(client, db):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "", "total_copies": "2"},
    )

    assert response.status_code == 400
    assert count_books(db) == 0


def test_copies_that_are_not_valid_show_an_error(client, db):
    for bad in ["0", "-3", "2.5", "abc", ""]:
        response = client.post(
            "/books/new",
            data={"title": "Dune", "author": "Frank Herbert", "total_copies": bad},
        )

        assert response.status_code == 400, bad
        assert b"whole number of at least 1" in response.data
    assert count_books(db) == 0


def test_form_keeps_what_the_user_typed_after_an_error(client):
    response = client.post(
        "/books/new",
        data={"title": "Dune", "author": "", "total_copies": "2"},
    )

    assert b'value="Dune"' in response.data

def test_new_book_appears_in_the_book_list(client):
    client.post(
        "/books/new",
        data={"title": "Dune", "author": "Frank Herbert", "total_copies": "2"},
    )

    response = client.get("/books")

    assert b"Dune" in response.data
    assert b"Frank Herbert" in response.data


def test_book_list_links_to_the_add_book_form(client):
    response = client.get("/books")

    assert b'href="/books/new"' in response.data
