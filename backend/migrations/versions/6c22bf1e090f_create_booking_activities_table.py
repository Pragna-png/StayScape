from alembic import op
import sqlalchemy as sa

revision = '6c22bf1e090f'
down_revision = 'd8be117c85e4'
branch_labels = None
depends_on = None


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
    op.drop_table('booking_activities')