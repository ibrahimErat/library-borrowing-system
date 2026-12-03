from .errors import LibraryError


def add_book(db, title, author, total_copies):
    """Add a new book. All copies start as available."""
    title = title.strip()
    author = author.strip()
    if not title or not author:
        raise LibraryError("Title and author are required.")
    if type(total_copies) is not int or total_copies < 1:
        raise LibraryError("Total copies must be a whole number of at least 1.")

    with db:
        cursor = db.execute(
            "INSERT INTO book (title, author, total_copies, available_copies) "
            "VALUES (?, ?, ?, ?)",
            (title, author, total_copies, total_copies),
        )
    return cursor.lastrowid