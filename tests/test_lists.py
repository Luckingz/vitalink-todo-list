"""Lists QA tests (Owners: LuckyME! & Kephar Moses)."""

from sqlalchemy import select

from app.models import Item, TodoList


def test_create_rename_and_delete_list(client, db, make_user, login):
    """Logged-in user can create, rename, and delete their own list."""
    user = make_user(email="alice@example.com", username="alice")
    assert login("alice").status_code == 302

    created = client.post("/lists", data={"name": "  Work  "}, follow_redirects=True)
    assert created.status_code == 200
    assert b"Work" in created.data

    todo_list = db.session.scalar(select(TodoList))
    assert todo_list is not None
    assert todo_list.name == "Work"
    assert todo_list.user_id == user.id

    renamed = client.post(
        f"/lists/{todo_list.id}/rename",
        data={"name": "Deep work"},
        follow_redirects=True,
    )
    assert renamed.status_code == 200
    assert b"Deep work" in renamed.data
    db.session.refresh(todo_list)
    assert todo_list.name == "Deep work"

    deleted = client.post(
        f"/lists/{todo_list.id}/delete", follow_redirects=True
    )
    assert deleted.status_code == 200
    assert db.session.get(TodoList, todo_list.id) is None


def test_create_list_validation(client, db, make_user, login):
    """Empty and overlong list names are rejected without creating a row."""
    make_user()
    login("alice")

    empty = client.post("/lists", data={"name": "   "}, follow_redirects=True)
    assert b"A list needs a name" in empty.data

    too_long = client.post(
        "/lists", data={"name": "x" * 121}, follow_redirects=True
    )
    assert b"at most 120 characters" in too_long.data

    assert db.session.scalar(select(TodoList)) is None


def test_rename_list_validation(client, db, make_user, login):
    """A blank rename is rejected and the original name is preserved."""
    make_user()
    login("alice")
    client.post("/lists", data={"name": "Original"}, follow_redirects=True)
    todo_list = db.session.scalar(select(TodoList))

    response = client.post(
        f"/lists/{todo_list.id}/rename",
        data={"name": "  "},
        follow_redirects=True,
    )
    assert b"A list needs a name" in response.data
    db.session.refresh(todo_list)
    assert todo_list.name == "Original"


def test_delete_list_cascades_to_items(client, db, make_user, login):
    """Deleting a list also removes its items."""
    make_user()
    login("alice")
    client.post("/lists", data={"name": "Chores"}, follow_redirects=True)
    todo_list = db.session.scalar(select(TodoList))
    item = Item(text="Wash dishes", list_id=todo_list.id)
    db.session.add(item)
    db.session.commit()
    item_id = item.id

    response = client.post(
        f"/lists/{todo_list.id}/delete", follow_redirects=True
    )
    assert response.status_code == 200
    assert db.session.get(TodoList, todo_list.id) is None
    assert db.session.get(Item, item_id) is None


def test_user_only_sees_own_lists(client, db, make_user, login):
    """Dashboard displays all lists for the logged-in user and none from others."""
    alice = make_user(
        email="alice@example.com", username="alice", password="Password123!"
    )
    bob = make_user(
        email="bob@example.com", username="bob", password="Password123!"
    )

    alice_list = TodoList(name="Alice private", user_id=alice.id)
    bob_list = TodoList(name="Bob private", user_id=bob.id)
    db.session.add_all([alice_list, bob_list])
    db.session.commit()

    login("alice", "Password123!")
    response = client.get("/")
    text = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Alice private" in text
    assert "Bob private" not in text


def test_cannot_rename_or_delete_another_users_list(
    client, db, make_user, login
):
    """POSTing to another user's list is denied and changes nothing."""
    make_user(email="alice@example.com", username="alice")
    bob = make_user(email="bob@example.com", username="bob")
    bob_list = TodoList(name="Bob private", user_id=bob.id)
    db.session.add(bob_list)
    db.session.commit()
    bob_list_id = bob_list.id

    login("alice")

    rename = client.post(
        f"/lists/{bob_list_id}/rename", data={"name": "Hijacked"}
    )
    assert rename.status_code == 403

    delete = client.post(f"/lists/{bob_list_id}/delete")
    assert delete.status_code == 403

    db.session.expire_all()
    untouched = db.session.get(TodoList, bob_list_id)
    assert untouched is not None
    assert untouched.name == "Bob private"


def test_missing_list_returns_404(client, make_user, login):
    """Renaming or deleting a nonexistent list is a 404."""
    make_user()
    login("alice")

    assert client.post("/lists/9999/rename", data={"name": "Nope"}).status_code == 404
    assert client.post("/lists/9999/delete").status_code == 404
