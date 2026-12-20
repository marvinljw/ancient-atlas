from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from models.dto.building_detail_response import BuildingDetailResponse
from models.dto.building_list_response import BuildingListResponse
from models.dto.building_summary_response import BuildingSummaryResponse
from services import buildings as buildings_service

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
    page: Annotated[int, Query(ge=1)] = 1,  # 1 = first page
) -> BuildingListResponse:
    if century == 0:  # no rule for "not equal to", so check it by hand
        raise HTTPException(status_code=422, detail="century cannot be 0")
    return buildings_service.list_buildings(query, style_id, country, century, page)


# Must come BEFORE "/{id}": FastAPI tries routes in order, and "/{id}" would
# otherwise catch "featured" and reject it as a non-number (422).
@router.get("/featured")  # GET /buildings/featured
def get_featured_building() -> BuildingSummaryResponse:
    building = buildings_service.get_featured_building()
    if building is None:
        raise HTTPException(status_code=404, detail="No buildings yet")
    return building


@router.get("/{id}")  # prefix + "/{id}" = GET /buildings/3
def get_building(id: Annotated[int, Path(ge=1)]) -> BuildingDetailResponse:
    building = buildings_service.get_building(id)
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    return building
