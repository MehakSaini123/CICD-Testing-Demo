"""
tests/integration/test_api.py

Integration tests: exercise the Flask routes together with the real
TaskStore and validation logic, using Flask's test client.
"""

import pytest

from app.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_tasks_starts_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Buy milk"})
    assert response.status_code == 201
    body = response.get_json()
    assert body["title"] == "Buy milk"
    assert body["done"] is False
    assert body["id"] == 1


def test_create_task_with_invalid_data_returns_400(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_get_task_by_id(client):
    create_response = client.post("/tasks", json={"title": "Walk the dog"})
    task_id = create_response.get_json()["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Walk the dog"


def test_get_nonexistent_task_returns_404(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404


def test_full_task_lifecycle(client):
    """Create, read, update, then delete a task -- verifying the whole
    flow works together, not just each endpoint in isolation."""
    create_response = client.post("/tasks", json={"title": "Finish report"})
    assert create_response.status_code == 201
    task_id = create_response.get_json()["id"]

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.get_json()["done"] is False

    patch_response = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert patch_response.status_code == 200
    assert patch_response.get_json()["done"] is True

    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204

    final_get = client.get(f"/tasks/{task_id}")
    assert final_get.status_code == 404


def test_list_reflects_multiple_created_tasks(client):
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second"})

    response = client.get("/tasks")
    titles = [t["title"] for t in response.get_json()]
    assert titles == ["First", "Second"]
