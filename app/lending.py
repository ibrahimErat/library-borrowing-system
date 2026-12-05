from . import catalog
from .errors import LibraryError


def return_book(db, loan_id, today):
    """Mark a loan as returned and give the copy back to the book.

    `today` is a datetime.date given by the caller. Domain functions never
    read the current date themselves, so they can be tested.
    """
    loan = db.execute(
        "SELECT book_id, return_date FROM loan WHERE id = ?", (loan_id,)
    ).fetchone()
    if loan is None:
        raise LibraryError("Loan not found.")
    if loan["return_date"] is not None:
        raise LibraryError("This book has already been returned.")

    # put_back_copy commits by itself, so it goes first: if it fails,
    # the loan is still active and nothing has been changed.
    catalog.put_back_copy(db, loan["book_id"])

    with db:
        db.execute(
            "UPDATE loan SET return_date = ? WHERE id = ?",
            (today.isoformat(), loan_id),
        )