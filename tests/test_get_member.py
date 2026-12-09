"""get_member: look up one member by id (used by borrowing US-06 and history US-10)."""
import pytest

from app.errors import LibraryError
from app.members import get_member, register_member


def test_get_member_returns_the_member(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    assert get_member(db, member_id) == {
        "id": member_id, "name": "Jane Doe", "email": "jane@example.com"
    }


def test_get_member_returns_the_right_member_when_there_are_several(db):
    register_member(db, "Adam Smith", "adam@example.com")
    jane_id = register_member(db, "Jane Doe", "jane@example.com")

    assert get_member(db, jane_id)["name"] == "Jane Doe"


def test_get_member_raises_for_an_unknown_id(db):
    with pytest.raises(LibraryError, match="Member not found."):
        get_member(db, 999)
