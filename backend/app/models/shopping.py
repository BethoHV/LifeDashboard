import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, UTCDateTime, utcnow


class Product(Base):
    """Produto já digitado alguma vez.

    Lembra a última categoria e unidade usadas e quantas vezes foi comprado,
    para sugerir nomes e preencher categoria sozinho.
    Na fase de receitas vira a base dos ingredientes.
    """

    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    # Nome normalizado (sem acento/maiúscula): "Pão" e "pao" são o mesmo produto.
    key: Mapped[str] = mapped_column(String(100), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    category: Mapped[str | None] = mapped_column(String(30))
    unit: Mapped[str] = mapped_column(String(10), default="un")
    # Quantas vezes passou de "falta" para "tenho em casa"
    times_bought: Mapped[int] = mapped_column(default=0)
    last_bought_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow, onupdate=utcnow)


class ShoppingItem(Base):
    """Um item da lista da casa.

    Os itens ficam na lista: marcado = tenho em casa, desmarcado = falta (comprar).
    """

    __tablename__ = "shopping_items"
    __table_args__ = (
        # Cada produto aparece uma vez só na lista (itens excluídos não contam).
        Index(
            "uq_shopping_items_product_id_active",
            "product_id",
            unique=True,
            sqlite_where=text("deleted_at IS NULL"),
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    # UUID em vez de inteiro: permite criar itens offline (celular/widget) sem colidir ids.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("products.id"))
    name: Mapped[str] = mapped_column(String(100))
    # Quanto comprar quando faltar
    quantity: Mapped[float] = mapped_column(default=1)
    unit: Mapped[str] = mapped_column(String(10), default="un")
    category: Mapped[str | None] = mapped_column(String(30))
    in_stock: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow, onupdate=utcnow)
    # Exclusão "suave": permite desfazer e, mais pra frente, sincronizar exclusões com o celular.
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime)

    product: Mapped[Product] = relationship()
