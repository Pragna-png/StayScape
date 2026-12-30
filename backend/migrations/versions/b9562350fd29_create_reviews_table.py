"""create reviews table

Revision ID: b9562350fd29
Revises: d0d18b2e6dfc
Create Date: 2026-12-18 18:40:23.402011

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'b9562350fd29'
down_revision: Union[str, Sequence[str], None] = 'd0d18b2e6dfc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'reviews',
        sa.Column('id', sa.Integer(), primary_key=True, index=True),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('resort_id', sa.Integer(), nullable=False),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('comment', sa.Text(), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.func.now()
        ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.ForeignKeyConstraint(['resort_id'], ['resorts.id'])
    )


def downgrade() -> None:
    op.drop_table('reviews')
