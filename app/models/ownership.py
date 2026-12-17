"""Ownership & authorization query helpers (Data team).

Every list and item lookup MUST go through an ownership-scoped query so one user
can never read or mutate another user's records by editing URLs or API payloads.
"""

from flask import abort
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.extensions import db
from app.models.item import Item
from app.models.todo_list import TodoList


def get_user_lists(user_id: int) -> list[TodoList]:
    """Return all lists belonging strictly to `user_id`, newest first."""
    return list(
        db.session.scalars(
            select(TodoList)
            .where(TodoList.user_id == user_id)
            .options(selectinload(TodoList.items))
            .order_by(TodoList.created_at.desc(), TodoList.id.desc())
        )
    )


def get_owned_list_or_404(list_id: int, user_id: int) -> TodoList:
    """Fetch a TodoList by ID only if it belongs to `user_id`; otherwise 404/403."""
    todo_list = db.session.get(TodoList, list_id)
    if todo_list is None:
        abort(404)
    if todo_list.user_id != user_id:
        abort(403)
    return todo_list


def get_owned_item_or_404(item_id: int, user_id: int) -> Item:
    """Fetch an Item by ID only if its parent list belongs to `user_id`."""
    item = db.session.get(Item, item_id)
    if item is None:
        abort(404)
    if item.todo_list.user_id != user_id:
        abort(403)
    return item
