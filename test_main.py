import pytest
from fastapi.testclient import TestClient

from main import app, reset_db


@pytest.fixture(autouse=True)
def clear_store():
    reset_db()
    yield
    reset_db()


client = TestClient(app)


@pytest.mark.parametrize("hearts", [1, 2, 3])
def test_create_quest_valid_hearts(hearts: int):
    response = client.post(
        "/quests",
        json={"title": f"Quest {hearts}", "description": "Valid quest", "hearts": hearts},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == "1"
    assert data["title"] == f"Quest {hearts}"
    assert data["hearts"] == hearts
    assert data["message"] == "Quest created successfully"


@pytest.mark.parametrize("invalid_hearts", [0, -1, 4, 10, "two", True, False, 2.5])
def test_create_quest_invalid_hearts(invalid_hearts):
    response = client.post(
        "/quests",
        json={"title": "Invalid Quest", "hearts": invalid_hearts},
    )
    assert response.status_code == 422


def test_create_quest_blank_title_rejected():
    response = client.post(
        "/quests",
        json={"title": "   ", "hearts": 2},
    )
    assert response.status_code == 422


def test_get_quest_success():
    created = client.post(
        "/quests",
        json={"title": "Find the Key", "description": "Check the library", "hearts": 2},
    )
    assert created.status_code == 201
    quest_id = created.json()["id"]

    fetched = client.get(f"/quests/{quest_id}")
    assert fetched.status_code == 200
    assert fetched.json() == {
        "id": quest_id,
        "title": "Find the Key",
        "description": "Check the library",
        "hearts": 2,
    }


def test_get_quest_unknown_id_returns_404():
    response = client.get("/quests/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

    response_alpha = client.get("/quests/does-not-exist")
    assert response_alpha.status_code == 404


def test_frontend_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Quests FastAPI Tester" in response.text

