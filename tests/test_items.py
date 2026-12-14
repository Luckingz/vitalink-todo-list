"""Items QA tests (Owners: Clem, RiskMarshal & Kephar Moses)."""

import pytest


@pytest.mark.skip(reason="Pending implementation by Clem & RiskMarshal on feature/items")
def test_add_edit_toggle_and_delete_item(client):
    """User can add, edit, toggle done/open, and delete items in their list."""


@pytest.mark.skip(reason="Pending implementation by Clem & RiskMarshal on feature/items")
def test_open_items_count_updates_on_toggle(client):
    """Each list accurately displays the count of open (not done) items."""
