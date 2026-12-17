import uuid

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database import DbSession
from app.models import ShoppingItem
from app.schemas.shopping import ItemCreate, ItemRead, ItemUpdate, ProductRead
from app.services import shopping as service

router = APIRouter(prefix="/api/shopping", tags=["Lista de compras"])


def get_item_or_404(db: Session, item_id: uuid.UUID) -> ShoppingItem:
    item = service.get_active_item(db, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item não encontrado")
    return item


def duplicate(error: service.DuplicateItemError) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, f"“{error.name}” já está na lista.")


# --- Itens da lista ---------------------------------------------------------


@router.get("/items", response_model=list[ItemRead])
def list_items(db: DbSession):
    return service.list_items(db)


@router.post(
    "/items",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "O produto já estava na lista: passou a faltar ou somou a quantidade"}},
)
def create_item(payload: ItemCreate, response: Response, db: DbSession):
    item, created = service.create_item(db, payload)
    if not created:
        response.status_code = status.HTTP_200_OK
    return item


@router.patch(
    "/items/{item_id}",
    response_model=ItemRead,
    responses={409: {"description": "Já existe outro item com esse nome na lista"}},
)
def update_item(item_id: uuid.UUID, payload: ItemUpdate, db: DbSession):
    item = get_item_or_404(db, item_id)
    try:
        return service.update_item(db, item, payload.model_dump(exclude_unset=True))
    except service.DuplicateItemError as error:
        db.rollback()
        raise duplicate(error) from None


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: uuid.UUID, db: DbSession):
    service.delete_item(db, get_item_or_404(db, item_id))


@router.post("/items/{item_id}/restore", response_model=ItemRead)
def restore_item(item_id: uuid.UUID, db: DbSession):
    """Desfaz a exclusão de um item."""
    try:
        item = service.restore_item(db, item_id)
    except service.DuplicateItemError as error:
        raise duplicate(error) from None
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item excluído não encontrado")
    return item


# --- Produtos (sugestões) ---------------------------------------------------


@router.get("/products", response_model=list[ProductRead])
def search_products(
    db: DbSession,
    q: str = Query("", max_length=100),
    limit: int = Query(6, ge=1, le=50),
):
    return service.search_products(db, q, limit)
