
from tests.conftest import VALID_USER


VALID_INTERVIEW = {
    "job_role": "Data Analyst",
    "difficulty": "Medium",
    "topic": "SQL",
    "num_questions": 5,
    "interview_type": "Technical",
}


def start_interview_and_get_question(client, auth_headers):
    created = client.post(
        "/api/interviews/",
        json=VALID_INTERVIEW,
        headers=auth_headers,
    )
    assert created.status_code == 201

    interview_id = created.json()["id"]

    started = client.post(
        f"/api/interviews/{interview_id}/start",
        headers=auth_headers,
    )
    assert started.status_code == 200

    question_id = started.json()["questions"][0]["id"]

    return interview_id, question_id


# ---------- Answer submission ----------

def test_submit_answer_success(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={
            "answer_text": "SQL is used to manage and query relational databases.",
            "is_skipped": False,
            "time_taken_seconds": 45,
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()

    assert body["question_id"] == question_id
    assert body["answer_text"].startswith("SQL")
    assert body["is_skipped"] is False
    assert body["time_taken_seconds"] == 45


def test_submit_skipped_answer(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={
            "answer_text": "",
            "is_skipped": True,
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_skipped"] is True


def test_empty_answer_is_rejected(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={
            "answer_text": "   ",
            "is_skipped": False,
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_negative_time_is_rejected(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={
            "answer_text": "A valid answer",
            "time_taken_seconds": -5,
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_answer_longer_than_limit_is_rejected(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={
            "answer_text": "A" * 10001,
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_submit_answer_requires_authentication(client):
    response = client.post(
        "/api/answers/question/1",
        json={"answer_text": "Test answer"},
    )

    assert response.status_code == 401


# ---------- Answer updates ----------

def test_update_existing_answer(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    url = f"/api/answers/question/{question_id}"

    first = client.post(
        url,
        json={"answer_text": "My first answer"},
        headers=auth_headers,
    )

    second = client.post(
        url,
        json={"answer_text": "My updated answer"},
        headers=auth_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]
    assert second.json()["answer_text"] == "My updated answer"


# ---------- Answer retrieval ----------

def test_get_saved_answer(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    client.post(
        f"/api/answers/question/{question_id}",
        json={"answer_text": "SQL is a database query language."},
        headers=auth_headers,
    )

    response = client.get(
        f"/api/answers/question/{question_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["question_id"] == question_id


def test_get_missing_answer_returns_404(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.get(
        f"/api/answers/question/{question_id}",
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_get_all_interview_answers(client, auth_headers):
    interview_id, question_id = start_interview_and_get_question(
        client, auth_headers
    )

    client.post(
        f"/api/answers/question/{question_id}",
        json={"answer_text": "SQL answer"},
        headers=auth_headers,
    )

    response = client.get(
        f"/api/answers/interview/{interview_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_users_cannot_submit_answers_to_others_questions(
    client, auth_headers
):
    _, question_id = start_interview_and_get_question(client, auth_headers)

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

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={"answer_text": "Unauthorized answer"},
        headers=other_headers,
    )

    assert response.status_code == 404
