"""Lists routes (Owner: LuckyME!).

Brief requirements to implement on your feature branch (`feature/lists`):
1. A logged-in user can create a new list with a name.
2. The user can rename a list.
3. The user can delete a list, with a confirmation step.
4. The user sees all of their own lists, and only their own.
"""

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.lists import lists_bp
from app.models.ownership import get_owned_list_or_404, get_user_lists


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
    # TODO(LuckyME!): Validate non-empty list name (<= 120 chars),
    # create TodoList(name=name, user_id=current_user.id), commit, and flash feedback.
    _name = (request.form.get("name") or "").strip()
    flash("Create list handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/rename", methods=["POST"])
@login_required
def rename_list(list_id: int):
    """Rename an existing list owned by current_user."""
    _todo_list = get_owned_list_or_404(list_id, current_user.id)
    # TODO(LuckyME!): Validate non-empty new name, update todo_list.name, commit.
    flash("Rename list handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))


@lists_bp.route("/lists/<int:list_id>/delete", methods=["POST"])
@login_required
def delete_list(list_id: int):
    """Delete a list owned by current_user (paired with confirmation UI)."""
    _todo_list = get_owned_list_or_404(list_id, current_user.id)
    # TODO(LuckyME!): Delete todo_list from db.session, commit, and flash confirmation.
    flash("Delete list handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))
