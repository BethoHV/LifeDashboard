"""products, trips, units and soft delete

- products: memória de nomes (categoria/unidade lembradas, vezes comprado)
- shopping_trips: compras finalizadas (histórico)
- shopping_items: product_id, trip_id, unit, deleted_at; quantity passa a aceitar decimais
- categorias por corredor: "alimentos" vira "mercearia"

Revision ID: 578e7766b72f
Revises: 24eb6885b327
Create Date: 2026-12-16 23:16:44.308839

"""
import unicodedata
import uuid
from datetime import datetime, timezone
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '578e7766b72f'
down_revision: Union[str, Sequence[str], None] = '24eb6885b327'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Categorias novas que, num downgrade, voltam a ser "alimentos"
FOOD_CATEGORIES = ("hortifruti", "padaria", "carnes", "laticinios", "mercearia", "congelados")


def _normalize_key(text: str) -> str:
    # Cópia de app.text.normalize_key: migrações não devem depender do código do app.
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.casefold().split())


def upgrade() -> None:
    op.create_table('products',
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('key', sa.String(length=100), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('category', sa.String(length=30), nullable=True),
    sa.Column('unit', sa.String(length=10), nullable=False),
    sa.Column('times_bought', sa.Integer(), nullable=False),
    sa.Column('last_bought_at', sa.DateTime(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_products')),
    sa.UniqueConstraint('key', name=op.f('uq_products_key'))
    )
    op.create_table('shopping_trips',
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('finished_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_shopping_trips'))
    )

    # 1) Colunas novas aceitando NULL, para não quebrar linhas que já existem
    with op.batch_alter_table('shopping_items', schema=None) as batch_op:
        batch_op.add_column(sa.Column('product_id', sa.Uuid(), nullable=True))
        batch_op.add_column(sa.Column('trip_id', sa.Uuid(), nullable=True))
        batch_op.add_column(sa.Column('unit', sa.String(length=10), nullable=True))
        batch_op.add_column(sa.Column('deleted_at', sa.DateTime(), nullable=True))
        batch_op.alter_column('quantity',
               existing_type=sa.INTEGER(),
               type_=sa.Float(),
               existing_nullable=False)

    # 2) Dados: unidade padrão, categorias por corredor e um produto para cada nome
    bind = op.get_bind()
    items = sa.table(
        'shopping_items',
        sa.column('id', sa.Uuid()),
        sa.column('name', sa.String()),
        sa.column('category', sa.String()),
        sa.column('unit', sa.String()),
        sa.column('product_id', sa.Uuid()),
    )
    products = sa.table(
        'products',
        sa.column('id', sa.Uuid()),
        sa.column('key', sa.String()),
        sa.column('name', sa.String()),
        sa.column('category', sa.String()),
        sa.column('unit', sa.String()),
        sa.column('times_bought', sa.Integer()),
        sa.column('created_at', sa.DateTime()),
        sa.column('updated_at', sa.DateTime()),
    )
    bind.execute(items.update().values(unit='un'))
    bind.execute(items.update().where(items.c.category == 'alimentos').values(category='mercearia'))

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    product_ids: dict[str, uuid.UUID] = {}
    for item_id, name, category in bind.execute(sa.select(items.c.id, items.c.name, items.c.category)).all():
        key = _normalize_key(name)
        if key not in product_ids:
            product_ids[key] = uuid.uuid4()
            bind.execute(products.insert().values(
                id=product_ids[key], key=key, name=name, category=category,
                unit='un', times_bought=0, created_at=now, updated_at=now,
            ))
        bind.execute(items.update().where(items.c.id == item_id).values(product_id=product_ids[key]))

    # 3) Agora as colunas podem ser obrigatórias e ganhar as chaves estrangeiras
    with op.batch_alter_table('shopping_items', schema=None) as batch_op:
        batch_op.alter_column('product_id', existing_type=sa.Uuid(), nullable=False)
        batch_op.alter_column('unit', existing_type=sa.String(length=10), nullable=False)
        batch_op.create_foreign_key(batch_op.f('fk_shopping_items_trip_id_shopping_trips'), 'shopping_trips', ['trip_id'], ['id'])
        batch_op.create_foreign_key(batch_op.f('fk_shopping_items_product_id_products'), 'products', ['product_id'], ['id'])


def downgrade() -> None:
    items = sa.table('shopping_items', sa.column('category', sa.String()))
    op.execute(items.update().where(items.c.category.in_(FOOD_CATEGORIES)).values(category='alimentos'))
    op.execute(items.update().where(items.c.category == 'pet').values(category='outros'))

    with op.batch_alter_table('shopping_items', schema=None) as batch_op:
        batch_op.drop_constraint(batch_op.f('fk_shopping_items_product_id_products'), type_='foreignkey')
        batch_op.drop_constraint(batch_op.f('fk_shopping_items_trip_id_shopping_trips'), type_='foreignkey')
        batch_op.alter_column('quantity',
               existing_type=sa.Float(),
               type_=sa.INTEGER(),
               existing_nullable=False)
        batch_op.drop_column('deleted_at')
        batch_op.drop_column('unit')
        batch_op.drop_column('trip_id')
        batch_op.drop_column('product_id')

    op.drop_table('shopping_trips')
    op.drop_table('products')
