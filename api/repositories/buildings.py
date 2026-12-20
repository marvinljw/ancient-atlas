# Repository: data access for buildings. Controllers call these functions and never touch
# the data directly. When Postgres arrives, only this file changes (the list
# and loops become SQL queries); the controllers stay the same.
from datetime import date, datetime

from models.entities.building import Building
from models.entities.building_feature import BuildingFeature
from models.entities.building_height import BuildingHeight
from models.entities.building_image import BuildingImage
from utils.dates import century_of
from utils.text import fold

# --- Fake data (temporary, replaced by Postgres later) ---------------------
BUILDINGS = [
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

# Photos: real Wikimedia Commons files (the building's Wikidata image, P18).
# position 0 = hero photo.
BUILDING_IMAGES = [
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
BUILDING_HEIGHTS = [
    BuildingHeight(id=1, building_id=1, height=48),                 # whole building
    BuildingHeight(id=2, building_id=3, height=69, part="tower"),
    BuildingHeight(id=3, building_id=3, height=90, part="spire",
                   end_date=date(2019, 4, 15)),                     # burned in the fire
]

# Key features. Notre-Dame has Wikidata parts (P527), so source="wikidata".
# The Colosseum and Speyer have none, so they get AI-drafted ones.
BUILDING_FEATURES = [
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


# --- Search (GET /buildings) ---------------------------------------------
def matches(b: Building, query, style_id, country, century) -> bool:
    """True if the building passes every filter that was given.

    Name search uses fold(): case and accents are ignored, so "carree"
    finds "Maison Carrée". In Postgres: unaccent(lower(name)) LIKE ...
    Country is an exact match: the value always comes from the /filters
    dropdown, so it's spelled exactly as stored, and the plain country
    index can be used. In Postgres: country = 'France'
    """
    return (
        (query is None or fold(query) in fold(b.name))
        and (style_id is None or b.style_id == style_id)
        and (country is None or b.country == country)
        and (century is None or century_of(b.year_built) == century)
    )


def search_buildings(query=None, style_id=None, country=None, century=None,
                     limit=24, offset=0) -> list[Building]:
    """One page of matching buildings, oldest first (id breaks ties).

    SQL: SELECT ... WHERE <filters> ORDER BY year_built, id LIMIT limit OFFSET offset
    """
    found = [b for b in BUILDINGS if matches(b, query, style_id, country, century)]
    found.sort(key=lambda b: (b.year_built, b.id))
    return found[offset:offset + limit]


def count_matching(query=None, style_id=None, country=None, century=None) -> int:
    """How many buildings match the filters, across all pages.

    SQL: SELECT count(*) FROM buildings WHERE <filters>
    """
    return sum(1 for b in BUILDINGS if matches(b, query, style_id, country, century))


# --- Catalog (GET /filters, GET /stats) ---------------------------------
def list_countries() -> list[str]:
    """Every country that has a building, A to Z, no duplicates.

    SQL: SELECT DISTINCT country FROM buildings ORDER BY country
    """
    return sorted({b.country for b in BUILDINGS})


def list_centuries() -> list[int]:
    """Every century that has a building, oldest first, no duplicates.

    SQL: SELECT DISTINCT <century of year_built> FROM buildings ORDER BY 1
    """
    return sorted({century_of(b.year_built) for b in BUILDINGS})


def count_countries() -> int:
    """How many different countries have buildings.

    SQL: SELECT count(DISTINCT country) FROM buildings
    """
    return len({b.country for b in BUILDINGS})


def get_year_span() -> tuple[int | None, int | None]:
    """(earliest, latest) year_built, or (None, None) if there are no buildings.

    SQL: SELECT min(year_built), max(year_built) FROM buildings
    """
    years = [b.year_built for b in BUILDINGS]
    return (min(years), max(years)) if years else (None, None)


def get_last_updated() -> datetime | None:
    """The newest updated_at of any building, or None if there are none.

    SQL: SELECT max(updated_at) FROM buildings
    """
    return max((b.updated_at for b in BUILDINGS), default=None)


# --- One building (GET /buildings/{id}) ----------------------------------
def get_building(building_id: int) -> Building | None:
    """The building with this id, or None if there isn't one."""
    for building in BUILDINGS:
        if building.id == building_id:
            return building
    return None


# --- Building of the day (GET /buildings/featured) -----------------------
def count_buildings() -> int:
    """How many buildings there are.  SQL: SELECT count(*) FROM buildings"""
    return len(BUILDINGS)


def get_building_at(position: int) -> Building | None:
    """The building at this position when sorted by id (0 = first), or None.

    Position, not id: ids can have gaps (deleted rows), positions never do.
    SQL: SELECT * FROM buildings ORDER BY id OFFSET position LIMIT 1
    """
    by_id = sorted(BUILDINGS, key=lambda b: b.id)
    if 0 <= position < len(by_id):
        return by_id[position]
    return None


# --- Photos --------------------------------------------------------------
def get_images(building_id: int) -> list[BuildingImage]:
    """Photos of one building, hero photo (position 0) first."""
    images = [i for i in BUILDING_IMAGES if i.building_id == building_id]
    return sorted(images, key=lambda i: i.position)


def get_hero_image(building_id: int) -> BuildingImage | None:
    """The building's hero photo (position 0), or None if it has no photos."""
    for image in BUILDING_IMAGES:
        if image.building_id == building_id and image.position == 0:
            return image
    return None


# --- Heights -------------------------------------------------------------
def get_heights(building_id: int) -> list[BuildingHeight]:
    """Heights of one building, tallest first."""
    heights = [h for h in BUILDING_HEIGHTS if h.building_id == building_id]
    return sorted(heights, key=lambda h: h.height, reverse=True)


# --- Key features --------------------------------------------------------
def get_features(building_id: int) -> list[BuildingFeature]:
    """Key features of one building, in the order they were added."""
    return [f for f in BUILDING_FEATURES if f.building_id == building_id]
