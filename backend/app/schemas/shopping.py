import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

# Mantenha em sincronia com frontend/src/constants/categories.js
Category = Literal["alimentos", "limpeza", "higiene", "bebidas", "outros"]

ItemName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Quantity = Annotated[int, Field(ge=1, le=999)]


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: ItemName
    quantity: Quantity = 1
    category: Category | None = None


class ItemUpdate(BaseModel):
    """Atualização parcial (PATCH): só os campos enviados são alterados."""

    model_config = ConfigDict(extra="forbid")

    name: ItemName | None = None
    quantity: Quantity | None = None
    category: Category | None = None
    done: bool | None = None

    @field_validator("name", "quantity", "done")
    @classmethod
    def not_null(cls, value):
        # `category: null` limpa a categoria; nos demais campos null não faz sentido.
        if value is None:
            raise ValueError("não pode ser nulo")
        return value


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    quantity: int
    category: Category | None
    done: bool
    created_at: datetime
    updated_at: datetime
