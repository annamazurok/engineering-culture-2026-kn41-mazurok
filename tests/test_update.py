from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_changes_only_given_fields():
    storage.clear()
    created = client.post(
        "/items", json={"title": "Синій рюкзак", "description": "біля входу"}
    ).json()

    response = client.patch(f"/items/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["title"] == "Синій рюкзак"
    assert body["description"] == "біля входу"


def test_patch_can_change_title():
    storage.clear()
    item_id = client.post("/items", json={"title": "Ключі"}).json()["id"]

    response = client.patch(f"/items/{item_id}", json={"title": "Ключі з брелоком"})

    assert response.json()["title"] == "Ключі з брелоком"
    assert client.get(f"/items/{item_id}").json()["title"] == "Ключі з брелоком"


def test_patch_unknown_id_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404