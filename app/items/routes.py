"""Items routes (Owners: Clem & RiskMarshal).

Implements the scaffold's item contract:
1. Add an item to a list.
2. Edit an item's text.
3. Toggle an item between done and open.
4. Show done items differently (styled and ordered after open items).
5. Delete an item.
6. Each list exposes `open_items_count` to the dashboard.
"""

from flask import flash, redirect, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.items import items_bp
from app.models import Item
from app.models.ownership import get_owned_item_or_404, get_owned_list_or_404

MAX_ITEM_TEXT = 500


def _validated_text() -> tuple[str, str | None]:
    text = (request.form.get("text") or "").strip()
    if not text:
        return "", "An item needs some text."
    if len(text) > MAX_ITEM_TEXT:
        return "", f"Item text can be at most {MAX_ITEM_TEXT} characters."
    return text, None


@items_bp.route("/lists/<int:list_id>/items", methods=["POST"])
@login_required
def create_item(list_id: int):
    """Add a new item to a list owned by current_user."""
    todo_list = get_owned_list_or_404(list_id, current_user.id)

    text, error = _validated_text()
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    item = Item(text=text, list_id=todo_list.id)
    db.session.add(item)
    db.session.commit()

    flash("Item added.", "success")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/edit", methods=["POST"])
@login_required
def edit_item(item_id: int):
    """Edit the text of an item belonging to current_user."""
    item = get_owned_item_or_404(item_id, current_user.id)

    text, error = _validated_text()
    if error:
        flash(error, "error")
        return redirect(url_for("lists.dashboard"))

    item.text = text
    db.session.commit()

    flash("Item updated.", "success")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/toggle", methods=["POST"])
@login_required
def toggle_item(item_id: int):
    """Toggle an item between done and open."""
    item = get_owned_item_or_404(item_id, current_user.id)

    item.is_done = not item.is_done
    db.session.commit()

    if item.is_done:
        flash("Item marked as done.", "success")
    else:
        flash("Item marked as open.", "info")
    return redirect(url_for("lists.dashboard"))


@items_bp.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id: int):
    """Delete an item belonging to current_user."""
    item = get_owned_item_or_404(item_id, current_user.id)

    db.session.delete(item)
    db.session.commit()

    flash("Item deleted.", "info")
    return redirect(url_for("lists.dashboard"))
