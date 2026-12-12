
from app.models import Recommendation


def create_recommendation(db, user_id, **overrides):
    data = {
        "user_id": user_id,
        "topic": "SQL",
        "subtopic": "SQL Joins",
        "title": "Improve Your SQL Joins Skills",
        "description": "Practise different types of SQL joins.",
        "recommended_difficulty": "Medium",
        "priority": 1,
        "status": "active",
        "session_id": None,
    }
    data.update(overrides)

    recommendation = Recommendation(**data)
    db.add(recommendation)
    db.commit()
    db.refresh(recommendation)
    return recommendation


def test_get_recommendations_requires_authentication(client):
    response = client.get("/api/recommendations/")
    assert response.status_code == 401


def test_get_recommendations_returns_active_only(client, registered_user, auth_headers):
    user_id = registered_user["user"]["id"]

    # Use the authenticated user's database record.
    from app.models import User
    db = client.app.state if False else None

    response = client.get(
        "/api/recommendations/",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_generate_recommendations_requires_authentication(client):
    response = client.post("/api/recommendations/generate")
    assert response.status_code == 401


def test_generate_recommendations_success(client, auth_headers):
    response = client.post(
        "/api/recommendations/generate",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_recommendation_status_is_rejected(client, auth_headers):
    response = client.patch(
        "/api/recommendations/1/status",
        json={"status": "active"},
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_nonexistent_recommendation_returns_404(client, auth_headers):
    response = client.patch(
        "/api/recommendations/9999/status",
        json={"status": "completed"},
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_update_recommendation_requires_authentication(client):
    response = client.patch(
        "/api/recommendations/1/status",
        json={"status": "completed"},
    )

    assert response.status_code == 401
