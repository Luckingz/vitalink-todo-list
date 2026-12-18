"""Lists routes (Owner: LuckyME!).

Functional requirements covered:
1. A logged-in user can create a new list with a name.
2. The user can rename a list.
3. The user can delete a list, with a confirmation step.
4. The dashboard only ever shows the current user's own lists.
"""

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.lists import lists_bp
from app.models import TodoList
from app.models.ownership import get_owned_list_or_404, get_user_lists

MAX_LIST_NAME_LENGTH = 120


def _validate_list_name(raw_name: str | None) -> tuple[str | None, str | None]:
    """Validate and normalize a list name, returning (clean_name, error_message)."""
    name = (raw_name or "").strip()
    if not name:
        return None, "Please enter a list name."
    if len(name) > MAX_LIST_NAME_LENGTH:
        return None, f"List name must be {MAX_LIST_NAME_LENGTH} characters or fewer."
    return name, None


@lists_bp.route("/")
@login_required
def dashboard():
    """Display all lists owned by the logged-in user, and only their own."""
    user_lists = get_user_lists(current_user.id)
    return render_template("dashboard.html", todo_lists=user_lists)


@lists_bp.route("/lists", methods=["POST"])
@login_required
def create_list():
    """Create a new to-do list owned by current_user."""
    name, error = _validate_list_name(request.form.get("name"))
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    todo_list = TodoList(name=name, user_id=current_user.id)
    db.session.add(todo_list)
    db.session.commit()

    flash(f'List "{todo_list.name}" created.', "success")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id: int):
    """Rename an existing list owned by current_user."""
    todo_list = get_owned_list_or_404(list_id, current_user.id)
    name, error = _validate_list_name(request.form.get("name"))
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    todo_list.name = name
    db.session.commit()

    flash(f'List renamed to "{todo_list.name}".', "success")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/delete", methods=["GET", "POST"])
@login_required
def delete_list(list_id: int):
    """Show delete confirmation (GET) or delete an owned list (POST)."""
    todo_list = get_owned_list_or_404(list_id, current_user.id)
    if request.method == "GET":
        return render_template("confirm_delete_list.html", todo_list=todo_list)

    deleted_name = todo_list.name
    db.session.delete(todo_list)
    db.session.commit()

    flash(f'List "{deleted_name}" and all of its items were deleted.', "info")
    return redirect(url_for("lists.dashboard"))
