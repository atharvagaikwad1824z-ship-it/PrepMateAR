
import pytest

from tests.conftest import VALID_USER


VALID_INTERVIEW = {
    "job_role": "Data Analyst",
    "difficulty": "Medium",
    "topic": "SQL",
    "num_questions": 5,
    "interview_type": "Technical",
}


def create_interview(client, auth_headers, payload=None):
    return client.post(
        "/api/interviews/",
        json=payload or VALID_INTERVIEW,
        headers=auth_headers,
    )


# ---------- Interview options ----------

def test_get_interview_options(client):
    response = client.get("/api/interviews/options")

    assert response.status_code == 200
    body = response.json()

    assert "Data Analyst" in body["job_roles"]
    assert "Medium" in body["difficulties"]
    assert "SQL" in body["topics"]
    assert 5 in body["question_counts"]
    assert "Technical" in body["interview_types"]


# ---------- Interview creation ----------

def test_create_interview_success(client, auth_headers):
    response = create_interview(client, auth_headers)

    assert response.status_code == 201

    body = response.json()
    assert body["job_role"] == "Data Analyst"
    assert body["difficulty"] == "Medium"
    assert body["topic"] == "SQL"
    assert body["num_questions"] == 5
    assert body["interview_type"] == "Technical"
    assert body["status"] == "created"


@pytest.mark.parametrize(
    "field,value",
    [
        ("job_role", "Astronaut"),
        ("difficulty", "Impossible"),
        ("topic", "Cooking"),
        ("num_questions", 7),
        ("interview_type", "Gaming"),
    ],
)
def test_create_interview_rejects_invalid_values(
    client, auth_headers, field, value
):
    payload = {**VALID_INTERVIEW, field: value}

    response = create_interview(client, auth_headers, payload)

    assert response.status_code == 422


def test_create_interview_requires_authentication(client):
    response = client.post(
        "/api/interviews/",
        json=VALID_INTERVIEW,
    )

    assert response.status_code == 401


# ---------- Interview listing and ownership ----------

def test_list_my_interviews(client, auth_headers):
    create_interview(client, auth_headers)
    create_interview(client, auth_headers)

    response = client.get(
        "/api/interviews/",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_users_cannot_see_each_others_interviews(client, auth_headers):
    created = create_interview(client, auth_headers)
    interview_id = created.json()["id"]

    other = client.post(
        "/api/auth/register",
        json={
            "email": "other@example.com",
            "password": "Passw0rd123",
            "full_name": "Other User",
        },
    ).json()

    other_headers = {
        "Authorization": f"Bearer {other['access_token']}"
    }

    response = client.get(
        f"/api/interviews/{interview_id}",
        headers=other_headers,
    )

    assert response.status_code == 404


def test_get_nonexistent_interview_returns_404(client, auth_headers):
    response = client.get(
        "/api/interviews/9999",
        headers=auth_headers,
    )

    assert response.status_code == 404


# ---------- Interview starting ----------

def test_start_interview_success(client, auth_headers):
    created = create_interview(client, auth_headers)
    interview_id = created.json()["id"]

    response = client.post(
        f"/api/interviews/{interview_id}/start",
        headers=auth_headers,
    )

    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "in_progress"
    assert body["interview_id"] == interview_id
    assert len(body["questions"]) == VALID_INTERVIEW["num_questions"]


def test_start_interview_twice_does_not_duplicate_questions(
    client, auth_headers
):
    created = create_interview(client, auth_headers)
    interview_id = created.json()["id"]

    first = client.post(
        f"/api/interviews/{interview_id}/start",
        headers=auth_headers,
    )

    second = client.post(
        f"/api/interviews/{interview_id}/start",
        headers=auth_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["status"] == "in_progress"
    assert len(second.json()["questions"]) == len(first.json()["questions"])


def test_start_nonexistent_interview_returns_404(client, auth_headers):
    response = client.post(
        "/api/interviews/9999/start",
        headers=auth_headers,
    )

    assert response.status_code == 404


# ---------- Interview completion ----------

def test_cannot_complete_interview_before_starting(
    client, auth_headers
):
    created = create_interview(client, auth_headers)
    interview_id = created.json()["id"]

    response = client.post(
        f"/api/interviews/{interview_id}/complete",
        headers=auth_headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only in-progress interviews can be completed"
    )
