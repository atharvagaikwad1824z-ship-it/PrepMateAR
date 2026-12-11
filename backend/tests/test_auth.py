from app.core.security import create_access_token, hash_password, verify_password
from tests.conftest import VALID_USER


def login(client, email=VALID_USER["email"], password=VALID_USER["password"]):
    # The login endpoint takes form data; "username" holds the email
    return client.post("/api/auth/login", data={"username": email, "password": password})


# ---- Registration (TC1) ----------------------------------------------------

def test_register_success(client):
    response = client.post("/api/auth/register", json=VALID_USER)
    assert response.status_code == 201
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == VALID_USER["email"]
    assert "password" not in body["user"]
    assert "hashed_password" not in body["user"]


def test_register_duplicate_email_rejected(client, registered_user):
    response = client.post("/api/auth/register", json=VALID_USER)
    assert response.status_code == 409


def test_register_duplicate_email_is_case_insensitive(client, registered_user):
    shouted = {**VALID_USER, "email": VALID_USER["email"].upper()}
    assert client.post("/api/auth/register", json=shouted).status_code == 409


def test_register_weak_password_rejected(client):
    for bad in ["short1", "onlyletters", "12345678"]:
        response = client.post("/api/auth/register", json={**VALID_USER, "password": bad})
        assert response.status_code == 422, bad


def test_register_invalid_email_rejected(client):
    response = client.post("/api/auth/register", json={**VALID_USER, "email": "not-an-email"})
    assert response.status_code == 422


def test_password_is_stored_hashed(client, registered_user):
    from sqlalchemy import select
    from app.dependencies import get_db
    from app.main import app
    from app.models import User

    db = next(app.dependency_overrides[get_db]())
    user = db.scalar(select(User))
    assert user.hashed_password != VALID_USER["password"]
    assert user.hashed_password.startswith("$2")  # bcrypt marker
    db.close()


# ---- Login (TC1) and invalid credentials -----------------------------------

def test_login_success(client, registered_user):
    response = login(client)
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_email_is_case_insensitive(client, registered_user):
    assert login(client, email=VALID_USER["email"].upper()).status_code == 200


def test_login_wrong_password(client, registered_user):
    response = login(client, password="WrongPassw0rd")
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_unknown_email_gives_same_error(client, registered_user):
    unknown = login(client, email="nobody@example.com")
    wrong_pw = login(client, password="WrongPassw0rd")
    assert unknown.status_code == 401
    assert unknown.json() == wrong_pw.json()  # nothing reveals which emails exist


# ---- JWT and protected routes ----------------------------------------------

def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_with_valid_token(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == VALID_USER["email"]


def test_me_with_garbage_token(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert response.status_code == 401


def test_me_with_expired_token(client, registered_user):
    expired = create_access_token(registered_user["user"]["id"], expires_minutes=-1)
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_token_for_deleted_user_is_rejected(client):
    ghost_token = create_access_token(9999)  # valid signature, but no such user
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {ghost_token}"})
    assert response.status_code == 401


def test_profile_requires_token(client):
    assert client.get("/api/users/profile").status_code == 401
    assert client.put("/api/users/profile", json={"bio": "x"}).status_code == 401


# ---- Profile management ----------------------------------------------------

def test_new_user_has_empty_profile(client, auth_headers):
    response = client.get("/api/users/profile", headers=auth_headers)
    assert response.status_code == 200
    profile = response.json()["profile"]
    assert profile["target_role"] is None
    assert profile["preferred_topics"] == []


def test_update_profile(client, auth_headers):
    payload = {
        "full_name": "Atharva G",
        "target_role": "Data Analyst",
        "experience_level": "Student",
        "preferred_topics": ["SQL", "Excel", "SQL"],
    }
    response = client.put("/api/users/profile", json=payload, headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["full_name"] == "Atharva G"
    assert body["profile"]["target_role"] == "Data Analyst"
    assert body["profile"]["preferred_topics"] == ["SQL", "Excel"]  # duplicate removed

    # And it persists
    again = client.get("/api/users/profile", headers=auth_headers).json()
    assert again["profile"]["target_role"] == "Data Analyst"


def test_partial_update_keeps_other_fields(client, auth_headers):
    client.put("/api/users/profile", json={"target_role": "QA Engineer"}, headers=auth_headers)
    client.put("/api/users/profile", json={"bio": "Hello"}, headers=auth_headers)
    profile = client.get("/api/users/profile", headers=auth_headers).json()["profile"]
    assert profile["target_role"] == "QA Engineer"
    assert profile["bio"] == "Hello"


def test_invalid_role_and_topic_rejected(client, auth_headers):
    bad_role = client.put("/api/users/profile", json={"target_role": "Astronaut"}, headers=auth_headers)
    bad_topic = client.put("/api/users/profile", json={"preferred_topics": ["Cooking"]}, headers=auth_headers)
    assert bad_role.status_code == 422
    assert bad_topic.status_code == 422


def test_users_cannot_see_each_others_profile(client, auth_headers):
    client.put("/api/users/profile", json={"bio": "Private bio"}, headers=auth_headers)

    other = client.post(
        "/api/auth/register",
        json={"email": "other@example.com", "password": "Passw0rd123", "full_name": "Other User"},
    ).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}

    profile = client.get("/api/users/profile", headers=other_headers).json()["profile"]
    assert profile["bio"] is None  # the first user's bio is not visible


# ---- Security helpers ------------------------------------------------------

def test_hash_and_verify_password():
    hashed = hash_password("Passw0rd123")
    assert hashed != "Passw0rd123"
    assert verify_password("Passw0rd123", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_same_password_gives_different_hashes():
    assert hash_password("Passw0rd123") != hash_password("Passw0rd123")  # random salt