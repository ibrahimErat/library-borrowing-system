from flask import Blueprint, flash, redirect, render_template, request
from app.catalog import add_book
from app.db import get_db
from app.errors import LibraryError

bp = Blueprint("books", __name__)


@bp.route("/books/new", methods=["GET", "POST"])
def new_book():
    if request.method == "GET":
        return render_template("books/new.html", book={})

    title = request.form.get("title", "")
    author = request.form.get("author", "")
    copies = request.form.get("total_copies", "")
    try:
        total_copies = int(copies)
    except ValueError:
        error = "Total copies must be a whole number of at least 1."
    else:
        try:
            add_book(get_db(), title, author, total_copies)
        except LibraryError as exc:
            error = str(exc)
        else:
            flash("Book added.", "success")
            return redirect("/books")

    entered = {"title": title, "author": author, "total_copies": copies}
    return render_template("books/new.html", book=entered, error=error), 400