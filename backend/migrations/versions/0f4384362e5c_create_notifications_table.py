"""create notifications table

Revision ID: 0f4384362e5c
Revises: 6c22bf1e090f
Create Date: 2026-12-21 17:07:18.196257

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0f4384362e5c'
down_revision: Union[str, Sequence[str], None] = '6c22bf1e090f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.create_table(
        'notifications',

        sa.Column('id', sa.Integer(), primary_key=True),

        sa.Column(
            'user_id',
            sa.Integer(),
            sa.ForeignKey('users.id'),
            nullable=False
        ),

        sa.Column(
            'booking_id',
            sa.Integer(),
            sa.ForeignKey('bookings.id'),
            nullable=True
        ),

        sa.Column('title', sa.String(100), nullable=False),

        sa.Column('message', sa.Text(), nullable=False),

        sa.Column(
            'is_read',
            sa.Boolean(),
            nullable=False,
            server_default=sa.false()
        ),

        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        )
    )


def downgrade() -> None:
    op.drop_table('notifications')

