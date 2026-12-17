"""Regras da lista da casa. As rotas só traduzem HTTP <-> estas funções.

Os itens ficam na lista: marcado = tenho em casa, desmarcado = falta (comprar).
"""

import uuid
from collections.abc import Sequence

from sqlalchemy import Select, case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import utcnow
from app.models import Product, ShoppingItem
from app.schemas.shopping import MAX_QUANTITY, ItemCreate
from app.text import normalize_key


class DuplicateItemError(Exception):
    """Já existe outro item na lista com esse nome."""

    def __init__(self, name: str):
        super().__init__(name)
        self.name = name


def _active_items() -> Select[tuple[ShoppingItem]]:
    """Itens que estão na lista (não excluídos)."""
    return select(ShoppingItem).where(ShoppingItem.deleted_at.is_(None))


def list_items(db: Session) -> Sequence[ShoppingItem]:
    return db.scalars(_active_items().order_by(ShoppingItem.created_at)).all()


def get_active_item(db: Session, item_id: uuid.UUID) -> ShoppingItem | None:
    return db.scalar(_active_items().where(ShoppingItem.id == item_id))


def find_product(db: Session, key: str) -> Product | None:
    return db.scalar(select(Product).where(Product.key == key))


def get_or_create_product(db: Session, name: str) -> Product:
    key = normalize_key(name)
    product = find_product(db, key)
    if product is None:
        product = Product(key=key, name=name, unit="un", times_bought=0)
        db.add(product)
    return product


def create_item(db: Session, data: ItemCreate) -> tuple[ShoppingItem, bool]:
    """Coloca um item como "falta". Devolve (item, criado).

    Se o produto já está na lista (criado=False):
    - estava em casa → passa a faltar;
    - já faltava → soma a quantidade.
    """
    try:
        return _create_item(db, data)
    except IntegrityError:
        # Outro pedido criou o mesmo produto/item ao mesmo tempo (ex.: toque duplo).
        # Na segunda tentativa ele já existe e cai na regra acima.
        db.rollback()
        return _create_item(db, data)


def _create_item(db: Session, data: ItemCreate) -> tuple[ShoppingItem, bool]:
    product = get_or_create_product(db, data.name)

    if data.unit:
        product.unit = data.unit
    if "category" in data.model_fields_set:
        category = data.category
        if data.category is not None:
            product.category = data.category
    else:
        category = product.category  # categoria lembrada

    db.flush()
    existing = db.scalar(_active_items().where(ShoppingItem.product_id == product.id))
    if existing is not None:
        _mark_missing(existing, data, category)
        db.commit()
        db.refresh(existing)
        return existing, False

    item = ShoppingItem(
        product=product,
        name=product.name,
        quantity=data.quantity or 1,
        unit=data.unit or product.unit or "un",
        category=category,
        in_stock=False,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item, True


def _mark_missing(item: ShoppingItem, data: ItemCreate, category: str | None) -> None:
    unit_changed = data.unit is not None and data.unit != item.unit
    if item.in_stock or unit_changed:
        # Estava em casa (ou mudou de unidade): começa a contar de novo.
        item.in_stock = False
        if data.quantity is not None or unit_changed:
            item.quantity = data.quantity or 1
        if data.unit:
            item.unit = data.unit
    else:
        # Já faltava: soma. A conta é feita pelo banco (quantity = quantity + x) para
        # dois pedidos ao mesmo tempo não lerem o mesmo valor e perderem uma soma.
        item.quantity = func.min(
            func.round(ShoppingItem.quantity + (data.quantity or 1), 3), MAX_QUANTITY
        )
    if category is not None:
        item.category = category


def update_item(db: Session, item: ShoppingItem, changes: dict) -> ShoppingItem:
    if "name" in changes:
        _rename(db, item, changes.pop("name"))

    if changes.get("in_stock") and not item.in_stock:
        # Passou de "falta" para "tenho": conta como compra (ordena as sugestões).
        item.product.times_bought += 1
        item.product.last_bought_at = utcnow()

    for field, value in changes.items():
        setattr(item, field, value)

    # O produto aprende com as correções feitas na lista.
    if changes.get("category") is not None:
        item.product.category = changes["category"]
    if "unit" in changes:
        item.product.unit = changes["unit"]

    db.commit()
    db.refresh(item)
    return item


def _rename(db: Session, item: ShoppingItem, name: str) -> None:
    key = normalize_key(name)
    product = item.product
    if key != product.key:
        other = find_product(db, key)
        if other is None:
            # Nome novo: renomeia o produto (ex.: corrigir erro de digitação),
            # mantendo o que ele já lembra.
            product.key = key
        else:
            clash = db.scalar(
                _active_items().where(ShoppingItem.product_id == other.id, ShoppingItem.id != item.id)
            )
            if clash is not None:
                raise DuplicateItemError(clash.name)
            # O nome é de um produto que já existe (fora da lista): passa a usar ele.
            item.product = product = other
    product.name = name
    item.name = name


def delete_item(db: Session, item: ShoppingItem) -> None:
    item.deleted_at = utcnow()
    db.commit()


def restore_item(db: Session, item_id: uuid.UUID) -> ShoppingItem | None:
    item = db.scalar(
        select(ShoppingItem).where(ShoppingItem.id == item_id, ShoppingItem.deleted_at.is_not(None))
    )
    if item is None:
        return None
    if db.scalar(_active_items().where(ShoppingItem.product_id == item.product_id)) is not None:
        # O produto voltou para a lista depois de excluído: não dá para ter dois.
        raise DuplicateItemError(item.name)
    item.deleted_at = None
    db.commit()
    db.refresh(item)
    return item


def search_products(db: Session, query: str, limit: int) -> Sequence[Product]:
    """Sugestões para o campo de nome: primeiro os que começam com o texto, depois os mais comprados."""
    key = normalize_key(query)
    if not key:
        return []
    starts_with = case((Product.key.startswith(key, autoescape=True), 0), else_=1)
    return db.scalars(
        select(Product)
        .where(Product.key.contains(key, autoescape=True))
        .order_by(
            starts_with,
            Product.times_bought.desc(),
            Product.last_bought_at.desc().nulls_last(),
            Product.name,
        )
        .limit(limit)
    ).all()
