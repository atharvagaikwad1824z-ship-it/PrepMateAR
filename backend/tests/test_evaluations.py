
from tests.test_answers import start_interview_and_get_question


def create_answer(client, auth_headers, answer_text="SQL is used to manage relational databases."):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    response = client.post(
        f"/api/answers/question/{question_id}",
        json={"answer_text": answer_text},
        headers=auth_headers,
    )

    assert response.status_code == 200
    return response.json()["id"]


def test_evaluate_answer_success(client, auth_headers):
    answer_id = create_answer(client, auth_headers)

    response = client.post(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    body = response.json()
    assert body["answer_id"] == answer_id
    assert 0 <= body["correctness_score"] <= 10
    assert 0 <= body["relevance_score"] <= 10
    assert 0 <= body["completeness_score"] <= 10
    assert 0 <= body["clarity_score"] <= 10
    assert 0 <= body["final_score"] <= 10
    assert body["evaluation_source"] == "fallback"


def test_get_saved_evaluation(client, auth_headers):
    answer_id = create_answer(client, auth_headers)

    client.post(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )

    response = client.get(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["answer_id"] == answer_id


def test_evaluation_is_updated_not_duplicated(client, auth_headers):
    answer_id = create_answer(client, auth_headers)

    first = client.post(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )
    second = client.post(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]


def test_skipped_answer_cannot_be_evaluated(client, auth_headers):
    _, question_id = start_interview_and_get_question(client, auth_headers)

    answer = client.post(
        f"/api/answers/question/{question_id}",
        json={"answer_text": "", "is_skipped": True},
        headers=auth_headers,
    )

    assert answer.status_code == 200

    response = client.post(
        f"/api/evaluations/answer/{answer.json()['id']}",
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_evaluation_requires_authentication(client):
    response = client.post("/api/evaluations/answer/1")
    assert response.status_code == 401


def test_nonexistent_answer_returns_404(client, auth_headers):
    response = client.post(
        "/api/evaluations/answer/9999",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_get_evaluation_before_evaluating_returns_404(client, auth_headers):
    answer_id = create_answer(client, auth_headers)

    response = client.get(
        f"/api/evaluations/answer/{answer_id}",
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_users_cannot_evaluate_others_answers(client, auth_headers):
    answer_id = create_answer(client, auth_headers)

    other = client.post(
        "/api/auth/register",
        json={
            "email": "other@example.com",
            "password": "Passw0rd123",
            "full_name": "Other User",
        },
    )

    other_headers = {
        "Authorization": f"Bearer {other.json()['access_token']}"
    }

    response = client.post(
        f"/api/evaluations/answer/{answer_id}",
        headers=other_headers,
    )

    assert response.status_code == 404
