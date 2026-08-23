"""
tests/e2e/test_e2e.py

End-to-end tests: start the actual Flask app on a real socket in a
background thread, then talk to it purely over HTTP using the requests
library -- exactly as a real client would.
"""

import threading
import time

import pytest
import requests
from werkzeug.serving import make_server

from app.app import create_app


class ServerThread(threading.Thread):
    def __init__(self, app, host="127.0.0.1", port=5050):
        super().__init__(daemon=True)
        self.server = make_server(host, port, app)
        self.host = host
        self.port = port

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


BASE_URL = "http://127.0.0.1:5050"


@pytest.fixture(scope="module")
def live_server():
    app = create_app()
    server = ServerThread(app)
    server.start()
    time.sleep(0.5)  # give the socket a moment to bind before we hit it
    yield BASE_URL
    server.shutdown()


def test_health_check_over_http(live_server):
    response = requests.get(f"{live_server}/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_fetch_task_over_http(live_server):
    create_response = requests.post(f"{live_server}/tasks", json={"title": "E2E task"})
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    get_response = requests.get(f"{live_server}/tasks/{task_id}")
    assert get_response.status_code == 200
    assert get_response.json()["title"] == "E2E task"


def test_full_lifecycle_over_http(live_server):
    create_response = requests.post(f"{live_server}/tasks", json={"title": "E2E lifecycle"})
    task_id = create_response.json()["id"]

    patch_response = requests.patch(f"{live_server}/tasks/{task_id}", json={"done": True})
    assert patch_response.status_code == 200
    assert patch_response.json()["done"] is True

    delete_response = requests.delete(f"{live_server}/tasks/{task_id}")
    assert delete_response.status_code == 204

    final_response = requests.get(f"{live_server}/tasks/{task_id}")
    assert final_response.status_code == 404


def test_invalid_task_returns_400_over_http(live_server):
    response = requests.post(f"{live_server}/tasks", json={})
    assert response.status_code == 400
    assert "error" in response.json()
