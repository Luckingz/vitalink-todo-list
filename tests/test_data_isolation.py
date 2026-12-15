"""Data persistence & cross-user isolation QA tests (Owners: Data Lead & Kephar Moses)."""

import pytest
from werkzeug.exceptions import Forbidden, NotFound

from app.models import Item, TodoList, User
from app.models.ownership import (
    get_owned_item_or_404,
    get_owned_list_or_404,
    get_user_lists,
)


@pytest.mark.skip(reason="Pending full feature integration on develop")
def test_lists_and_items_persist_across_sessions(client):
    """Logging in from a fresh test client/session shows the same server-stored data."""


@pytest.mark.skip(reason="Pending full feature integration on develop")
def test_user_cannot_read_or_modify_another_users_list_or_item(client):
    """Direct URL/POST requests to another user's list_id or item_id return 403/404."""


def _create_user(db, email: str, username: str) -> User:
    user = User(email=email, username=username)
    user.set_password("StrongPass123!")
    db.session.add(user)
    db.session.commit()
    return user


def test_models_persist_counts_and_cascade_delete(db):
    """Users, lists, and items persist to the DB, track open counts, and cascade on delete."""
    alice = _create_user(db, "alice@example.com", "alice")
    todo_list = TodoList(name="Groceries", user_id=alice.id)
    db.session.add(todo_list)
    db.session.commit()

    item_open = Item(title="Buy milk", list_id=todo_list.id, is_done=False)
    item_done = Item(title="Buy bread", list_id=todo_list.id, is_done=True)
    db.session.add_all([item_open, item_done])
    db.session.commit()

    list_id = todo_list.id
    item_id = item_open.id
    db.session.expire_all()

    reloaded_list = db.session.get(TodoList, list_id)
    assert reloaded_list is not None
    assert reloaded_list.open_items_count == 1

    db.session.delete(reloaded_list)
    db.session.commit()
    assert db.session.get(Item, item_id) is None


def test_ownership_helpers_isolate_user_lists(db):
    """Users only see their own lists; accessing another user's list raises 403, missing raises 404."""
    alice = _create_user(db, "alice_lists@example.com", "alice_lists")
    bob = _create_user(db, "bob_lists@example.com", "bob_lists")

    alice_list = TodoList(name="Alice Private", user_id=alice.id)
    bob_list = TodoList(name="Bob Private", user_id=bob.id)
    db.session.add_all([alice_list, bob_list])
    db.session.commit()

    alice_lists = get_user_lists(alice.id)
    assert [lst.id for lst in alice_lists] == [alice_list.id]

    assert get_owned_list_or_404(alice_list.id, alice.id).id == alice_list.id

    with pytest.raises(Forbidden):
        get_owned_list_or_404(alice_list.id, bob.id)

    with pytest.raises(NotFound):
        get_owned_list_or_404(999999, alice.id)


def test_ownership_helpers_isolate_user_items(db):
    """Accessing another user's item raises 403; missing item raises 404."""
    alice = _create_user(db, "alice_items@example.com", "alice_items")
    bob = _create_user(db, "bob_items@example.com", "bob_items")

    alice_list = TodoList(name="Alice Tasks", user_id=alice.id)
    db.session.add(alice_list)
    db.session.commit()

    alice_item = Item(title="Secret task", list_id=alice_list.id)
    db.session.add(alice_item)
    db.session.commit()

    assert get_owned_item_or_404(alice_item.id, alice.id).id == alice_item.id

    with pytest.raises(Forbidden):
        get_owned_item_or_404(alice_item.id, bob.id)

    with pytest.raises(NotFound):
        get_owned_item_or_404(999999, alice.id)
