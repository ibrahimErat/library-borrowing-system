from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from app.db import get_db
from app.catalog import add_book, delete_book, get_book, list_books, update_book
from app.errors import LibraryError

bp = Blueprint("books", __name__)


def _entered_values():
    """The values the user typed, so the form can be shown again after an error."""
    return {
        "title": request.form.get("title", ""),
        "author": request.form.get("author", ""),
        "total_copies": request.form.get("total_copies", ""),
    }


def _read_book_form():
    """Read the book form. Returns the typed values and the copies as an int.

    Raises LibraryError if the number of copies is not a whole number.
    """
    entered = _entered_values()
    try:
        copies = int(entered["total_copies"])
    except ValueError:
        raise LibraryError("Total copies must be a whole number of at least 1.")
    return entered, copies


@bp.get("/books")
def books_list():
    db = get_db()
    books = list_books(db)
    return render_template("books/list.html", books=books)


@bp.route("/books/new", methods=["GET", "POST"])
def new_book():
    if request.method == "GET":
        return render_template("books/new.html", book={})

    try:
        entered, copies = _read_book_form()
        add_book(get_db(), entered["title"], entered["author"], copies)
    except LibraryError as exc:
        return render_template(
            "books/new.html", book=_entered_values(), error=str(exc)
        ), 400

    flash("Book added.", "success")
    return redirect("/books")


@bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    db = get_db()
    try:
        book = get_book(db, book_id)
    except LibraryError:
        abort(404)
    if request.method == "GET":
        return render_template("books/edit.html", book=book)

    try:
        entered, copies = _read_book_form()
        update_book(db, book_id, entered["title"], entered["author"], copies)
    except LibraryError as exc:
        return render_template(
            "books/edit.html", book=_entered_values(), error=str(exc)
        ), 400

    flash("Book updated.", "success")
    return redirect(url_for("books.books_list"))


@bp.post("/books/<int:book_id>/delete")
def delete(book_id):
    try:
        title = delete_book(get_db(), book_id)
    except LibraryError as error:
        flash(str(error), "error")
    else:
        flash(f"Deleted '{title}'.", "success")
    return redirect("/books")
