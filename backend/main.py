from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, constr, field_validator
from sqlalchemy.orm import Session

from database import get_db, engine, Base
from models import ShoppingItem

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ItemCreate(BaseModel):
    name: constr(min_length=1, max_length=100, strip_whitespace=True)
    quantity: int = 1

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if "<" in v or ">" in v:
            raise ValueError("HTML não permitido no nome")
        return v


class ItemUpdate(BaseModel):
    name: str | None = None
    quantity: int | None = None
    done: bool | None = None


class ItemResponse(BaseModel):
    id: int
    name: str
    quantity: int
    done: bool
    created_at: datetime

    model_config = {"from_attributes": True}


@app.get("/api/items", response_model=list[ItemResponse])
def get_items(db: Session = Depends(get_db)):
    return db.query(ShoppingItem).order_by(ShoppingItem.created_at.asc()).all()


@app.post("/api/items", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    db_item = ShoppingItem(name=item.name, quantity=item.quantity)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@app.put("/api/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate, db: Session = Depends(get_db)):
    db_item = db.query(ShoppingItem).filter(ShoppingItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.name is not None:
        db_item.name = item.name
    if item.quantity is not None:
        db_item.quantity = item.quantity
    if item.done is not None:
        db_item.done = item.done
    db.commit()
    db.refresh(db_item)
    return db_item


@app.delete("/api/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(ShoppingItem).filter(ShoppingItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(db_item)
    db.commit()
