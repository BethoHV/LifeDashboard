ITEMS = "/api/shopping/items"
PRODUCTS = "/api/shopping/products"


def buy(client, add, name):
    """Coloca na lista como "falta" e marca como "tenho" (conta uma compra)."""
    item = add(name, expected_status=None)
    response = client.patch(f"{ITEMS}/{item['id']}", json={"in_stock": True})
    assert response.status_code == 200


def search(client, q):
    return [p["name"] for p in client.get(PRODUCTS, params={"q": q}).json()]


def test_search_prefers_names_starting_with_the_text(client, add):
    for name in ["Farinha de arroz", "Arroz", "Feijão"]:
        add(name)
    assert search(client, "arr") == ["Arroz", "Farinha de arroz"]


def test_search_ignores_accents_and_case(client, add):
    add("Feijão")
    assert search(client, "FEIJAO") == ["Feijão"]


def test_search_ranks_most_bought_first(client, add):
    add("Leite condensado")
    buy(client, add, "Leite")
    buy(client, add, "Leite")
    assert search(client, "lei") == ["Leite", "Leite condensado"]


def test_search_with_empty_or_wildcard_text(client, add):
    add("Arroz")
    assert search(client, "") == []
    assert search(client, "%") == []  # "%" é literal, não curinga do SQL


def test_search_includes_products_removed_from_the_list(client, add):
    item = add("Arroz")
    client.delete(f"{ITEMS}/{item['id']}")
    assert search(client, "arroz") == ["Arroz"]
