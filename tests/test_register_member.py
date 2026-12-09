"""US-05 Register a member: domain functions in app/members.py."""
import pytest

from app.errors import LibraryError
from app.members import list_members, register_member


def members(db):
    return db.execute("SELECT * FROM member").fetchall()


def test_register_member_saves_the_member(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    saved = members(db)
    assert len(saved) == 1
    assert saved[0]["id"] == member_id
    assert saved[0]["name"] == "Jane Doe"
    assert saved[0]["email"] == "jane@example.com"


def test_register_member_removes_spaces_and_lowercases_email(db):
    register_member(db, "  Jane Doe ", "  Jane@Example.COM ")

    saved = members(db)[0]
    assert saved["name"] == "Jane Doe"
    assert saved["email"] == "jane@example.com"


@pytest.mark.parametrize("name, email", [
    ("", "jane@example.com"),
    ("Jane Doe", ""),
    ("   ", "jane@example.com"),
    ("Jane Doe", "   "),
])
def test_name_and_email_are_required(db, name, email):
    with pytest.raises(LibraryError, match="Name and email are required."):
        register_member(db, name, email)

    assert members(db) == []


def test_email_must_look_like_an_email_address(db):
    with pytest.raises(LibraryError, match="valid email"):
        register_member(db, "Jane Doe", "jane.example.com")

    assert members(db) == []


def test_email_must_be_unique(db):
    register_member(db, "Jane Doe", "jane@example.com")

    with pytest.raises(LibraryError, match="already"):
        register_member(db, "Jane Roe", "jane@example.com")

    assert len(members(db)) == 1


def test_email_is_unique_regardless_of_upper_and_lower_case(db):
    register_member(db, "Jane Doe", "jane@example.com")

    with pytest.raises(LibraryError, match="already"):
        register_member(db, "Jane Roe", "JANE@example.com")

    assert len(members(db)) == 1


def test_list_members_is_empty_at_first(db):
    assert list_members(db) == []


def test_list_members_returns_members_ordered_by_name(db):
    register_member(db, "Zoe Brown", "zoe@example.com")
    register_member(db, "Adam Smith", "adam@example.com")

    names = [member["name"] for member in list_members(db)]
    assert names == ["Adam Smith", "Zoe Brown"]


def test_list_members_returns_id_name_and_email(db):
    member_id = register_member(db, "Jane Doe", "jane@example.com")

    assert list_members(db) == [
        {"id": member_id, "name": "Jane Doe", "email": "jane@example.com"}
    ]
