"""TodoList model — owned by Data & Lists teams."""

from datetime import datetime, timezone

from app.extensions import db


class TodoList(db.Model):
    """A named to-do list belonging strictly to a single User."""

    __tablename__ = "todo_lists"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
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

    owner = db.relationship("User", back_populates="lists")
    items = db.relationship(
        "Item",
        back_populates="todo_list",
        cascade="all, delete-orphan",
        order_by="Item.is_done.asc(), Item.created_at.asc()",
        lazy="select",
    )

    @property
    def open_items_count(self) -> int:
        """Return the count of items in this list that are not yet done."""
        return sum(1 for item in self.items if not item.is_done)

    def __repr__(self) -> str:
        return f"<TodoList id={self.id} name={self.name!r} user_id={self.user_id}>"
