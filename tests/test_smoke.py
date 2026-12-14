"""Smoke tests verifying the scaffolded app boots and protects private routes."""


def test_health_endpoint(client):
    """The /health endpoint returns HTTP 200 OK."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_dashboard_redirects_signed_out_visitors(client):
    """Signed-out visitors hitting / are redirected to the login page."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_auth_pages_render(client):
    """Login and sign-up pages render cleanly with HTTP 200."""
    assert client.get("/auth/login").status_code == 200
    assert client.get("/auth/register").status_code == 200
