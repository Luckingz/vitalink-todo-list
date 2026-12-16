
from sqlalchemy import Identity, Text

from app.extensions import db


class TodoList(db.Model):
    __tablename__ = "lists"


    __table_args__ = {
        "comment": "Stores the lists of tasks created by individual users."
        }

    id = db.Column(
        db.Integer,
        Identity(always=True),
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE", name="fk_lists_user_id_users"),
        nullable=False
    )

    name = db.Column(
        Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    def __repr__(self):
        return f"<TodoList {self.name}>"
