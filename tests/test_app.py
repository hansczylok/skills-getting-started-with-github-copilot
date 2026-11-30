import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def activity_name():
    name = "Automated Test Activity"
    activities[name] = {
        "description": "An activity created for API tests",
        "schedule": "Fridays",
        "max_participants": 3,
        "participants": [],
    }

    yield name

    activities.pop(name, None)


def test_list_activities_returns_data_without_caching(client, activity_name):
    # Arrange
    email = "student@example.edu"
    activities[activity_name]["participants"].append(email)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json()[activity_name]["participants"] == [email]


def test_signup_adds_participant(client, activity_name):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }
    assert activities[activity_name]["participants"] == [email]


def test_signup_rejects_duplicate_participant(client, activity_name):
    # Arrange
    email = "student@example.edu"
    activities[activity_name]["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities[activity_name]["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.post(
        "/activities/Unknown Activity/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_all_matching_participant_entries(client, activity_name):
    # Arrange
    email = "student@example.edu"
    other_email = "other@example.edu"
    activities[activity_name]["participants"] = [email, email, other_email]

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert activities[activity_name]["participants"] == [other_email]


def test_unregister_rejects_unregistered_participant(client, activity_name):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.delete(
        "/activities/Unknown Activity/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
