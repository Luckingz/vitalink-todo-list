"""Items routes (Owners: Clem & RiskMarshal).

Brief requirements to implement on your feature branch (`feature/items`):
1. The user can add an item to a list.
2. The user can edit an item's text.
3. The user can mark an item as done, and mark it as not done again.
4. Done items are visibly different from open items (struck through / moved to bottom).
5. The user can delete an item.
6. Each list shows how many items are open (`todo_list.open_items_count`).
"""

from flask import flash, redirect, request, url_for
from flask_login import current_user, login_required

from app.items import items_bp
from app.models.ownership import get_owned_item_or_404, get_owned_list_or_404


@items_bp.route("/lists/<int:list_id>/items", methods=["POST"])
@login_required
def create_item(list_id: int):
    """Add a new item to a list owned by current_user."""
    _todo_list = get_owned_list_or_404(list_id, current_user.id)
    # TODO(Clem & RiskMarshal): Validate non-empty item text (<= 500 chars),
    # create Item(text=text, list_id=todo_list.id), commit, redirect to dashboard.
    _text = (request.form.get("text") or "").strip()
    flash("Add item handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/edit", methods=["POST"])
@login_required
def edit_item(item_id: int):
    """Edit the text of an item belonging to current_user."""
    _item = get_owned_item_or_404(item_id, current_user.id)
    # TODO(Clem & RiskMarshal): Validate non-empty text, update item.text, commit.
    flash("Edit item handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/toggle", methods=["POST"])
@login_required
def toggle_item(item_id: int):
    """Toggle an item between done and open."""
    _item = get_owned_item_or_404(item_id, current_user.id)
    # TODO(Clem & RiskMarshal): Flip item.is_done = not item.is_done, commit.
    flash("Toggle item handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id: int):
    """Delete an item belonging to current_user."""
    _item = get_owned_item_or_404(item_id, current_user.id)
    # TODO(Clem & RiskMarshal): Delete item from db.session, commit.
    flash("Delete item handler is not implemented yet.", "warning")
    return redirect(url_for("lists.dashboard"))
