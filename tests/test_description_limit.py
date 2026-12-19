from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_description_over_limit_is_rejected():
    storage.clear()
    response = client.post("/items", json={"title": "Запис", "description": "x" * 2001})
    assert response.status_code == 422


def test_description_at_limit_is_accepted():
    storage.clear()
    response = client.post("/items", json={"title": "Запис", "description": "x" * 2000})
    assert response.status_code == 201
