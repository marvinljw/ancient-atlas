from datetime import datetime, timezone

from fastapi import APIRouter

from models.building import Building

# prefix: every route in this file starts with /buildings
# tags:   groups these routes together on the /docs page
router = APIRouter(prefix="/buildings", tags=["buildings"])


# --- Fake data (temporary, replaced by Postgres later) ---------------------
BUILDINGS = [
    Building(
        id=1,
        name="Colosseum",
        style="roman",
        country="Italy",
        year_built=80,
        created_at=datetime(2026, 12, 3, tzinfo=timezone.utc),
    ),
    # TODO (you): add a romanesque and a gothic building here
]


# --- Endpoints -------------------------------------------------------------
@router.get("")  # prefix + '' = GET /buildings
def list_buildings() -> list[Building]:
    return BUILDINGS
