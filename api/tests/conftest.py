# Shared test setup. pytest loads this file automatically before the tests.
#
# TODO (future): add integration tests against a real Postgres.
#   Start a throwaway Postgres (Docker or CI service), load db/schema.sql plus
#   known test rows, run the API against it, then wipe it. That also tests the
#   SQL itself, which this mocked data can't. Keep these mocked unit tests too:
#   they're fast and need no database.
from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient

from repositories import buildings as buildings_repo
from repositories import styles as styles_repo
from main import app
from models.entities.building import Building
from models.entities.building_feature import BuildingFeature
from models.entities.building_height import BuildingHeight
from models.entities.building_image import BuildingImage
from models.entities.style import Style
from models.entities.style_feature import StyleFeature


# Test-only data: a copy of the sample buildings in repositories/buildings.py.
# It's a copy (not an import) on purpose, so editing the sample data
# can't break the tests.
TEST_BUILDINGS = [
    Building(
        id=1,
        style_id=1,  # roman
        name="Colosseum",
        building_type="amphitheatre",
        substyle=None,
        summary="The largest amphitheatre of ancient Rome, finished in AD 80 under Emperor Titus.",
        history=(
            "Begun under Vespasian around AD 72 and completed by his son Titus in 80, "
            "the Colosseum held gladiator fights and public spectacles for up to 50,000 people. "
            "Earthquakes and stone robbing in the Middle Ages left it a partial ruin."
        ),
        city="Rome",
        country="Italy",
        year_built=80,
        is_year_built_approx=False,  # Wikidata: exact year
        materials=["travertine", "tuff", "brick", "Roman concrete"],
        architects=[],
        latitude=41.890278,
        longitude=12.492222,
        wikidata_id="Q10285",
        wikipedia_url="https://en.wikipedia.org/wiki/Colosseum",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Building(
        id=2,
        style_id=2,  # romanesque
        name="Speyer Cathedral",
        building_type="cathedral",
        substyle=None,
        summary="One of the largest Romanesque churches in the world, begun in 1030 by Emperor Conrad II.",
        history=(
            "Built as a burial church for the Salian emperors, Speyer Cathedral was consecrated in 1061. "
            "Its groin-vaulted nave was one of the boldest of its time. "
            "It was badly damaged in 1689 and later restored."
        ),
        city="Speyer",
        country="Germany",
        year_built=1030,
        is_year_built_approx=False,  # Wikidata: exact year
        materials=["red sandstone"],
        architects=[],
        latitude=49.317222,
        longitude=8.4425,
        wikidata_id="Q22720",
        wikipedia_url="https://en.wikipedia.org/wiki/Speyer_Cathedral",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Building(
        id=3,
        style_id=3,  # gothic
        name="Notre-Dame de Paris",
        building_type="cathedral",
        substyle="French Gothic",
        summary="The early Gothic cathedral of Paris, begun in 1163 and reopened in 2024 after the fire of 2019.",
        history=(
            "Construction began in 1163 under Bishop Maurice de Sully, on an island in the Seine. "
            "Its flying buttresses let the walls rise higher and open up for large windows. "
            "A fire in April 2019 destroyed the roof and spire; the cathedral reopened in December 2024."
        ),
        city="Paris",
        country="France",
        year_built=1163,
        is_year_built_approx=False,  # Wikidata: exact year
        materials=["limestone"],
        architects=["Jean de Chelles", "Pierre de Montreuil"],
        latitude=48.853,
        longitude=2.3498,
        wikidata_id="Q2981",
        wikipedia_url="https://en.wikipedia.org/wiki/Notre-Dame_de_Paris",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
]


# Copies of the child rows in repositories/buildings.py (same reason as above).
# Photos: real Wikimedia Commons files (the building's Wikidata image, P18).
# position 0 = hero photo.
TEST_BUILDING_IMAGES = [
    BuildingImage(id=1, building_id=1, position=0,
                  url="https://upload.wikimedia.org/wikipedia/commons/d/de/Colosseo_2020.jpg",
                  caption="Exterior", author="FeaturedPics", licence="CC BY-SA 4.0"),
    BuildingImage(id=2, building_id=1, position=1,
                  url="https://upload.wikimedia.org/wikipedia/commons/f/f5/Panoramic_photograph_of_interior_of_Colosseum.jpg",
                  caption="Interior", author="ThePhotografer", licence="CC BY-SA 4.0"),
    BuildingImage(id=3, building_id=2, position=0,
                  url="https://upload.wikimedia.org/wikipedia/commons/0/06/Speyer-Dom-01-Suedseite_vom_Technikmuseum-gje.jpg",
                  caption="South side", author="Gerd Eichmann", licence="CC BY-SA 4.0"),
    BuildingImage(id=4, building_id=2, position=1,
                  url="https://upload.wikimedia.org/wikipedia/commons/4/40/Aerial_image_of_the_Speyer_Cathedral_%28view_from_the_southwest%29_%28cropped%29.jpg",
                  caption="Aerial view from the southwest", author="Carsten Steger", licence="CC BY-SA 4.0"),
    BuildingImage(id=5, building_id=3, position=0,
                  url="https://upload.wikimedia.org/wikipedia/commons/a/af/Notre-Dame_de_Paris_2013-07-24.jpg",
                  caption="West facade", author="P e z i", licence="CC BY-SA 3.0"),
]

# Heights from Wikidata (P2048). Speyer has none here on purpose: the detail
# page must cope with an empty list.
TEST_BUILDING_HEIGHTS = [
    BuildingHeight(id=1, building_id=1, height=48),                 # whole building
    BuildingHeight(id=2, building_id=3, height=69, part="tower"),
    BuildingHeight(id=3, building_id=3, height=90, part="spire",
                   end_date=date(2019, 4, 15)),                     # burned in the fire
]

# Key features. Notre-Dame has Wikidata parts (P527), so source="wikidata".
# The Colosseum and Speyer have none, so they get AI-drafted ones.
TEST_BUILDING_FEATURES = [
    BuildingFeature(id=1, building_id=1, source="ai", title="Arena and hypogeum",
                    description="A sand-covered wooden floor over tunnels where animals and fighters waited."),
    BuildingFeature(id=2, building_id=1, source="ai", title="Three orders of columns",
                    description="Doric, Ionic and Corinthian half-columns on the outer wall, one order per level."),
    BuildingFeature(id=3, building_id=2, source="ai", title="Imperial crypt",
                    description="One of the largest Romanesque crypts, burial place of eight emperors and kings."),
    BuildingFeature(id=4, building_id=2, source="ai", title="Groin-vaulted nave",
                    description="Among the earliest large stone vaults over a nave in Europe."),
    BuildingFeature(id=5, building_id=3, source="wikidata", wikidata_id="Q63168906",
                    title="South rose window", description="rose window"),
    BuildingFeature(id=6, building_id=3, source="wikidata", wikidata_id="Q63169252",
                    title="Gargoyles"),                             # Wikidata has no description
    BuildingFeature(id=7, building_id=3, source="wikidata", wikidata_id="Q63170328",
                    title="Spire", description="spire of the cathedral of Notre-Dame de Paris"),
    BuildingFeature(id=8, building_id=3, source="wikidata", wikidata_id="Q63339908",
                    title="Portal of the Last Judgement"),
]



# Copy of the sample styles in repositories/styles.py (same reason as above).
TEST_STYLES = [
    Style(
        id=1,
        name="roman",
        summary="The Romans took the column and the temple front from the Greeks and added the arch, the vault and concrete.",
        start_year=-100,  # c. 100 BC
        end_year=400,
        arches="Round",
        ceilings="Concrete vaults and domes",
        walls="Concrete faced with brick or stone",
        windows="Few on temples, large in baths",
        weight_carried_by="Massive walls and piers",
        built_for="Temples, amphitheatres, aqueducts, baths",
        construction=(
            "Roman concrete mixed lime mortar, volcanic ash and rubble. It could be poured into "
            "curved formwork and even set underwater. Builders usually hid it behind a facing of "
            "brick or cut stone."
        ),
        history=(
            "Roman building spread with the empire, from Britain to the Middle East. After the "
            "Western Empire fell in 476, large building projects in the West mostly stopped. Many "
            "Roman buildings survived because they were reused: the Pantheon has been a church since 609."
        ),
        image_url=None,
        image_caption="A temple front on a podium, as on the Maison Carrée",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Style(
        id=2,
        name="romanesque",
        summary="Around the year 1000, western Europe began building in stone on a large scale again, reviving the Roman round arch.",
        start_year=1000,
        end_year=1200,
        arches="Round",
        ceilings="Stone barrel and groin vaults",
        walls="Thick masonry",
        windows="Small and few",
        weight_carried_by="Thick walls",
        built_for="Abbeys and pilgrimage churches",
        construction=(
            "Walls were often two faces of cut stone with rubble packed between them. A stone vault "
            "pushes outward along the whole wall, so builders kept walls thick and openings small."
        ),
        history=(
            "Monasteries and pilgrimage drove much of the building. The style varied by region: "
            "banded marble in Pisa, Norman vaults in Durham, imperial scale in Speyer. The name was "
            "coined in the 19th century, for buildings that looked \"Roman-like\"."
        ),
        image_url=None,
        image_caption="Nave, side aisles, crossing tower and a stepped portal",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Style(
        id=3,
        name="gothic",
        summary="Pointed arches, rib vaults and flying buttresses let Gothic builders raise taller walls filled with stained glass.",
        start_year=1140,
        end_year=1500,
        arches="Pointed",
        ceilings="Stone rib vaults",
        walls="Thin, between piers",
        windows="Large, filled with stained glass",
        weight_carried_by="Piers and flying buttresses",
        built_for="Cathedrals and royal chapels",
        construction=(
            "Teams of masons worked from drawings and templates, and passed their methods down over "
            "generations. Some cathedrals took centuries: Cologne was begun in 1248 and finished in 1880."
        ),
        history=(
            "Gothic began in the 1140s at the abbey of Saint-Denis, north of Paris, and spread across "
            "Europe until the Renaissance. Renaissance writers called it \"Gothic\" as an insult. "
            "It returned in the 19th-century Gothic Revival."
        ),
        image_url=None,
        image_caption="Twin spires, a rose window and pointed portals",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
]

TEST_STYLE_FEATURES = [
    # roman
    StyleFeature(id=1, style_id=1, position=0, title="Round arches",
                 description="Semicircular arches, often repeated in long arcades on amphitheatres and aqueducts."),
    StyleFeature(id=2, style_id=1, position=1, title="Concrete vaults and domes",
                 description="The Pantheon's dome, 43 m across, is still the largest unreinforced concrete dome in the world."),
    StyleFeature(id=3, style_id=1, position=2, title="Classical columns",
                 description="Doric, Ionic and Corinthian columns, often applied as decoration."),
    StyleFeature(id=4, style_id=1, position=3, title="Temple fronts on a podium",
                 description="A raised base, steps at the front only, and a portico of columns."),
    StyleFeature(id=5, style_id=1, position=4, title="Engineering at scale",
                 description="Aqueducts, bridges, baths and amphitheatres built to serve whole cities."),
    # romanesque
    StyleFeature(id=6, style_id=2, position=0, title="Round arches",
                 description="Over doors, windows and the arcades of the nave."),
    StyleFeature(id=7, style_id=2, position=1, title="Thick walls and massive piers",
                 description="The walls carry the weight of the stone vault, so they have to be heavy."),
    StyleFeature(id=8, style_id=2, position=2, title="Small windows",
                 description="Every opening weakens the wall, so interiors are dim and solid."),
    StyleFeature(id=9, style_id=2, position=3, title="Barrel and groin vaults",
                 description="Stone ceilings replace timber roofs."),
    StyleFeature(id=10, style_id=2, position=4, title="Carved portals",
                 description="Doorways stepped back in several arches, with a carved tympanum above."),
    # gothic
    StyleFeature(id=11, style_id=3, position=0, title="Pointed arches",
                 description="They send weight down more steeply than a round arch."),
    StyleFeature(id=12, style_id=3, position=1, title="Rib vaults",
                 description="Stone ribs carry the ceiling's weight down to the piers."),
    StyleFeature(id=13, style_id=3, position=2, title="Flying buttresses",
                 description="External arches that brace the walls from outside."),
    StyleFeature(id=14, style_id=3, position=3, title="Stained glass and rose windows",
                 description="With the walls freed from carrying the roof, they open up into huge windows."),
    StyleFeature(id=15, style_id=3, position=4, title="Height and spires",
                 description="Naves and towers reach upward. Cologne's twin spires stand 157 m tall."),
]


@pytest.fixture
def client(monkeypatch):
    """A fake HTTP client that calls the app directly, no server needed.

    monkeypatch swaps the app's data for the TEST_ data during each test
    and puts the real data back afterwards.
    """
    # TO DO, postgres has no buildings
    monkeypatch.setattr(buildings_repo, "BUILDINGS", TEST_BUILDINGS)
    monkeypatch.setattr(buildings_repo, "BUILDING_IMAGES", TEST_BUILDING_IMAGES)
    monkeypatch.setattr(buildings_repo, "BUILDING_HEIGHTS", TEST_BUILDING_HEIGHTS)
    monkeypatch.setattr(buildings_repo, "BUILDING_FEATURES", TEST_BUILDING_FEATURES)
    monkeypatch.setattr(styles_repo, "STYLES", TEST_STYLES)
    monkeypatch.setattr(styles_repo, "STYLE_FEATURES", TEST_STYLE_FEATURES)
    return TestClient(app)
