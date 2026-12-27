from flask import Blueprint, abort, flash, redirect, render_template, request

from app.db import get_db
from app.errors import LibraryError
from app.lending import member_history
from app.members import get_member, list_members, register_member
from app.limits import MAX_ID

bp = Blueprint("members", __name__)


@bp.get("/members")
def members_list():
    return render_template("members/list.html", members=list_members(get_db()))


@bp.route("/members/new", methods=["GET", "POST"])
def new_member():
    if request.method == "GET":
        return render_template("members/new.html", member={})

    entered = {
        "name": request.form.get("name", ""),
        "email": request.form.get("email", ""),
    }
    try:
        register_member(get_db(), entered["name"], entered["email"])
    except LibraryError as exc:
        return render_template(
            "members/new.html", member=entered, error=str(exc)
        ), 400

    flash("Member registered.", "success")
    return redirect("/members")


@bp.get(f"/members/<int(max={MAX_ID}):member_id>/history")
def history(member_id):
    db = get_db()
    try:
        member = get_member(db, member_id)
    except LibraryError:
        abort(404)
    return render_template(
        "members/history.html", member=member, loans=member_history(db, member_id)
    )