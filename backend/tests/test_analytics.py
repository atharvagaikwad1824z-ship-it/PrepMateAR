
def test_analytics_dashboard_requires_authentication(client):
    response = client.get("/api/analytics/dashboard")
    assert response.status_code == 401


def test_analytics_dashboard_success(client, auth_headers):
    response = client.get(
        "/api/analytics/dashboard",
        headers=auth_headers,
    )

    assert response.status_code == 200

    body = response.json()

    assert "summary" in body
    assert "score_trend" in body

    summary = body["summary"]

    assert summary["total_interviews"] == 0
    assert summary["completed_interviews"] == 0
    assert summary["in_progress_interviews"] == 0
    assert summary["average_score"] == 0
    assert summary["best_score"] == 0
    assert summary["total_questions_answered"] == 0

    assert body["score_trend"] == []


def test_analytics_counts_created_interview(client, auth_headers):
    interview_data = {
        "job_role": "Data Analyst",
        "difficulty": "Medium",
        "topic": "SQL",
        "num_questions": 5,
        "interview_type": "Technical",
    }

    created = client.post(
        "/api/interviews/",
        json=interview_data,
        headers=auth_headers,
    )

    assert created.status_code == 201

    response = client.get(
        "/api/analytics/dashboard",
        headers=auth_headers,
    )

    assert response.status_code == 200

    summary = response.json()["summary"]

    assert summary["total_interviews"] == 1
    assert summary["completed_interviews"] == 0
    assert summary["in_progress_interviews"] == 0


def test_analytics_counts_in_progress_interview(client, auth_headers):
    interview_data = {
        "job_role": "Data Analyst",
        "difficulty": "Medium",
        "topic": "SQL",
        "num_questions": 5,
        "interview_type": "Technical",
    }

    created = client.post(
        "/api/interviews/",
        json=interview_data,
        headers=auth_headers,
    )

    interview_id = created.json()["id"]

    started = client.post(
        f"/api/interviews/{interview_id}/start",
        headers=auth_headers,
    )

    assert started.status_code == 200

    response = client.get(
        "/api/analytics/dashboard",
        headers=auth_headers,
    )

    assert response.status_code == 200

    summary = response.json()["summary"]

    assert summary["total_interviews"] == 1
    assert summary["in_progress_interviews"] == 1


def test_analytics_does_not_expose_other_users_data(client, auth_headers):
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

    interview_data = {
        "job_role": "Data Analyst",
        "difficulty": "Medium",
        "topic": "SQL",
        "num_questions": 5,
        "interview_type": "Technical",
    }

    client.post(
        "/api/interviews/",
        json=interview_data,
        headers=other_headers,
    )

    response = client.get(
        "/api/analytics/dashboard",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["summary"]["total_interviews"] == 0
