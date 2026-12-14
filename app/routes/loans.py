from datetime import date

from flask import Blueprint, flash, redirect, render_template
from app.db import get_db
from app.errors import LibraryError
from app.lending import overdue_loans, return_book

bp = Blueprint("loans", __name__)


@bp.get("/loans/overdue")
def overdue():
    loans = overdue_loans(get_db(), date.today())
    return render_template("loans/overdue.html", loans=loans)


@bp.post("/loans/<int:loan_id>/return")
def return_loan(loan_id):
    try:
        return_book(get_db(), loan_id, date.today())
    except LibraryError as exc:
        flash(str(exc), "error")
    else:
        flash("Book returned.", "success")
    return redirect("/books")
