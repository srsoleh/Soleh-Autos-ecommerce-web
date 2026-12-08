"""expand order statuses

Revision ID: a172babd5b1d
Revises: 3705bdd4789d
Create Date: 2026-12-03 21:15:57.941369

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a172babd5b1d'
down_revision: Union[str, Sequence[str], None] = '3705bdd4789d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint("ck_orders_status", "orders", type_="check")
    op.create_check_constraint(
        "ck_orders_status",
        "orders",
        "status IN ('PENDING', 'CONFIRMED', 'PAID', 'DELIVERED', 'CANCELLED')",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_orders_status", "orders", type_="check")
    op.create_check_constraint(
        "ck_orders_status",
        "orders",
        "status IN ('PENDING', 'PAID', 'DELIVERED')",
    )
