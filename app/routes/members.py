from flask import Blueprint, flash, redirect, render_template, request

from app.db import get_db
from app.errors import LibraryError
from app.members import list_members, register_member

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
