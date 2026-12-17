"""Lists feature & authorization tests (Owners: LuckyME! & Kephar Moses)."""

from app.models import Item, TodoList, User


def _create_user(db, email: str, username: str) -> User:
    user = User(email=email, username=username)
    user.set_password("StrongPass123!")
    db.session.add(user)
    db.session.commit()
    return user


def _login_as(client, user: User) -> None:
    """Set Flask-Login session directly so list tests stay decoupled from auth routes."""
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)
        sess["_fresh"] = True


def test_create_rename_and_delete_list(client, db):
    """Logged-in user can create, rename, confirm-delete, and delete their own list."""
    user = _create_user(db, "lucky@example.com", "lucky")
    _login_as(client, user)

    # Create
    create_resp = client.post("/lists", data={"name": "  Groceries  "}, follow_redirects=True)
    assert create_resp.status_code == 200
    assert b"Groceries" in create_resp.data

    todo_list = db.session.query(TodoList).filter_by(user_id=user.id).one()
    assert todo_list.name == "Groceries"

    # Rename
    rename_resp = client.post(
        f"/lists/{todo_list.id}/rename",
        data={"name": "Weekly Groceries"},
        follow_redirects=True,
    )
    assert rename_resp.status_code == 200
    assert b"Weekly Groceries" in rename_resp.data
    db.session.refresh(todo_list)
    assert todo_list.name == "Weekly Groceries"

    # Delete confirmation step (GET)
    confirm_resp = client.get(f"/lists/{todo_list.id}/delete")
    assert confirm_resp.status_code == 200
    assert b"Confirm delete" in confirm_resp.data
    assert b"Weekly Groceries" in confirm_resp.data

    # Delete (POST) with cascade to items
    db.session.add(Item(text="Milk", list_id=todo_list.id))
    db.session.commit()

    delete_resp = client.post(f"/lists/{todo_list.id}/delete", follow_redirects=True)
    assert delete_resp.status_code == 200
    assert db.session.get(TodoList, todo_list.id) is None
    assert db.session.query(Item).count() == 0


def test_list_validation_rejects_blank_or_oversized_names(client, db):
    """Blank or overly long list names are rejected without mutating data."""
    user = _create_user(db, "val@example.com", "val")
    _login_as(client, user)

    resp_blank = client.post("/lists", data={"name": "   "}, follow_redirects=True)
    assert resp_blank.status_code == 200
    assert b"Please enter a list name." in resp_blank.data
    assert db.session.query(TodoList).count() == 0

    resp_long = client.post("/lists", data={"name": "x" * 121}, follow_redirects=True)
    assert resp_long.status_code == 200
    assert b"120 characters or fewer" in resp_long.data
    assert db.session.query(TodoList).count() == 0

    existing = TodoList(name="Keep Me", user_id=user.id)
    db.session.add(existing)
    db.session.commit()

    resp_blank_rename = client.post(
        f"/lists/{existing.id}/rename",
        data={"name": "   "},
        follow_redirects=True,
    )
    assert resp_blank_rename.status_code == 200
    assert b"Please enter a list name." in resp_blank_rename.data
    db.session.refresh(existing)
    assert existing.name == "Keep Me"


def test_user_only_sees_and_modifies_own_lists(client, db):
    """Dashboard shows only current user's lists and blocks cross-user mutations."""
    alice = _create_user(db, "alice@example.com", "alice")
    bob = _create_user(db, "bob@example.com", "bob")

    alice_list = TodoList(name="Alice Secret List", user_id=alice.id)
    bob_list = TodoList(name="Bob Private List", user_id=bob.id)
    db.session.add_all([alice_list, bob_list])
    db.session.commit()

    _login_as(client, alice)

    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert b"Alice Secret List" in dashboard.data
    assert b"Bob Private List" not in dashboard.data

    assert client.post(f"/lists/{bob_list.id}/rename", data={"name": "Hacked"}).status_code == 403
    assert client.get(f"/lists/{bob_list.id}/delete").status_code == 403
    assert client.post(f"/lists/{bob_list.id}/delete").status_code == 403

    db.session.refresh(bob_list)
    assert bob_list.name == "Bob Private List"

    assert client.post("/lists/99999/rename", data={"name": "Missing"}).status_code == 404


def test_signed_out_user_cannot_mutate_lists(client, db):
    """Signed-out requests to list endpoints are redirected to login."""
    owner = _create_user(db, "owner@example.com", "owner")
    todo_list = TodoList(name="Owner List", user_id=owner.id)
    db.session.add(todo_list)
    db.session.commit()

    for resp in (
        client.post("/lists", data={"name": "Anon"}),
        client.post(f"/lists/{todo_list.id}/rename", data={"name": "Anon"}),
        client.get(f"/lists/{todo_list.id}/delete"),
        client.post(f"/lists/{todo_list.id}/delete"),
    ):
        assert resp.status_code == 302
        assert "/auth/login" in resp.headers["Location"]
