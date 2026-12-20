# Tests for controllers/buildings.py
# Data comes from TEST_BUILDINGS in conftest.py, not the app's sample data.
from datetime import date, timedelta

import pytest

from repositories import buildings as buildings_repo
from services import buildings as buildings_service
from tests.conftest import TEST_BUILDINGS
from utils.dates import century_of
from utils.text import fold


def ids(response):
    """The building ids in a list response, e.g. [1, 3]."""
    return [b["id"] for b in response.json()["items"]]


# --- GET /buildings ----------------------------------------------------------
def test_list_returns_all_buildings(client):
    response = client.get("/buildings")

    assert response.status_code == 200
    assert ids(response) == [1, 2, 3]


def test_list_items_have_card_fields(client):
    building = client.get("/buildings").json()["items"][0]

    for field in ["id", "style_id", "name", "city", "country", "year_built",
                  "is_year_built_approx", "latitude", "longitude", "hero_image"]:
        assert field in building


def test_list_items_leave_out_detail_fields(client):
    building = client.get("/buildings").json()["items"][0]

    for field in ["history", "architects", "images", "heights", "features"]:
        assert field not in building  # only on GET /buildings/{id}


def test_list_hero_image_is_position_0(client):
    building = client.get("/buildings").json()["items"][0]  # Colosseum has 2 photos

    assert building["hero_image"]["position"] == 0
    assert building["hero_image"]["building_id"] == building["id"]


def test_list_hero_image_is_null_without_photos(client, monkeypatch):
    monkeypatch.setattr(buildings_repo, "BUILDING_IMAGES", [])  # no photos at all

    assert all(b["hero_image"] is None for b in client.get("/buildings").json()["items"])


@pytest.mark.parametrize(
    "params, expected_ids",
    [
        ({"query": "notre"}, [3]),  # name contains
        ({"query": "NOTRE"}, [3]),  # case-insensitive
        ({"query": "cathedral"}, [2]),  # searches the name only
        ({"query": "e"}, [1, 2, 3]),  # several matches
        ({"style_id": 1}, [1]),
        ({"country": "Italy"}, [1]),  # exact value from the /filters dropdown
        ({"country": "italy"}, []),  # exact match: no case folding for dropdown values
        ({"century": 12}, [3]),
        ({"style_id": 3, "country": "France"}, [3]),  # filters combine (AND)
        ({"style_id": 3, "country": "Italy"}, []),  # no match is still 200
    ],
)
def test_list_filters(client, params, expected_ids):
    response = client.get("/buildings", params=params)

    assert response.status_code == 200
    assert ids(response) == expected_ids


def test_list_is_oldest_first(client, monkeypatch):
    monkeypatch.setattr(buildings_repo, "BUILDINGS", list(reversed(TEST_BUILDINGS)))

    assert ids(client.get("/buildings")) == [1, 2, 3]  # years 80, 1030, 1163


@pytest.mark.parametrize(
    "params, expected_ids",
    [
        ({}, [1, 2]),  # page 1 by default
        ({"page": 2}, [3]),  # last page, only 1 left
        ({"page": 3}, []),  # past the end: empty page, still 200
    ],
)
def test_list_pages(client, monkeypatch, params, expected_ids):
    monkeypatch.setattr(buildings_service, "PAGE_SIZE", 2)  # 3 test buildings -> 2 pages

    response = client.get("/buildings", params=params)

    assert response.status_code == 200
    assert ids(response) == expected_ids


def test_list_page_info(client, monkeypatch):
    monkeypatch.setattr(buildings_service, "PAGE_SIZE", 2)

    body = client.get("/buildings", params={"page": 2}).json()

    assert body["page"] == 2
    assert body["page_size"] == 2
    assert body["total"] == 3  # all matches, not just this page
    assert body["total_pages"] == 2  # 3 buildings / 2 per page, rounded up


def test_list_defaults_to_page_1_of_24(client):
    body = client.get("/buildings").json()

    assert (body["page"], body["page_size"], body["total_pages"]) == (1, 24, 1)


def test_list_ignores_page_size_param(client):
    body = client.get("/buildings", params={"page_size": 2}).json()

    assert body["page_size"] == 24  # the client can't change it


def test_list_total_counts_filtered_matches(client):
    body = client.get("/buildings", params={"query": "notre"}).json()

    assert (body["total"], body["total_pages"]) == (1, 1)


def test_list_no_matches_has_zero_pages(client):
    body = client.get("/buildings", params={"query": "zzz"}).json()

    assert (body["total"], body["total_pages"], body["items"]) == (0, 0, [])


def test_approx_year_flag_reaches_list_and_detail(client, monkeypatch):
    # Pantheon-style date: only roughly known
    approx = TEST_BUILDINGS[0].model_copy(update={"is_year_built_approx": True})
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [approx] + TEST_BUILDINGS[1:])

    listed = client.get("/buildings").json()["items"]
    assert [b["is_year_built_approx"] for b in listed] == [True, False, False]
    assert client.get("/buildings/1").json()["is_year_built_approx"] is True


@pytest.mark.parametrize(
    "query",
    ["carree", "CARREE", "Carrée", "carrée", "maison carree"],
)
def test_search_ignores_accents_and_case(client, monkeypatch, query):
    accented = TEST_BUILDINGS[0].model_copy(update={"id": 4, "name": "Maison Carrée"})
    monkeypatch.setattr(buildings_repo, "BUILDINGS", TEST_BUILDINGS + [accented])

    assert ids(client.get("/buildings", params={"query": query})) == [4]


def test_search_accented_query_finds_plain_name(client):
    # the user types an accent the stored name doesn't have
    assert ids(client.get("/buildings", params={"query": "nötre"})) == [3]


@pytest.mark.parametrize(
    "text, folded",
    [("Carrée", "carree"), ("NÎMES", "nimes"), ("Straße", "strasse"), ("plain", "plain")],
)
def test_fold(text, folded):
    assert fold(text) == folded


# --- GET /buildings: errors --------------------------------------------------
@pytest.mark.parametrize(
    "params",
    [
        {"style_id": "gothic"},  # must be a number
        {"style_id": -1},  # ids start at 1
        {"century": "twelfth"},  # must be a number
        {"century": 0},  # there is no century 0 (1 BC is followed by AD 1)
        {"query": "x" * 101},  # too long (max 100 characters)
        {"page": 0},  # pages start at 1
    ],
)
def test_list_rejects_invalid_filters(client, params):
    response = client.get("/buildings", params=params)

    assert response.status_code == 422  # Unprocessable Entity (validation error)

def test_list_ignores_unknown_params(client):
    response = client.get("/buildings", params={"colour": "red"})

    assert response.status_code == 200
    assert ids(response) == [1, 2, 3]


def test_list_empty_query_returns_all(client):
    response = client.get("/buildings", params={"query": ""})

    assert response.status_code == 200
    assert ids(response) == [1, 2, 3]


# --- GET /buildings/featured -------------------------------------------------
def test_featured_returns_a_building(client):
    response = client.get("/buildings/featured")

    assert response.status_code == 200  # not 422: route is declared before /{id}
    assert response.json()["id"] in [1, 2, 3]
    assert response.json()["hero_image"]["position"] == 0


def featured_on(client, monkeypatch, day: date) -> int:
    """The featured building id when 'today' is `day`."""
    monkeypatch.setattr(buildings_service, "today_in_singapore", lambda: day)
    return client.get("/buildings/featured").json()["id"]


def test_featured_is_the_same_all_day(client, monkeypatch):
    day = date(2026, 12, 18)

    assert featured_on(client, monkeypatch, day) == featured_on(client, monkeypatch, day)


def test_featured_rotates_daily(client, monkeypatch):
    start = date(2026, 12, 18)

    picks = [featured_on(client, monkeypatch, start + timedelta(days=n)) for n in range(3)]

    assert sorted(picks) == [1, 2, 3]  # 3 days in a row = each building once


def test_featured_works_with_id_gaps(client, monkeypatch):
    # building 2 deleted: ids are 1 and 3, count is 2
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [TEST_BUILDINGS[0], TEST_BUILDINGS[2]])
    start = date(2026, 12, 18)

    picks = [featured_on(client, monkeypatch, start + timedelta(days=n)) for n in range(2)]

    assert sorted(picks) == [1, 3]  # every day still finds a building


def test_featured_404_when_no_buildings(client, monkeypatch):
    monkeypatch.setattr(buildings_repo, "BUILDINGS", [])

    response = client.get("/buildings/featured")

    assert response.status_code == 404
    assert response.json() == {"detail": "No buildings yet"}


# --- GET /buildings/{id} --------------------------------------------
def test_get_building(client):
    response = client.get("/buildings/3")

    assert response.status_code == 200
    assert response.json()["name"] == "Notre-Dame de Paris"


def test_get_building_includes_child_lists(client):
    body = client.get("/buildings/3").json()

    assert {"images", "heights", "features"} <= body.keys()
    # every child row belongs to this building
    for key in ("images", "heights", "features"):
        assert all(row["building_id"] == 3 for row in body[key])


def test_get_building_images_hero_first(client):
    images = client.get("/buildings/1").json()["images"]

    assert [i["position"] for i in images] == [0, 1]


def test_get_building_heights_tallest_first(client):
    heights = client.get("/buildings/3").json()["heights"]

    assert [(h["height"], h["part"]) for h in heights] == [(90, "spire"), (69, "tower")]
    assert heights[0]["end_date"] == "2019-04-15"  # the spire burned


def test_get_building_features_by_source(client):
    assert {f["source"] for f in client.get("/buildings/3").json()["features"]} == {"wikidata"}
    assert {f["source"] for f in client.get("/buildings/1").json()["features"]} == {"ai"}


def test_get_building_without_heights_returns_empty_list(client):
    body = client.get("/buildings/2").json()

    assert body["heights"] == []  # empty list, not missing or null


# --- GET /buildings/{id}: errors ------------------------------------
def test_get_building_not_found(client):
    response = client.get("/buildings/99")

    assert response.status_code == 404
    assert response.json() == {"detail": "Building not found"}


@pytest.mark.parametrize("bad_id", ["abc", "0", "-5"])
def test_get_building_rejects_invalid_id(client, bad_id):
    response = client.get(f"/buildings/{bad_id}")

    assert response.status_code == 422  # invalid id, not "missing" (404)


# --- century_of (helper) -----------------------------------------------------
@pytest.mark.parametrize(
    "year, century",
    [
        (80, 1),
        (100, 1),  # 100 is still the 1st century
        (101, 2),
        (1163, 12),
        (-16, -1),  # 16 BC = 1st century BC
    ],
)
def test_century_of(year, century):
    assert century_of(year) == century
