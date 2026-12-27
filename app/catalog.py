from .errors import LibraryError
from .limits import MAX_COPIES


def list_books(db):
    """Return all books ordered by title."""
    rows = db.execute(
        "SELECT id, title, author, total_copies, available_copies "
        "FROM book ORDER BY title"
    ).fetchall()
    return [dict(row) for row in rows]


def search_books(db, query):
    """Return books whose title or author contains the query, ignoring case."""
    query = query.strip().casefold()
    rows = db.execute(
        "SELECT id, title, author, total_copies, available_copies "
        "FROM book ORDER BY title"
    )
    return [
        row for row in rows
        if query in row["title"].casefold() or query in row["author"].casefold()
    ]


def get_book(db, book_id):
    """Return one book by its ID. Raises LibraryError if it does not exist."""
    row = db.execute(
        "SELECT id, title, author, total_copies, available_copies "
        "FROM book WHERE id = ?",
        (book_id,)
    ).fetchone()
    if row is None:
        raise LibraryError("Book not found.")
    return dict(row)


def update_book(db, book_id, title, author, total_copies):
    """Update a book while preserving the number of copies on loan."""
    title = title.strip()
    author = author.strip()
    if not title or not author:
        raise LibraryError("Title and author are required.")
    if type(total_copies) is not int or total_copies < 1:
        raise LibraryError("Total copies must be a whole number of at least 1.")
    if total_copies > MAX_COPIES:
        raise LibraryError(f"Total copies must be at most {MAX_COPIES}.")

    with db:
        updated = db.execute(
            "UPDATE book SET title = ?, author = ?, "
            "available_copies = available_copies + (? - total_copies), total_copies = ? "
            "WHERE id = ? AND ? >= total_copies - available_copies",
            (title, author, total_copies, total_copies, book_id, total_copies),
        )
        if updated.rowcount == 0:
            get_book(db, book_id)  # raises "Book not found." for an unknown id
            raise LibraryError("Total copies cannot be less than the number on loan.")


def add_book(db, title, author, total_copies):
    """Add a new book. All copies start as available."""
    title = title.strip()
    author = author.strip()
    if not title or not author:
        raise LibraryError("Title and author are required.")
    if type(total_copies) is not int or total_copies < 1:
        raise LibraryError("Total copies must be a whole number of at least 1.")
    if total_copies > MAX_COPIES:
        raise LibraryError(f"Total copies must be at most {MAX_COPIES}.")

    with db:
        cursor = db.execute(
            "INSERT INTO book (title, author, total_copies, available_copies) "
            "VALUES (?, ?, ?, ?)",
            (title, author, total_copies, total_copies),
        )
    return cursor.lastrowid


def check_can_delete(db, book_id, title):
    """Raise LibraryError if the book still has an active loan."""
    active_loans = db.execute(
        "SELECT COUNT(*) FROM loan WHERE book_id = ? AND return_date IS NULL",
        (book_id,),
    ).fetchone()[0]
    if active_loans > 0:
        raise LibraryError(
            f"'{title}' cannot be deleted because it has an active loan."
        )


def delete_book(db, book_id):
    """Delete a book that has no active loans and return its title.

    Returned loans of the book are deleted with it, because a loan must
    reference an existing book.
    """
    book = db.execute("SELECT title FROM book WHERE id = ?", (book_id,)).fetchone()
    if book is None:
        raise LibraryError("Book not found.")

    check_can_delete(db, book_id, book["title"])

    with db:
        db.execute("DELETE FROM loan WHERE book_id = ?", (book_id,))
        db.execute("DELETE FROM book WHERE id = ?", (book_id,))
    return book["title"]


# Lending commits or rolls back stock and loan changes together.
def take_copy(db, book_id):
    """Take one available copy of a book."""
    cursor = db.execute(
        "UPDATE book SET available_copies = available_copies - 1 "
        "WHERE id = ? AND available_copies > 0",
        (book_id,),
    )

    if cursor.rowcount == 0:
        get_book(db, book_id)
        raise LibraryError("No copies available.")


def put_back_copy(db, book_id):
    """Return one borrowed copy of a book."""
    cursor = db.execute(
        "UPDATE book SET available_copies = available_copies + 1 "
        "WHERE id = ? AND available_copies < total_copies",
        (book_id,),
    )

    if cursor.rowcount == 0:
        get_book(db, book_id)
        raise LibraryError("No borrowed copies to return.")
