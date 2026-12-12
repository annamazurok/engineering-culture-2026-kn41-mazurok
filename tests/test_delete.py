from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_removes_item_from_list():
    storage.clear()
    item_id = client.post("/items", json={"title": "Синій рюкзак"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_repeated_delete_returns_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Ключі з брелоком"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404
