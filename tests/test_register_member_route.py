"""US-05 Register a member: pages /members and /members/new."""
from app.members import register_member


def count_members(db):
    return db.execute("SELECT COUNT(*) FROM member").fetchone()[0]


def test_register_form_is_shown(client):
    response = client.get("/members/new")

    assert response.status_code == 200
    assert b"Register a member" in response.data
    assert b'name="name"' in response.data
    assert b'name="email"' in response.data


def test_valid_form_saves_the_member_and_redirects_to_the_list(client, db):
    response = client.post(
        "/members/new", data={"name": "Jane Doe", "email": "jane@example.com"}
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/members"
    member = db.execute("SELECT * FROM member").fetchone()
    assert member["name"] == "Jane Doe"
    assert member["email"] == "jane@example.com"


def test_registered_member_appears_in_the_member_list(client):
    client.post(
        "/members/new", data={"name": "Jane Doe", "email": "jane@example.com"}
    )

    response = client.get("/members")

    assert response.status_code == 200
    assert b"Jane Doe" in response.data
    assert b"jane@example.com" in response.data


def test_success_message_is_shown_after_registering(client):
    response = client.post(
        "/members/new",
        data={"name": "Jane Doe", "email": "jane@example.com"},
        follow_redirects=True,
    )

    assert b"Member registered." in response.data


def test_empty_name_shows_an_error_and_saves_nothing(client, db):
    response = client.post(
        "/members/new", data={"name": "", "email": "jane@example.com"}
    )

    assert response.status_code == 400
    assert b"Name and email are required." in response.data
    assert count_members(db) == 0


def test_empty_email_shows_an_error_and_saves_nothing(client, db):
    response = client.post("/members/new", data={"name": "Jane Doe", "email": ""})

    assert response.status_code == 400
    assert b"Name and email are required." in response.data
    assert count_members(db) == 0


def test_duplicate_email_shows_an_error_and_saves_nothing(client, db):
    register_member(db, "Jane Doe", "jane@example.com")

    response = client.post(
        "/members/new", data={"name": "Jane Roe", "email": "jane@example.com"}
    )

    assert response.status_code == 400
    assert b"already" in response.data
    assert count_members(db) == 1


def test_form_keeps_what_the_user_typed_after_an_error(client):
    response = client.post(
        "/members/new", data={"name": "Jane Doe", "email": ""}
    )

    assert b'value="Jane Doe"' in response.data


def test_empty_member_list_says_so(client):
    response = client.get("/members")

    assert response.status_code == 200
    assert b"No members yet" in response.data


def test_member_list_links_to_the_register_form(client):
    response = client.get("/members")

    assert b'href="/members/new"' in response.data
