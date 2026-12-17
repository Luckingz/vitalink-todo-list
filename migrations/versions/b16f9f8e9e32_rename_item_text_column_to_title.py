"""Rename item text column to title

Revision ID: b16f9f8e9e32
Revises: 102899034700
Create Date: 2026-12-15 14:52:18.274465

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b16f9f8e9e32'
down_revision = '102899034700'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    columns = [col["name"] for col in sa.inspect(bind).get_columns("items")]
    if "text" in columns and "title" not in columns:
        op.alter_column("items", "text", new_column_name="title")

    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.alter_column(
            "title",
            existing_type=sa.TEXT(),
            type_=sa.String(length=500),
            nullable=False,
        )


def downgrade():
    bind = op.get_bind()
    columns = [col["name"] for col in sa.inspect(bind).get_columns("items")]
    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.alter_column(
            "title",
            existing_type=sa.String(length=500),
            type_=sa.TEXT(),
            nullable=True,
        )

    if "title" in columns and "text" not in columns:
        op.alter_column("items", "title", new_column_name="text")