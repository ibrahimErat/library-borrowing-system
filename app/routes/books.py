from flask import Blueprint, abort, redirect, render_template, request, url_for
from app.db import get_db
from app.catalog import get_book, list_books, update_book
from app.errors import LibraryError

bp = Blueprint("books", __name__)

@bp.get("/books")
def books_list():
    db = get_db()
    books = list_books(db)
    return render_template("books/list.html", books=books)


@bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    db = get_db()
    book = get_book(db, book_id)
    if book is None:
        abort(404)
    if request.method == "GET":
        return render_template("books/edit.html", book=book)

    title = request.form.get("title", "")
    author = request.form.get("author", "")
    copies = request.form.get("total_copies", "")
    try:
        total_copies = int(copies)
    except ValueError:
        error = "Total copies must be a whole number of at least 1."
    else:
        try:
            update_book(db, book_id, title, author, total_copies)
        except LibraryError as exc:
            error = str(exc)
        else:
            return redirect(url_for("books.books_list"))

    entered = {"title": title, "author": author, "total_copies": copies}
    return render_template("books/edit.html", book=entered, error=error), 400
