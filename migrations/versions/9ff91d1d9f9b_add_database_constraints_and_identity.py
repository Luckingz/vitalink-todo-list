
"""Add database constraints and identity

Revision ID: 9ff91d1d9f9b
Revises: 12756f43f91b
Create Date: 2026-12-16 00:32:43.714985
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "9ff91d1d9f9b"
down_revision = "12756f43f91b"
branch_labels = None
depends_on = None


def upgrade():

    # Make items.id an auto-generated identity column.
    op.execute(
        "ALTER TABLE items "
        "ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY"
    )

    # Add foreign key from items to lists.
    op.create_foreign_key(
        "fk_items_list_id_lists",
        "items",
        "lists",
        ["list_id"],
        ["id"],
        ondelete="CASCADE"
    )

    # Add foreign key from lists to users.
    op.create_foreign_key(
        "fk_lists_user_id_users",
        "lists",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE"
    )

    # Add unique constraints to users.
    op.create_unique_constraint(
        "uq_users_username",
        "users",
        ["username"]
    )

    op.create_unique_constraint(
        "uq_users_email",
        "users",
        ["email"]
    )


def downgrade():

    # Remove unique constraints.
    op.drop_constraint(
        "uq_users_email",
        "users",
        type_="unique"
    )

    op.drop_constraint(
        "uq_users_username",
        "users",
        type_="unique"
    )

    # Remove foreign keys.
    op.drop_constraint(
        "fk_lists_user_id_users",
        "lists",
        type_="foreignkey"
    )

    op.drop_constraint(
        "fk_items_list_id_lists",
        "items",
        type_="foreignkey"
    )

    # Remove identity generation.
    op.execute(
        "ALTER TABLE items "
        "ALTER COLUMN id DROP IDENTITY IF EXISTS"
    )
