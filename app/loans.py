from datetime import date

from .errors import LibraryError


def return_book(db, loan_id, today=None):
    """Mark a loan as returned and give the copy back to the book."""
    today = today or date.today()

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

        db.execute(
            "UPDATE book SET available_copies = available_copies + 1 "
            "WHERE id = (SELECT book_id FROM loan WHERE id = ?)",
            (loan_id,),
        )