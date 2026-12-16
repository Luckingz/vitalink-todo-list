
from sqlalchemy import Text, Identity, ForeignKey

from app.extensions import db


class Item(db.Model):
    __tablename__ = "items"

    __table_args__ = {
        "comment": "Stores tasks belonging to individual lists."
        }

    id = db.Column(
        db.Integer,
        Identity(always=True),
        primary_key=True
        
    )

    list_id = db.Column(
        db.Integer,
        db.ForeignKey("lists.id", ondelete="CASCADE", name="fk_items_list_id_lists"),
        nullable=False
    )

    title = db.Column(
        Text,
        nullable=False
    )

    is_done = db.Column(
        db.Boolean,
        nullable=True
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
        return f"<Item {self.title}>"
