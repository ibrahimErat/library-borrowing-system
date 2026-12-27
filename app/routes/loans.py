from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.db import get_db
from app.errors import LibraryError
from app.limits import MAX_ID, fits_in_sqlite
from app.lending import overdue_loans, return_book

bp = Blueprint("loans", __name__)


@bp.get("/loans/overdue")
def overdue():
    loans = overdue_loans(get_db(), date.today())
    return render_template("loans/overdue.html", loans=loans)


@bp.post(f"/loans/<int(max={MAX_ID}):loan_id>/return")
def return_loan(loan_id):
    try:
        return_book(get_db(), loan_id, date.today())
    except LibraryError as exc:
        flash(str(exc), "error")
    else:
        flash("Book returned.", "success")

    member_id = request.form.get("member_id", type=int)
    if member_id is not None and fits_in_sqlite(member_id):
        return redirect(url_for("members.history", member_id=member_id))
    return redirect("/books")