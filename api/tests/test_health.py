# Tests for controllers/health.py

# --- GET /health -------------------------------------------------------------
def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- Errors ------------------------------------------------------------------
def test_health_rejects_post(client):
    response = client.post("/health")

    assert response.status_code == 405  # Method Not Allowed


def test_unknown_path_returns_404(client):
    response = client.get("/does-not-exist")

    assert response.status_code == 404
