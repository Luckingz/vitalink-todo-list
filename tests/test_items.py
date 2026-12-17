"""Items QA tests (Owners: Clem, RiskMarshal & Kephar Moses)."""

import re

from sqlalchemy import func, select

from app.models import Item, TodoList


def _login_and_create_list(client, db, make_user, login, name: str = "Work"):
    make_user()
    assert login("alice").status_code == 302
    response = client.post("/lists", data={"name": name}, follow_redirects=True)
    assert response.status_code == 200
    return db.session.scalar(select(TodoList))


def _dashboard_list_counts(html: str) -> dict[str, int]:
    """Extract list name -> displayed open-item count from dashboard HTML."""
    counts = {}
    for card in html.split('<article class="list-card">')[1:]:
        name = re.search(r"<h2>(.*?)</h2>", card)
        badge = re.search(r'<span class="badge">(\d+) open</span>', card)
        if name and badge:
            counts[name.group(1)] = int(badge.group(1))
    return counts


def test_add_edit_toggle_and_delete_item(client, db, make_user, login):
    """User can add, edit, toggle done/open, and delete items in their list."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    created = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "  Buy milk  "},
        follow_redirects=True,
    )
    assert created.status_code == 200
    assert b"Buy milk" in created.data

    item = db.session.scalar(select(Item))
    assert item is not None
    assert item.text == "Buy milk"
    assert item.is_done is False
    assert item.list_id == todo_list.id

    edited = client.post(
        f"/items/{item.id}/edit",
        data={"text": "Buy oat milk"},
        follow_redirects=True,
    )
    assert edited.status_code == 200
    assert b"Buy oat milk" in edited.data
    db.session.refresh(item)
    assert item.text == "Buy oat milk"

    done = client.post(f"/items/{item.id}/toggle", follow_redirects=True)
    assert done.status_code == 200
    assert b"item-done" in done.data
    db.session.refresh(item)
    assert item.is_done is True
    assert b"0 open" in done.data

    reopened = client.post(f"/items/{item.id}/toggle", follow_redirects=True)
    assert reopened.status_code == 200
    db.session.refresh(item)
    assert item.is_done is False
    assert b"1 open" in reopened.data

    deleted = client.post(f"/items/{item.id}/delete", follow_redirects=True)
    assert deleted.status_code == 200
    assert db.session.get(Item, item.id) is None


def test_add_item_validation(client, db, make_user, login):
    """Empty, missing and overlong text is rejected; 500-char text is accepted."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    empty = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "   "},
        follow_redirects=True,
    )
    assert b"An item needs some text" in empty.data

    missing = client.post(
        f"/lists/{todo_list.id}/items",
        data={},
        follow_redirects=True,
    )
    assert b"An item needs some text" in missing.data

    too_long = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "x" * 501},
        follow_redirects=True,
    )
    assert b"at most 500 characters" in too_long.data

    count = db.session.scalar(select(func.count()).select_from(Item))
    assert count == 0

    boundary_text = "y" * 500
    boundary = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": f"  {boundary_text}  "},
        follow_redirects=True,
    )
    assert boundary.status_code == 200
    saved = db.session.scalar(select(Item))
    assert saved is not None
    assert saved.text == boundary_text
    assert len(saved.text) == 500


def test_edit_item_validation(client, db, make_user, login):
    """Blank, missing and overlong edits are rejected and original text survives."""
    todo_list = _login_and_create_list(client, db, make_user, login)
    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Original text"},
        follow_redirects=True,
    )
    item = db.session.scalar(select(Item))

    blank = client.post(
        f"/items/{item.id}/edit",
        data={"text": "  "},
        follow_redirects=True,
    )
    assert b"An item needs some text" in blank.data
    db.session.refresh(item)
    assert item.text == "Original text"

    overlong = client.post(
        f"/items/{item.id}/edit",
        data={"text": "x" * 501},
        follow_redirects=True,
    )
    assert b"at most 500 characters" in overlong.data
    db.session.refresh(item)
    assert item.text == "Original text"

    missing = client.post(
        f"/items/{item.id}/edit",
        data={},
        follow_redirects=True,
    )
    assert b"An item needs some text" in missing.data
    db.session.refresh(item)
    assert item.text == "Original text"


def test_open_items_count_updates_on_toggle(client, db, make_user, login):
    """Each list accurately displays the count of open (not done) items."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    for text in ("One", "Two", "Three"):
        client.post(
            f"/lists/{todo_list.id}/items",
            data={"text": text},
            follow_redirects=True,
        )

    items = list(db.session.scalars(select(Item).order_by(Item.id.asc())))
    assert len(items) == 3

    first_toggle = client.post(
        f"/items/{items[0].id}/toggle", follow_redirects=True
    )
    assert b"2 open" in first_toggle.data

    second_toggle = client.post(
        f"/items/{items[1].id}/toggle", follow_redirects=True
    )
    assert b"1 open" in second_toggle.data

    third_toggle = client.post(
        f"/items/{items[2].id}/toggle", follow_redirects=True
    )
    assert b"0 open" in third_toggle.data

    reopened = client.post(
        f"/items/{items[0].id}/toggle", follow_redirects=True
    )
    assert b"1 open" in reopened.data


def test_deleting_items_updates_open_count(client, db, make_user, login):
    """Deleting an open item reduces the count; deleting a done item does not."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    for text in ("Open one", "Done item", "Delete me"):
        client.post(
            f"/lists/{todo_list.id}/items",
            data={"text": text},
            follow_redirects=True,
        )

    items = {
        item.text: item
        for item in db.session.scalars(select(Item).order_by(Item.id.asc()))
    }
    assert todo_list.open_items_count == 3

    done = client.post(
        f"/items/{items['Done item'].id}/toggle", follow_redirects=True
    )
    assert b"2 open" in done.data
    db.session.expire_all()
    assert db.session.get(TodoList, todo_list.id).open_items_count == 2

    deleted_open = client.post(
        f"/items/{items['Delete me'].id}/delete", follow_redirects=True
    )
    assert b"1 open" in deleted_open.data
    assert db.session.get(Item, items["Delete me"].id) is None

    deleted_done = client.post(
        f"/items/{items['Done item'].id}/delete", follow_redirects=True
    )
    assert b"1 open" in deleted_done.data
    assert db.session.get(Item, items["Done item"].id) is None
    db.session.expire_all()
    assert db.session.get(TodoList, todo_list.id).open_items_count == 1


def test_item_changes_persist_across_refresh_and_fresh_login(
    app, client, db, make_user, login
):
    """Edited text and done/reopen state survive refresh and a fresh login."""
    todo_list = _login_and_create_list(client, db, make_user, login)
    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Original task"},
        follow_redirects=True,
    )
    item = db.session.scalar(select(Item))

    edited = client.post(
        f"/items/{item.id}/edit",
        data={"text": "Edited task"},
        follow_redirects=True,
    )
    assert b"Edited task" in edited.data

    done = client.post(f"/items/{item.id}/toggle", follow_redirects=True)
    assert b"item-done" in done.data
    assert b"0 open" in done.data

    refreshed = client.get("/")
    assert b"Edited task" in refreshed.data
    assert b"item-done" in refreshed.data
    assert b"0 open" in refreshed.data

    client.post("/auth/logout")
    fresh_client = app.test_client()
    login_response = fresh_client.post(
        "/auth/login",
        data={"identifier": "alice", "password": "Password123!"},
        follow_redirects=True,
    )
    assert login_response.status_code == 200
    fresh_dashboard = fresh_client.get("/")
    fresh_html = fresh_dashboard.get_data(as_text=True)
    assert "Edited task" in fresh_html
    assert "item-done" in fresh_html
    assert "0 open" in fresh_html

    reopened = fresh_client.post(
        f"/items/{item.id}/toggle", follow_redirects=True
    )
    assert b"1 open" in reopened.data
    assert b"item-done" not in reopened.data
    db.session.expire_all()
    persisted = db.session.get(Item, item.id)
    assert persisted is not None
    assert persisted.text == "Edited task"
    assert persisted.is_done is False


def test_open_item_counts_are_per_list_and_isolated_between_users(
    client, db, make_user, login
):
    """Counts are per list and one user's items never affect another's count."""
    alice = make_user(email="alice@example.com", username="alice")
    bob = make_user(email="bob@example.com", username="bob")
    work = TodoList(name="Work", user_id=alice.id)
    home = TodoList(name="Home", user_id=alice.id)
    bob_list = TodoList(name="Bob list", user_id=bob.id)
    db.session.add_all([work, home, bob_list])
    db.session.flush()
    db.session.add_all(
        [
            Item(text="Work open 1", list_id=work.id),
            Item(text="Work open 2", list_id=work.id),
            Item(text="Work done", list_id=work.id, is_done=True),
            Item(text="Home open", list_id=home.id),
            Item(text="Bob open 1", list_id=bob_list.id),
            Item(text="Bob open 2", list_id=bob_list.id),
            Item(text="Bob done", list_id=bob_list.id, is_done=True),
        ]
    )
    db.session.commit()
    work_id, home_id, bob_list_id = work.id, home.id, bob_list.id

    login("alice")
    alice_dashboard = client.get("/")
    alice_html = alice_dashboard.get_data(as_text=True)
    assert _dashboard_list_counts(alice_html) == {"Work": 2, "Home": 1}
    assert "Bob list" not in alice_html
    assert "Bob open 1" not in alice_html

    client.post(
        f"/lists/{work.id}/items",
        data={"text": "Work open 3"},
        follow_redirects=True,
    )
    updated_alice_html = client.get("/").get_data(as_text=True)
    assert _dashboard_list_counts(updated_alice_html) == {"Work": 3, "Home": 1}
    db.session.expire_all()
    assert db.session.get(TodoList, work_id).open_items_count == 3
    assert db.session.get(TodoList, home_id).open_items_count == 1
    assert db.session.get(TodoList, bob_list_id).open_items_count == 2

    client.post("/auth/logout")
    login("bob")
    bob_html = client.get("/").get_data(as_text=True)
    assert _dashboard_list_counts(bob_html) == {"Bob list": 2}
    assert "Work open" not in bob_html
    assert "Home open" not in bob_html

    db.session.expire_all()
    assert db.session.get(TodoList, work_id).open_items_count == 3
    assert db.session.get(TodoList, bob_list_id).open_items_count == 2


def test_done_items_are_moved_below_open_items(client, db, make_user, login):
    """Completed items are visually distinct and ordered after open items."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "First task"},
        follow_redirects=True,
    )
    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Second task"},
        follow_redirects=True,
    )
    first_item = db.session.scalar(
        select(Item).where(Item.text == "First task")
    )

    response = client.post(
        f"/items/{first_item.id}/toggle", follow_redirects=True
    )
    html = response.get_data(as_text=True)

    assert "item-done" in html
    assert html.index("Second task") < html.index("First task")


def test_cannot_modify_another_users_items(client, db, make_user, login):
    """Cross-user item POSTs are denied and leave the data untouched."""
    make_user(email="alice@example.com", username="alice")
    bob = make_user(email="bob@example.com", username="bob")
    bob_list = TodoList(name="Bob list", user_id=bob.id)
    db.session.add(bob_list)
    db.session.flush()
    bob_item = Item(text="Bob task", list_id=bob_list.id)
    db.session.add(bob_item)
    db.session.commit()
    bob_list_id = bob_list.id
    bob_item_id = bob_item.id

    login("alice")

    add = client.post(
        f"/lists/{bob_list_id}/items", data={"text": "Injected"}
    )
    assert add.status_code == 403

    edit = client.post(
        f"/items/{bob_item_id}/edit", data={"text": "Hijacked"}
    )
    assert edit.status_code == 403

    toggle = client.post(f"/items/{bob_item_id}/toggle")
    assert toggle.status_code == 403

    delete = client.post(f"/items/{bob_item_id}/delete")
    assert delete.status_code == 403

    db.session.expire_all()
    untouched = db.session.get(Item, bob_item_id)
    assert untouched is not None
    assert untouched.text == "Bob task"
    assert untouched.is_done is False

    count = db.session.scalar(
        select(func.count()).select_from(Item).where(Item.list_id == bob_list_id)
    )
    assert count == 1


def test_missing_list_or_item_returns_404(client, db, make_user, login):
    """Adding an item to a missing list, or touching a missing item, is a 404."""
    make_user()
    login("alice")

    assert (
        client.post("/lists/9999/items", data={"text": "Nope"}).status_code
        == 404
    )
    assert (
        client.post("/items/9999/edit", data={"text": "Nope"}).status_code
        == 404
    )
    assert client.post("/items/9999/toggle").status_code == 404
    assert client.post("/items/9999/delete").status_code == 404
