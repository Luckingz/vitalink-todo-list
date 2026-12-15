"""Data persistence & cross-user isolation QA tests (Owners: Data Lead & Kephar Moses)."""

from sqlalchemy import select

from app.models import Item, TodoList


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


def test_signed_out_visitors_cannot_mutate_data(
    client, db, make_user, login
):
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
