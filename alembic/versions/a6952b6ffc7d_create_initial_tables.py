"""create initial tables

Revision ID: a6952b6ffc7d
Revises:
Create Date: 2026-11-25 21:15:44.347481

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a6952b6ffc7d'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        # TODO 1：username
        sa.Column("username", sa.String(50), nullable=False, unique=True),
        # TODO 2：email
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        # TODO 3：hashed_password
        sa.Column("hashed_password", sa.String(), nullable=False)
    )
    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        # TODO 1: title
        sa.Column("title", sa.String(), nullable=False),
        # TODO 2: content
        sa.Column("content", sa.Text(), nullable=False),
        # TODO 3: created_at
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now())
    )


def downgrade() -> None:
    op.drop_table('documents')
    op.drop_table('users')
