"""pantry list: in_stock, one item per product, drop trips

A lista passa a ser a lista da casa: os itens ficam nela,
marcado = tenho em casa, desmarcado = falta.

- shopping_items.done vira in_stock (marcado continua marcado)
- itens de compras finalizadas voltam para a lista como "tenho em casa"
- um item por produto na lista (índice único parcial, ignorando excluídos)
- shopping_trips e shopping_items.trip_id deixam de existir

Revision ID: b969c9438b6b
Revises: 578e7766b72f
Create Date: 2026-12-16 23:44:12.493301

"""
from datetime import datetime, timezone
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b969c9438b6b'
down_revision: Union[str, Sequence[str], None] = '578e7766b72f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

INDEX = 'uq_shopping_items_product_id_active'
ACTIVE = sa.text('deleted_at IS NULL')


def upgrade() -> None:
    bind = op.get_bind()
    items = sa.table(
        'shopping_items',
        sa.column('id', sa.Uuid()),
        sa.column('product_id', sa.Uuid()),
        sa.column('trip_id', sa.Uuid()),
        sa.column('done', sa.Boolean()),
        sa.column('updated_at', sa.DateTime()),
        sa.column('deleted_at', sa.DateTime()),
    )
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # 1) Dados: deixar um item só por produto, sem perder nada que estava na lista.
    #    Prioridade: o que está na lista e falta > o que está na lista e tenho >
    #    o último comprado numa compra finalizada (volta como "tenho em casa").
    #    Os outros viram itens excluídos (continuam no banco).
    rows = bind.execute(
        sa.select(items.c.id, items.c.product_id, items.c.trip_id, items.c.done, items.c.updated_at)
        .where(items.c.deleted_at.is_(None))
    ).all()

    def priority(row):
        in_list = row.trip_id is None
        return (in_list, in_list and not row.done, row.updated_at)

    best: dict = {}
    for row in rows:
        current = best.get(row.product_id)
        if current is None or priority(row) > priority(current):
            best[row.product_id] = row

    keep = {row.id for row in best.values()}
    for row in rows:
        if row.id not in keep:
            bind.execute(items.update().where(items.c.id == row.id).values(deleted_at=now))
        elif row.trip_id is not None:
            bind.execute(items.update().where(items.c.id == row.id).values(trip_id=None, done=True))

    # 2) Estrutura
    with op.batch_alter_table('shopping_items', schema=None) as batch_op:
        batch_op.drop_constraint('fk_shopping_items_trip_id_shopping_trips', type_='foreignkey')
        batch_op.drop_column('trip_id')
        batch_op.alter_column('done', new_column_name='in_stock', existing_type=sa.Boolean(), existing_nullable=False)

    op.create_index(
        INDEX, 'shopping_items', ['product_id'], unique=True,
        sqlite_where=ACTIVE, postgresql_where=ACTIVE,
    )
    op.drop_table('shopping_trips')


def downgrade() -> None:
    # Os itens continuam na lista (marcados = done); o histórico não é recriado.
    op.create_table('shopping_trips',
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('finished_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_shopping_trips'))
    )
    op.drop_index(INDEX, table_name='shopping_items', sqlite_where=ACTIVE, postgresql_where=ACTIVE)

    with op.batch_alter_table('shopping_items', schema=None) as batch_op:
        batch_op.alter_column('in_stock', new_column_name='done', existing_type=sa.Boolean(), existing_nullable=False)
        batch_op.add_column(sa.Column('trip_id', sa.Uuid(), nullable=True))
        batch_op.create_foreign_key('fk_shopping_items_trip_id_shopping_trips', 'shopping_trips', ['trip_id'], ['id'])
