"""Items QA tests (Owners: Clem, RiskMarshal & Kephar Moses)."""

from sqlalchemy import func, select

from app.models import Item, TodoList


def _login_and_create_list(client, db, make_user, login, name: str = "Work"):
    make_user()
    assert login("alice").status_code == 302
    response = client.post("/lists", data={"name": name}, follow_redirects=True)
    assert response.status_code == 200
    return db.session.scalar(select(TodoList))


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
    """Empty and overlong item text is rejected."""
    todo_list = _login_and_create_list(client, db, make_user, login)

    empty = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "   "},
        follow_redirects=True,
    )
    assert b"An item needs some text" in empty.data

    too_long = client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "x" * 501},
        follow_redirects=True,
    )
    assert b"at most 500 characters" in too_long.data

    count = db.session.scalar(select(func.count()).select_from(Item))
    assert count == 0


def test_edit_item_validation(client, db, make_user, login):
    """A blank edit is rejected and the original text is preserved."""
    todo_list = _login_and_create_list(client, db, make_user, login)
    client.post(
        f"/lists/{todo_list.id}/items",
        data={"text": "Original text"},
        follow_redirects=True,
    )
    item = db.session.scalar(select(Item))

    response = client.post(
        f"/items/{item.id}/edit",
        data={"text": "  "},
        follow_redirects=True,
    )
    assert b"An item needs some text" in response.data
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
