"""initial_schema_with_room_id_pk

Revision ID: aa55a35162f7
Revises: 
Create Date: 2025-12-29 12:05:00.663911

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aa55a35162f7'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: Drop old users table and create new one with room_id as PK."""
    # Drop the old table (if it exists)
    op.execute("DROP TABLE IF EXISTS users")

    # Create new users table with room_id as primary key
    op.create_table(
        'users',
        sa.Column('room_id', sa.String(), nullable=False),
        sa.Column('user_name', sa.String(), nullable=True),
        sa.Column('phone_number', sa.String(), nullable=True),
        sa.Column('user_email', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('room_id')
    )

    # Create indexes
    op.create_index(op.f('ix_users_room_id'), 'users', ['room_id'], unique=False)
    op.create_index(op.f('ix_users_user_email'), 'users', ['user_email'], unique=False)


def downgrade() -> None:
    """Downgrade schema: Drop new table and recreate old schema."""
    # Drop the new table
    op.drop_index(op.f('ix_users_user_email'), table_name='users')
    op.drop_index(op.f('ix_users_room_id'), table_name='users')
    op.drop_table('users')

    # Recreate old schema (for rollback capability)
    op.create_table(
        'users',
        sa.Column('user_email', sa.String(), nullable=False),
        sa.Column('room_id', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('user_email')
    )
    op.create_index(op.f('ix_users_user_email'), 'users', ['user_email'], unique=False)
