import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def activity(monkeypatch):
    name = "Test Activity"
    details = {
        "description": "An activity for API tests",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 3,
        "participants": [],
    }
    monkeypatch.setitem(activities, name, details)
    return name, details


def test_get_activities_returns_list_and_no_store_header(client, activity):
    # Arrange
    activity_name, _ = activity

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert activity_name in response.json()


def test_signup_adds_participant(client, activity):
    # Arrange
    activity_name, details = activity
    email = "student@example.com"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert details["participants"] == [email]


def test_signup_rejects_duplicate_participant(client, activity):
    # Arrange
    activity_name, details = activity
    email = "student@example.com"
    details["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert details["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "student@example.com"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, activity):
    # Arrange
    activity_name, details = activity
    email = "student@example.com"
    details["participants"].append(email)

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity_name}"}
    assert details["participants"] == []


def test_unregister_rejects_unregistered_participant(client, activity):
    # Arrange
    activity_name, details = activity
    email = "student@example.com"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert details["participants"] == []


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "student@example.com"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
