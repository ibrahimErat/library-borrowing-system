from .errors import LibraryError


def delete_book(db, book_id):
    """Delete a book that has no active loans and return its title.

    Returned loans of the book are deleted with it, because a loan must
    reference an existing book.
    """
    book = db.execute("SELECT title FROM book WHERE id = ?", (book_id,)).fetchone()
    if book is None:
        raise LibraryError("Book not found.")

    active_loans = db.execute(
        "SELECT COUNT(*) FROM loan WHERE book_id = ? AND return_date IS NULL",
        (book_id,),
    ).fetchone()[0]
    if active_loans > 0:
        raise LibraryError(
            f"'{book['title']}' cannot be deleted because it has an active loan."
        )

    with db:
        db.execute("DELETE FROM loan WHERE book_id = ?", (book_id,))
        db.execute("DELETE FROM book WHERE id = ?", (book_id,))
    return book["title"]
