from fastapi import APIRouter

from models.dto.filters_response import FiltersResponse
from models.dto.stats_response import StatsResponse
from services import catalog as catalog_service

# No prefix: these describe the whole atlas, so they sit at the top level.
router = APIRouter(tags=["catalog"])


# --- Endpoints -------------------------------------------------------------
@router.get("/filters")  # GET /filters
def get_filters() -> FiltersResponse:
    return catalog_service.get_filters()


@router.get("/stats")  # GET /stats
def get_stats() -> StatsResponse:
    return catalog_service.get_stats()
