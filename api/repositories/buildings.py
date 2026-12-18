# Repository: data access for buildings. Controllers call these functions and never touch
# the data directly. When Postgres arrives, only this file changes (the list
# and loops become SQL queries); the controllers stay the same.
from datetime import datetime

from models.entities.building import Building
from utils.dates import century_of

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
        materials=["travertine", "tuff", "brick", "Roman concrete"],
        architects=[],
        latitude=41.890278,
        longitude=12.492222,
        is_featured=False,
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
        materials=["red sandstone"],
        architects=[],
        latitude=49.317222,
        longitude=8.4425,
        is_featured=False,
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
        materials=["limestone"],
        architects=["Jean de Chelles", "Pierre de Montreuil"],
        latitude=48.853,
        longitude=2.3498,
        is_featured=True,
        wikidata_id="Q2981",
        wikipedia_url="https://en.wikipedia.org/wiki/Notre-Dame_de_Paris",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
]


def matches(b: Building, query, style_id, country, century) -> bool:
    """True if the building passes every filter that was given."""
    return (
        (query is None or query.lower() in b.name.lower())
        and (style_id is None or b.style_id == style_id)
        and (country is None or b.country.lower() == country.lower())
        and (century is None or century_of(b.year_built) == century)
    )


def search_buildings(query=None, style_id=None, country=None, century=None) -> list[Building]:
    return [b for b in BUILDINGS if matches(b, query, style_id, country, century)]


def get_building(building_id: int) -> Building | None:
    """The building with this id, or None if there isn't one."""
    for building in BUILDINGS:
        if building.id == building_id:
            return building
    return None
