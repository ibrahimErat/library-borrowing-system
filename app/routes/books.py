from flask import Blueprint, flash, redirect

from app.catalog import delete_book
from app.db import get_db
from app.errors import LibraryError

bp = Blueprint("books", __name__)


@bp.post("/books/<int:book_id>/delete")
def delete(book_id):
    try:
        title = delete_book(get_db(), book_id)
    except LibraryError as error:
        flash(str(error), "error")
    else:
        flash(f"Deleted '{title}'.", "success")
    return redirect("/books")
