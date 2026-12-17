import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, field_validator

# Mantenha em sincronia com frontend/src/constants/categories.js e units.js
Category = Literal[
    "hortifruti",
    "padaria",
    "carnes",
    "laticinios",
    "mercearia",
    "congelados",
    "bebidas",
    "limpeza",
    "higiene",
    "pet",
    "outros",
]
Unit = Literal["un", "kg", "g", "l", "ml", "pct", "cx", "dz"]

MAX_QUANTITY = 9999


def _round_quantity(value: float) -> float:
    value = round(value, 3)
    if value <= 0:
        raise ValueError("deve ser maior que zero")
    return value


def _collapse_spaces(value: str) -> str:
    return " ".join(value.split())


ItemName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    AfterValidator(_collapse_spaces),
]
Quantity = Annotated[float, Field(gt=0, le=MAX_QUANTITY), AfterValidator(_round_quantity)]


class ItemCreate(BaseModel):
    """Adicionar à lista. O item entra como "falta" (desmarcado)."""

    model_config = ConfigDict(extra="forbid")

    name: ItemName
    # Omitida = 1 num item novo; num item que já está na lista, mantém a quantidade dele.
    quantity: Quantity | None = None
    # Omitidos = usar o que o produto já lembra (ou "un" / sem categoria se for novo).
    # `category: null` explícito = sem categoria.
    unit: Unit | None = None
    category: Category | None = None


class ItemUpdate(BaseModel):
    """Atualização parcial (PATCH): só os campos enviados são alterados."""

    model_config = ConfigDict(extra="forbid")

    name: ItemName | None = None
    quantity: Quantity | None = None
    unit: Unit | None = None
    category: Category | None = None
    in_stock: bool | None = None

    @field_validator("name", "quantity", "unit", "in_stock")
    @classmethod
    def not_null(cls, value):
        # `category: null` limpa a categoria; nos demais campos null não faz sentido.
        if value is None:
            raise ValueError("não pode ser nulo")
        return value


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    name: str
    quantity: float
    unit: Unit
    category: Category | None
    # Marcado = tenho em casa; desmarcado = falta (comprar)
    in_stock: bool
    created_at: datetime
    updated_at: datetime


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    category: Category | None
    unit: Unit
    times_bought: int
    last_bought_at: datetime | None
