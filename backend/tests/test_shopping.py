import uuid
from datetime import datetime, timezone

import pytest

URL = "/api/shopping/items"


def parse_dt(value: str) -> datetime:
    # fromisoformat só aceita "Z" a partir do Python 3.11
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def create(client, **data):
    payload = {"name": "Arroz", **data}
    response = client.post(URL, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_create_item_with_defaults(client):
    item = create(client, name="  Pão  ")
    assert item["name"] == "Pão"  # espaços removidos
    assert item["quantity"] == 1
    assert item["category"] is None
    assert item["done"] is False
    uuid.UUID(item["id"])  # id é um UUID válido
    assert parse_dt(item["created_at"]).utcoffset() == timezone.utc.utcoffset(None)


def test_create_item_with_quantity_and_category(client):
    item = create(client, name="Detergente", quantity=3, category="limpeza")
    assert item["quantity"] == 3
    assert item["category"] == "limpeza"


def test_name_with_angle_brackets_is_allowed(client):
    # O Vue já escapa o texto; não há motivo para bloquear "<" e ">".
    assert create(client, name="Feijão <1kg>")["name"] == "Feijão <1kg>"


@pytest.mark.parametrize(
    "payload",
    [
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 101},
        {"name": "Leite", "quantity": 0},
        {"name": "Leite", "quantity": -5},
        {"name": "Leite", "quantity": 1000},
        {"name": "Leite", "category": "eletronicos"},
        {"name": "Leite", "done": True},  # campo desconhecido na criação
        {},
    ],
)
def test_create_rejects_invalid_payload(client, payload):
    assert client.post(URL, json=payload).status_code == 422


def test_list_items_in_creation_order(client):
    names = ["Café", "Açúcar", "Banana"]
    for name in names:
        create(client, name=name)
    assert [i["name"] for i in client.get(URL).json()] == names


def test_patch_updates_only_sent_fields(client):
    item = create(client, name="Leite", quantity=2, category="alimentos")
    response = client.patch(f"{URL}/{item['id']}", json={"done": True})
    assert response.status_code == 200
    updated = response.json()
    assert updated["done"] is True
    assert updated["name"] == "Leite"
    assert updated["quantity"] == 2
    assert updated["category"] == "alimentos"
    assert parse_dt(updated["updated_at"]) >= parse_dt(item["updated_at"])


def test_patch_can_clear_category(client):
    item = create(client, category="bebidas")
    response = client.patch(f"{URL}/{item['id']}", json={"category": None})
    assert response.json()["category"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {"name": None},
        {"name": ""},
        {"quantity": None},
        {"quantity": 0},
        {"done": None},
        {"category": "x"},
        {"id": str(uuid.uuid4())},
    ],
)
def test_patch_rejects_invalid_payload(client, payload):
    item = create(client)
    assert client.patch(f"{URL}/{item['id']}", json=payload).status_code == 422


def test_patch_unknown_item_returns_404(client):
    assert client.patch(f"{URL}/{uuid.uuid4()}", json={"done": True}).status_code == 404


def test_invalid_id_returns_422(client):
    assert client.patch(f"{URL}/123", json={"done": True}).status_code == 422


def test_delete_item(client):
    item = create(client)
    assert client.delete(f"{URL}/{item['id']}").status_code == 204
    assert client.get(URL).json() == []
    assert client.delete(f"{URL}/{item['id']}").status_code == 404
