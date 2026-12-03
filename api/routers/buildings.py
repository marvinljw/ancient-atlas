from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from db import buildings as buildings_db
from models.building import Building

# prefix: every route in this file starts with /buildings
# tags:   groups these routes together on the /docs page
router = APIRouter(prefix="/buildings", tags=["buildings"])

# --- Endpoints -------------------------------------------------------------
# Annotated[type, Query(...)] adds validation rules on top of the type.
# ge = greater than or equal, le = less than or equal.
# A value that breaks a rule gets a 422 response automatically.
@router.get("")  # prefix + '' = GET /buildings
def list_buildings(
    query: Annotated[str | None, Query(max_length=100)] = None,
    style_id: Annotated[int | None, Query(ge=1)] = None,
    country: Annotated[str | None, Query(max_length=100)] = None,
    century: Annotated[int | None, Query(ge=-10, le=21)] = None,  # -10 = 10th century BC
) -> list[Building]:
    if century == 0:  # no rule for "not equal to", so check it by hand
        raise HTTPException(status_code=422, detail="century cannot be 0")
    return buildings_db.search_buildings(query, style_id, country, century)


@router.get("/{building_id}")  # prefix + "/{building_id}" = GET /buildings/3
def get_building(building_id: Annotated[int, Path(ge=1)]) -> Building:
    building = buildings_db.get_building(building_id)
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    return building
