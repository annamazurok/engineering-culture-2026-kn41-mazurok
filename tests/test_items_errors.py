from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_item_gives_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_gives_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_post_without_title_gives_422():
    storage.clear()

    response = client.post("/items", json={"description": "без назви"})

    assert response.status_code == 422


def test_title_longer_than_200_chars_gives_422():
    storage.clear()

    response = client.post("/items", json={"title": "а" * 201})

    assert response.status_code == 422


def test_delete_missing_item_gives_404():
    storage.clear()

    response = client.delete("/items/999")

    assert response.status_code == 404


def test_unknown_sort_field_gives_422():
    storage.clear()

    response = client.get("/items", params={"sort": "title"})

    assert response.status_code == 422


def test_invalid_status_filter_gives_422():
    storage.clear()

    response = client.get("/items", params={"status": "archived"})

    assert response.status_code == 422


def test_created_item_is_returned_with_201_and_defaults():
    storage.clear()

    response = client.post("/items", json={"title": "Задача"})

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Задача"
    assert body["description"] == ""
    assert body["status"] == "new"


def test_deleted_item_is_gone():
    storage.clear()
    created = client.post("/items", json={"title": "Тимчасовий"})
    item_id = created.json()["id"]

    delete_response = client.delete(f"/items/{item_id}")
    get_response = client.get(f"/items/{item_id}")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
