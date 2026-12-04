# Tests for routers/styles.py
# Data comes from TEST_STYLES / TEST_STYLE_FEATURES in conftest.py.


# --- GET /styles -------------------------------------------------------------
def test_list_returns_all_styles_oldest_first(client):
    response = client.get("/styles")

    assert response.status_code == 200
    assert [s["name"] for s in response.json()] == ["roman", "romanesque", "gothic"]


def test_each_style_has_only_its_own_features(client):
    for style in client.get("/styles").json():
        assert len(style["features"]) == 5
        assert all(f["style_id"] == style["id"] for f in style["features"])


def test_features_are_in_display_order(client):
    gothic = client.get("/styles").json()[2]

    assert [f["position"] for f in gothic["features"]] == [0, 1, 2, 3, 4]
    assert gothic["features"][0]["title"] == "Pointed arches"


# --- Errors ------------------------------------------------------------------
def test_style_by_id_does_not_exist(client):
    response = client.get("/styles/3")

    assert response.status_code == 404  # there is no /styles/{id} endpoint
