"""Data persistence & cross-user isolation QA tests (Owners: Data Lead & Kephar Moses)."""

import pytest


@pytest.mark.skip(reason="Pending full feature integration on develop")
def test_lists_and_items_persist_across_sessions(client):
    """Logging in from a fresh test client/session shows the same server-stored data."""


@pytest.mark.skip(reason="Pending full feature integration on develop")
def test_user_cannot_read_or_modify_another_users_list_or_item(client):
    """Direct URL/POST requests to another user's list_id or item_id return 403/404."""
