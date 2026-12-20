# Tests for controllers/catalog.py
# Data comes from the TEST_ data in conftest.py.
from datetime import datetime

from repositories import buildings as buildings_repo
from tests.conftest import TEST_BUILDINGS


# --- GET /filters ------------------------------------------------------------
def test_filters_returns_all_options(client):
    response = client.get("/filters")

    assert response.status_code == 200
    assert response.json() == {
        "styles": [
            {"id": 1, "name": "roman"},
            {"id": 2, "name": "romanesque"},
            {"id": 3, "name": "gothic"},
        ],
        "countries": ["France", "Germany", "Italy"],  # A to Z
        "centuries": [1, 11, 12],  # oldest first
    }


def test_filters_have_no_duplicates(client, monkeypatch):
    # a second Italian building from the 1st century
    extra = TEST_BUILDINGS[0].model_copy(update={"id": 4, "year_built": 72})
    monkeypatch.setattr(buildings_repo, "BUILDINGS", TEST_BUILDINGS + [extra])

    body = client.get("/filters").json()

    assert body["countries"] == ["France", "Germany", "Italy"]
    assert body["centuries"] == [1, 11, 12]


def test_filters_put_bc_centuries_first(client, monkeypatch):
    bc = TEST_BUILDINGS[0].model_copy(update={"id": 4, "year_built": -16})  # 16 BC
    monkeypatch.setattr(buildings_repo, "BUILDINGS", TEST_BUILDINGS + [bc])

    assert client.get("/filters").json()["centuries"] == [-1, 1, 11, 12]


def test_filters_empty_without_buildings(client, monkeypatch):
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [])

    body = client.get("/filters").json()

    assert (body["countries"], body["centuries"]) == ([], [])
    assert len(body["styles"]) == 3  # styles don't depend on buildings


# --- GET /stats --------------------------------------------------------------
def test_stats(client):
    response = client.get("/stats")

    assert response.status_code == 200
    assert response.json() == {
        "buildings": 3,
        "styles": 3,
        "countries": 3,
        "earliest_year": 80,  # Colosseum
        "latest_year": 1163,  # Notre-Dame
        "last_updated": "2026-12-03T00:00:00",
    }


def test_stats_span_includes_bc(client, monkeypatch):
    bc = TEST_BUILDINGS[0].model_copy(update={"id": 4, "year_built": -16})  # 16 BC
    monkeypatch.setattr(buildings_repo, "BUILDINGS", TEST_BUILDINGS + [bc])

    assert client.get("/stats").json()["earliest_year"] == -16


def test_stats_last_updated_is_newest(client, monkeypatch):
    newer = TEST_BUILDINGS[1].model_copy(update={"updated_at": datetime(2026, 12, 20)})
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [TEST_BUILDINGS[0], newer, TEST_BUILDINGS[2]])

    assert client.get("/stats").json()["last_updated"] == "2026-12-20T00:00:00"


def test_stats_ignore_filters(client):
    # stats describe the whole atlas, so query params change nothing
    assert client.get("/stats", params={"style_id": 3}).json()["buildings"] == 3


def test_stats_without_buildings(client, monkeypatch):
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [])

    assert client.get("/stats").json() == {
        "buildings": 0,
        "styles": 3,
        "countries": 0,
        "earliest_year": None,
        "latest_year": None,
        "last_updated": None,
    }
