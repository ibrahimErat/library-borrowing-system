from .errors import LibraryError


def return_book(db, loan_id, today):
    """Mark a loan as returned and give the copy back to the book.

    `today` is a datetime.date given by the caller. Domain functions never
    read the current date themselves, so they can be tested.
    """
    with db:
        updated = db.execute(
            "UPDATE loan SET return_date = ? WHERE id = ? AND return_date IS NULL",
            (today.isoformat(), loan_id),
        )
        if updated.rowcount == 0:
            exists = db.execute(
                "SELECT 1 FROM loan WHERE id = ?", (loan_id,)
            ).fetchone()
            if exists is None:
                raise LibraryError("Loan not found.")
            raise LibraryError("This book has already been returned.")

        # TODO: replace with catalog.put_back_copy once it is merged
        db.execute(
            "UPDATE book SET available_copies = available_copies + 1 "
            "WHERE id = (SELECT book_id FROM loan WHERE id = ?)",
            (loan_id,),
        )