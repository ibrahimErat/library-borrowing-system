from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from app.db import get_db
from app.catalog import add_book, delete_book, get_book, list_books, search_books, update_book
from app.errors import LibraryError
from app.limits import MAX_ID, fits_in_sqlite
from app.lending import borrow_book
from app.members import get_member, list_members
from app.catalog import check_can_delete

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
    query = request.args.get("q", "").strip()
    books = search_books(db, query) if query else list_books(db)
    return render_template(
        "books/list.html", books=books, members=list_members(db), query=query
    )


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


@bp.route(f"/books/<int(max={MAX_ID}):book_id>/edit", methods=["GET", "POST"])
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


@bp.get(f"/books/<int(max={MAX_ID}):book_id>/delete")
def confirm_delete(book_id):
    """Ask the librarian to confirm before a book is deleted (#53).

    A book on loan cannot be deleted, so we say so at once instead of asking.
    """
    db = get_db()
    try:
        book = get_book(db, book_id)
    except LibraryError:
        abort(404)
    try:
        check_can_delete(db, book_id, book["title"])
    except LibraryError as error:
        flash(str(error), "error")
        return redirect("/books")
    return render_template("books/delete.html", book=book)


@bp.post(f"/books/<int(max={MAX_ID}):book_id>/delete")
def delete(book_id):
    try:
        title = delete_book(get_db(), book_id)
    except LibraryError as error:
        flash(str(error), "error")
    else:
        flash(f"Deleted '{title}'.", "success")
    return redirect("/books")


@bp.post(f"/books/<int(max={MAX_ID}):book_id>/borrow")
def borrow(book_id):
    db = get_db()
    # Go back to the same search if the book was borrowed from one (#52).
    query = request.form.get("q", "").strip()
    back_to_list = url_for("books.books_list", q=query or None)
    try:
        member_id = int(request.form.get("member_id", ""))
    except ValueError:
        flash("Choose a member who borrows the book.", "error")
        return redirect(back_to_list)
    if not fits_in_sqlite(member_id):
        flash("Choose a member who borrows the book.", "error")
        return redirect(back_to_list)

    try:
        loan_id = borrow_book(db, member_id, book_id, date.today())
    except LibraryError as error:
        flash(str(error), "error")
        return redirect(back_to_list)

    loan = db.execute("SELECT due_date FROM loan WHERE id = ?", (loan_id,)).fetchone()
    member = get_member(db, member_id)
    book = get_book(db, book_id)
    flash(
        f"{member['name']} borrowed '{book['title']}'. Due date: {loan['due_date']}.",
        "success",
    )
    return redirect(back_to_list)
