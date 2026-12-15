"""Lists routes (Owner: LuckyME!).

Implements the scaffold's list contract:
1. A logged-in user can create a list.
2. The user can rename a list.
3. The user can delete a list after confirmation.
4. The dashboard only ever shows the current user's own lists.
"""

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.lists import lists_bp
from app.models import TodoList
from app.models.ownership import get_owned_list_or_404, get_user_lists

MAX_LIST_NAME = 120


def _validated_name() -> tuple[str, str | None]:
    name = (request.form.get("name") or "").strip()
    if not name:
        return "", "A list needs a name."
    if len(name) > MAX_LIST_NAME:
        return "", f"List names can be at most {MAX_LIST_NAME} characters."
    return name, None


@lists_bp.route("/")
@login_required
def dashboard():
    """Display the authenticated user's to-do lists and items."""
    user_lists = get_user_lists(current_user.id)
    return render_template("dashboard.html", todo_lists=user_lists)


@lists_bp.route("/lists", methods=["POST"])
@login_required
def create_list():
    """Create a new to-do list owned by current_user."""
    name, error = _validated_name()
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    todo_list = TodoList(name=name, user_id=current_user.id)
    db.session.add(todo_list)
    db.session.commit()

    flash(f'List "{name}" created.', "success")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id: int):
    """Rename an existing list owned by current_user."""
    todo_list = get_owned_list_or_404(list_id, current_user.id)

    name, error = _validated_name()
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    todo_list.name = name
    db.session.commit()

    flash("List renamed.", "success")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id: int):
    """Delete a list owned by current_user (paired with confirmation UI)."""
    todo_list = get_owned_list_or_404(list_id, current_user.id)
    name = todo_list.name

    db.session.delete(todo_list)
    db.session.commit()

    flash(f'List "{name}" and all of its items were deleted.', "info")
    return redirect(url_for("lists.dashboard"))
