"""Lists QA tests (Owners: LuckyME! & Kephar Moses)."""

import pytest


@pytest.mark.skip(reason="Pending implementation by LuckyME! on feature/lists")
def test_create_rename_and_delete_list(client):
    """Logged-in user can create, rename, and delete their own list."""


@pytest.mark.skip(reason="Pending implementation by LuckyME! on feature/lists")
def test_user_only_sees_own_lists(client):
    """Dashboard displays all lists for the logged-in user and none from others."""
