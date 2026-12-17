import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import DbSession
from app.models import ShoppingItem
from app.schemas.shopping import ItemCreate, ItemRead, ItemUpdate

router = APIRouter(prefix="/api/shopping/items", tags=["Lista de compras"])


def get_item_or_404(db: Session, item_id: uuid.UUID) -> ShoppingItem:
    item = db.get(ShoppingItem, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item não encontrado")
    return item


@router.get("", response_model=list[ItemRead])
def list_items(db: DbSession):
    return db.scalars(select(ShoppingItem).order_by(ShoppingItem.created_at)).all()


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, db: DbSession):
    item = ShoppingItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(item_id: uuid.UUID, payload: ItemUpdate, db: DbSession):
    item = get_item_or_404(db, item_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: uuid.UUID, db: DbSession):
    item = get_item_or_404(db, item_id)
    db.delete(item)
    db.commit()
