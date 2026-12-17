import uuid
from datetime import datetime, timezone

import pytest

from app.services import shopping as service

URL = "/api/shopping/items"


def parse_dt(value: str) -> datetime:
    # fromisoformat só aceita "Z" a partir do Python 3.11
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def items(client):
    return client.get(URL).json()


def names(client):
    return [i["name"] for i in items(client)]


def set_in_stock(client, item, value=True):
    response = client.patch(f"{URL}/{item['id']}", json={"in_stock": value})
    assert response.status_code == 200, response.text
    return response.json()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_new_item_starts_missing(add):
    item = add("  Pão   de  forma ")
    assert item["name"] == "Pão de forma"  # espaços sobrando removidos
    assert item["quantity"] == 1
    assert item["unit"] == "un"
    assert item["category"] is None
    assert item["in_stock"] is False  # entra como "falta"
    uuid.UUID(item["id"])
    uuid.UUID(item["product_id"])
    assert parse_dt(item["created_at"]).utcoffset() == timezone.utc.utcoffset(None)


def test_create_item_with_decimal_quantity_unit_and_category(add):
    item = add("Banana", quantity=1.5, unit="kg", category="hortifruti")
    assert (item["quantity"], item["unit"], item["category"]) == (1.5, "kg", "hortifruti")


def test_quantity_is_rounded_to_three_decimals(add):
    assert add("Queijo", quantity=0.12345, unit="kg")["quantity"] == 0.123


def test_name_with_angle_brackets_is_allowed(add):
    # O Vue já escapa o texto; não há motivo para bloquear "<" e ">".
    assert add("Feijão <1kg>")["name"] == "Feijão <1kg>"


@pytest.mark.parametrize(
    "payload",
    [
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 101},
        {"name": "Leite", "quantity": 0},
        {"name": "Leite", "quantity": -5},
        {"name": "Leite", "quantity": 0.0001},  # vira 0 ao arredondar
        {"name": "Leite", "quantity": 10000},
        {"name": "Leite", "unit": "barril"},
        {"name": "Leite", "category": "eletronicos"},
        {"name": "Leite", "category": "alimentos"},  # categoria antiga, substituída por corredores
        {"name": "Leite", "in_stock": True},  # campo não aceito na criação
        {"name": "Leite", "done": True},  # campo antigo
        {},
    ],
)
def test_create_rejects_invalid_payload(client, payload):
    assert client.post(URL, json=payload).status_code == 422


def test_list_items_in_creation_order(client, add):
    for name in ["Café", "Açúcar", "Banana"]:
        add(name)
    assert names(client) == ["Café", "Açúcar", "Banana"]


# --- Tenho em casa / falta ---------------------------------------------------


def test_checked_items_stay_in_the_list(client, add):
    leite = add("Leite")
    assert set_in_stock(client, leite)["in_stock"] is True
    assert [(i["name"], i["in_stock"]) for i in items(client)] == [("Leite", True)]
    assert set_in_stock(client, leite, False)["in_stock"] is False


def test_adding_item_that_is_in_stock_marks_it_missing(client, add):
    leite = set_in_stock(client, add("Leite", quantity=2))
    again = add("leite", expected_status=200)
    assert again["id"] == leite["id"]
    assert again["in_stock"] is False
    assert again["quantity"] == 2  # sem quantidade digitada, mantém a de sempre
    assert again["name"] == "Leite"  # mantém o nome do item


def test_adding_in_stock_item_with_quantity_replaces_it(client, add):
    set_in_stock(client, add("Leite", quantity=2))
    assert add("Leite", expected_status=200, quantity=6)["quantity"] == 6


def test_adding_missing_item_sums_quantity(client, add):
    first = add("Leite", quantity=1)
    merged = add("  LEITE ", expected_status=200, quantity=2)
    assert merged["id"] == first["id"]
    assert merged["quantity"] == 3
    assert add("leite", expected_status=200)["quantity"] == 4  # sem quantidade: +1
    assert names(client) == ["Leite"]


def test_summed_quantity_is_rounded_and_capped(add):
    add("Queijo", quantity=0.1, unit="kg")
    assert add("Queijo", expected_status=200, quantity=0.2, unit="kg")["quantity"] == 0.3
    add("Ovos", quantity=9998)
    assert add("Ovos", expected_status=200, quantity=5)["quantity"] == 9999


def test_adding_with_another_unit_replaces_quantity_and_unit(client, add):
    add("Queijo", quantity=1)
    item = add("Queijo", expected_status=200, quantity=300, unit="g")
    assert (item["quantity"], item["unit"]) == (300, "g")
    assert len(items(client)) == 1


def test_accents_do_not_create_a_new_item(add):
    first = add("Pão")
    assert add("pao", expected_status=200)["id"] == first["id"]


def test_product_created_concurrently_is_merged_instead_of_failing(add, monkeypatch):
    # Simula dois pedidos ao mesmo tempo: a busca não acha o produto,
    # mas outro pedido já o criou quando este tenta inserir.
    add("Leite")
    lookups = []
    original = service.find_product

    def miss_first_lookup(db, key):
        lookups.append(key)
        return None if len(lookups) == 1 else original(db, key)

    monkeypatch.setattr(service, "find_product", miss_first_lookup)
    assert add("leite", expected_status=200)["quantity"] == 2
    assert len(lookups) == 2


def test_checking_an_item_counts_as_a_purchase(client, add):
    leite = add("Leite")
    set_in_stock(client, leite)
    set_in_stock(client, leite)  # já estava em casa: não conta de novo
    set_in_stock(client, leite, False)
    set_in_stock(client, leite)
    product = client.get("/api/shopping/products", params={"q": "leite"}).json()[0]
    assert product["times_bought"] == 2
    assert product["last_bought_at"] is not None


# --- Memória de categoria e unidade -------------------------------------------


def test_product_remembers_category_and_unit(client, add):
    first = add("Banana", unit="kg", category="hortifruti")
    client.delete(f"{URL}/{first['id']}")
    again = add("banana")
    assert again["id"] != first["id"]
    assert (again["category"], again["unit"], again["name"]) == ("hortifruti", "kg", "Banana")


def test_explicit_null_category_is_respected(client, add):
    first = add("Banana", category="hortifruti")
    client.delete(f"{URL}/{first['id']}")
    assert add("Banana", category=None)["category"] is None


def test_editing_category_teaches_the_product(client, add):
    first = add("Sabão")
    client.patch(f"{URL}/{first['id']}", json={"category": "limpeza"})
    client.delete(f"{URL}/{first['id']}")
    assert add("sabao")["category"] == "limpeza"


# --- Edição -------------------------------------------------------------------


def test_patch_updates_only_sent_fields(client, add):
    item = add("Leite", quantity=2, category="laticinios")
    updated = set_in_stock(client, item)
    assert (updated["name"], updated["quantity"], updated["category"]) == ("Leite", 2, "laticinios")
    assert parse_dt(updated["updated_at"]) >= parse_dt(item["updated_at"])


def test_rename_fixes_the_product(client, add):
    item = add("Detergnte", category="limpeza", unit="un")
    renamed = client.patch(f"{URL}/{item['id']}", json={"name": "Detergente"}).json()
    assert renamed["name"] == "Detergente"
    assert renamed["product_id"] == item["product_id"]  # mesmo produto, nome corrigido
    products = client.get("/api/shopping/products", params={"q": "deter"}).json()
    assert [p["name"] for p in products] == ["Detergente"]
    assert add("detergente", expected_status=200)["id"] == item["id"]


def test_rename_and_change_category_together(client, add):
    item = add("Cafe")
    edited = client.patch(f"{URL}/{item['id']}", json={"name": "Café", "category": "mercearia"}).json()
    assert (edited["name"], edited["category"]) == ("Café", "mercearia")


def test_rename_to_a_product_outside_the_list_reuses_it(client, add):
    old = add("Leite integral", category="laticinios")
    client.delete(f"{URL}/{old['id']}")
    item = add("Leite")
    renamed = client.patch(f"{URL}/{item['id']}", json={"name": "leite integral"}).json()
    assert renamed["product_id"] == old["product_id"]
    assert renamed["name"] == "leite integral"


def test_rename_to_an_item_already_in_the_list_returns_409(client, add):
    add("Leite")
    cafe = add("Café")
    response = client.patch(f"{URL}/{cafe['id']}", json={"name": "LEITE", "category": "bebidas"})
    assert response.status_code == 409
    assert response.json()["detail"] == "“Leite” já está na lista."
    # Nada mudou
    assert [(i["name"], i["category"]) for i in items(client)] == [("Leite", None), ("Café", None)]


def test_patch_can_clear_category(client, add):
    item = add(category="bebidas")
    assert client.patch(f"{URL}/{item['id']}", json={"category": None}).json()["category"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {"name": None},
        {"name": ""},
        {"quantity": None},
        {"quantity": 0},
        {"unit": None},
        {"unit": "x"},
        {"in_stock": None},
        {"done": True},
        {"category": "x"},
        {"id": str(uuid.uuid4())},
    ],
)
def test_patch_rejects_invalid_payload(client, add, payload):
    item = add()
    assert client.patch(f"{URL}/{item['id']}", json=payload).status_code == 422


def test_patch_unknown_item_returns_404(client):
    assert client.patch(f"{URL}/{uuid.uuid4()}", json={"in_stock": True}).status_code == 404


def test_invalid_id_returns_422(client):
    assert client.patch(f"{URL}/123", json={"in_stock": True}).status_code == 422


# --- Excluir e desfazer -------------------------------------------------------


def test_delete_and_restore_item(client, add):
    item = add()
    assert client.delete(f"{URL}/{item['id']}").status_code == 204
    assert items(client) == []
    assert client.delete(f"{URL}/{item['id']}").status_code == 404
    assert client.patch(f"{URL}/{item['id']}", json={"in_stock": True}).status_code == 404

    restored = client.post(f"{URL}/{item['id']}/restore")
    assert restored.status_code == 200
    assert restored.json()["id"] == item["id"]
    assert names(client) == ["Arroz"]


def test_restore_when_product_is_back_in_the_list_returns_409(client, add):
    item = add("Leite")
    client.delete(f"{URL}/{item['id']}")
    add("Leite")
    assert client.post(f"{URL}/{item['id']}/restore").status_code == 409


def test_restore_item_that_is_not_deleted_returns_404(client, add):
    item = add()
    assert client.post(f"{URL}/{item['id']}/restore").status_code == 404
    assert client.post(f"{URL}/{uuid.uuid4()}/restore").status_code == 404
