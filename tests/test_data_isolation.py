"""Data persistence & cross-user isolation QA tests (Owners: Data Lead & Kephar Moses)."""

import pytest
from sqlalchemy import select
from werkzeug.exceptions import Forbidden, NotFound

from app.models import Item, TodoList, User
from app.models.ownership import (
    get_owned_item_or_404,
    get_owned_list_or_404,
    get_user_lists,
)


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


def test_lists_and_items_persist_across_sessions(app, client, db, make_user):
    """Logging in from a fresh test client/session shows the same server-stored data."""
    make_user(email="alice@example.com", username="alice")

    first_client = client
    first_client.post(
        "/auth/login",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=True,
    )
    first_client.post("/lists", data={"name": "Persistent list"}, follow_redirects=True)
    todo_list = db.session.scalar(select(TodoList))
    first_client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Persistent item"},
        follow_redirects=True,
    )
    first_client.post("/auth/logout")

    second_client = app.test_client()
    login = second_client.post(
        "/auth/login",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=True,
    )
    assert login.status_code == 200
    dashboard = second_client.get("/")
    text = dashboard.get_data(as_text=True)
    assert "Persistent list" in text
    assert "Persistent item" in text


def test_user_cannot_read_or_modify_another_users_list_or_item(
    client, db, make_user, login
):
    """Direct URL/POST requests to another user's list_id or item_id return 403/404."""
    make_user(email="alice@example.com", username="alice")
    bob = make_user(email="bob@example.com", username="bob")

    bob_list = TodoList(name="Bob private list", user_id=bob.id)
    db.session.add(bob_list)
    db.session.flush()
    bob_item = Item(text="Bob private item", list_id=bob_list.id)
    db.session.add(bob_item)
    db.session.commit()
    bob_list_id = bob_list.id
    bob_item_id = bob_item.id

    login("alice")

    dashboard = client.get("/")
    dashboard_text = dashboard.get_data(as_text=True)
    assert "Bob private list" not in dashboard_text
    assert "Bob private item" not in dashboard_text

    # Direct GETs to POST-only routes are rejected by method (405); POSTs are
    # rejected by the ownership helpers (403/404). Neither exposes Bob's data.
    assert client.get(f"/lists/{bob_list_id}/rename").status_code == 405
    assert client.get(f"/items/{bob_item_id}/edit").status_code == 405

    assert (
        client.post(
            f"/lists/{bob_list_id}/rename", data={"name": "Hijacked"}
        ).status_code
        == 403
    )
    assert client.get(f"/lists/{bob_list_id}/delete").status_code == 403
    assert client.post(f"/lists/{bob_list_id}/delete").status_code == 403
    assert (
        client.post(
            f"/lists/{bob_list_id}/items", data={"text": "Injected"}
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/items/{bob_item_id}/edit", data={"text": "Hijacked"}
        ).status_code
        == 403
    )
    assert client.post(f"/items/{bob_item_id}/toggle").status_code == 403
    assert client.post(f"/items/{bob_item_id}/delete").status_code == 403

    db.session.expire_all()
    assert db.session.get(TodoList, bob_list_id).name == "Bob private list"
    assert db.session.get(Item, bob_item_id).text == "Bob private item"


def test_signed_out_visitors_cannot_mutate_data(client, db, make_user, login):
    """Signed-out POSTs are redirected to login and change nothing."""
    make_user(email="alice@example.com", username="alice")
    login("alice")
    client.post("/lists", data={"name": "Private"}, follow_redirects=True)
    todo_list = db.session.scalar(select(TodoList))
    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Private item"},
        follow_redirects=True,
    )
    item = db.session.scalar(select(Item))
    client.post("/auth/logout")

    create = client.post("/lists", data={"name": "Intruder list"})
    assert create.status_code == 302
    assert "/login" in create.headers["Location"]

    toggle = client.post(f"/items/{item.id}/toggle")
    assert toggle.status_code == 302
    assert "/login" in toggle.headers["Location"]

    db.session.expire_all()
    assert db.session.get(TodoList, todo_list.id).name == "Private"
    assert db.session.get(Item, item.id).is_done is False
