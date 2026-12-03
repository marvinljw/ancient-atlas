from fastapi import APIRouter, HTTPException

from db import buildings as buildings_db
from models.building import Building

# prefix: every route in this file starts with /buildings
# tags:   groups these routes together on the /docs page
router = APIRouter(prefix="/buildings", tags=["buildings"])

# --- Endpoints -------------------------------------------------------------
@router.get("")  # prefix + '' = GET /buildings
def list_buildings(
    query: str | None = None,
    style_id: int | None = None,
    country: str | None = None,
    century: int | None = None,
) -> list[Building]:
    return buildings_db.search_buildings(query, style_id, country, century)


@router.get("/{building_id}")  # prefix + "/{building_id}" = GET /buildings/3
def get_building(building_id: int) -> Building:
    building = buildings_db.get_building(building_id)
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    return building
