# Service: business logic for buildings. Controllers call these functions;
# these call the repository and turn its entities (table rows) into DTOs.
# No HTTP here (no status codes, no HTTPException): that stays in the controller.
import math
from datetime import date, datetime
from zoneinfo import ZoneInfo

from models.dto.building_detail_response import BuildingDetailResponse
from models.dto.building_list_response import BuildingListResponse
from models.dto.building_summary_response import BuildingSummaryResponse
from models.entities.building import Building
from repositories import buildings as buildings_repo

# Buildings per page on GET /buildings. Fixed by the API, not chosen by the client.
PAGE_SIZE = 24

# The featured building changes at midnight in this time zone.
FEATURED_TIMEZONE = ZoneInfo("Asia/Singapore")


def to_summary(building: Building) -> BuildingSummaryResponse:
    """Entity -> card DTO: the card fields plus the hero photo (position 0)."""
    return BuildingSummaryResponse(
        **building.model_dump(include=set(BuildingSummaryResponse.model_fields)),
        hero_image=buildings_repo.get_hero_image(building.id),
    )


def list_buildings(query=None, style_id=None, country=None, century=None,
                   page=1) -> BuildingListResponse:
    """One page of matching buildings (hero photo only) plus paging info."""
    offset = (page - 1) * PAGE_SIZE  # page 1 skips 0, page 2 skips 24, ...
    found = buildings_repo.search_buildings(query, style_id, country, century,
                                            limit=PAGE_SIZE, offset=offset)
    total = buildings_repo.count_matching(query, style_id, country, century)
    return BuildingListResponse(
        page=page,
        page_size=PAGE_SIZE,
        total=total,
        total_pages=math.ceil(total / PAGE_SIZE),  # 25 buildings / 24 per page = 2 pages
        items=[to_summary(b) for b in found],
    )


def today_in_singapore() -> date:
    """Today's date in Singapore. Its own function so tests can swap it for a fixed date."""
    return datetime.now(FEATURED_TIMEZONE).date()


def get_featured_building() -> BuildingSummaryResponse | None:
    """Building of the day: the same one all day, a different one tomorrow.

    Picks from all buildings. None only if there are no buildings at all.
    """
    today = today_in_singapore()
    count = buildings_repo.count_buildings()
    if count == 0:
        return None

    # toordinal() = days since 1 Jan of year 1, so it goes up by 1 each day.
    # % count turns it into a valid position and cycles through every building.
    position = today.toordinal() % count
    return to_summary(buildings_repo.get_building_at(position))


def get_building(building_id: int) -> BuildingDetailResponse | None:
    """The building with its photos, heights and features, or None if not found."""
    building = buildings_repo.get_building(building_id)
    if building is None:
        return None
    return BuildingDetailResponse(
        **building.model_dump(),
        images=buildings_repo.get_images(building_id),
        heights=buildings_repo.get_heights(building_id),
        features=buildings_repo.get_features(building_id),
    )
