"""Item model — owned by Data & Items teams."""

from datetime import datetime, timezone

from app.extensions import db


class Item(db.Model):
    """A single to-do item inside a TodoList."""

    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    text = db.synonym("title")
    is_done = db.Column(db.Boolean, nullable=False, default=False, index=True)
    list_id = db.Column(
        db.Integer,
        db.ForeignKey("todo_lists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    todo_list = db.relationship("TodoList", back_populates="items")

    def __repr__(self) -> str:
        return f"<Item id={self.id} list_id={self.list_id} is_done={self.is_done}>"
