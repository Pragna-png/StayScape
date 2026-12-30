
"""create experiences table

Revision ID: 2f13a51bb071
Revises: b9562350fd29
"""

from alembic import op
import sqlalchemy as sa

revision = '2f13a51bb071'
down_revision = 'b9562350fd29'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'experiences',

        sa.Column('id', sa.Integer(), primary_key=True, index=True),

        sa.Column(
            'resort_id',
            sa.Integer(),
            sa.ForeignKey('resorts.id'),
            nullable=False
        ),

        sa.Column('name', sa.String(length=100), nullable=False),

        sa.Column('category', sa.String(length=50), nullable=False),

        sa.Column('description', sa.Text(), nullable=False),

        sa.Column('price', sa.Integer(), nullable=False, server_default='0'),

        sa.Column('duration', sa.String(length=50), nullable=True),

        sa.Column('is_available', sa.Boolean(), nullable=False, server_default=sa.true()),

        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.func.now()
        )
    )


def downgrade() -> None:
    op.drop_table('experiences')
